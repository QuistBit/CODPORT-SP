from pathlib import Path
import runpy,sys,hashlib,json,zipfile,collections,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0540')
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

ts=[(k,i,e) for k,es in records.items() for i,e in enumerate(es) if e.get('classname','').lower()=='trigger_multiple']
rows=[];excl=[]
for k,i,e in ts:
    f=int(e.get('spawnflags','0'))
    assert e['classname']=='trigger_multiple' and f in range(32) and not any(x in e for x in ('angle','angles','random'))
    if not re.fullmatch(r'\*[1-9]\d*',e['model']):excl.append([k,i])
    rows.append([k,i,f,e.get('wait'),bool(e.get('origin')),bool(e.get('targetname'))])
flags=Counter(r[2]for r in rows);waits=Counter(str(r[3])for r in rows)
pf=Counter(f for k,i,f,*_ in rows if k=='maps/pathfinder.bsp')
doc=dict(rows=rows,flags=flags,waits=waits,pf=pf,explicit_model_exceptions=excl)
payload=(json.dumps(doc,separators=(',',':'))+'\n').encode()
(w/'MAPS.json').write_bytes(payload)
print(len(records),len(rows),flags,waits,pf,len(excl),len(payload),sha(payload))
