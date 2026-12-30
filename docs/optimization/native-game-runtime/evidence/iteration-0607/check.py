from pathlib import Path
import sys,json,runpy,hashlib,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0607').resolve()
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text('utf-8-sig')
def write(p,m):
    buf=(json.dumps(m,indent=2,sort_keys=True)+'\n').encode()
    if where.resolve()==w and not p.exists():p.write_bytes(buf)
    assert p.read_bytes()==buf,p
ev=Path('docs/optimization/native-game-runtime/evidence')
def previous(n,f):
    p=ev/f'iteration-{n:04d}'
    blob=(p/f).read_bytes().replace(b'\r\n',b'\n')
    assert pin(blob)==read(p/'MANIFEST.json')['files'][f],f
    return json.loads(blob)
for name in ["QUESTION.txt","prepare.py","g_cod1_map_clock.h","g_cod1_actor_map_clock.inc","g_cod1_map_clock_driver.inc","source.json","game.py","game.cmd","GAME.json","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","probe.c","map.c","row.c","probe.cmd","vfs.py","plain-clips.json","asan-clips.json","plain.txt","asan.txt","check.py"]:
    assert '\n'.join(x.rstrip() for x in text(w/name).rstrip().splitlines())=='\n'.join(x.rstrip() for x in text(where/name).rstrip().splitlines()),name
prepared=runpy.run_path(str(where/'prepare.py'),run_name='verify')
pin=prepared['pin']
aggregate=prepared['aggregate']
fixture=runpy.run_path(str(where/'fixture.py'),run_name='verify')
build=runpy.run_path(str(where/'game.py'),run_name='verify')
proof=build['approved']
replay=build['replay']
record=build['record']
source=read(w/'source.json')
previous_proof=previous(606,'BUILD_INPUTS.json')
assert previous_proof['source']['after']==source['before']==proof['source']['after']
assert len(fixture['objs'])==len(read(w/'objects.json'))==56
assert record['abi']==[85,61] and record['protocol']==61 and proof['total_units']==299
g=read(w/'game-inputs.json')
assert record['revision_aware_inputs']==aggregate(g)
compare={}
for k,n in [('uninterrupted',3),('stop',1),('no-owner',0)]:
    original=previous(412,k+'.json')
    assert original['dispatch_returns']==['0x47b3c5','0x47b3c5','0x47b742'][:n]
    assert original['no_waiter_lookup_ticks']==[99,134,134][:n]
    assert original['events']==[[99,0,36107,42,63],[134,0,36107,42,64],[134,1,36107,42,64]][:n]
    compare[k]=dict(events=n,trace=original['trace_sha256'])
