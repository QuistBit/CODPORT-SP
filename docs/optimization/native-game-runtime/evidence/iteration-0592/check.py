from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0592').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","base-objects.json","NODES.json","context.c","session.c","controls.inc","probe.cmd","plain.txt","base.txt","check.py"]:
    def local(p):
        t=text(p).rstrip()
        return '\n'.join(l.rstrip() for l in t.splitlines()) if name in ('base.txt','plain.txt') else t
    assert local(w/name)==local(where/name),name
fixture=runpy.run_path(str(where/'fixture.py'),run_name='verify')
scope=runpy.run_path(str(where/'prepare.py'),run_name='verify')
pin=scope['pin']
aggregate=scope['aggregate']
prev=scope['prev'].resolve()
s=scope['root'].resolve()
compiled=scope['after']
changes=scope['changes']
base=read(ev/'iteration-0458/BUILD_INPUTS.json')
prior=w.parent/'iteration-0458'
r=dict(experiment='E0594',parent='a47422bdb641ccf772de5a340aa5844eefb706ba',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==4 and len(compiled)==1942
from collections import Counter
import re
ordinary=scope['before']
prev_entry=json.loads(scope['prior'](591,'ENTRY.json'))
assert prev_entry['candidate_set']==b['source']['after'] and b['experiment']=='E0593'
assert prev_entry['effect']['vehicle_node_refused'] and prev_entry['effect']['vehicle_nodes_ready']==199
assert prev_entry['effect']['node_query_bsp']==1606
assert set(changes)=={'src/game/cod1_gsc/'+t for t in ('gsc_session.c','gsc_session.h','gsc_session_vehicle_nodes.inc')}|{'src/game/gsc_host/g_cod1_gsc_test.c'}
def src(name):return text(s/'src/game'/name)
assert 'now!=level.time||!VehicleAvailable()' in src('g_cod1_vehicle_nodes.inc')
assert 'r->now_ms=host_now;' in src('cod1_gsc/gsc_vm_r237_frame_buckets.inc')
assert 's->view.last_host_ms=now;s->view.logical_ms=(int)delta;' in src('cod1_gsc/gsc_session_r237_frame_buckets.inc')
assert 'gsc_session_select_game_vehicle_nodes(gscTestSession,G_Cod1VehicleNodeHost(),' in src('gsc_host/g_cod1_gsc_test.c')
assert 'gsc_session_select_vehicle_nodes(gscTestSession,G_Cod1VehicleNodeHost(),' in text(prev/'candidate-src/src/game/gsc_host/g_cod1_gsc_test.c')
enter=src('cod1_gsc/gsc_session_vehicle_nodes.inc').split('static int session_vehicle_node_enter(')[1]
assert enter.index('s->view.last_host_ms<0 || s->view.last_host_ms>INT_MAX')<enter.index('l->physical=(int)s->view.last_host_ms;')
for prefix,home in [('',w),('base-',prev)]:
    records=read(w/(prefix+'objects.json'))
    obj=home/'game-fields/obj/game'
    assert len(records)==57
    assert set(records)=={p.name for p in obj.glob('*.obj') if p.stem not in {'g_spawn','gsc_session','gsc_fixture'}}
    for k,t in records.items():assert pin((obj/k).read_bytes())==t
r['generated']={k:pin((w/k).read_bytes()) for k in ('objects.rsp','base-objects.rsp','vehicle-local.txt','support.inc')}
r['catalog']=read(w/'NODES.json')
traces={}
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

for name in ('base','plain','asan'):
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==3,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert (ordinary if name=='base' else compiled)[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'session.c','support.inc','controls.inc','context.c','g_spawn.c','gsc_session.c','gsc_fixture.c','g_cod1_vehicle_nodes.inc','gsc_session_vehicle_nodes.inc','gsc_vm_vehicle_nodes.inc','gsc_session_r237_frame_buckets.inc','gsc_session.h'}
    assert {k.split('/')[0] for k in local if '/candidate-src/' in k}=={'iteration-0591' if name=='base' else 'iteration-0592'}
    log=(folder/'compile.log').read_bytes()
    assert b'error C' not in log and b'error LNK' not in log
    import re
    from collections import Counter
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert 'C4013' not in counts and log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    lines=output.decode().splitlines()
    from itertools import product
    current=name!='base'
    keys=list(product(range(2),(1150,0),range(2),range(2)))
    assert lines[-1]=='PASS 16 Session clock comparisons'
    guards=[l for l in lines if ' isolated ' in l]
    assert guards==([f'vm={k} isolated positive=3 refused=54 publication=0' for k in (0,1)] if current else [])
    rows=[l for l in lines[:-1] if l not in guards]
    assert len(rows)==len(keys)
    traces[name]={}
    for l,key in zip(rows,keys):
        m=re.fullmatch(r'vm=(\d+) origin=(\d+) selected=(\d+) shift=(\d+) stamp=(\d+) q=(\d+) v=(\d+) r=(\d+) ok=(\d+) (.*)',l)
        assert m,l
        data=tuple(map(int,m.groups()[:9]))
        assert data[:4]==key
        expected=100+key[1]*(current and key[2])
        good=expected==100+key[1]+key[3]
        assert data[4:]==((expected,3,24,2,1) if good else (expected,1,0,0,0)),l
        assert m.group(10)==('' if good else 'line 1: node query refused: host callback failed [maps/session_probe::main/2]')
        traces[name][key]=data[4:]
    passed=sum(v[4] for v in traces[name].values())
    assert passed==(6 if current else 4)
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output),trials=len(keys),passed=passed,isolated_deny=54*len(guards))
    assert len(result['objects'])==3 and not {'C4244','C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
assert traces['plain']==traces['asan']
fixed=[k for k,v in traces['base'].items() if traces['plain'][k][-1]!=v[-1]]
assert fixed==[(k,1150,1,0) for k in (0,1)]
r['observed']=dict(calls=16,accepted=6,refused=10,repaired=len(fixed),unchanged_result=14,
    other_game_objects=57,instrumented_tu=3,component_bucket=50,component_logical=100,
    component_physical=1250,vm_count=2,isolated_positive=6,isolated_refusal=108,controlled_engine=True)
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
pair=w.parent/'iteration-0589'
approved=read(ev/'iteration-0589/BUILD_INPUTS.json')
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
