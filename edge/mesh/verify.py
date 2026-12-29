"""Verify both versions of the current issue and skip duplicate scheduled deployments."""
from concurrent.futures import ThreadPoolExecutor
import sys
import time
from urllib.request import Request, urlopen
from collect import OUT, current

ORIGIN = "https://holiday-alarm-mesh.ike147359.workers.dev/"


def request(name):
    return Request(ORIGIN + name, headers={
        "User-Agent": "HolidayAlarmMeshCheck/1.0 (https://kamesanapp.com)"})


def verify(path):
    req = request(path.relative_to(OUT).as_posix())
    for delay in (0, 3, 8, 15, 30):
        if delay:
            time.sleep(delay)
        try:
            with urlopen(req, timeout=12) as response:
                if response.status == 200 and response.read(49153) == path.read_bytes():
                    return
        except OSError:
            pass
    raise RuntimeError(path)


def already_published():
    try:
        (issue, _), _ = current()
        with urlopen(request(f"v2/{issue}/ready.txt"), timeout=8) as response:
            return response.status == 200 and response.read(32).strip() == issue.encode()
    except (OSError, EOFError, ValueError, KeyError):
        return False


if __name__ == "__main__":
    if "--check-current" in sys.argv:
        print("current=" + str(already_published()).lower())
        sys.exit()
    files = []
    for version in ("v2", "v1"):
        shards = list((OUT / version).glob("*/[0-9]*.txt"))
        if len(shards) != 128:
            raise ValueError("expected 128 shards per version")
        files.extend(shards)
    files.extend((OUT / "v2").glob("*/ready.txt"))
    files.append(files[0].parent / "targetTimes.json")
    files.append(OUT / "source.txt")
    verify(files[0])
    with ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(verify, files[1:]))
    print("Verified current and legacy mesh files and attribution for", files[0].parent.name)
