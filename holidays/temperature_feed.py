"""Validate only the computed public averages, never publish the input history."""
from datetime import datetime, timedelta, timezone
from pathlib import Path

NEW = Path("temperature-candidate")
PREFIX = "/holiday-alarm/temperature/v1/"


def validate():
    if {p.name for p in NEW.iterdir()} != {f"{i}.tsv" for i in range(128)}:
        raise ValueError("Expected all 128 temperature files")
    today = datetime.now(timezone(timedelta(hours=9))).date()
    cells = set()
    for i in range(128):
        path = NEW / f"{i}.tsv"
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 48000:
            raise ValueError(path)
        lines = path.read_text(encoding="ascii").splitlines()
        if len(lines) < 2 or lines[0] != f"JMA1\t{today}\t{i}":
            raise ValueError(f"Invalid temperature header: {path}")
        for line in lines[1:]:
            key, *values = line.split("\t")
            if len(values) != 8 or len(key) != 7 or not key.isdigit() or key in cells:
                raise ValueError("Invalid grid row")
            if ((int(key)*2654435761 >> 25) & 127) != i:
                raise ValueError("Wrong shard")
            cells.add(key)
            for v in values:
                if v != "-":
                    total, count = map(int, v.split("/"))
                    if v != f"{total}/{count}" or not 7 <= count <= 14 or not -90 <= total/count <= 65:
                        raise ValueError("Invalid temperature average")
    if not 30000 <= len(cells) <= 40000:
        raise ValueError("Unexpected grid size")
    print("Validated cells:", len(cells))
