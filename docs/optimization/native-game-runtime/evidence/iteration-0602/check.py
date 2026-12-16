from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0602').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","prepare.py","source.inc","capture.inc","source.json","original.py","ROW4.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","probe.c","map.c","row.c","vfs.py","probe.cmd","plain-clips.json","plain.txt","check.py"]:
    assert '\n'.join(x.rstrip() for x in text(w/name).rstrip().splitlines())=='\n'.join(x.rstrip() for x in text(where/name).rstrip().splitlines()),name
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
r=dict(experiment='E0604',parent='12466608eefa295154686b389c2b01b0a53d8ab6',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert scope['entry']['failed']['helper']=='ActorControllerMapCapture'
assert scope['entry']['experiment']=='E0603'
old=json.loads(scope['prior'](570,'ROW4.json'))
assert old['count']==180 and old['state']==4
assert len(changes)==2 and len(compiled)==1942
from collections import Counter
from itertools import product
host='src/game/gsc_host/g_cod1_actor_'
assert set(changes)=={host+k+'.inc' for k in ('scripted_controller','placed_init')}
assert len(read(w/'objects.json'))==56
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
assert set(read(w/'objects.json'))=={p.name for p in (w/'game-fields/obj/game').glob('*.obj') if p.stem not in {'g_cod1_entity_host','gsc_fixture','gsc_session','g_spawn'}}
for n,sha in {'human.atr':'9c3f0585d21ddd196ee695f554c48ee432f4759c5104fba4b72e47d8b1ae774c','other.atr':'6be7cbc652b89cf8e5ee74c7b11ea9c1b9e746c5b149d2e3df462e35f21fb8f8','scripted.txt':'f5142905752de4f837297e30142cfdb2f0439477ecf37fd4aa686564fd5b6558'}.items():
    assert pin((w.parent/'iteration-0418'/n).read_bytes())['sha256']==sha
clips=read(w/'plain-clips.json')
assert clips==read(w/'asan-clips.json')
generated={k:pin((w/k).read_bytes()) for k in ('support.inc','bridge.inc','admit.inc','select.inc','filesystem.inc')}
r['generated']=generated

assert clips==dict(json.loads(scope['prior'](568,'BUILD_INPUTS.json'))['observed']['clips'],cases=256)
native=read(w/'ROW4.json')
ref=json.loads(scope['prior'](569,'ACTOR_MODEL.json'))
assert pin((w/'ROW4.json').read_bytes())['sha256']=='585cefa8d1d58759ef0da36c1c3a4f14284a52728c1989a18d411890c32f3a0e'
assert native['engine']==ref['engine'] and native['game']==ref['game']
assert native['state']==4 and native['start']=='4D884' and native['count']==216
records=[]
times=(0,1,50,17050,0x7fffffff-2000,1150)
lows=(0,0x1042,0xffff)
blocks=(0,1,0x100,0x80000000)
match={}
for slot,now,low,block in product((144,536,941),times,lows,blocks):
    writes=[['a',0x6f4,2,0],['a',0x6f6,2,0],['a',0x774,4,0],['a',40,4,500],
        ['a',44,4,now+50],['a',52,4,now+550],['a',52,4,now+2000],
        ['e',420,4,now],['e',424,4,2]]
    result=[500,now+50,now+2000,0,low,0,now,2]
    records.append([slot,now,low,block,result,writes])
    if slot==144:match[(now,low,block)]=result
assert pin(json.dumps(records,separators=(',',':')).encode())['sha256']==native['transcript']
without_new=[r for r in records if r[1]!=1150]
assert len(without_new)==180 and pin(json.dumps(without_new,separators=(',',':')).encode())['sha256']==old['transcript']
assert [r for r in records if r[0]==144 and r[2:4]==[0x1042,1]]==native['samples']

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
    assert {Path(p).name for p in local}>={'probe.c','map.c','row.c','g_spawn.c','support.inc','bridge.inc','select.inc','admit.inc','filesystem.inc','gsc_fixture.c','gsc_session.c','gsc_session_map_actor_look.inc','gsc_vm_r232_actor_look.inc','g_cod1_entity_host.c','g_cod1_actor_placed_init.inc','g_cod1_actor_look_host.inc','g_cod1_actor_generic_host.inc','cod1_xanim_commands.h','cod1_xanim_instance.h'}|{Path(k).name for k in changes}
    log=(folder/'vm.log').read_bytes()+b'\n'+(folder/'compile.log').read_bytes()
    assert b'error C' not in log and b'error LNK' not in log
    import re
    from collections import Counter
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert 'C4013' not in counts and log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    lines=output.decode().splitlines()

    assert lines[-1]=='PASS 256'
    split=next(i for i,v in enumerate(lines) if v.startswith('clock '))
    assert split and lines[0].startswith('placed ')
    ref_lines=scope['prior'](570,'plain.txt').splitlines()
    assert [l.rstrip() for l in lines[split:-1]]==[l.rstrip() for l in ref_lines[:-1]] and ref_lines[-1]=='PASS 128'
    it=iter(lines[split:-1]+lines[:split]);totals=Counter()
    for vm,wide,case in product((0,1),(0,1),range(32)):
        model=int(bool(case%2 or case==22))
        ok=int(case<10);moved=int(20<=case<30)
        now=times[case//2] if ok else 17050
        low=lows[(case+wide)%3];block=blocks[(case+2*wide)%4]
        checks=8 if ok else 6 if moved else 1
        reads=2 if ok or moved else 0
        assert next(it)==f'clock wide={wide} variant={case} model={model} now={now} low={low} block={block} ok={ok} checks={checks} reads={reads} drift={moved}'
        if ok:
            timer=next(it).split()
            assert timer[0]=='timers' and list(map(int,timer[1:]))==[now,low,block]+match[now,low,block][:6]
        assert next(it)==f'vm={vm} case=2 constructed=1 hooks=1 entries=1 init=1 returned=1 checks=1 accepted=1 invokes=1 injected=0 rc=1 state=3 reason='
        assert next(it)==f'end wide={wide} case=2 model={model} installed={1+ok} look=1 reviews=1 expired=2 rejected=4 live={0 if case==29 else 2}'
        totals.update(clocks=ok,timers=ok,with_model=ok*model,refused=1-ok,drift=moved,retired=int(case==29),
                      protected=3+2*ok,reads=reads,issued=checks)
    placed=Counter()
    for vm,wide,case in product((0,1),(0,1),range(32)):
        model=int(bool(case%2 or case==22))
        ok=int(case<10);moved=int(20<=case<30)
        now=1150 if case<6 else 17050
        low=0x1042 if case%2 else 0xffff
        block=1 if wide else 256
        calls=2 if ok or moved else 0
        row=next(it)
        assert row==f'placed wide={wide} variant={case} model={model} now={now} low={low} block={block} ok={ok} returns=1 frames={calls} drift={moved}',row
        if ok:
            timer=next(it).split()
            assert timer[0]=='stored' and list(map(int,timer[1:]))==[now,low,block]+match[now,low,block]
        state=3 if ok else 5
        reason='' if ok else 'placed currentstate callback failed or retired'
        row=next(it)
        assert row==f'vm={vm} case=2 constructed=1 hooks=1 entries=1 init=1 returned={ok} checks=1 accepted=1 invokes=1 injected=0 rc={ok} state={state} reason={reason}',row
        row=next(it)
        assert row==f'end wide={wide} case=2 model={model} installed={1+ok} look=1 reviews=1 expired=2 rejected=4 live=2',row
        placed.update(clocks=ok,timers=ok,entity_stores=2*ok,with_model=ok*model,refused=1-ok,drift=moved,actual_return=1,
                      start_1150=int(ok and now==1150),reads=calls)
    assert placed==Counter(clocks=40,timers=40,entity_stores=80,with_model=20,refused=88,drift=40,actual_return=128,start_1150=24,reads=160)
    assert next(it,None)==None
    assert totals==Counter(clocks=40,timers=40,with_model=20,refused=88,drift=40,retired=4,protected=464,reads=160,issued=608)
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==5 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k

r['observed']=dict(clips=clips,calls=256,retail=native['count'],other_game_objects=56,instrumented_tu=5,
    dynamic=totals,placed=placed,synthetic_model_records=True,selected='clock selection and actor controller on returned INIT',
    risk='The placed path uses actual Session, GAME and VM returns with a controlled single prepared prefix, model and test program. It does not certify post-cohort or the entire map. The dynamic source authority is controlled.')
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
assert r['warnings']==b['warnings']==2084
write(w/'BUILD_INPUTS.json',r)
print(r['total_units'],r['warnings'],r['observed']['calls'])
