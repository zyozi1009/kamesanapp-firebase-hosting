"""Reject incomplete and stale batches before touching the shared Hosting site."""
import re
import time
from pathlib import Path

NEW = Path('hourly-candidate')
PREFIX = '/holiday-alarm/hourly/v1/'


def check(lines, code, now):
    tag, region, start, cycle, issued = lines[0].split('\t')
    start, cycle, issued = map(int, (start, cycle, issued))
    if (len(lines) != 49 or tag != 'HA1' or region != code or start % 3600 or cycle % 21600
            or not now - 7200 <= start <= now or not now - 64800 <= cycle <= start
            or not now - 86400 <= issued <= now + 600):
        raise ValueError('Invalid hourly header or length: ' + code)
    for row in lines[1:]:
        t, w, p, icon = row.split('\t')
        if icon != '-' and not re.fullmatch('[a-z_]{2,60}', icon):
            raise ValueError('Invalid MET icon: ' + code)
        temp, wind, probability = map(int, (t, w, p))
        if not (-100 <= temp <= 70 and 0 <= wind <= 1500 and 0 <= probability <= 100):
            raise ValueError('Invalid hourly value: ' + code)
    return start, cycle


def validate():
    regions = Path('outlook/regions.tsv').read_text().splitlines()
    names = {s.split('\t')[0] + '.tsv' for s in regions}
    if len(names) != 142 or {p.name for p in NEW.iterdir()} != names:
        raise ValueError('Unexpected hourly regions')
    now = int(time.time())
    runs = set()
    for path in NEW.iterdir():
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 4096:
            raise ValueError(path)
        runs.add(check(path.read_text(encoding='ascii').splitlines(), path.stem, now))
    if len(runs) != 1:
        raise ValueError('Inconsistent hourly runs')
