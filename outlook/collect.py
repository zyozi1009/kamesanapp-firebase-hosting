"""Build the display-only Japan three-hour outlook. No user coordinates or API keys."""
import concurrent.futures as futures
import io
import re
import subprocess
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode

import h5py
import numpy as np

UTC = timezone.utc
HOUR = 3600
OUTPUT = Path('outlook-candidate')
REGIONS = [line.split('\t') for line in Path(__file__).with_name('regions.tsv').read_text().splitlines()]
FIELDS = {
    'temperature_at_screen_level': ('air_temperature', b'K', 1.5),
    'wind_speed_at_10m': ('wind_speed', b'm s-1', 10),
    'precipitation_accumulation-PT03H': ('probability_of_lwe_thickness_of_precipitation_amount_above_threshold', b'1', None),
}
TEMP, WIND, RAIN = FIELDS
HOURLY_RAIN = "precipitation_accumulation-PT01H"


def get(url, *args):
    # Retry each public S3 read with a new buffer. Reusing a pipe after a reset
    # can prepend an incomplete response to the next HDF5 range.
    retries = 3 if '.amazonaws.com/' in url else 0
    for attempt in range(retries + 1):
        try:
            return subprocess.run(['curl', '--fail', '--silent', '--show-error', '--location',
                                   '--max-time', '25', '--connect-timeout', '8', *args, url],
                                  stdout=subprocess.PIPE, check=True).stdout
        except subprocess.CalledProcessError:
            if attempt == retries:
                raise
            time.sleep(2 ** attempt)


# Every layer occupies one compressed chunk. Avoid downloading the 14 other
# percentiles or the 26 other thresholds. The chunk offsets change with each file.
class RemoteFile(io.RawIOBase):
    def __init__(self, url, size):
        self.url, self.size, self.pos = url, size, 0
        self.blocks = {}

    def readable(self):
        return True

    def seekable(self):
        return True

    def seek(self, offset, whence=0):
        self.pos = [0, self.pos, self.size][whence] + offset
        return self.pos

    def tell(self):
        return self.pos

    def readinto(self, buf):
        n = min(len(buf), self.size - self.pos)
        if n <= 0:
            return 0
        for start, block in self.blocks.items():
            if start <= self.pos and self.pos + n <= start + len(block):
                break
        else:
            start = self.pos
            end = min(self.size, start + max(n, 65536))
            if len(self.blocks) >= 30 or end - start > 5_000_000:
                raise ValueError('Unexpected NetCDF layout')
            block = get(self.url, '--range', f'{start}-{end-1}')
            if len(block) != end - start:
                raise ValueError('Incomplete range')
            self.blocks[start] = block
        offset = self.pos - start
        buf[:n] = block[offset:offset+n]
        self.pos += n
        return n


def inventory(kind, cycle, rain=RAIN):
    product = 'global-gridded-' + kind
    base = f'https://met-office-{product}.s3.eu-west-2.amazonaws.com/'
    date = datetime.fromtimestamp(cycle, UTC)
    prefix = date.strftime(product + '/%Y/%m/%d/T%H00Z/')
    query = {'list-type': '2', 'prefix': prefix}
    files = {}
    for _ in range(10):
        xml = ET.fromstring(get(base + '?' + urlencode(query)))
        for item in xml.findall('{*}Contents'):
            key = item.findtext('{*}Key')
            stamp, _, field = key.split('/')[-1][:-3].split('-', 2)
            if field not in (TEMP, WIND, rain) or (kind == 'probabilities') != (field == rain):
                continue
            when = int(datetime.strptime(stamp, '%Y%m%dT%H%MZ').replace(tzinfo=UTC).timestamp())
            start = when - (HOUR if field == HOURLY_RAIN else 3 * HOUR if field == RAIN else 0)
            files[start, field] = (base + key, int(item.findtext('{*}Size')))
        token = xml.findtext('{*}NextContinuationToken')
        if not token:
            return files
        query['continuation-token'] = token
    raise ValueError('Truncated Met Office inventory')


