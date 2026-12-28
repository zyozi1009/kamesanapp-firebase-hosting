"""Validate the complete, independent three-hour display feed before publishing."""
import re
import time
from pathlib import Path

NEW = Path("outlook-candidate")
PREFIX = "/holiday-alarm/outlook/v1/"


def validate():
    regions = Path("outlook/regions.tsv").read_text().splitlines()
    expected = {s.split("\t")[0] + ".tsv" for s in regions}
    if len(expected) != 142 or {p.name for p in NEW.iterdir()} != expected:
        raise ValueError("Unexpected outlook regions")
    now = int(time.time())
    reference = None
    for path in NEW.iterdir():
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 8192:
            raise ValueError(path)
        lines = path.read_text(encoding="ascii").splitlines()
        tag, region, issued, icons = lines[0].split("\t")
        cycle = int(issued)
        if (tag != "HA3" or path.stem != region or not re.fullmatch("[0-9]{6}", region)
                or cycle % 21600 or not now - 64800 <= cycle <= now or
                (icons != "0" and not now - 90000 <= int(icons) <= now + 600)):
            raise ValueError("Invalid forecast origin")
        times = []
        for line in lines[1:]:
            ts, temp, wind, pop, symbol = line.split("\t")
            start = int(ts)
            if (start % 10800 or not cycle <= start <= cycle+237*3600 or
                    not -100 <= int(temp) <= 70 or not 0 <= int(wind) <= 1500 or not 0 <= int(pop) <= 100
                    or not re.fullmatch(r"-|[16]:[a-z_]{2,60}", symbol)):
                raise ValueError("Invalid outlook row")
            times.append(start)
        if not 48 <= len(times) <= 56 or times != list(range(times[0], times[-1]+1, 10800)):
            raise ValueError("Incomplete forecast")
        if reference is None:
            reference = (cycle, times)
        if reference != (cycle, times):
            raise ValueError("Inconsistent regional forecasts")
    print("Validated", len(expected), "regions with", len(reference[1]), "three-hour periods")
