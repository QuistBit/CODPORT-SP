from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0530').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ORIGINAL.json","scan.py","SITES.json","stance.inc","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","cases.py","CASES.json","fixture.py","observer.inc","parts.json","objects.json","assets.json","probe.cmd","plain-clips.json","plain.txt","check.py"]:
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
r=dict(experiment='E0532',parent='ccc646678dc1284491acd64a39cbf286336371a1',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==3 and len(compiled)==1938
assert len(read(w/'objects.json'))==56
assert read(w/'assets.json')==read(ev/'iteration-0513/assets.json')
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
original=read(w/'ORIGINAL.json')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='f9fdcb6989f2e58ab70469cd1e58943ea5c9c61cdf809840cf892368ad3620e5'
assert all(original[k]==read(ev/'iteration-0526/ORIGINAL.json')[k]for k in ('game','engine','api'))
assert original['counts']==dict(values=dict(prone=256,crouch=128,stand=128),argc={'0':172,'1':172,'2':168},bad=12)
assert len(samples['sets'])==49
scan=read(w/'SITES.json')
assert scan['total']==809 and scan['calls']['getstance']==32
hits=[(p['path'],v)for p in scan['sites'] for v in p['calls']if v['kind']=='getstance']
assert len(hits)==32 and len(set(k for k,v in hits))==7 and [v['line']for k,v in hits if k=='maps/pathfinder.gsc']==[2015,2017]
assert all(v['receiver'].endswith('player') and v['argument_hash']==hashlib.sha256(b'').hexdigest()for k,v in hits)
assert samples['report']['matched']==512 and samples['report']['calls']==530
r['generated']={f:pin((w/f).read_bytes())for f in ('map.c','probe.c','life.c','support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc','samples.inc','monitor.inc','vfs.py','objects.rsp','objects.json','parts.json')}
for n,f in [(529,'BUILD_INPUTS.json'),(529,'parts.json'),(529,'plain-clips.json'),(519,'config.inc'),(519,'monitor.inc'),(519,'life.c'),(526,'BUILD_INPUTS.json'),(526,'original.py'),(526,'ORIGINAL.json'),(526,'plain-clips.json'),(463,'original.py'),(515,'life.c'),(402,'BINDINGS.json'),(517,'original.py'),(517,'ORIGINAL.json'),(517,'plain-clips.json'),(513,'parts.json'),(512,'REFERENCE.json'),(508,'REFERENCE.json'),(500,'original.py'),(488,'compare.inc'),(480,'fixture.py'),(480,'map.c'),(480,'probe.c'),(480,'filesystem.inc'),(480,'vfs.py'),(420,'compiler.py'),(401,'run_contact_entry.py'),(315,'run_partial_child.py')]:
    p=ev/f'iteration-{n:04d}'/f
    q=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    assert q==read(p.parent/'MANIFEST.json')['files'][f]
    r['tools'][f'{n}/{f}']=q
r['tools']['E0081']=pin((ev/'iteration-0079/original-getfloat-contract.json').read_bytes().replace(b'\r\n',b'\n'))
r['tools']['E0290']=pin((ev/'iteration-0288/NOTIFY_ARGUMENT_FLOW.json').read_bytes().replace(b'\r\n',b'\n'))
name_host='src/game/gsc_host/g_cod1_player_natives.inc'
legacy=text(prev/'candidate-src'/name_host)
updated=text(s/name_host)
marker='    request=*input;memset(&result,0,sizeof(result));'
old=legacy[legacy.index(marker):].replace('strcpy(result.text,(before.pm_flags&PMF_COD1_PRONE)?"prone":(before.pm_flags&PMF_DUCKED)?"crouch":"stand");','strcpy(result.text,PlayerStanceName(before.pm_flags));')
assert old==updated[updated.index(marker):]
assert updated.index('return PlayerMapStanceRead(')<updated.index('    playerState_t before,after;')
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
    assert len(items)==5,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','map.c','gsc_fixture.c','gsc_session.c','gsc_vm_r232_actor_animations.inc','gsc_session_map_actor_animations.inc','g_cod1_actor_placed_init.inc','g_cod1_actor_immediate_host.inc','cod1_xanim_commands.h','bridge.inc','g_cod1_entity_host.c','g_cod1_actor_registry.inc','g_cod1_player_lifetime.inc','g_cod1_actor_script_fields.inc','samples.inc','monitor.inc','g_cod1_player_natives.inc','life.c','g_client.c','observer.inc'}|{Path(k).name for k in changes if not k.endswith('g_cod1_gsc_test.c')}
    log=(folder/'vm.log').read_bytes()+b'\n'+(folder/'compile.log').read_bytes()
    assert b'error C' not in log and b'error LNK' not in log
    import re
    from collections import Counter
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert 'C4244' not in counts and 'C4013' not in counts and log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    lines=output.decode().splitlines()
    assert len(lines)==303 and lines[-1]=='PASS 98',lines[-2:]
    expected=[17050,17150,17200,17250]
    times=[int(t.split('physical=')[1])for t in lines if t.startswith('stance-sample=')]
    assert times==expected*2
    body=[t for t in lines[:-1]if not t.startswith('stance-sample=')]
    assert len(body)==294
    counters=Counter()
    for i,(sample,line,v,last)in enumerate(zip(samples['sets']*2,body[0::3],body[1::3],body[2::3])):
        tag,script,ids,fault,success=sample
        assert line.startswith(f'vm={i//49} case={i%49} name={tag} rc={success} state={3 if success else 5} reason='),line
        if not success:assert ('division by zero' if fault==14 else 'player native refused') in line,line
        vals={k:int(n)for k,n in re.findall(r'(\w+)=(\d+)',v)}
        assert v.startswith('observed name='+tag+' ')
        calls=0 if fault in (13,14)else len(ids)
        assert vals['fault']==fault and vals['injected']==int(bool(fault and calls))
        assert vals['calls']==calls and vals['same']==calls*(not fault)
        assert vals['good']==success*calls and vals['repeated']==calls-int(fault==8)
        assert vals['refused']==calls*(not success)-int(fault==8)
        assert vals['foreign']==4*calls and vals['retired']==calls-int(not i)
        assert vals['checked']==(0 if fault in (1,8,9,15)else (1 if fault in (7,12)else calls*2))
        counters.update(vals)
        assert last==('total calls=%d accepted=%d resolved=%d expired=%d callbacks=%d fake=%d window=2'%(
            counters['calls'],counters['good'],counters['same'],counters['retired'],counters['checked'],1+int(i>=88) if i>=39 else 0)),last
    assert counters['good']==1038 and counters['calls']==1060 and counters['same']==1024
    assert counters['foreign']==4240 and counters['refused']==20 and counters['checked']==2100
    clips=read(w/(name+'-clips.json'))
    assert clips['cases']==98 and clips['reads']==263
    assert clips==dict(read(ev/'iteration-0529/plain-clips.json'),cases=98)
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},clips=clips,binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==5 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output','clips'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(session_backends=2,sessions=98,original=original['game'],original_matrix=original['counts'],
    calls=1060,source_sites=32,physical_accepts=1038,original_matched=1024,physical_refusals=20,
    false_success=2,preflight_refusals=4,read_windows=dict(counters),physical_times=expected,
    risk='The player completion and Session graph use controlled inputs. No movement simulation or claim about the visible Actor transition.',live_activation=False)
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
