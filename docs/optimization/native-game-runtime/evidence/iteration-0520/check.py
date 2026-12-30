from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0520').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","REFERENCE.json","identity.inc","resolve.inc","player.inc","client.inc","prepare.py","source.json","build.cmd","full.py","ABI_GAME.txt","ABI_PAIR.txt","plan.py","DEFS.json","wire.py","wire.cmd","view.c","wire-plain.txt","cases.py","CASES.json","fixture.py","observer.inc","life.c","monitor.inc","config.inc","server.c","parts.json","objects.json","assets.json","probe.cmd","plain-clips.json","plain.txt","check.py"]:
    assert text(w/name).rstrip()==text(where/name).rstrip(),name
wire=runpy.run_path(str(where/'wire.py'),run_name='verify')
samples=runpy.run_path(str(where/'cases.py'),run_name='verify')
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
r=dict(experiment='E0522',parent='b93e661e0efa2646c0c2d1bd5b637cbd81f566ca',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==12 and len(compiled)==1938
assert len(read(w/'objects.json'))==56
assert read(w/'assets.json')==read(ev/'iteration-0514/assets.json')
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
bank=read(ev/'iteration-0519/BANK.json')
original=read(ev/'iteration-0519/ORIGINAL.json')
assert bank['definitions']==read(w/'DEFS.json') and bank['metadata']==original['bank']
ref=read(w/'REFERENCE.json')
assert ref['inputs']==bank['metadata'] and ref['profile']==original['profile']
assert ref['cgame']=='6e51c61f3780654cbaecdef149810ccf3ab665aaeafa5ae75a13f714abc0f29b'
assert ref['summary']==dict(steps=32,reads=27,visits=583,changes=297,calls=2700,live=33,definitions=48,max_key=60)
assert [t['label'] for t in ref['choices']]==[t['name'] for t in original['views'][0:48:12]]
assert len(ref['records'])==32 and ref['records'][-3]['changed']==[4] and not ref['records'][-2]['changed']
assert len(original['views'])==49
if len(sys.argv)>1:runpy.run_path(str(where/'plan.py'),run_name='verify')
assert read(w/'CASES.json')['sets']==66
r['generated']={f:pin((w/f).read_bytes()) for f in ('map.c','probe.c','support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc','samples.inc','starting.inc','vfs.py','objects.rsp','objects.json','parts.json','views.inc','table.inc','next.inc','read.inc','msg.inc','consumer.inc','receive.py','wire.c')}
for n,f in [(519,'BUILD_INPUTS.json'),(519,'BANK.json'),(519,'ORIGINAL.json'),(519,'observer.inc'),(515,'parts.json'),(514,'assets.json'),(488,'compare.inc'),(480,'fixture.py'),(480,'map.c'),(480,'probe.c'),(480,'filesystem.inc'),(480,'vfs.py'),(458,'BUILD_INPUTS.json'),(449,'extract.py'),(449,'wire.c'),(449,'build.py'),(402,'audit.py')]:
    p=ev/f'iteration-{n:04d}'/f
    q=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    assert q==read(p.parent/'MANIFEST.json')['files'][f]
    r['tools'][f'{n}/{f}']=q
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

for name in ('wire-plain','wire-asan'):
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==3
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'wire.c','huffman.c','msg.inc','view.c','consumer.inc','next.inc','read.inc','views.inc','table.inc',
        'bg_cod1_viewprofile.h','bg_cod1_weapon_table14.inc','bg_cod1_viewhands.h','cg_local.h','q_shared.h','bg_cod1_native_mode.h'}
    log=(folder/'compile.log').read_bytes()
    assert b'error' not in log and b'C4013' not in log
    raw=(w/(name+'.txt')).read_bytes()
    seq=raw.decode().splitlines()
    assert seq==[f'mode={i} changes=297 profiles=32 calls={n} fallback={270 if i==4 else 0}' for i,n in enumerate([244,253,253,297,567])]+[
      'partial=15 checked_keys=768 longest=61','PASS received=155 changes=1485 transfers=2001 faults=6'],seq
    assert 15 not in bank['mapped']
    write(w/(name+'-inputs.json'),local)
    r['components'][name]=dict(count=len(local),inputs=aggregate(local),binary=pin((folder/'test.exe').read_bytes()),
        compile=pin(log),warnings=log.count(b'warning C'),output=pin(raw))
    print(name,len(local),log.count(b'warning C'))
