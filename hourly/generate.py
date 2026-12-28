"""Display-only: join actual one-hour periods, never interpolate from coarser data."""
import concurrent.futures as futures
import re
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from outlook.collect import HOUR, HOURLY_RAIN, REGIONS, inventory, load
from outlook.location import properties

OUTPUT = Path('hourly-candidate')


def select_cycle(now, times):
    for delay in range(3):
        cycle = (now // 21600 - delay) * 21600
        files = inventory('probabilities', cycle, HOURLY_RAIN)
        if all((t, HOURLY_RAIN) in files for t in times):
            return cycle, [(cycle, t, HOURLY_RAIN, files[t, HOURLY_RAIN]) for t in times]
    raise ValueError('No complete recent UK hourly run')


def timestamp(value):
    return int(datetime.fromisoformat(value.replace('Z', '+00:00')).timestamp())


def station(data, times):
    units = data['meta']['units']
    if units['air_temperature'] != 'celsius' or units['wind_speed'] != 'm/s':
        raise ValueError('Unexpected MET units')
    values = {}
    for item in data['timeseries']:
        t = timestamp(item['time'])
        if t not in times or 'next_1_hours' not in item['data']:
            continue
        details = item['data']['instant']['details']
        temp, wind = details['air_temperature'], details['wind_speed']
        if not (-100 <= temp <= 70 and 0 <= wind <= 150) or t in values:
            raise ValueError('Invalid MET reading')
        icon = item['data']['next_1_hours'].get('summary', {}).get('symbol_code', '')
        values[t] = round(temp), round(10 * wind), icon if re.fullmatch('[a-z_]{2,60}', icon) else '-'
    if set(values) != set(times):
        raise ValueError('Incomplete MET coverage')
    return timestamp(data['meta']['updated_at']), values


def generate():
    now = int(time.time())
    start = now // HOUR * HOUR
    times = range(start, start + 48 * HOUR, HOUR)
    cycle, tasks = select_cycle(now, times)
    print('Forecast start', start, 'UK cycle', cycle, flush=True)
    with futures.ProcessPoolExecutor(max_workers=5) as pool:
        results = pool.map(load, tasks)
        stations = [station(properties(code, lat, lon), times) for code, lat, lon, _ in REGIONS]
        rain = dict(results)
    OUTPUT.mkdir(exist_ok=True)
    for i, ((code, _, _, _), (issued, values)) in enumerate(zip(REGIONS, stations)):
        rows = [f'HA1\t{code}\t{start}\t{cycle}\t{issued}']
        for t in times:
            temp, wind, icon = values[t]
            rows.append(f'{temp}\t{wind}\t{rain[t, HOURLY_RAIN][i]}\t{icon}')
        (OUTPUT / (code + '.tsv')).write_text('\n'.join(rows) + '\n', encoding='ascii')


if __name__ == '__main__':
    generate()
