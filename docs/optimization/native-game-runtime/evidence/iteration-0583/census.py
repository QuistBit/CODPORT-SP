from pathlib import Path
import runpy,sys,hashlib,json,zipfile,struct,collections
from collections import Counter
d=Path('docs/optimization/native-game-runtime/evidence')
source=d/'iteration-0036/campaign_census.py'
def digest(b):return hashlib.sha256(b).hexdigest()
prior=json.loads((source.parent/'campaign-module-metadata.json').read_bytes())
assert prior['generator_sha256']==digest(source.read_bytes().replace(b'\r\n',b'\n'))
parse=runpy.run_path(str(source))['entities']
sp=sorted((r for r in prior['BSP_members']if r['map_category']!='mp-path'),key=lambda r:r['fs_key'])
def entities(j):
    rec=sp[j];l=rec['entity_lump']
    with zipfile.ZipFile(Path(sys.argv[1])/rec['archive']) as z:blob=z.read(rec['member'])
    assert digest(blob)==rec['sha256']
    raw=blob[l['offset']:l['offset']+l['bytes']]
    assert digest(raw)==l['sha256']
    for pairs in parse(raw):
        fields={}
        for k,v in pairs:fields.setdefault(k.lower(),v)
        yield fields
w=Path('build/native-game-runtime/iteration-0583')
def measure(ix):
    row=sp[ix];l=row['entity_lump']
    with zipfile.ZipFile(Path(sys.argv[1])/row['archive']) as z:blob=z.read(row['member'])
    assert digest(blob)==row['sha256']
    raw=blob[l['offset']:l['offset']+l['bytes']]
    assert digest(raw)==l['sha256']
    keys={'script_noteworthy':Counter(),'export':Counter()}
    detail=Counter()
    for i,rec in enumerate(parse(raw)):
        h={k.lower():v for k,v in rec}
        for field,c in keys.items():
            items=[v for k,v in rec if k.lower()==field]
            if not items:continue
            c['rows']+=1
            c['repeated']+=int(len(items)>1)
            c['empty']+=int(items[-1]=='')
            c['longest']=max(c['longest'],max(map(len,items)))
            c['nonplain']+=sum(int(any(ord(x)<32 or ord(x)>126 or x=='\\' for x in v))for v in items)
            c['actors']+=int(h.get('classname','').startswith('actor_'))
            if ix==12 and field=='script_noteworthy':
                detail[h.get('classname','').split('_')[0]]+=1
                if items[-1]=='flare triggers':assert i in (84,1268,1269,1270,1271,1412) and h['classname']=='trigger_use'
                if items[-1]=='press use':assert i==1543 and h['classname']=='trigger_multiple'
    return dict(map_sha256=row['sha256'],entity_sha256=l['sha256'],counts=keys,noteworthy_detail=detail)
maps=[measure(i)for i in range(len(sp))]
assert len(maps)==33 and sp[12]['fs_key']=='maps/pathfinder.bsp'
summary={}
for k in ('script_noteworthy','export'):
    out=Counter()
    for r in maps:out.update(r['counts'][k])
    out['longest']=max(r['counts'][k]['longest']for r in maps)
    summary[k]=out
print(summary,maps[12]['counts'],maps[12]['noteworthy_detail'])
result=dict(total=summary,maps=maps)
data=(json.dumps(result,indent=2,sort_keys=True)+'\n').encode()
p=w/'FIELDS.json'
if not p.exists():p.write_bytes(data)
assert p.read_bytes()==data
