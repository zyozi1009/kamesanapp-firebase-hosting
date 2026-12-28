"""Build a globally searchable dictionary of place suffixes. No user data."""
from collections import Counter
from pathlib import Path
import json, math, re, time, unicodedata, zipfile

start=time.monotonic()
src=Path('source')
dest=Path('assets')
dest.mkdir(exist_ok=True)
count=4096
shards=[[] for _ in range(count)]
counts=Counter()
facility_countries=Counter()
shortcuts={
    'ユニバーサル・スタジオ・ジャパン':['USJ','ユニバ','Universal Studios Japan'],
    '東京ディズニーランド':['TDL','Tokyo Disneyland'],
    '東京ディズニーシー':['TDS','Tokyo DisneySea'],
    '東京ディズニーリゾート':['TDR'],
}
def fold(s):
    s=unicodedata.normalize('NFKC',s).lower()
    return ''.join(chr(ord(c)-96) if 'ァ'<=c<='ヶ' else c for c in s if c.isalnum() or unicodedata.category(c).startswith('M'))

def rows(name,inner=None,only=None):
    with zipfile.ZipFile(src/(name+'.zip')) as z, z.open((inner or name)+'.txt') as f:
        for raw in f:
            if only and raw.split(b'\t',8)[7] not in only:
                continue
            yield raw.decode().rstrip('\r\n').split('\t')

def bucket(s):
    h=2166136261
    for v in s.encode():
        h=((h^v)*16777619)&0xffffffff
    return h%count

def emit(cc,rank,name,lat,lon,area,aliases=()):
    name=name.strip()
    if not name or len(name)>128 or not re.fullmatch('[A-Z]{2}',cc): return
    lat,lon=round(float(lat),5),round(float(lon),5)
    if not (-90<=lat<=90 and -180<=lon<=180):return
    data=json.dumps([name,cc,area[:100],lat,lon],ensure_ascii=False,separators=(',',':')).encode()
    matches={}
    for label in [name,*shortcuts.get(name,()),*aliases]:
        word=fold(label)[:64]
        for i in range(len(word)-1):
            tail=word[i:]
            # Exact names and prefixes precede infixes for popular short queries.
            for key in (tail,tail[:2] if len(tail)>2 else '',tail[:3] if len(tail)>3 else ''):
                if key:
                    match=2 if i else int(len(key)!=len(word))
                    matches[key]=min(matches.get(key,3),match)
    for key,match in matches.items():
        row=key.encode()+b'\t'+bytes([48+match,48+rank])+data
        shards[bucket(key[:4])].append(row)
    counts[cc]+=1

scripts=[re.compile(r) for r in ['[가-힣]','[ァ-ヶ]','[一-龯]','[ก-ฮ]','[ء-ي]','[А-Яа-я]','[ऀ-ॿ]']]
def script_aliases(data):
    found={}
    for a in data.split(','):
        if 1<len(a)<=36:
            typ=next((k for k,r in enumerate(scripts) if r.search(a)),None)
            if typ is not None:found.setdefault(typ,a)
    return list(found.values())

local_names={}
for country,language in [('JP','ja'),('KR','ko'),('TW','zh-TW')]:
    for r in rows('alternate-'+country,country):
        if r[2]==language and not r[6] and not r[7] and (r[1] not in local_names or r[4]):
            local_names[r[1]]=r[3]
admin={}
for row in (src/'admin1.txt').read_text().splitlines():
    code,label,_,geo_id=row.split('\t')
    admin[code]=local_names.get(geo_id,label)

def from_geo(r,rank):
    cc=r[8]
    aliases=[r[1],r[2]]
    if rank<=4 or cc in ('JP','TW','KR'):
        aliases.extend(script_aliases(r[3]))
    emit(cc,rank,local_names.get(r[0]) or r[1],r[4],r[5],admin.get(cc+'.'+r[10],''),aliases)

for r in rows('cities500'):
    pop=int(r[14] or '0')
    rank=0 if pop>=1000000 or r[7]=='PPLC' else 2 if pop>=100000 else 4 if pop>=10000 else 6
    from_geo(r,rank)
print('cities',sum(counts.values()),'countries/territories',len(counts),flush=True)
if len(counts)<240 or sum(counts.values())<220000:raise ValueError('Incomplete city data')
broad={'JP','TW','SG','GB','KR','FR','AU'}
world=set('AIRP OPRA AMTH AMUS AQUA CSTL MNMT STDM TOWR ZOO'.split())
details=set('BLDG BRDG CAVE GDN HSP ISL LK LIB MT MUS PARK PAL PAN PRK RSTN RSTP SCH SHOP SHRN THTR TMPL UNIV'.split())
japan={'ADM1','ADM2','ADM3','SPNG'}
for r in rows('allCountries',only={k.encode() for k in world|details|japan}):
    cc,kind=r[8],r[7]
    if kind not in world and not (cc in broad and kind in details) and not (cc=='JP' and kind in japan):
        continue
    rank=1 if kind in ('TOWR','MNMT') else 3 if kind in ('AIRP','AMUS','MUS','STDM','UNIV','ZOO') else 5 if kind=='RSTN' else 7
    from_geo(r,rank)
    if cc:facility_countries[cc]+=1
print('GeoNames additional places',sum(facility_countries.values()),'countries',len(facility_countries),flush=True)
used=set()
for dataset in ('jp-landmarks','towers'):
    before=sum(counts.values())
    for item in json.loads((src/(dataset+'.json')).read_text())['results']['bindings']:
        entry=item['item']['value']
        if entry in used:continue
        lon,lat=map(float,item['loc']['value'][6:-1].split())
        if dataset=='jp-landmarks' and not (20<=lat<=46 and 122<=lon<=154):continue
        used.add(entry)
        emit(item.get('cc',{}).get('value','JP'),2 if dataset=='jp-landmarks' else 1,
             item['name']['value'],lat,lon,'',[item.get('en',{}).get('value','')])
    print(dataset,sum(counts.values())-before,flush=True)
sizes=[]
for i,lines in enumerate(shards):
    lines.sort()
    path=dest/('%04d.idx'%i)
    with path.open('wb') as f:
        last=None
        prefix=None
        for line in lines:
            if line==last:continue
            last=line
            key=line.split(b'\t',1)[0]
            if key!=prefix:prefix=key;copies=0
            copies+=1
            if copies<=128:f.write(line+b'\n')
    sizes.append(path.stat().st_size)
    lines.clear()
print('rows',sum(counts.values()),'files',len(sizes),'bytes',sum(sizes),'largest',max(sizes),'seconds',round(time.monotonic()-start,2))
if max(sizes)>=25*1024**2 or len(facility_countries)<150:raise ValueError('Coverage or size regression')
