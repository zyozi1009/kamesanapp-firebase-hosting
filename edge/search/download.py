"""Fetch public inputs only. Interrupted downloads never replace valid snapshots."""
import pathlib, urllib.parse, urllib.request, time, json, zipfile, concurrent.futures, shutil
from pathlib import Path
root = Path('source')
root.mkdir(exist_ok=True)
base = 'https://download.geonames.org/export/dump/'
sources = {s+'.zip':base+s+'.zip' for s in ['cities500','allCountries']}
sources['admin1.txt']=base+'admin1CodesASCII.txt'
for c in ['JP','KR','TW']:
    sources['alternate-'+c+'.zip']=base+'alternatenames/'+c+'.zip'
sources['jp-landmarks.json']='https://query.wikidata.org/sparql?'+urllib.parse.urlencode({'query':Path(__file__).with_name('landmarks.rq').read_text(),'format':'json'})
sources['towers.json']='https://query.wikidata.org/sparql?'+urllib.parse.urlencode({'query':Path(__file__).with_name('towers.rq').read_text(),'format':'json'})
def fetch(k):
    if (root/k).is_file():return
    tmp=root/(k+'.part')
    for i in range(3):
        try:
            req=urllib.request.Request(sources[k],headers={'Accept': 'application/sparql-results+json' if k.endswith('json') else '*/*', 'User-Agent':'HolidayAlarmPlaces/1.0 (https://kamesanapp.com/)'})
            with urllib.request.urlopen(req, timeout=65) as r, tmp.open('wb') as f:
                shutil.copyfileobj(r,f)
            if k.endswith('zip'):
                with zipfile.ZipFile(tmp) as z: assert z.testzip() is None
            elif k.endswith('json'): assert len(json.loads(tmp.read_text())['results']['bindings'])>100
            else: assert len(tmp.read_text().splitlines())>1000
            tmp.replace(root/k)
            print('received',k,tmp.parent.joinpath(k).stat().st_size,flush=True)
            return
        except Exception as e:
            print(k,type(e).__name__,getattr(e,'code',None),flush=True)
            if i<2:time.sleep(8*(i+1))
    raise RuntimeError('download unavailable: '+k)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    list(pool.map(fetch,sources))
