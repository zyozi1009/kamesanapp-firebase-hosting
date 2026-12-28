"""Shared, conditional MET Norway reads for the fixed public station list."""
import gzip
import json
import time
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

CACHE = Path('.met-stations')


def properties(code, lat, lon):
    url = 'https://api.met.no/weatherapi/locationforecast/2.0/compact?' + urlencode({'lat': lat, 'lon': lon})
    path = CACHE / (code + '.json.gz')
    headers = {'User-Agent': 'HolidayAlarm/1.1 (https://kamesanapp.com)', 'Accept-Encoding': 'gzip'}
    cached = None
    if path.exists():
        saved = json.loads(gzip.decompress(path.read_bytes()))
        if saved['url'] == url:
            cached = saved
            if saved['expires'] > time.time():
                return saved['data']
            if saved['modified']:
                headers['If-Modified-Since'] = saved['modified']
    for attempt in range(3):
        time.sleep(0.27 + attempt * 1.5)
        try:
            with urlopen(Request(url, headers=headers), timeout=16) as reply:
                raw = reply.read()
                data = json.loads(gzip.decompress(raw) if raw.startswith(b'\x1f\x8b') else raw)['properties']
                expires = reply.headers.get('Expires')
                saved = dict(url=url, data=data, modified=reply.headers.get('Last-Modified'),
                             expires=parsedate_to_datetime(expires).timestamp() if expires else 0)
                CACHE.mkdir(exist_ok=True)
                path.write_bytes(gzip.compress(json.dumps(saved).encode()))
                return data
        except HTTPError as error:
            if error.code == 304 and cached:
                return cached['data']
            if 400 <= error.code < 500:
                raise
        except OSError:
            pass
    if cached:
        return cached['data']  # Consumers check issue time and each slot.
    raise OSError('No station data for ' + code)
