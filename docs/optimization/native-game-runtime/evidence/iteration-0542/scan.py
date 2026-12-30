from pathlib import Path
import runpy,sys,hashlib,json,zipfile,collections,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0542')
d=Path('docs/optimization/native-game-runtime/evidence')
p=d/'iteration-0036'
source=p/'campaign_census.py'
def sha(b):return hashlib.sha256(b).hexdigest()
prior=json.loads((p/'campaign-module-metadata.json').read_bytes())
assert prior['generator_sha256']==sha(source.read_bytes().replace(b'\r\n',b'\n'))=='ad9b34348887734fa4cf9475b93e2ca362f1d24cd431e146e26dad6a6270a06c'
parse=runpy.run_path(str(source))['entities']
assets=Path(sys.argv[1])
maps=[];coverage=Counter();classes=Counter();sources=Counter()
records={}
for m in prior['BSP_members']:
    if m['map_category']=='mp-path':continue
    lump=m['entity_lump']
    with zipfile.ZipFile(assets/m['archive']) as z:
        with z.open(m['member']) as stream:
            stream.seek(lump['offset']);raw=stream.read(lump['bytes'])
    assert sha(raw)==lump['sha256']
    rows=parse(raw)
    assert len(rows)==m['entity_count']
    data=[];names=collections.defaultdict(list)
    for i,r in enumerate(rows):
        e={}
        for k,v in r:e.setdefault(k.lower(),v)
        data.append(e)
        if 'targetname'in e:names[e['targetname']].append(i)
    records[m['fs_key']]=data

doors=[(k,i,e)for k,es in records.items()for i,e in enumerate(es)if e.get('classname','').lower()=='func_door_rotating']
print(len(doors),Counter(k for _,_,e in doors for k in e),Counter(e.get('spawnflags','0')for _,_,e in doors))
print(Counter(k for k,_,e in doors))
import struct,math
data=[];rows=[]
for k,i,e in doors:
    assert set(e)<={'classname','origin','model','spawnflags'}
    assert re.fullmatch(r'\*[1-9][0-9]*',e['model'])
    j=int(e['model'][1:]);f=int(e.get('spawnflags','0'))
    assert f in (0,3)
    origin=list(map(float,e.get('origin','0 0 0').split()))
    m=next(r for r in prior['BSP_members'] if r['fs_key']==k)
    with zipfile.ZipFile(assets/m['archive']) as z:
        with z.open(m['member']) as stream:
            header=stream.read(8+33*8)
            assert struct.unpack_from('<4sI',header)==(b'IBSP',59)
            n,off=struct.unpack_from('<II',header,8+27*8)
            assert not n%48 and 0<j<n//48
            stream.seek(off+48*j)
            model=stream.read(48);bounds=list(struct.unpack_from('<6f',model))
    assert all(map(math.isfinite,bounds)) and all(bounds[i]<=bounds[3+i] for i in range(3))
    data.append(dict(map=k,index=i,inline=j,flags=f,origin=origin,low=bounds[:3],high=bounds[3:],record=sha(model)))
for a in data:
    rows.append([a['inline'],a['flags'],a['origin'],a['low'],a['high']])
for b in [[20,40,60],[60,20,40],[40,60,20],[20,20,60],[40,40,40]]:
    for f in [0,3]:
        rows.append([17,f,[5,10,-20],[-x for x in b],b])
doc=dict(doors=data,samples=rows,maps=len(records))
payload=(json.dumps(doc,separators=(',',':'))+'\n').encode()
(w/'MAPS.json').write_bytes(payload)
print(data,len(payload),sha(payload))
