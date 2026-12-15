from pathlib import Path
import sys,hashlib,zipfile,json,re
assets=Path(sys.argv[1])
idx={}
for pak in sorted(assets.glob("pak*.pk3")):
    with zipfile.ZipFile(pak) as z:
        for x in z.infolist():
            name=x.filename.lower().replace('\\','/')
            if name.endswith('.gsc'):idx[name]=(pak.name,z.read(x))
def clean(t):
    return re.sub(r'//[^\n]*|/\*.*?\*/',lambda m:'\n'*m.group(0).count('\n'),t,flags=re.S)

def pin(b):return {'sha256':sha(b),'bytes':len(b)}

import runpy,collections
from collections import Counter
w=Path('build/native-game-runtime/iteration-0537')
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
calls=Counter()
modules={}
for key,rows in records.items():
    roots=Counter()
    for row in rows:
        c=row.get('classname','')
        if not c.startswith('actor_'):continue
        module='aitype/'+c[6:].lower()+'.gsc'
        roots[module]+=1
        calls[module]+=1
    maps[key]=dict(actors=sum(roots.values()),distinct=len(roots),spawners=sum(
        r.get('classname','').startswith('actor_') and int(r.get('spawnflags','0'))&1 for r in rows))
    if key=='maps/pathfinder.bsp':maps[key]['roots']=roots
def rows(k):
    pak,data=idx[k]
    modules[k]=dict(archive=pak,source=pin(data))
    return clean(data.decode('cp1252')).splitlines()
for k in sorted(calls):
    t=rows(k)
    modules[k]['rows']=calls[k]
    modules[k]['entry']=[n for n,l in enumerate(t,1) if re.match(r'(?i)^\s*main\s*\(\s*\)',l)]
    modules[k]['model_calls']=[n for n,l in enumerate(t,1) if re.search(r'(?i)\bsetmodel\s*\(',l)]
    modules[k]['character_calls']=sum(len(re.findall(r'(?i)\bcharacter\\\w+::main\s*\(',l))for l in t)
    assert len(modules[k]['entry'])==1,k
m='maps/pathfinder.gsc'
t=rows(m)
sites=[n for n,l in enumerate(t,1) if re.search(r'(?i)\bdospawn\s*\(',l)]
assert sites[0]==197 and len(sites)==8
assert re.fullmatch(r'\s*early_guy\s*\(\s*spawner\s*\)\s*',t[185])
assert re.fullmatch(r'\s*\{\s*return\s*;\s*',' '.join(t[186:189]))
assert t[197].strip()=='}' and not any('{'in x or '}'in x for x in t[189:197])
modules[m].update(first_entry=186,unconditional_return=189,sites=sites)
init='animscripts/init.gsc'
t=rows(init)
def lines(pattern):
    return [n for n,l in enumerate(t,1) if re.search(pattern,l,re.I)]
start=lines(r'^\s*main\s*\(')
assert start==[28] and t[135].strip()=='}'
mods=modules[init]
mods.update(entry=start[0],end=136,guard=lines(r'!\s*isdefined\s*\(\s*anim\.notfirsttime'),
            per_actor=[i for i in lines(r'^\s*self\.\w+\s*=') if 28<i<=136],
            threads=[i for i in lines(r'\bthread\b') if 28<i<=136],
            variants=lines(r'^\s*SetupUniqueAnims\s*\('),
            direct_animation_calls=lines(r'\b(?:setanim|animknob|animknobrestart|updateprone|setproneanimnodes)\s*\('))
assert mods['guard']==[31] and mods['threads']==[39,116,117] and mods['variants']==[114,324]
assert not mods['direct_animation_calls']
assert len(maps)==33 and sum(calls.values())==2117
assert maps['maps/pathfinder.bsp']['distinct']==7
summary=dict(maps=len(maps),native_rows=sum(calls.values()),roots=len(calls),
             spawners=sum(a['spawners'] for a in maps.values()),
             zero_placed=sum(a['actors']==a['spawners'] and a['actors']>0 for a in maps.values()))
result=dict(summary=summary,maps=maps,modules=modules,
    scope='E0537 pinned BSP rows, case-folded aitype roots in installed VFS, bounded source inspection. The early return precedes one syntactic call. The arithmetic, internal call graph, actual invocation and resource ownership are not established by static occurrence counts.')
out=(json.dumps(result,indent=2,sort_keys=True)+'\n').encode()
(w/'ROOTS.json').write_bytes(out)
print(summary,pin(out))
