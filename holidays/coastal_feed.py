"""Validate fixed public MET Norway points before Firebase credentials are used."""
import re
import time
from pathlib import Path

NEW = Path("coastal-candidate")
PREFIX = "/holiday-alarm/coastal/v1/"
SHARDS = 256
COUNT = 1256
POINTS = Path(__file__).resolve().parents[1] / "coastal/points.tsv"
LIVE = Path("public") / PREFIX.lstrip("/")


def coordinates():
    rows = POINTS.read_text(encoding="ascii").splitlines()
    if len(set(rows)) != COUNT or len(rows) != COUNT:
        raise ValueError("Unexpected coastal index")
    for row in rows:
        if not re.fullmatch(r"[0-9]{2}\.[0-9]{4}\t1[0-9]{2}\.[0-9]{4}", row):
            raise ValueError("Invalid coastal point")
        lat, lon = map(float, row.split())
        if not (20 <= lat < 46 and 122 <= lon < 155):
            raise ValueError("Outside Japan coverage")
    return rows


def validate():
    points = coordinates()
    expected = {f"{n}.tsv" for n in range(SHARDS)}
    if {p.name for p in NEW.iterdir()} != expected:
        raise ValueError("Unexpected coastal paths")
    now = int(time.time())
    seen = set()
    fresh = 0
    for path in NEW.iterdir():
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 16384:
            raise ValueError(path)
        lines = path.read_text(encoding="ascii").splitlines()
        if lines[0] != "HAC1\t" + path.stem:
            raise ValueError("Wrong coastal shard")
        for line in lines[1:]:
            key, lat, lon, fetched, expires, modified, issue, start, *slots = line.split("\t")
            index = int(key)
            if (index in seen or not 0 <= index < COUNT or index % SHARDS != int(path.stem)
                    or points[index] != lat + "\t" + lon):
                raise ValueError("Unexpected point")
            seen.add(index)
            fetched, expires, modified, issue, start = map(int, (fetched, expires, modified, issue, start))
            if not (0 < fetched <= now + 600 and 0 <= expires <= fetched + 86400 and
                    0 <= modified <= fetched + 600 and 0 < issue <= fetched + 600 and
                    issue-3600 <= start <= issue+86400 and start % 3600 == 0 and 24 <= len(slots) <= 48):
                raise ValueError("Invalid coastal timing")
            for slot in slots:
                temp, wind, mark = slot.split(",")
                if not (-1000 <= int(temp) <= 700 and 0 <= int(wind) <= 1500 and
                        re.fullmatch(r"-|[a-z_]{2,64}", mark)):
                    raise ValueError("Invalid coastal reading")
            if issue >= now - 18*3600 and start + len(slots)*3600 >= now + 18*3600:
                fresh += 1
    if fresh < COUNT * 0.95:
        raise ValueError(f"Only {fresh} fresh points. Keeping existing version.")
    print("Validated", fresh, "fresh points of", COUNT, "in", SHARDS, "files")
