"""Compute recovery deadlines from the actual files, never the deploy time."""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys
import time
from urllib.request import Request, urlopen

JST = timezone(timedelta(hours=9))
HOUR = 3600
BASE = Path(__file__).resolve().parents[2] / "public/holiday-alarm"
URL = "https://holiday-alarm-data.ike147359.workers.dev/holiday-alarm/weather-status.json"


def deadlines(base=BASE):
    def headers(folder, count):
        files = list((base / folder).glob("*.tsv"))
        if len(files) != count:
            raise ValueError(folder)
        for path in files:
            with path.open(encoding="ascii") as stream:
                yield stream.readline().strip().split("\t")

    hourly = min(int(row[2]) for row in headers("hourly/v2", 142))
    outlook = min(int(row[2]) for row in headers("outlook/v1", 142))
    day = min(row[1] for v in ("v1", "v2") for row in headers(f"temperature/{v}", 128))
    midnight = datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=JST)
    # A few coastal stations can legitimately lag. Use the same 95% cutoff
    # as the collector, and check both the fetch time and forecast origin.
    coast = []
    for path in (base / "coastal/v1").glob("*.tsv"):
        for line in path.read_text(encoding="ascii").splitlines()[1:]:
            fields = line.split("\t", 8)
            coast.append(min(int(fields[3]) + 9 * HOUR, int(fields[6]) + 14 * HOUR))
    if len(coast) != 1256:
        raise ValueError("unexpected coastal station count")
    return {"hourly": hourly + 9 * HOUR, "outlook": outlook + 18 * HOUR,
            "coastal": sorted(coast)[len(coast) // 20],
            "temperature": int((midnight + timedelta(days=1, hours=8)).timestamp())}


def published():
    req = Request(URL, headers={"Cache-Control": "no-cache", "User-Agent": "HolidayAlarmFeedCheck/1.0"})
    with urlopen(req, timeout=8) as response:
        if response.status != 200:
            raise ValueError("missing weather status")
        return json.loads(response.read(2048))


def recovery(kind, current, now, read=published):
    if kind not in ("hourly", "outlook", "coastal", "temperature"):
        raise ValueError("invalid weather feed")
    if current[kind] <= now:
        return kind
    try:
        if read()[kind] == current[kind]:
            return "skip"
    except (OSError, ValueError, TypeError, KeyError):
        pass
    # A failed publication does not require another contact with the providers.
    return "publish"


if __name__ == "__main__":
    print(recovery(sys.argv[1], deadlines(), int(time.time())))