cases={};data={};logs={}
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
    assert len(items)==3,len(items)
    extra=w.parent/'iteration-0606'/name
    reused=sorted((extra/'deps').glob('gsc_*.json'))
    assert len(reused)==2
    local=deps(items+reused)
    prior=previous_proof['components'][name]
    assert aggregate(read(w.parent/'iteration-0606'/(name+'-inputs.json')))==prior['inputs']
    saved=read(w.parent/'iteration-0606'/(name+'-inputs.json'))
    assert all(saved[k]==v for k,v in deps(reused).items())
    for k,v in local.items():
        if '/candidate-src/' in k:assert g[k.split('/candidate-src/')[1]]==v,k
    expected=set('g_cod1_map_clock.h g_cod1_map_clock_driver.inc g_cod1_actor_map_clock.inc driver.inc probe.c map.c row.c g_spawn.c support.inc bridge.inc select.inc admit.inc filesystem.inc gsc_session.c gsc_fixture.c gsc_session_r237_frame_buckets.inc gsc_session_r243_controller.inc gsc_session_map_scripted_pair.inc gsc_vm_r243_controller_driver.inc g_cod1_entity_host.c g_cod1_actor_placed_init.inc g_cod1_actor_scripted_prefix.inc g_cod1_actor_scripted_controller.inc g_cod1_actor_bootstrap_host.inc g_cod1_actor_face_frame.inc g_cod1_turret_host.inc cod1_xanim_commands.h cod1_xanim_instance.h'.split())
    missing=expected-{Path(k).name for k in local}
    assert not missing,missing
    log=(folder/'compile.log').read_bytes()
    assert not any(b in log for b in (b'error C',b'error LNK',b'error D',b'C4013',b'C4098'))
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()))
    assert len(result['objects'])==3
    for p in reused:
        k=p.name.removesuffix('.c.json')+'.obj'
        h=pin((extra/k).read_bytes())
        assert prior['objects'][k]==h
        result['objects'][k]=h
    assert len(result['objects'])==5
    output=text(w/(name+'.txt'))
    assert output.rstrip().endswith('PASS 32') and 'AddressSanitizer' not in output
    assert output.count('end wide=')==32
    assert len(re.findall(r'^vm=[01] case=2 constructed=1 hooks=1 entries=1 init=1 returned=1 checks=1 accepted=1 invokes=1 injected=0 rc=1 state=3 reason=$',output,re.M))==32
    data[name]=read(w/(name+'-clips.json'))
    assert data[name]['cases']==32
    rows=re.findall(r'^map placed=(\d+) wide=(\d+) ordinal=(\d+) tick=(\d+) delta=(\d+) command=(\d+) actual=4 future=(\d+) ready=(\d+) faceDelta=(\d+) revisions=2 paused=1$',output,re.M)
    expect=[(p,a,n,j,j*50,int(n!=0),9 if n else 4,int(n!=0),j*50) for p in (1,0) for vm in (0,1) for a in (0,1) for n in (0,914,918,927) for j in (1,2)]
    assert [tuple(map(int,row))for row in rows]==expect
    base=w.parent/'iteration-0606'
    assert data[name]==previous_proof['observed']['clips']
    assert pin(text(base/(name+'.txt')).encode())==previous_proof['components'][name]['output']
    before=re.findall(r'^closed placed=(\d+) wide=(\d+) ordinal=(\d+) tick=(\d+) delta=(\d+) command=(\d+) actual=4 future=(\d+) selected=0 record=0 faceDelta=0 stale=3 session=0 host=0$',text(base/(name+'.txt')),re.M)
    assert [tuple(map(int,z)) for z in before]==[z[:7]for z in expect]
    counts=Counter(output.splitlines())
    assert counts['two slots=142,144 passes=2 phases=0.002500,0.005000']==8
    for j in (1,2,3,4):assert counts[f'profile change={j} injected={j} result=0']==2
    assert counts['clock ordinal=0 result=1 notes=0 wakes=0 payload= before=0.000000 after=0.000000 error=']==8
    assert counts['clock ordinal=914 result=1 notes=0 wakes=0 payload= before=0.000000 after=0.005000 error=']==8
    label='anim_gunhand = "left"'
    assert counts[f'clock ordinal=918 result=2 notes=1 wakes=1 payload={label} before=0.003333 after=0.013733 error=']==8
    assert counts['clock ordinal=927 result=2 notes=1 wakes=1 payload=end before=0.990000 after=1.000000 error=']==6
    assert output.count('clock ordinal=927 result=1 notes=1 wakes=1 payload=end before=0.990000 after=1.000000 error=\ncomplete closed=1\n')==2
    for drop in (0,1):
        assert counts[f'resume ordinal=918 result=1 drop={drop} notes=1 wakes=1 payload={label} error=']==4
    assert counts['resume ordinal=927 result=1 drop=0 notes=2 wakes=1 payload=end error=']==2
    assert counts['resume ordinal=927 result=1 drop=1 notes=1 wakes=1 payload=end error=']==4
    assert counts['complete closed=1']==2
    assert sum(line.startswith('resume ')for line in output.splitlines())==14
    logs[name]=output
    result.update(output=pin(output.encode()),calls=32,closed_frames=len(rows),with_queue=48,without_queue=16)
    cases[name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
assert logs['plain']==logs['asan'] and data['plain']==data['asan']
assert cases['plain']['inputs']==cases['asan']['inputs']
summary=dict(experiment='E0609',base='E0607',source=source,abi=record['abi'],protocol=record['protocol'],
    artifacts=record['artifacts'],components=cases,game_inputs=aggregate(g),game=record,reference=compare,
    reused_objects=aggregate(read(w/'objects.json')),base_rebuild=record['base_rebuild'],
    observed=dict(clips=data['plain'],owners=['placed','controlled factory return'],sessions_per_binary=32,
      scripted_queued=24,controls=8,vm_frames_per_session=2,clock_advance_ms=[50,100],future_state=9,actual_state=4,
      two_actors=8,resource_changes=8,partial=16,retained=6,freed_and_reused=8,last_thread=2,woken=16,
      ready_after_clock=48,controller_prefix_available=False,consumed=0,live_attempt=False,live_game_clock_measured=False))
write(w/'BUILD_INPUTS.json',summary)
print('E0609 confirmed',data['plain'],record['artifacts']['qagamex86.dll']['sha256'])
