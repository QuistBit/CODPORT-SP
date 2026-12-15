from pathlib import Path
import runpy,sys,hashlib,json,zipfile,collections,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0544')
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

maps={}
for name,rows in records.items():
    table=[]
    for i,e in enumerate(rows):
        value=e.get('classname','')
        if not value.lower().startswith('actor_'):continue
        f=int(e.get('spawnflags','0'))
        table.append((i,value.lower()[6:],bool(f&1)))
    order=[];known=set();unique=[]
    for k,(i,label,is_spawner) in enumerate(table):
        if label not in known:unique.append(label)
        index=unique.index(label)
        if is_spawner:order.append(('spawner',k,index))
        if label not in known:order.append(('precache',k,index))
        known.add(label)
    maps[name]=dict(entities=len(table),placed=sum(not t[2]for t in table),
        spawners=sum(t[2]for t in table),resources=len(unique),hooks=len(order),
        input_hash=sha(json.dumps(table,separators=(',',':')).encode()),
        order_hash=sha(json.dumps(order,separators=(',',':')).encode()))
    if name.endswith('/pathfinder.bsp'):
        pf=name
        sample=[(i,unique.index(label),int(is_spawner))for i,label,is_spawner in table]
        calls=order
assert len(maps)==33 and all(v['hooks']==v['spawners']+v['resources']for v in maps.values())
maxima={k:max(v[k]for v in maps.values())for k in ('entities','placed','spawners','resources','hooks')}
doc=dict(maps=maps,maxima=maxima,pathfinder=pf,input=sample,calls=calls,
         over_entity_limit=sum(m['entities']>32 for m in maps.values()),
         over_hook_limit=sum(m['hooks']>64 for m in maps.values()))
data=(json.dumps(doc,separators=(',',':'))+'\n').encode()
(w/'MAPS.json').write_bytes(data)
print(sha(data),maxima,doc['over_entity_limit'],doc['over_hook_limit'],pf,maps[pf])
