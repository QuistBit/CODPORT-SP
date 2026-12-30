from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0531').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ORIGINAL.json","time_header.inc","time_vm.inc","time_session.inc","time_game.inc","time_bridge.inc","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","cases.py","CASES.json","fixture.py","observer.inc","parts.json","objects.json","assets.json","probe.cmd","plain-clips.json","plain.txt","check.py"]:
    assert text(w/name).rstrip()==text(where/name).rstrip(),name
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
r=dict(experiment='E0533',parent='77e016dcd996b88308b1d47c3141b51126b5ef99',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==7 and len(compiled)==1938
assert len(read(w/'objects.json'))==57
assert read(w/'assets.json')==read(ev/'iteration-0513/assets.json')
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
original=read(w/'ORIGINAL.json')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='dbab2e6982e139a24c427686844c4f130a0525325e6b5959e00d7ccaa1141bcc'
assert all(original[k]==read(ev/'iteration-0526/ORIGINAL.json')[k]for k in ('game','engine','api'))
assert original['counts']==dict(rows=230,errors=15,untimed=28,live=153,absent=49,client=16,branch=82,extra=102,phase_reads=202)
assert original['fixture']==pin(Path('tools/tests/verify_retail_xanim_commands.py').read_bytes().replace(b'\r\n',b'\n'))['sha256']
assert len(samples['cases'])==231 and samples['info']['original']==192 and samples['info']['matched_values']==168
scan=read(ev/'iteration-0530/SITES.json')
hits=[(p['path'],v['line'])for p in scan['sites'] for v in p['calls']if v['kind']=='getanimtime']
assert hits==[('animscripts/setposemovement.gsc',598),('animscripts/setposemovement.gsc',623)]
r['generated']={f:pin((w/f).read_bytes())for f in ('map.c','probe.c','support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc','samples.inc','vfs.py','objects.rsp','objects.json','parts.json')}
for n,f in [(530,'BUILD_INPUTS.json'),(530,'parts.json'),(530,'SITES.json'),(512,'original.py'),(526,'BUILD_INPUTS.json'),(526,'original.py'),(526,'ORIGINAL.json'),(526,'plain-clips.json'),(463,'original.py'),(515,'life.c'),(402,'BINDINGS.json'),(517,'original.py'),(517,'ORIGINAL.json'),(517,'plain-clips.json'),(513,'parts.json'),(512,'REFERENCE.json'),(508,'REFERENCE.json'),(500,'original.py'),(488,'compare.inc'),(480,'fixture.py'),(480,'map.c'),(480,'probe.c'),(480,'filesystem.inc'),(480,'vfs.py'),(420,'compiler.py'),(401,'run_contact_entry.py'),(315,'run_partial_child.py')]:
    p=ev/f'iteration-{n:04d}'/f
    q=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    assert q==read(p.parent/'MANIFEST.json')['files'][f]
    r['tools'][f'{n}/{f}']=q
r['tools']['E0081']=pin((ev/'iteration-0079/original-getfloat-contract.json').read_bytes().replace(b'\r\n',b'\n'))
r['tools']['E0290']=pin((ev/'iteration-0288/NOTIFY_ARGUMENT_FLOW.json').read_bytes().replace(b'\r\n',b'\n'))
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
    assert len(items)==4,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','map.c','gsc_fixture.c','gsc_session.c','gsc_vm_r232_actor_animations.inc','gsc_session_map_actor_animations.inc','g_cod1_actor_placed_init.inc','g_cod1_actor_immediate_host.inc','cod1_xanim_commands.h','bridge.inc','g_cod1_entity_host.c','g_cod1_actor_registry.inc','samples.inc','observer.inc','cod1_xanim_instance.h','gsc_vm_animation_namespace.inc'}|{Path(k).name for k in changes if not k.endswith('g_cod1_gsc_test.c')}
    log=(folder/'vm.log').read_bytes()+b'\n'+(folder/'compile.log').read_bytes()
    if name=='plain' and (w/'draft0/compile.log').exists() and b'probe.c' not in log:
        reused=b'\n'.join(x for x in (w/'draft0/compile.log').read_bytes().splitlines() if b'warning C'in x and b'probe.c)' in x)
        assert reused.count(b'warning C')==2077
        log+=b'\n'+reused
    assert b'error C' not in log and b'error LNK' not in log
    import re
    from collections import Counter
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert 'C4244' not in counts and 'C4013' not in counts and log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    lines=output.decode().splitlines()
    assert len(lines)==1849 and lines[-1]=='PASS 462',lines[-2:]
    assert set(lines[:-1:4])=={'R243 ANIMTIME_SESSION_BOUND mapActorRead1 clockGrant0'}
    counters=Counter()
    for i,(sample,line,v,last)in enumerate(zip(samples['cases']*2,lines[1:-1:4],lines[2:-1:4],lines[3:-1:4])):
        tag,script,n,producer,k,bits,live,issue,ori,success=sample
        assert line.startswith(f'vm={i//231} case={i%231} name={tag} rc={success} state={3 if success else 5} reason='),line
        if not success:
            msg={2:'getAnimTime caller/Actor scope changed',18:'typed animation',19:'division by zero'}.get(issue,'getAnimTime native provider refused')
            assert msg in line,line
        vals={k:int(n)for k,n in re.findall(r'(\w+)=(\d+)',v)}
        calls=0 if issue in (18,19)else 1+int(issue==23)
        wins=0 if issue==27 or n==5 else 6 if issue==2 else 7 if issue==15 else 8*calls
        ok=calls*success+int(issue==28)
        assert vals==dict(n=n,issue=issue,producer=int(bool(producer)),same=int(ori>=0),calls=calls,
            ok=ok,copies=5*calls,replay=calls-int(issue==27),expired=calls-int(i==0),
            callbacks=wins,injected=int(1<=issue<=17 or issue>=24)),v
        counters.update(vals)
        counters.update(dict(live=ok*live,absent=ok*(not live),sessions_ok=success,controls=int(issue!=0)))
        assert last==('total calls=%d same=%d good=%d live=%d absent=%d set=%d windows=%d mutated=%d window=%d sample=232'%(
            counters['calls'],counters['same'],counters['ok'],counters['live'],counters['absent'],counters['producer'],
            counters['callbacks'],counters['injected']-sum(1 for t in (227,228,458,459)if t<=i),8 if counters['ok'] else 0)),last
    assert counters['ok']==372 and counters['calls']==460 and counters['same']==384
    assert counters['copies']==2300 and counters['callbacks']==3274 and counters['sessions_ok']==368
    clips=read(w/(name+'-clips.json'))
    assert clips['cases']==462 and len(clips['profiles'])==231
    assert all(c['reads']==c['unique']and c['reads']>=263 for c in clips['profiles'])
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},clips=dict(cases=462,sequence=aggregate(clips['profiles'])),binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==4 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output','clips'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(session_backends=2,sessions=462,original=original['game'],original_matrix=original['counts'],
    calls=460,matching_controls=384,matching_values=336,matching_untimed=48,preflight_refusals=4,after_provider_refusals=4,
    physical_producers=366,physical_calls=458,physical_accepts=372,live=290,absent=82,
    callbacks=3274,sample_bytes=232,read_windows=dict(counters),
    risk='Placement, phase bytes and fault injection are controlled. Slot creation uses real SetAnim. No clock step, notetrack, CGAME frame or map activation.',live_activation=False)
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
