from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0538').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","audit.inc","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","scan.py","NAV.json","nav.c","probe.cmd","plain.txt","check.py"]:
    assert text(w/name).rstrip()==text(where/name).rstrip(),name

scope=runpy.run_path(str(where/'prepare.py'),run_name='verify')
pin=scope['pin']
aggregate=scope['aggregate']
prev=scope['prev'].resolve()
s=scope['root'].resolve()
compiled=scope['after']
changes=scope['changes']
base=read(ev/'iteration-0458/BUILD_INPUTS.json')
prior=w.parent/'iteration-0458'
r=dict(experiment='E0540',parent='6bccea550e0bb3e23261ad1ecebe6fe24ab06431',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==4 and len(compiled)==1939
from collections import Counter
import re
static=read(w/'NAV.json')
assert pin((w/'NAV.json').read_bytes())['sha256']=='add05cdeacf0816334266cd26086e6a1a2eabe7f5d847fb68d113af2a9fbf91d'
assert static['summary']==dict(maps=33,valid=27,no_bytes=6,unsupported_keys=0,nodes=27917,dynamic_brushes=144,nonzero_multiple=679)
assert static['input']==pin((w/'input.bin').read_bytes())
prior_inputs=json.loads(scope['prior'](535,'TARGETS.json'))
assert {m['map']:m['entity']['sha256']for m in static['maps']}=={m['map']:m['lump']for m in prior_inputs['maps']}
assert set(changes)=={'src/game/'+name for name in scope['names']}
assert set(k for k in changes if '/cod1_gsc/' in k)==set()
assert pin((s/'src/game/g_cod1_node_v7.h').read_bytes())==scope['before']['src/game/g_cod1_node_v7.h']

def deps(items):
    items=list(items)
    local={}
    for p in items:
        d=read(p)['Data']
        for k in [d['Source']]+d['Includes']:
            entry=Path(k).resolve()
            if entry.is_relative_to(w.parent):
                local[entry.relative_to(w.parent).as_posix()]=pin(entry.read_bytes())
            elif entry==Path('tools/tests/xanim_commands_test.c').resolve():local['tools/tests/xanim_commands_test.c']=pin(entry.read_bytes())
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    return local

for name in ('plain','asan'):
    folder=w/name
    local=deps([folder/'nav.json'])
    assert {Path(k).name for k in local}=={'nav.c','g_cod1_node_v7.h'}
    log=(folder/'compile.log').read_bytes()
    assert not any(x in log for x in (b'warning C',b'error C',b'error LNK'))
    output=(w/(name+'.txt')).read_bytes()
    lines=output.decode().splitlines()
    result=dict(inputs=aggregate(local),count=len(local),warnings=0,compile=pin(log),output=pin(output),
        objects={'nav.obj':pin((folder/'nav.obj').read_bytes())},binary=pin((folder/'test.exe').read_bytes()))
    write(w/(name+'-inputs.json'),local)
    assert len(lines)==34 and lines[-1]=='PASS 33'
    total=Counter()
    for i,(line,m) in enumerate(zip(lines,static['maps'])):
        v={k:int(x) for k,x in (t.split('=')for t in line.split())}
        assert v['id']==i and v['nodes']==m['nodes'] and v['bytes']==m['navigation']['bytes']
        d=m['decoded']
        assert v['valid']==(d is not None)==(v['bytes']>0)
        if d:
            assert v['edges']==d['edges'] and v['offset']==d['compressed_offset']
            assert v['consumed']==d['consumed'] and v['visibility']==d['visibility']['bytes']
            assert v['tag']==d['visibility_tag'] and v['negative']==(5 if v['nodes']>1 else 3)
        else:assert not any(v[k]for k in ('edges','offset','consumed','visibility','tag','negative'))
        total.update({k:v[k]for k in ('edges','nodes','bytes','visibility','valid','negative')})
    r['components'][name]=result
    print(name,total)
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(calls=33,static_inputs=static['summary'],totals=total,
    probe_delta='E0539 isolated failure markers only. Do not retain as gameplay.',
    risk='The independent decoders test the BSP V7 data and bounds, not GAME placement or world acquisition. No authority calls were added by the diagnostic census.')
files={k.lower():v for k,v in compiled.items()}
source={'changed':{k.lower():v for k,v in changes.items()},
        'revision_headers':r['source']['revision_headers']}
r.update(targets={},inputs={},artifacts={})
r['inputs']['build_proposal_game.py']=pin((ev/'iteration-0101/build_proposal_game.py').read_bytes())
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
used=set()
for k,digest in source['revision_headers'].items():
    assert pin((s/k).read_bytes())==digest==files['src/game/q_shared.h']
pair=w.parent/'iteration-0520'
approved=read(ev/'iteration-0520/BUILD_INPUTS.json')
r['reused_targets']={}
for name in set(targets)-{'game'}:
    recorded=read(pair/(name+'-inputs.json'))
    assert aggregate(recorded)==approved['targets'][name]['revision_aware_inputs']
    for k,seal in recorded.items():
        assert pin((s/k).read_bytes())==seal,(name,k)
    r['reused_targets'][name]=approved['targets'][name]['revision_aware_inputs']
for name in ['game']:
    dest=w/'game-fields'
    obj=dest/'obj'/name
    root=dest/'obj/inputs'
    seen={}
    groups={}
    for i,group in enumerate(targets[name]['compile']):
        for a in group['sources']:
            assert a.lower() not in groups
            groups[a.lower()]=(i,group.get('headers'))
    for p in (obj/'dependencies').glob('*.json'):
        data=json.loads(p.read_bytes())['Data']
        key=Path(data['Source']).relative_to(root).as_posix().lower()
        i,h=groups.pop(key)
        headers={k.lower():v for k,v in sets.get(h,{}).items()}
        for entry in [data['Source'],*data['Includes']]:
            path=Path(entry)
            if not path.is_relative_to(root):continue
            local=path.relative_to(root).as_posix().lower()
            actual=headers.get(local,local)
            if local=='src/game/q_shared.h':assert (s/actual).read_bytes()==(s/local).read_bytes()
            if actual not in seen:
                digest=pin((s/actual).read_bytes())
                if all(local not in {x.lower() for x in hset.keys()} for hset in sets.values()):
                    assert pin(path.read_bytes())==digest
                seen[actual]=digest
            if actual in source['changed']:
                assert seen[actual]==source['changed'][actual]
                used.add(actual)
    assert not groups,groups
    if name in ('game','cgame'):assert 'src/game/bg_cod1_prone_pitch.h' in seen and 'src/game/bg_public.h' in seen
    if name=='wolf':assert 'src/client/cl_cod1_stance.h' in seen
    log=b'\n'.join(p.read_bytes() for p in sorted(obj.glob('*.log')))
    assert b'C4013' not in log and b'C4098' not in log and b'error C' not in log
    r['targets'][name]={'tu':len(list((obj/'dependencies').glob('*.json'))),'local_inputs':len(seen),
                        'revision_aware_inputs':aggregate(seen),'warnings':log.count(b'warning C')}
    write(w/(name+'-inputs.json'),seen)
    print(name,r['targets'][name]['tu'],len(seen),r['targets'][name]['warnings'])
assert set(source['changed'])==used,set(source['changed'])-used
d=Path('docs/optimization/native-game-runtime/evidence')
r['abi']=[85,61]
for binary in ('qagamex86.dll','cgamex86.dll','WolfSP.exe','uix86.dll'):
    src=w if binary=='qagamex86.dll' else pair
    r['artifacts'][binary]=pin((src/'game-fields/bin'/binary).read_bytes())
    if src==pair:assert r['artifacts'][binary]==approved['artifacts'][binary]
for k in ('abi.exe','pair.exe'):
    r['inputs'][k]=pin((prior/k).read_bytes())
    assert r['inputs'][k]==base['inputs'][k]
assert r['inputs']['build_proposal_game.py']==base['inputs']['build_proposal_game.py']
assert b'#define COD1_STATE_PROTOCOL 61 ' in (s/'src/game/q_shared.h').read_bytes()
r['protocol']=61
assert r['targets']['game']['tu']==60
assert all('/DCOD1_GSC_TEST_WIP=1' in str(group) for group in targets['game']['compile'] if any(a.endswith(('g_active.c','g_main.c','g_utils.c','g_client.c','g_cod1_entity_host.c')) for a in group['sources']))
for k in ('tools/windows-x86.json','tools/windows-headers.json'):
    r['inputs'][k]=pin((s/k).read_bytes())
assert b'GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in (w/'ABI_PAIR.txt').read_bytes()
assert b'PASS configured GAME ABI=85' in (w/'ABI_GAME.txt').read_bytes()
r['total_units']=sum(t['tu'] for t in r['targets'].values())
r['warnings']=sum(t['warnings'] for t in r['targets'].values())
write(w/'BUILD_INPUTS.json',r)
print(r['total_units'],r['warnings'],r['observed']['calls'])
