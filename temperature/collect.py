"""Collect JMA forecast temperatures, keyed by valid time (JST) and 5 km cell."""
import datetime as dt
import gzip
import hashlib
import json
import math
from pathlib import Path
import time
from urllib.request import urlopen
import sys

ROOT = 'https://www.jma.go.jp/bosai/jmatile/data/wdist'
JST = dt.timezone(dt.timedelta(hours=9))
HOUR = dt.timedelta(hours=1)
DAY = dt.timedelta(days=1)


def fetch(path):
    for attempt in range(3):
        try:
            with urlopen(ROOT + '/' + path, timeout=30) as response:
                body = response.read(6000000)
                if body.startswith(bytes([31,139])):
                    body = gzip.decompress(body)
                return json.loads(body)
        except (OSError, ValueError):
            if attempt == 2:
                raise
            time.sleep(4)


def instant(stamp):
    return dt.datetime.strptime(stamp, '%Y%m%d%H%M%S').replace(tzinfo=dt.timezone.utc).astimezone(JST)


def collect(out, now):
    history = out/'history'
    history.mkdir(parents=True, exist_ok=True)
    today = now.date()
    for file in history.glob('*.gz'):
        if dt.date.fromisoformat(file.name[:10]) < today - 14*DAY:
            file.unlink()
    rows = fetch('targetTimes.json')
    latest = max(instant(row['basetime']) for row in rows)
    if not now - 18*HOUR < latest <= now:
        raise ValueError('Stale or future JMA issue')
    for row in rows:
        base, valid = row['basetime'], row['validtime']
        at = instant(valid)
        if (row['member'] != 'none' or 'temp_point' not in row['elements']
                or instant(base) != latest or not latest < at <= latest + 24*HOUR
                or at.hour % 3 or at.minute or at.second):
            continue
        path = history/at.strftime('%Y-%m-%d-%H.gz')
        # Keep the first prediction. Retries and later runs never duplicate a slot.
        if path.exists():
            continue
        values = {}
        for feature in fetch(f'{base}/none/{valid}/surf/temp_point/data.geojson')['features']:
            lon, lat = feature['geometry']['coordinates']
            t = int(feature['properties']['value'])
            if not (20 <= lat <= 47 and 122 <= lon <= 155 and -90 <= t <= 65):
                raise ValueError('Unexpected JMA cell')
            key = math.floor(lat*20)*10000 + math.floor(lon*16)
            if key in values:
                raise ValueError('Duplicate mesh cell')
            values[key] = t
        if not 30000 <= len(values) <= 40000:
            raise ValueError('Unexpected cell count')
        keys = sorted(values)
        grid = '\n'.join(map(str, keys)).encode()
        digest = hashlib.sha256(grid).hexdigest()
        (history/(digest+'.grid')).write_bytes(grid)
        path.write_bytes(gzip.compress(digest.encode()+bytes(values[k]+90 for k in keys), mtime=0))
        print(at, len(values), flush=True)
        time.sleep(1)
    if not any(history.glob(today.isoformat()+'-*.gz')):
        raise ValueError('No forecasts for current day')
    publish(out, today)


def publish(out, today):
    history = out/'history'
    cells = set()
    comparisons = {}
    for hour in range(0, 24, 3):
        total, count, week, days, yesterday = {}, {}, {}, {}, {}
        for age in range(15):
            path = history / f'{today-age*DAY}-{hour:02d}.gz'
            if not path.exists():
                continue
            record = gzip.decompress(path.read_bytes())
            keys = (history/(record[:64].decode()+'.grid')).read_text().splitlines()
            if len(record) != 64+len(keys):
                raise ValueError('Inconsistent temperature grid')
            values = dict(zip(keys, (v-90 for v in record[64:])))
            cells.update(values)
            if age == 0:
                continue
            if age == 1:
                yesterday = values
            for key, t in values.items():
                if not -90 <= t <= 65:
                    raise ValueError('Invalid temperature')
                if age <= 7:
                    week[key] = week.get(key, 0) + t
                    days[key] = days.get(key, 0) + 1
                total[key] = total.get(key, 0) + t
                count[key] = count.get(key, 0) + 1
        comparisons[hour] = {
            k: (str(yesterday.get(k, '-')),
                f'{week[k]}/{days[k]}' if days.get(k, 0) >= 4 else '-',
                f'{total[k]}/{count[k]}' if count[k] >= 7 else '-')
            for k in total
        }
    v2 = out/'v2'
    v2.mkdir(exist_ok=True)
    shards = [[f'JMA1\t{today}\t{i}\n'] for i in range(128)]
    richer = [[f'JMA2\t{today}\t{i}\n'] for i in range(128)]
    for key in sorted(cells):
        shard = ((int(key)*2654435761) >> 25) & 127
        row = [comparisons[h].get(key, ('-', '-', '-')) for h in range(0, 24, 3)]
        shards[shard].append('\t'.join([key] + [slot[2] for slot in row])+'\n')
        richer[shard].append('\t'.join([key] + [','.join(slot) for slot in row])+'\n')
    for target, batches, limit in ((out, shards, 48000), (v2, richer, 64000)):
        for i, lines in enumerate(batches):
            body = ''.join(lines)
            if len(lines) < 2 or len(body) > limit:
                raise ValueError('Check shard size')
            (target/f'{i}.tsv').write_text(body)


if __name__ == '__main__':
    collect(Path(sys.argv[1]), dt.datetime.now(JST))