for k in ('inputs','output'):
    assert r['components']['wire-plain'][k]==r['components']['wire-asan'][k]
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
    assert len(lines)==397 and lines[-1]=='PASS 132',lines[-2:]
    runs=lines[:-1:3];checks=lines[1:-1:3];totals=lines[2:-1:3]
    assert len(runs)==len(checks)==len(totals)==132
    def parse(v):return {k:int(n)for k,n in re.findall(r'(\w+)=(\d+)',v)}
    total=Counter();actions=Counter();no_authority=0;paired=0;actor_new=0;actor_refused=0;reused_scans=0
    for i,(sample,line,v,stats) in enumerate(zip(samples['sets']*2,runs,checks,totals)):
        tag,script,arg,label,idx,actor,start,value,ok,fault=sample
        assert line.startswith(f'vm={i//66} case={i%66} name={tag} rc={ok} state={3 if ok else 5} reason='),line
        vals=parse(v);t=parse(stats)
        assert v.startswith('observed name='+tag+' ')
        assert vals['good']==ok and vals['refused']==1-ok
        assert vals['copied']==2 and vals['repeated']==1 and vals['retired']==int(i!=0)
        assert vals['fault']==fault and vals['injected']==int(fault!=0)
        assert vals['at']==(0 if start else 100)
        assert not t['writes'] and not t['loads']
        if not fault:
            slot=int(tag.split('-')[-1])
            row=original['views'][slot]
            assert bool(row['writes'])==bool(1-vals['same'])
            if row['writes']:
                assert not ok and start and vals['result']==327 and t['reads']==1
                no_authority+=1
            else:
                assert not row['errors'] if ok else row['errors']
                assert vals['result']==(row['value']+256 if row['value'] else 0)
                if ok and idx:
                    paired+=1;reused_scans+=row['scans']
                    assert t['reads']==row['scans']+2 and t['checks']==3 and t['queries']==1
        if t['cold']==2:
            actor_new+=1
            assert fault>=18 and ok and t['extra_writes']==t['extra_loads']==1 and vals['result']==257
        if t['cold']==1:
            actor_refused+=1
            assert not ok
        t.pop('total');total.update(vals);actions.update(t)
    print(total,actions)
    assert (no_authority,paired,actor_new,actor_refused)==(8,64,8,16)
    assert total['same']==82 and total['good']==74 and total['refused']==58 and total['injected']==42
    assert actions==dict(reads=5060,writes=0,queries=86,loads=0,checks=242,actors=172,files=212,cold=32,extra_reads=572,extra_writes=14,extra_queries=40,extra_loads=22)
    clips=read(w/(name+'-clips.json'))
    assert clips['cases']==132 and clips['reads']==132*263+212 and clips['unique']==268
    assert len({q[1][0] for q in clips['extra'].values()})==1
    assert {q[0][3] for q in clips['extra'].values()}=={t['sha'] for t in ref['choices']}
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},clips=clips,binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==6 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output','clips'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(session_backends=2,sessions=132,original_game=original['game'],original_cgame=ref['cgame'],
    original_views=49,snapshot_reference=ref['summary'],snapshots=155,swaps=1485,transfers=2001,resolution_keys=768,
    calls=len(runs),compared=total['same'],accepted=total['good'],controls=total['injected'],
    no_creation_grant=no_authority,registered=paired,original_reads=reused_scans,extra_reads=paired*2,
    new_from_actor=actor_new,actor_refused=actor_refused,operations=dict(actions),
    copied_refusals=total['copied'],repeat_refusals=total['repeated'],retired=total['retired'],
    real_actor_allocation=True,vm_scope=True,instrumented_tu=6,other_game_objects=56,
    risk='The returning bootstrap fixture does not grant synchronous map creation. Renderer handles, VM bodies, mount and initial state controlled. No cold player creation or visual acceptance.',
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
for name in targets:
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
    r['artifacts'][binary]=pin((w/'game-fields/bin'/binary).read_bytes())
for k in ('abi.exe','pair.exe'):
    r['inputs'][k]=pin((prior/k).read_bytes())
    assert r['inputs'][k]==base['inputs'][k]
assert r['inputs']['build_proposal_game.py']==base['inputs']['build_proposal_game.py']
assert r['targets']['game']['local_inputs']==b['targets']['game']['local_inputs']
assert b'#define COD1_STATE_PROTOCOL 61 ' in (s/'src/game/q_shared.h').read_bytes()
r['protocol']=61
assert r['targets']['game']['tu']==60 and r['targets']['cgame']['tu']==33 and r['targets']['wolf']['tu']==62
assert all('/DCOD1_GSC_TEST_WIP=1' in str(group) for group in targets['game']['compile'] if any(a.endswith(('g_active.c','g_main.c','g_utils.c','g_client.c','g_cod1_entity_host.c')) for a in group['sources']))
for k in ('tools/windows-x86.json','tools/windows-headers.json'):
    r['inputs'][k]=pin((s/k).read_bytes())
assert b'GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in (w/'ABI_PAIR.txt').read_bytes()
assert b'PASS configured GAME ABI=85' in (w/'ABI_GAME.txt').read_bytes()
r['total_units']=sum(t['tu'] for t in r['targets'].values())
r['warnings']=sum(t['warnings'] for t in r['targets'].values())
write(w/'BUILD_INPUTS.json',r)
print(r['total_units'],r['warnings'],r['observed']['calls'])
