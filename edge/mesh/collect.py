"""Stage one complete JMA 5 km temperature issue as 128 static files."""
from datetime import datetime, timedelta, timezone
import gzip
import json
import math
from pathlib import Path
import re
import shutil
import time
from urllib.request import Request, urlopen

ROOT = "https://www.jma.go.jp/bosai/jmatile/data/wdist/"
JST = timezone(timedelta(hours=9))
STAMP = "%Y%m%d%H%M%S"
STEP = timedelta(hours=3)
OUT = Path(__file__).resolve().parent / "assets"


def fetch(path):
    req = Request(ROOT + path, headers={
        "Accept-Encoding": "gzip", "User-Agent": "HolidayAlarmMesh/1.0 (https://kamesanapp.com)"})
    for attempt in range(3):
        try:
            with urlopen(req, timeout=20) as response:
                raw = response.read(6_000_001)
                if response.status != 200 or len(raw) > 6_000_000:
                    raise ValueError("unexpected JMA response")
            if raw.startswith(b"\x1f\x8b"):
                raw = gzip.decompress(raw)
            if len(raw) > 6_000_000:
                raise ValueError("oversize JMA file")
            return json.loads(raw)
        except (OSError, EOFError, ValueError):
            if attempt == 2:
                raise
            time.sleep(5 * (attempt + 1))


def instant(stamp):
    if not re.fullmatch(r"[0-9]{14}", stamp):
        raise ValueError("invalid time")
    return datetime.strptime(stamp, STAMP).replace(tzinfo=timezone.utc)


def plan(index, now):
    # Newest issue only. Regular forecasts run through 24:00 JST tomorrow.
    rows = [r for r in index if r["member"] == "none" and "temp_point" in r["elements"]]
    base = max(r["basetime"] for r in rows)
    start = instant(base).astimezone(JST)
    local = now.astimezone(JST)
    expected = max((local - timedelta(days=days)).replace(hour=h, minute=0, second=0, microsecond=0)
                   for days in (0, 1) for h in (5, 11, 17)
                   if days or local.hour >= h)
    if not expected <= start <= local:
        raise ValueError("old or future issue " + base)
    times = sorted(r["validtime"] for r in rows if r["basetime"] == base)
    end = start.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=2)
    first = start.replace(hour=start.hour // 3 * 3, minute=0, second=0, microsecond=0) + STEP
    if [instant(t) for t in times] != [first + i * STEP for i in range(1 + (end - first) // STEP)]:
        raise ValueError("incomplete or duplicate forecast times")
    return base, times


def temperatures(obj):
    if obj.get("type") != "FeatureCollection" or obj.get("notes") == "NoData":
        raise ValueError("missing temperature data")
    data = {}
    for f in obj["features"]:
        point = f["geometry"]
        lon, lat = point["coordinates"]
        if (point["type"] != "Point" or not (20 <= lat <= 47 and 122 <= lon <= 155)
                or abs(lon * 16 % 1 - .5) > .01 or abs(lat * 20 % 1 - .5) > .01):
            raise ValueError("unexpected point")
        k = math.floor(lat * 20) * 10000 + math.floor(lon * 16)
        v = str(f["properties"]["value"])
        if k in data or not re.fullmatch(r"-?[0-9]{1,2}", v) or not -90 <= int(v) <= 65:
            raise ValueError("invalid or duplicate reading")
        data[k] = int(v)
    if not 30000 <= len(data) <= 40000:
        raise ValueError("unexpected grid size")
    return data


def shard(cell):
    return ((cell * 2654435761) >> 25) & 127


def stage(base, times, columns, out=OUT):
    if len(times) != len(columns) or not columns:
        raise ValueError("missing forecast columns")
    keys = sorted(set().union(*columns))
    files = [["\t".join(["JMT1", base, str(i)] + times)] for i in range(128)]
    for key in keys:
        files[shard(key)].append("\t".join([str(key)] + [str(col.get(key, "-")) for col in columns]))
    if out.exists():
        shutil.rmtree(out)
    folder = out / "v1" / base
    folder.mkdir(parents=True)
    # Round-trip every published value, including missing cells.
    seen = set()
    for i, lines in enumerate(files):
        path = folder / f"{i}.tsv"
        path.write_bytes(("\n".join(lines) + "\n").encode("ascii"))
        if not 1 < len(lines) or path.stat().st_size > 32768:
            raise ValueError("invalid shard size")
        header, *rows = path.read_text().splitlines()
        if header.split("\t") != ["JMT1", base, str(i)] + times:
            raise ValueError("bad header")
        for row in rows:
            k, *values = row.split("\t")
            cell = int(k)
            if (shard(cell) != i or cell in seen
                    or [None if v == "-" else int(v) for v in values] != [c.get(cell) for c in columns]):
                raise ValueError("round trip mismatch")
            seen.add(cell)
    if seen != set(keys):
        raise ValueError("incomplete output")
    (out / "_headers").write_text("/v1/*\n  Cache-Control: public, max-age=300, must-revalidate\n  X-Content-Type-Options: nosniff\n")
    (out / "source.txt").write_text("気象庁「天気分布予報」 https://www.jma.go.jp/bosai/wdist/\n"
        "祝日アラームが気温を格子番号・発表時刻・予報対象時刻別に抽出、再配置。時刻はUTC、気温は℃。- は欠測。\n")
    print("Validated", base, len(times), "times,", len(keys), "cells, 128 files")


def current():
    return plan(fetch("targetTimes.json"), datetime.now(timezone.utc))


if __name__ == "__main__":
    for attempt in range(3):
        try:
            base, times = current()
            break
        except ValueError:
            if attempt == 2:
                raise
            time.sleep(60)
    readings = []
    for valid in times:
        time.sleep(1)
        readings.append(temperatures(fetch(f"{base}/none/{valid}/surf/temp_point/data.geojson")))
        print(valid, len(readings[-1]), flush=True)
    if current() != (base, times):
        raise ValueError("JMA changed during collection")
    stage(base, times, readings)
