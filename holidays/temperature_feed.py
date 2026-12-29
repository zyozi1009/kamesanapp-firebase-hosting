"""Strict allowlist for the legacy and comparison snapshots. No raw history."""
from datetime import datetime, timedelta, timezone
from pathlib import Path

NEW = Path("temperature-candidate")
PREFIX = "/holiday-alarm/temperature/"


def check_average(value, minimum, maximum):
    if value == "-":
        return
    total, count = map(int, value.split("/"))
    if value != f"{total}/{count}" or not minimum <= count <= maximum or not -90 <= total/count <= 65:
        raise ValueError("Invalid temperature average")


def validate():
    if {p.name for p in NEW.iterdir()} != {"v1", "v2"}:
        raise ValueError("Missing temperature version")
    today = datetime.now(timezone(timedelta(hours=9))).date()
    legacy = {}
    for version, limit in ((1, 48000), (2, 64000)):
        folder = NEW / f"v{version}"
        if folder.is_symlink() or {p.name for p in folder.iterdir()} != {f"{i}.tsv" for i in range(128)}:
            raise ValueError("Expected all 128 temperature files")
        cells = set()
        for i in range(128):
            path = folder / f"{i}.tsv"
            if path.is_symlink() or not path.is_file() or path.stat().st_size > limit:
                raise ValueError(path)
            text = path.read_text(encoding="ascii")
            lines = text.splitlines()
            if len(lines) < 2 or lines[0] != f"JMA{version}\t{today}\t{i}" or not text.endswith("\n"):
                raise ValueError(f"Invalid temperature header: {path}")
            for line in lines[1:]:
                key, *values = line.split("\t")
                if len(values) != 8 or len(key) != 7 or not key.isdigit() or key in cells:
                    raise ValueError("Invalid grid row")
                if ((int(key)*2654435761 >> 25) & 127) != i:
                    raise ValueError("Wrong shard")
                cells.add(key)
                if version == 1:
                    for v in values:
                        check_average(v, 7, 14)
                    legacy[key] = values
                else:
                    for slot, value in enumerate(values):
                        prev, week, fortnight = value.split(",")
                        if prev != "-" and (str(int(prev)) != prev or not -90 <= int(prev) <= 65):
                            raise ValueError("Invalid previous day")
                        check_average(week, 4, 7)
                        if fortnight != legacy[key][slot]:
                            raise ValueError("Mismatched legacy average")
        if not 30000 <= len(cells) <= 40000 or cells != set(legacy):
            raise ValueError("Unexpected grid size")
        print("Validated temperature version", version, "cells:", len(cells))
