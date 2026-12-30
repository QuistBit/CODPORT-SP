from pathlib import Path
import sys,hashlib,zipfile,json,re
assets=Path(sys.argv[1])
w=Path('build/native-game-runtime/iteration-0539')
def sha(b):return hashlib.sha256(b).hexdigest()
idx={}
for pak in sorted(assets.glob("pak*.pk3")):
    with zipfile.ZipFile(pak) as z:
        for x in z.infolist():
            name=x.filename.lower().replace('\\','/')
            if name.endswith('.gsc'):idx[name]=(pak.name,z.read(x))
def clean(t):
    return re.sub(r'//[^\n]*|/\*.*?\*/',lambda m:'\n'*m.group(0).count('\n'),t,flags=re.S)

def pin(b):return {'sha256':sha(b),'bytes':len(b)}

from pathlib import Path
import runpy,sys,hashlib,json,zipfile,collections,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0539')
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

stats=Counter()
for name,data in sorted(records.items()):
    checks=[]
    for i,e in enumerate(data):
        cls=e.get('classname','').lower()
        if not cls.startswith('item_health'):continue
        model={'item_health_small':'small','item_health':'medium','item_health_large':'large'}[cls]
        assert cls==e['classname'] and e['model']=='xmodel/health_'+model
        flags=int(e.get('spawnflags','0'))
        assert flags in (0,1) and len(e.get('targetname','-')) in range(1,128)
        key=e.get('targetname')
        refs=[j for j,z in enumerate(data) if key and z.get('target')==key]
        checks.append(dict(index=i,size=model,flags=flags,named=bool(key),shared=sum(1 for z in data if z.get('targetname')==key) if key else 0,
            auto1636=key=='auto1636',refs=refs,exploder='script_exploder' in e))
        stats['health']+=1
        stats['named']+=int(bool(key))
        stats['suspended']+=flags
        stats['named_suspended']+=int(bool(key))*flags
        stats['exploder']+=int('script_exploder' in e)
        stats['targeted']+=int(bool(refs))
    maps.append(dict(map=name,items=checks))
targets=records['maps/pathfinder.bsp'][2047]
assert targets['classname']=='trigger_multiple' and targets['target']=='auto1636' and targets['targetname']=='dead_autosave'
assert all(actor['classname']=='trigger_multiple' for data in records.values() for ent in data
           if ent.get('classname','').startswith('item_health') and ent.get('targetname')
           for actor in data if actor.get('target')==ent['targetname'])
matches=sorted(k for k,(_,s) in idx.items() if 'auto1636' in clean(s.decode('latin1')).lower())
doc=dict(maps=maps,counts=stats,gsc_files=len(idx),literal=matches)
payload=(json.dumps(doc,separators=(',',':'))+'\n').encode()
(w/'MAPS.json').write_bytes(payload)
print(len(maps),stats,len(idx),matches,len(payload),sha(payload))
print([x for m in maps if m['map']=='maps/pathfinder.bsp' for x in m['items'] if x['named']])
