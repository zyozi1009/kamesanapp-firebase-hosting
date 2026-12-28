"""Display-only: publish hourly Met Office wind and probability with MET weather icons."""
import concurrent.futures as futures
import re
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from outlook.collect import HOUR, HOURLY_RAIN, WIND, REGIONS, inventory, load
from outlook.location import properties

OUTPUT = Path('hourly-candidate')


def select_cycle(now, times):
    for delay in range(3):
        cycle = (now // 21600 - delay) * 21600
        files = inventory('probabilities', cycle, HOURLY_RAIN)
        if not all((t, HOURLY_RAIN) in files for t in times):
            continue
        files.update(inventory('percentiles', cycle))
        if all((t, WIND) in files for t in times):
            return cycle, [(cycle, t, field, files[t, field]) for t in times for field in (HOURLY_RAIN, WIND)]
    raise ValueError('No complete recent UK hourly run')


def timestamp(value):
    return int(datetime.fromisoformat(value.replace('Z', '+00:00')).timestamp())


def station(data, times):
    values = {}
    for item in data['timeseries']:
        t = timestamp(item['time'])
        if t not in times or 'next_1_hours' not in item['data']:
            continue
        if t in values:
            raise ValueError('Duplicate MET time')
        icon = item['data']['next_1_hours'].get('summary', {}).get('symbol_code', '')
        values[t] = icon if re.fullmatch('[a-z_]{2,60}', icon) else '-'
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
        readings = dict(results)
    OUTPUT.mkdir(exist_ok=True)
    for i, ((code, _, _, _), (issued, icons)) in enumerate(zip(REGIONS, stations)):
        rows = [f'HA2\t{code}\t{start}\t{cycle}\t{issued}']
        for t in times:
            rows.append(f'{readings[t, WIND][i]}\t{readings[t, HOURLY_RAIN][i]}\t{icons[t]}')
        (OUTPUT / (code + '.tsv')).write_text('\n'.join(rows) + '\n', encoding='ascii')


if __name__ == '__main__':
    generate()
