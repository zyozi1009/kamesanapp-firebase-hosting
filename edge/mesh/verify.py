"""Smoke-test the current issue and all 128 deployed shards."""
from concurrent.futures import ThreadPoolExecutor
import time
from urllib.request import Request, urlopen
from collect import OUT

ORIGIN = "https://holiday-alarm-mesh.ike147359.workers.dev/"


def verify(path):
    req = Request(ORIGIN + path.relative_to(OUT).as_posix(), headers={
        "User-Agent": "HolidayAlarmMeshCheck/1.0 (https://kamesanapp.com)"})
    for delay in (0, 3, 8, 15, 30):
        if delay:
            time.sleep(delay)
        try:
            with urlopen(req, timeout=12) as response:
                if response.status == 200 and response.read(32769) == path.read_bytes():
                    return
        except OSError:
            pass
    raise RuntimeError(path)


if __name__ == "__main__":
    files = list((OUT / "v1").glob("*/*.tsv"))
    if len(files) != 128:
        raise ValueError("expected exactly 128 shards")
    verify(files[0])
    with ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(verify, files[1:] + [OUT / "source.txt"]))
    print("Verified 128 live temperature files and attribution for", files[0].parent.name)
