"""Read the pinned E0660 baseline, A68 set and A76 projection in memory."""
from pathlib import Path
import hashlib
import json
import runpy
import sys

if not __debug__:
    raise RuntimeError('Assertions required')
HERE=Path(__file__).resolve().parent
load=lambda p:json.loads(p.read_bytes())
sha=lambda b:hashlib.sha256(b).hexdigest()
pins=load(HERE/'pins.json')
mod=lambda i,n:runpy.run_path(str(HERE.parent/f'audio-a{i}'/n))
A68=mod(68,'project.py')
A76=mod(76,'stage.py')
MAIN='src/game/g_main.c'
PROFILE='src/game/gsc_host/g_cod1_frame_profile35.h'
PRIVATE='src/game/gsc_host/a76_main_profile.h'
F,H=A68['F'],A68['H']


def seal(data):
    return dict(bytes=len(data),sha256=sha(data))


def aggregate(data):
    return seal(json.dumps(data,sort_keys=True,separators=(',',':')).encode())


def main(arm,kit):
    profile=arm/'profile-src'
    records={}
    for name,pin in pins['records'].items():
        p=(arm.parent if name in ('CLOSURE.json','PLAN.json') else arm)/name
        assert sha(p.read_bytes())==pin,name
        records[name]=load(p)
    game=records['GAME.json']
    inputs=records['game-inputs.json']
    assert aggregate(inputs)==game['revision_aware_inputs']
    sets,overlay=A68['verify'](profile,kit)
    data={n:(kit/'overlay'/n).read_bytes() for n in overlay}
    a76={n.as_posix():v for n,v in A76['generate'](profile).items()}
    assert {k:sha(v) for k,v in a76.items()}==pins['A76']
    assert not data.keys() & a76.keys()
    data.update(a76)
    assert set(data)-inputs.keys()=={PRIVATE} and len(data)==8
    for name,b in data.items():
        assert name==PRIVATE or seal(b)!=inputs[name]
    other=[k for k in records if k.endswith('-inputs.json') and k!='game-inputs.json']
    assert len(other)==6 and not any(data.keys()&records[n].keys() for n in other)
    client={'src/cgame/cg_cod1_'+s+'.inc' for s in ('face_unmounted_actor','turret_actor')}
    assert not client & inputs.keys()
    assert client<=records['cgame-inputs.json'].keys()
    rsp=arm/'game-fields/obj/game'
    flags=[]
    for name in ('test','main','link'):
        path=rsp/(name+'.rsp')
        assert seal(path.read_bytes())==game['responses'][name]
        if name!='link':
            flags.append(path.read_text('utf16').split('/I')[0])
    assert flags[0]==flags[1] and '/DGAMEDLL ' in flags[0] and '/GL ' in flags[0]
    objects=[Path(s) for s in (rsp/'link.rsp').read_text('utf16').split() if s.endswith('.obj')]
    assert len(objects)==60 and len(set(o.name for o in objects))==60
    assert {o.name for o in objects}==records['reused.json'].keys()|game['rebuilt'].keys()
    graph={}
    for obj in objects:
        dep=obj.parent/'dependencies'/(obj.stem+'.c.json')
        assert sha(dep.read_bytes())==pins['deps'][dep.name]
        d=load(dep)['Data']
        def local(p):
            x=Path(p).as_posix()
            return 'src/'+x.split('/src/',1)[1] if '/src/' in x else None
        name=local(d['Source'])
        assert name and name not in graph and Path(name).stem==obj.stem
        graph[name]={n for n in map(local,[d['Source']]+d['Includes']) if n}
    revisions={x for x in inputs if x.startswith('tools/source-revisions/')}
    assert len(revisions)==6 and set.union(*graph.values())==inputs.keys()-revisions
    assert all(seal((profile/k).read_bytes())==inputs[k] for k in revisions)
    for k in (F,H):
        assert graph[k]==sets[k][0]
    for k,names in records['PLAN.json']['expected_game'].items():
        assert graph[k]==set(names)
    assert {k for k,v in graph.items() if PROFILE in v}=={H,MAIN}
    affected={k:sorted(names & data.keys()) for k,names in graph.items() if names & data.keys()}
    assert set(affected)=={F,H,MAIN}
    assert [len(graph[k]) for k in (F,H,MAIN)]==[253,280,53]
    graph[MAIN].remove(PROFILE)
    graph[MAIN].add(PRIVATE)
    predicted=inputs|{k:seal(v) for k,v in data.items()}
    assert len(predicted)==1118 and set.union(*graph.values())|revisions==predicted.keys()
    for k in graph[F]|graph[H]|graph[MAIN]:
        assert seal(data[k] if k in data else (profile/k).read_bytes())==predicted[k],k
    assert data[MAIN].count(b'#include "gsc_host/a76_main_profile.h"')==1
    assert data[PRIVATE].count(b'A76Flush();\n A42Report();')==1
    assert b'A76' not in (profile/PROFILE).read_bytes()
    assert b'A76' not in data[A68['V']]
    aux=mod(72,'volume.py')
    a72=aux['budget']()
    extra=8192*18+342*13+128
    return dict(affected=affected,link_reuse=57,inputs=aggregate(predicted),
                manifest={k:sha(v) for k,v in data.items()},
                max_extra_lf=extra+a72['bytes_upper_lf'],
                max_extra_lines=343+a72['lines'],max_rest_lf=aux['MAX']-extra-a72['bytes_upper_lf'])


if __name__=='__main__':
    print(json.dumps(main(*map(Path,sys.argv[1:])),sort_keys=True))
