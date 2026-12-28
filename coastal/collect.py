"""Collect only the fixed coastal list. User pins never enter this workflow."""
import concurrent.futures
import datetime as dt
import email.utils
import gzip
import json
from pathlib import Path
import ssl
import sys
import threading
import time
import urllib.request
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "holidays"))
from coastal_feed import LIVE, NEW, SHARDS, coordinates, validate

API = "https://api.met.no/weatherapi/locationforecast/2.0/compact"
AGENT = "HolidayAlarm/1.1 (https://kamesanapp.com)"
STOP = threading.Event()
LOCK = threading.Lock()
CONTEXT = ssl.create_default_context()


def stamp(iso):
    return int(dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp())


def http_date(headers, key):
    value = headers.get(key)
    return int(email.utils.parsedate_to_datetime(value).timestamp()) if value else 0


def extract(body, now):
    props = body["properties"]
    meta = props["meta"]
    if meta["units"]["air_temperature"] != "celsius" or meta["units"]["wind_speed"] != "m/s":
        raise ValueError("Units changed")
    issue = stamp(meta["updated_at"])
    if not now - 18*3600 <= issue <= now + 600:
        raise ValueError("Unexpected model time")
    readings = []
    for slot in props["timeseries"]:
        instant = stamp(slot["time"])
        if not readings:
            start = instant
        if instant != start + len(readings)*3600 or len(readings) >= 48:
            break
        data = slot["data"]
        detail = data["instant"]["details"]
        mark = data.get("next_1_hours", {}).get("summary", {}).get("symbol_code", "-")
        temp = round(10 * detail["air_temperature"])
        wind = round(10 * detail["wind_speed"])
        readings.append(f"{temp},{wind},{mark}")
    if len(readings) < 24:
        raise ValueError("Missing hourly forecast")
    return [str(issue), str(start)] + readings


def due(old, now):
    return not old or (now >= int(old[3]) + 10800 and now >= int(old[4]))


def fetch(index, coords, old):
    now = int(time.time())
    if not due(old, now) or STOP.is_set():
        return old
    lat, lon = coords.split()
    headers = {"User-Agent": AGENT, "Accept-Encoding": "gzip"}
    if old and int(old[5]):
        headers["If-Modified-Since"] = email.utils.formatdate(int(old[5]), usegmt=True)
    request = urllib.request.Request(f"{API}?lat={lat}&lon={lon}", headers=headers)
    with LOCK:
        if STOP.is_set():
            return old
        time.sleep(0.2)  # maximum five starts per second across the workers
    try:
        try:
            with urllib.request.urlopen(request, context=CONTEXT, timeout=15) as response:
                if response.status == 203:
                    STOP.set()
                    raise ValueError("Deprecated API")
                raw = response.read(500000)
                if response.headers.get("Content-Encoding") == "gzip":
                    raw = gzip.decompress(raw)
                values = extract(json.loads(raw), now)
                if old and int(values[0]) < int(old[6]):
                    return old
                expires = http_date(response.headers, "Expires")
                modified = http_date(response.headers, "Last-Modified")
        except HTTPError as error:
            if error.code in (403, 429):
                STOP.set()
            if not old or error.code != 304:
                raise
            values = old[6:]
            expires = http_date(error.headers, "Expires")
            modified = http_date(error.headers, "Last-Modified") or int(old[5])
        return [str(index), lat, lon, str(int(time.time())), str(expires), str(modified)] + values
    except (OSError, KeyError, ValueError, TypeError, EOFError) as error:
        print("Point", index, type(error).__name__, getattr(error, "code", ""), flush=True)
        return old


def main():
    prior = {}
    for path in LIVE.glob("*.tsv"):
        for line in path.read_text().splitlines()[1:]:
            row = line.split("\t")
            prior[int(row[0])] = row
    points = coordinates()
    shards = [["HAC1\t" + str(n)] for n in range(SHARDS)]
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        tasks = [pool.submit(fetch, i, coords, prior.get(i)) for i, coords in enumerate(points)]
        for i, task in enumerate(tasks):
            row = task.result()
            if row:
                shards[i % SHARDS].append("\t".join(row))
            if i % 100 == 0:
                print(i, "of", len(tasks), flush=True)
    if STOP.is_set():
        raise ValueError("Provider rate limit or access restriction. Stopped collection.")
    NEW.mkdir(exist_ok=True)
    for i, lines in enumerate(shards):
        (NEW / f"{i}.tsv").write_text("\n".join(lines)+"\n", encoding="ascii")
    validate()


if __name__ == "__main__":
    main()
