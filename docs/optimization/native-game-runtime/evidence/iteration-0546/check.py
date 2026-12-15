from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0546').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ORIGINAL.json","start.inc","composed.inc","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","parts.json","assets.json","observer.inc","cases.py","CASES.json","probe.cmd","plain.txt","plain-clips.json","check.py"]:
    assert text(w/name).rstrip()==text(where/name).rstrip(),name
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
r=dict(experiment='E0548',parent='0c34b6313352f872204064da02918a8680f2bf48',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==4 and len(compiled)==1939
from collections import Counter
import re
assert len(read(w/'objects.json'))==56
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
phase=read(w/'ORIGINAL.json')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='b49eb2ce2edf59af659d340cb08a61fdb039633c75cf89c96d93bf22eaeb0617'
assert len(phase['rows'])==16 and sum(r['final']==36 for r in phase['rows'])==8
for row in phase['rows']:
    assert all(active==1 and sub==(1+row['mode'] if op in ('call','release') else 0)for op,active,sub,v in row['events'])
original=json.loads(scope['prior'](519,'ORIGINAL.json'))
assert phase['game']==original['game'] and len(original['views'])==49
ref=json.loads(scope['prior'](520,'REFERENCE.json'))
samples=runpy.run_path(str(where/'cases.py'),run_name='verify')
assert len(samples['sets'])==83
r['generated']={f:pin((w/f).read_bytes())for f in ('map.c','probe.c','life.c','server.c','monitor.inc','config.inc','support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc','samples.inc','starting.inc','vfs.py','objects.rsp','objects.json','parts.json')}
for n,f in [(519,'ORIGINAL.json'),(520,'REFERENCE.json'),(520,'config.inc'),(520,'life.c'),(520,'monitor.inc'),(520,'server.c'),(520,'parts.json'),(488,'compare.inc'),(480,'fixture.py'),(480,'map.c'),(480,'probe.c'),(480,'filesystem.inc'),(480,'vfs.py')]:
    raw=scope['prior'](n,f)
    r['tools'][f'{n}/{f}']=pin(raw.encode())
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
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==6,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','map.c','gsc_fixture.c','gsc_session.c','gsc_vm_r232_actor_animations.inc','gsc_session_map_actor_animations.inc','g_cod1_actor_placed_init.inc','g_cod1_actor_immediate_host.inc','cod1_xanim_commands.h','bridge.inc','gsc_fixture.h','gsc_session.h','g_cod1_player_normal_health.inc','g_cod1_player_natives.inc','gsc_receiver_bind.inc','gsc_player_descriptor.inc','gsc_vm_player_natives.inc','gsc_session_modules.inc','g_cod1_player_lifetime.inc','g_cod1_player_lifetime.h','g_client.c','life.c','g_cod1_shellshock_host.inc','monitor.inc','cod1_normal_health14.h','samples.inc','observer.inc','starting.inc','server.c','g_cod1_player_viewmodel.inc','g_cod1_actor_model_registry.inc','bg_cod1_viewhands.h','sv_cod1_precache.inc','sv_cod1_model_collision.h','cod1_model_resource.h','g_cod1_ammo_inventory.inc','bg_cod1_ammo_registry.h','bg_cod1_ammo_pickup.h'}
    log=(folder/'server.log').read_bytes()+b'\n'+(folder/'vm.log').read_bytes()+b'\n'+(folder/'compile.log').read_bytes()
    assert b'error C' not in log and b'error LNK' not in log
    import re
    from collections import Counter
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert 'C4013' not in counts and log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    lines=output.decode().splitlines()

    assert len(lines)==499 and lines[-1]=='PASS 166',lines[-2:]
    runs=lines[:-1:3];checks=lines[1:-1:3];totals=lines[2:-1:3]
    assert len(runs)==len(checks)==len(totals)==166
    def parse(v):return {k:int(n)for k,n in re.findall(r'(\w+)=(\d+)',v)}
    total=Counter();actions=Counter();paired=0;actor_new=0;reused_scans=0
    for i,(sample,line,v,stats) in enumerate(zip(samples['sets']*2,runs,checks,totals)):
        tag,script,arg,label,idx,actor,start,value,ok,fault=sample
        assert line.startswith(f'vm={i//83} case={i%83} name={tag} rc={ok} state={3 if ok else 5} reason='),line
        vals=parse(v);t=parse(stats)
        assert v.startswith('observed name='+tag+' ')
        if fault==22:
            assert not ok and 'configured main bootstrap map retired' in line
            assert not vals['good'] and not vals['refused'] and vals['result']==327
            assert not vals['copied'] and not t['writes'] and not t['reads'] and not t['queries'] and not t['loads']
            total['retired_plan']+=1
            continue
        assert vals['good']==ok and vals['refused']==1-ok
        assert vals['copied']==2 and vals['repeated']==1 and vals['retired']==int(i!=0)
        assert vals['fault']==fault and vals['injected']==int(fault!=0)
        assert vals['at']==(0 if start else 50 if tag.startswith('thread-') and tag.endswith('-4') else 100),(tag,vals)
        if not start:assert not t['writes'] and not t['loads']
        if tag.startswith('original-'):
            slot=int(tag.split('-')[-1])
            row=original['views'][slot]
            assert bool(row['writes'])==bool(t['writes'])
            assert bool(row['errors'])==bool(1-ok)
            assert vals['result']==(row['value']+256 if row['value'] else 0)
            if row['writes']:
                assert start and t['reads']==5 and t['checks']==4 and t['queries']==2 and t['loads']==t['writes']==1
                total['cold_player']+=1
            if ok and idx:
                paired+=1;reused_scans+=row['scans']
                assert t['reads']==row['scans']+2 and t['checks']==3 and t['queries']==1
            total['compared']+=1
        if tag.startswith('thread-'):
            assert vals['result']==(257 if ok else 327)
            assert t['writes']==t['loads']==int(start)
            total['child']+=1
        if t['cold']==2:
            actor_new+=1
            assert fault>=18 and ok and t['extra_writes']==t['extra_loads']==1 and vals['result']==257
        if fault in (7,8,15):assert t['writes']==1 and not ok and vals['result']==327
        t.pop('total');total.update(vals);actions.update(t)
    print(total,actions)
    assert (total['compared'],total['cold_player'],paired,actor_new)==(90,8,64,8)
    assert total['child']==32 and total['good']==98 and total['refused']==66 and total['injected']==42 and total['retired_plan']==2
    clips=read(w/(name+'-clips.json'))
    assert clips['cases']==166 and clips['reads']==166*263+actions['files'] and clips['unique']==268
    assert len({q[1][0] for q in clips['extra'].values()})==1
    assert {q[0][3] for q in clips['extra'].values()}=={t['sha'] for t in ref['choices']}
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},clips=clips,binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==6 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output','clips'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(session_backends=2,sessions=166,original_game=original['game'],phase=16,
    calls=len(runs),totals=total,transactions=actions,instrumented_tu=6,other_game_objects=56,
    risk='The original initialization loop has controlled dependencies. Session, player, scheduler and server bank are real; early actor setup, file mount, CS strings and callbacks are controlled. E0522 consumer checks retained. No renderer or full campaign acceptance.',
    live_activation=False)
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
