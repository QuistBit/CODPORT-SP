from pathlib import Path
import runpy,sys,hashlib,json,zipfile,collections,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0535')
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
    sumkind=Counter();spawn=0;placed=0;details=[]
    for i,e in enumerate(data):
        if not e.get('classname','').startswith('actor_'):continue
        flags=int(e.get('spawnflags','0'))
        if not flags&1:
            placed+=1;continue
        spawn+=1
        t=e.get('target')
        kind='absent'if t is None else 'empty'if not t else 'numeric'if t[0]in '-.0123456789' else 'named'
        hits=names[t]if kind=='named'else []
        matches=[data[j].get('classname','')for j in hits]
        if kind=='named':
            classes.update(matches)
            kind+='-missing'if not matches else '-node'if all(s.startswith('node_')for s in matches)else '-entity'
        sumkind[kind]+=1
        row=dict(ordinal=i,flags=flags,kind=kind,matches=hits,classes=matches,
                 count=e.get('count') and int(e['count']),named_source=int('targetname'in e))
        if t is not None:details.append(row)
        sources[e['classname']]+=1
    assert placed+spawn==m['actor_occurrences']
    coverage.update(sumkind)
    records[m['fs_key']]=data
    maps.append(dict(map=m['fs_key'],lump=lump['sha256'],placed=placed,spawners=spawn,
        target=sumkind,with_target=details))
assert sum(coverage.values())+sum(t['placed']for t in maps)==2117
result=dict(summary=dict(maps=len(maps),spawners=sum(coverage.values()),placed=sum(t['placed']for t in maps),
    spawner_classes=len(sources),target=coverage,matched_classes=classes),maps=maps,
    limits='Pinned BSP59 entity metadata. Exact source field and targetname by entity ordinal. Static node/entity class hints cannot prove that the loaded map has live matching owners, retains all source fields, or follows this order after script mutations.')
if __name__=='__main__':
    payload=(json.dumps(result,indent=1)+'\n').encode()
    (w/'TARGETS.json').write_bytes(payload)
    print(result['summary'],sha(payload))
    for item in maps:
        if item['spawners']:print(item['map'],item['placed'],item['spawners'],item['target'])