def select_cycle(now):
    # UTC+9 midnight plus two days. Include only complete, published periods.
    first = (now + 9*HOUR) // 86400 * 86400 - 9*HOUR + 2*86400
    # Prefer an extended 00/12 UTC run. Retain a reserve day to cover
    # midnight in Japan even if the next scheduled deployment starts late.
    fallback = None
    for cycle in range(now // 43200 * 43200, now - 18*HOUR, -43200):
        files = inventory('probabilities', cycle)
        if not files:
            continue
        files.update(inventory('percentiles', cycle))
        times = []
        for start in range(first, first + 7*86400, 3*HOUR):
            if not all((start, field) in files for field in FIELDS):
                break
            times.append(start)
        if len(times) == 56:
            return cycle, files, times
        if len(times) >= 48 and fallback is None:
            fallback = (cycle, files, times)
    if fallback is not None:
        return fallback
    raise RuntimeError('No recent, sufficiently complete Met Office forecast')


def sample(data, field, ts, cycle):
    hourly = field == HOURLY_RAIN
    if hourly:
        field = RAIN
    name, units, height = FIELDS[field]
    values = data[name]
    end = ts + (HOUR if hourly else 3 * HOUR if field == RAIN else 0)
    if (values.attrs['units'] != units or int(data['time'][()]) != end or
            int(data['blend_time'][()]) != cycle or
            not np.array_equal(data['latitude'][:], -89.90625 + np.arange(960)*0.1875) or
            not np.array_equal(data['longitude'][:], -179.859375 + np.arange(1280)*0.28125)):
        raise ValueError('Unexpected units, grid or timestamp')
    if field == RAIN:
        axis = data['threshold']
        if (tuple(data['time_bnds'][:]) != (ts, end) or axis.attrs['units'] != b'm' or
                axis.attrs['spp__relative_to_threshold'] != b'greater_than'):
            raise ValueError('Unexpected precipitation interval or threshold')
        target = 0.0001
    else:
        if float(data['height'][()]) != height:
            raise ValueError('Unexpected height')
        axis = data['percentile']
        target = 50
    index, = np.flatnonzero(np.isclose(axis[:], target, rtol=0, atol=1e-9))
    layer = values[index]
    readings = []
    for _, lat, lon, _ in REGIONS:
        row = round((float(lat) + 89.90625) / 0.1875)
        col = round((float(lon) + 179.859375) / 0.28125)
        value = float(layer[row, col])
        if field == TEMP and 173.15 <= value <= 343.15:
            readings.append(round(value - 273.15))
        elif field == WIND and 0 <= value <= 150:
            readings.append(round(value * 10))
        elif field == RAIN and 0 <= value <= 1:
            readings.append(round(value * 100))
        else:
            raise ValueError(f'Invalid {field} at {row},{col}')
    return readings


def load(task):
    cycle, start, field, remote = task
    with h5py.File(RemoteFile(*remote), 'r') as data:
        return (start, field), sample(data, field, start, cycle)


def met_symbols(properties, times):
    updated = int(datetime.fromisoformat(properties['meta']['updated_at'].replace('Z', '+00:00')).timestamp())
    rows = {int(datetime.fromisoformat(row['time'].replace('Z', '+00:00')).timestamp()): row['data']
            for row in properties['timeseries']}
    symbols = {}
    for t in times:
        # Use only published symbols. A six-hour period spans two chart columns.
        for start, duration in [(t, 1), (t, 6), (t-3*HOUR, 6)]:
            item = rows.get(start, {}).get(f'next_{duration}_hours', {})
            symbol = item.get('summary', {}).get('symbol_code', '')
            if re.fullmatch('[a-z_]{2,60}', symbol):
                symbols[t] = f'{duration}:{symbol}'
                break
    return updated, symbols


def icons(times, now):
    if __package__:
        from .location import properties
    else:
        from location import properties
    result = {}
    for code, lat, lon, _ in REGIONS:
        try:
            updated, symbols = met_symbols(properties(code, lat, lon), times)
            if now - 24*HOUR <= updated <= now + 600:
                result[code] = (updated, symbols)
        except (OSError, ValueError, KeyError, TypeError):
            print('No symbols:', code)
    return result


def write(cycle, times, series, marks):
    OUTPUT.mkdir(exist_ok=True)
    for i, (code, _, _, _) in enumerate(REGIONS):
        updated, symbols = marks.get(code, (0, {}))
        rows = [f'HA3\t{code}\t{cycle}\t{updated}']
        for t in times:
            temp, wind, pop = (series[t, field][i] for field in FIELDS)
            rows.append(f'{t}\t{temp}\t{wind}\t{pop}\t{symbols.get(t, "-")}')
        (OUTPUT / (code + '.tsv')).write_text('\n'.join(rows) + '\n', encoding='ascii')


def main():
    now = int(time.time())
    cycle, files, times = select_cycle(now)
    print('Cycle:', datetime.fromtimestamp(cycle, UTC), 'slots:', len(times), flush=True)
    tasks = [(cycle, ts, field, files[ts, field]) for ts in times for field in FIELDS]
    with futures.ProcessPoolExecutor(max_workers=5) as pool:
        series = dict(pool.map(load, tasks))
    marks = icons(times, now)
    print('Regions with weather symbols:', len(marks))
    write(cycle, times, series, marks)


if __name__ == '__main__':
    main()
