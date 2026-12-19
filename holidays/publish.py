"""Preserve the current live Hosting version except for the validated feed files."""
import concurrent.futures
import gzip
import hashlib
import json
import os
import time
import urllib.parse
import urllib.request

from validate import BASE, NEW, validate

SITE = "sites/kamesanapp"
ROOT = "https://firebasehosting.googleapis.com/v1beta1/"
PREFIX = "/holiday-alarm/v1/"
ORIGIN = "https://kamesanapp.web.app"
TOKEN = os.environ["HOSTING_TOKEN"]


def call(path, data=None, method=None):
    headers = {"Authorization": "Bearer " + TOKEN}
    url = ROOT + path
    if isinstance(data, bytes):
        if urllib.parse.urlsplit(path).hostname != "upload-firebasehosting.googleapis.com":
            raise ValueError("Unexpected upload host")
        url = path
        headers["Content-Type"] = "application/octet-stream"
    elif data is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(data).encode()
    req = urllib.request.Request(url, data, headers, method=method)
    with urllib.request.urlopen(req, timeout=45) as response:
        return json.loads(response.read() or b"{}")


def current():
    return call(SITE + "/releases?pageSize=1")["releases"][0]["version"]


def verify(path):
    for delay in (0, 3, 12, 25):
        time.sleep(delay)
        try:
            with urllib.request.urlopen(ORIGIN + PREFIX + path.name + "?verify=" + os.environ["GITHUB_RUN_ID"], timeout=30) as r:
                if r.read() == path.read_bytes():
                    return
        except OSError:
            pass
    raise ValueError("Live verification failed: " + path.name)


def main():
    validate()
    live = current()
    print("Current version:", live["name"], flush=True)
    if os.environ.get("CHECK_ONLY") == "true":
        return
    files = {}
    token = ""
    while True:
        page = call(live["name"] + "/files?" + urllib.parse.urlencode({"pageSize":1000, "pageToken":token}))
        for f in page["files"]:
            if f["status"] != "ACTIVE" or not f.get("hash"):
                raise ValueError(f["path"])
            files[f["path"]] = f["hash"]
        token = page.get("nextPageToken")
        if not token:
            break
    replacement = {}
    blobs = {}
    for p in NEW.iterdir():
        payload = gzip.compress(p.read_bytes(), compresslevel=9, mtime=0)
        digest = hashlib.sha256(payload).hexdigest()
        blobs[digest] = payload
        replacement[PREFIX+p.name] = digest
    if {k for k in files if k.startswith(PREFIX)} != set(replacement):
        raise ValueError("Unexpected live feed paths")
    if all(files[k] == v for k,v in replacement.items()):
        print("No deployment necessary")
        return
    files.update(replacement)
    version = call(SITE + "/versions", {"config":live["config"]})["name"]
    def upload(item):
        url, digest = item
        call(url + "/" + digest, blobs[digest])
    items = list(files.items())
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        for i in range(0, len(items), 900):
            result = call(version + ":populateFiles", {"files":dict(items[i:i+900])})
            list(pool.map(upload, [(result["uploadUrl"], h) for h in result.get("uploadRequiredHashes", [])]))
    final = call(version + "?updateMask=status", {"status":"FINALIZED"}, "PATCH")
    if final["status"] != "FINALIZED" or current()["name"] != live["name"]:
        raise ValueError("Hosting version changed during deployment")
    call(SITE + "/releases?versionName=" + version, {"message":"Holiday feeds " + os.environ["GITHUB_RUN_ID"]})
    print("Released", version, flush=True)
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        list(pool.map(verify, NEW.iterdir()))
    print("Verified all 244 live files")


if __name__ == "__main__":
    main()
