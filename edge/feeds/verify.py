"""Verify deployed bytes against this generation, allowing for propagation."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import time
import urllib.request
import sys
from stage import output,groups

origin='https://holiday-alarm-data.ike147359.workers.dev'
def verify(file):
    url=origin+'/'+file.relative_to(output).as_posix()
    for delay in (0, 3, 8, 15, 35):
        if delay: time.sleep(delay)
        try:
            request=urllib.request.Request(url,headers={'User-Agent':'HolidayAlarmFeedCheck/1.0 (https://kamesanapp.com)'})
            with urllib.request.urlopen(request,timeout=12) as r:
                if r.status==200 and r.read(1048577)==file.read_bytes():
                    return
        except OSError:
            pass
    raise RuntimeError(file)
if __name__=='__main__':
    files=[output / 'holiday-alarm/weather-status.json']
    for name in groups:
        paths=sorted((output/'holiday-alarm'/name).iterdir())
        files.extend(paths if '--all' in sys.argv else [paths[0],paths[len(paths)//2],paths[-1]])
    with ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(verify,files))
    print('Verified',len(files),'live files across',len(groups),'feeds.')
