"""Validate the artifact without importing any third-party package."""
import datetime as dt
import hashlib
import json
import re
from pathlib import Path

BASE = Path("public/holiday-alarm/v1")
NEW = Path("candidate")


def validate():
    paths = sorted(BASE.iterdir())
    if len(paths) != 244 or [p.name for p in paths] != sorted(p.name for p in NEW.iterdir()):
        raise ValueError("Country set changed")
    digest = hashlib.sha256()
    for p in paths:
        file = NEW / p.name
        if file.is_symlink() or not file.is_file() or file.stat().st_size > 150000:
            raise ValueError(p)
        digest.update(p.name.encode() + hashlib.sha256(file.read_bytes()).digest())
    fingerprint = digest.hexdigest()
    print("Candidate SHA256:", fingerprint)
    approved = fingerprint == Path("holidays/reviewed.sha256").read_text().strip()
    license_file = "license.txt"
    pattern = r"Generated with Vacanza holidays (\d+\.\d+(?:\.\d+)?)\. "
    licenses = [(folder / license_file).read_text() for folder in (BASE, NEW)]
    before, after = [tuple(map(int, re.search(pattern, t)[1].split("."))) for t in licenses]
    if after < before or re.sub(pattern, "", licenses[0]) != re.sub(pattern, "", licenses[1]):
        raise ValueError("Version rollback or license change")
    years = list(range(2020, 2036))
    if dt.date.today().year >= years[-1] - 1:
        raise ValueError("Extend the calendar horizon and review app compatibility")
    changed = 0
    for p in BASE.glob("*.json"):
        doc = json.loads((NEW / p.name).read_text())
        code = p.stem.upper()
        if doc["country"] != code or doc["years"] != years or set(doc) != {"country","years","holidays"}:
            raise ValueError(p)
        dates = []
        for item in doc["holidays"]:
            name = item["local"]
            day = dt.date.fromisoformat(item["date"])
            if (set(item) != {"date","local"} or not isinstance(name, str) or not name.strip()
                    or not name.isprintable() or "�" in name or len(name) > 350
                    or day.isoformat() != item["date"] or day.year not in years):
                raise ValueError((code, day))
            dates.append(day)
        if dates != sorted(set(dates)):
            raise ValueError(f"{code} dates not unique and sorted")
        old = {dt.date.fromisoformat(x["date"]) for x in json.loads(p.read_text())["holidays"]}
        if old != set(dates):
            changed += 1
        for year in years:
            a = {day for day in old if day.year == year}
            b = {day for day in dates if day.year == year}
            if not b or len(b) > 90 or (code == "SE" and sum(d.weekday()==6 for d in b)<52):
                raise ValueError((code, year, len(b)))
            if not approved and (len(a ^ b) > 5 or len(a - b) >= max(2, len(a)*0.3)):
                raise ValueError(f"Review {code} {year}: removed {a-b}, added {b-a}")
    if changed > 45 and not approved:
        raise ValueError(f"Review date changes across {changed} countries")
    print(f"Validated 243 calendars, {changed} with date changes")


if __name__ == "__main__":
    validate()
