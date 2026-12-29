"""Publish the current JMA 5 km forecast without changing the temperature-only feed."""
from bands import LEVELS, classify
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


def band_columns(base, times, grid, index, read, pause):
    # Temperature is instantaneous. A band at T ends at T, starting at T-3h.
    # The first temperature in a regular issue has no preceding band.
    offered = {r["validtime"]: set(r["elements"]) for r in index
               if r["member"] == "none" and r["basetime"] == base}
    result = {layer: [] for layer in LEVELS}
    failures = 0
    deadline = time.monotonic() + 300
    for i, valid in enumerate(times):
        for layer in LEVELS:
            values = {}
            if i or layer in offered.get(valid, set()):
                try:
                    if not {layer, layer + "_nd"} <= offered.get(valid, set()):
                        raise ValueError("layer absent from index")
                    if time.monotonic() > deadline:
                        raise TimeoutError("supplemental collection deadline")
                    folder = f"{base}/none/{valid}/surf/{layer}"
                    pause()
                    data = read(folder + "/data.geojson")
                    pause()
                    mask = read(folder + "_nd/data.geojson")
                    values = classify(layer, data, mask, grid)
                except (OSError, EOFError, ValueError, KeyError, TypeError, AttributeError, ArithmeticError) as exc:
                    failures += 1
                    print(f"::warning::Missing {valid} {layer} ({type(exc).__name__}), clients will request JMA")
            result[layer].append(values)
    return result, failures


def mesh_index(base, times, index):
    # Keep only the exact validated JMX1 issue and client-facing elements.
    rows = {r["validtime"]: r["elements"] for r in index
            if r["member"] == "none" and r["basetime"] == base and "temp_point" in r["elements"]}
    return [dict(basetime=base, member="none", validtime=t,
                 elements=[key for key in ("temp_point", *LEVELS) if key in rows[t]])
            for t in times]


def stage(base, times, columns, out=OUT, bands=None, complete=False, index=None):
    if len(times) != len(columns) or not columns:
        raise ValueError("missing forecast columns")
    keys = sorted(set().union(*columns))
    if out.exists():
        shutil.rmtree(out)
    for version in ("v1", "v2") if bands is not None else ("v1",):
        combined = version == "v2"
        magic = "JMX1" if combined else "JMT1"
        folder = out / version / base
        folder.mkdir(parents=True)
        files = [["\t".join([magic, base, str(i)] + times)] for i in range(128)]
        for key in keys:
            row = [str(key)] + [str(col.get(key, "-")) for col in columns]
            if combined:
                row += ["".join(col.get(key, "-") for col in bands[layer]) for layer in LEVELS]
            files[shard(key)].append("\t".join(row))
        seen = set()
        for i, lines in enumerate(files):
            path = folder / f"{i}.txt"
            path.write_bytes(("\n".join(lines) + "\n").encode("ascii"))
            if not 1 < len(lines) or path.stat().st_size > (49152 if combined else 32768):
                raise ValueError("invalid shard size")
            header, *rows = path.read_text().splitlines()
            if header.split("\t") != [magic, base, str(i)] + times:
                raise ValueError("bad header")
            for row in rows:
                k, *fields = row.split("\t")
                cell = int(k)
                values = fields[:len(times)]
                layers = fields[len(times):]
                if (shard(cell) != i or cell in seen or len(layers) != (3 if combined else 0)
                        or [None if v == "-" else int(v) for v in values] != [c.get(cell) for c in columns]):
                    raise ValueError("round trip mismatch")
                for layer, codes in zip(LEVELS, layers):
                    allowed = set(LEVELS[layer].values()) | ({"-"} if layer == "wm" else {"-", "0"})
                    if (len(codes) != len(times) or not set(codes) <= allowed or
                            list(codes) != [c.get(cell, "-") for c in bands[layer]]):
                        raise ValueError("band mismatch")
                seen.add(cell)
        if seen != set(keys):
            raise ValueError("incomplete output")
        print("Validated", version, base, len(times), "times,", len(keys), "cells, 128 files")
    if index is not None and bands is not None:
        payload = json.dumps(mesh_index(base, times, index), separators=(",", ":"))
        if len(payload) > 32000:
            raise ValueError("oversized issue index")
        (out / "v2" / base / "targetTimes.json").write_text(payload + "\n")
    if complete and bands is not None:
        (out / "v2" / base / "ready.txt").write_text(base + "\n")
    (out / "_headers").write_text("/*\n  Cache-Control: public, max-age=300, must-revalidate\n  X-Content-Type-Options: nosniff\n")
    (out / "source.txt").write_text("気象庁「天気分布予報」 https://www.jma.go.jp/bosai/wdist/\n"
        "祝日アラームが気温・天気・3時間降水量・3時間降雪量を格子ごとに抽出、区分を符号化。時刻はUTC、気温は℃。- は欠測。\n")


def current():
    index = fetch("targetTimes.json")
    return plan(index, datetime.now(timezone.utc)), index


if __name__ == "__main__":
    for attempt in range(3):
        try:
            (base, times), index = current()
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
    bands, failures = band_columns(base, times, set().union(*readings), index, fetch, lambda: time.sleep(.7))
    if current()[0] != (base, times):
        raise ValueError("JMA changed during collection")
    stage(base, times, readings, bands=bands, complete=not failures, index=index)
    print("Missing supplemental layers:", failures)
