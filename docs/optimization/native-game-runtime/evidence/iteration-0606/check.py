from pathlib import Path
import sys,json,runpy,hashlib,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0606').resolve()
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text('utf-8-sig')
def write(p,m):
    buf=(json.dumps(m,indent=2,sort_keys=True)+'\n').encode()
    if where.resolve()==w and not p.exists():p.write_bytes(buf)
    assert p.read_bytes()==buf,p
for name in 'QUESTION.txt fixture.py objects.json probe.c map.c row.c probe.cmd vfs.py witness.py QUEUE.json plain-clips.json asan-clips.json plain.txt asan.txt check.py'.split():
    assert '\n'.join(x.rstrip() for x in text(w/name).rstrip().splitlines())=='\n'.join(x.rstrip() for x in text(where/name).rstrip().splitlines()),name
fixture=runpy.run_path(str(where/'fixture.py'),run_name='verify')
control=runpy.run_path(str(where/'witness.py'),run_name='verify')
pin=control['pin']
aggregate=control['agg']
g=control['g']
proof=control['proof']
prev=control['prev']
replay=control['rebuilt']
assert len(fixture['objs'])==len(read(w/'objects.json'))==56
assert all(pin((prev/'rebuilt/bin'/k).read_bytes())==v for k,v in replay['artifacts'].items())
assert proof['abi']==[85,61] and proof['protocol']==61 and proof['total_units']==299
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
    assert len(items)==5,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert g[k.split('/candidate-src/')[1]]==v,k
    expected=set('probe.c map.c row.c g_spawn.c support.inc bridge.inc select.inc admit.inc filesystem.inc gsc_session.c gsc_fixture.c gsc_session_r237_frame_buckets.inc gsc_session_r243_controller.inc gsc_session_map_scripted_pair.inc gsc_vm_r243_controller_driver.inc g_cod1_entity_host.c g_cod1_actor_placed_init.inc g_cod1_actor_scripted_prefix.inc g_cod1_actor_scripted_controller.inc g_cod1_actor_bootstrap_host.inc g_cod1_actor_face_frame.inc g_cod1_turret_host.inc cod1_xanim_commands.h cod1_xanim_instance.h'.split())
    missing=expected-{Path(k).name for k in local}
    assert not missing,missing
    log=(folder/'vm.log').read_bytes()+b'\n'+(folder/'compile.log').read_bytes()
    assert not any(b in log for b in (b'error C',b'error LNK',b'error D',b'C4013',b'C4098'))
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()))
    assert len(result['objects'])==5
    output=text(w/(name+'.txt'))
    assert output.rstrip().endswith('PASS 32') and 'AddressSanitizer' not in output
    assert output.count('end wide=')==32
    assert len(re.findall(r'^vm=[01] case=2 constructed=1 hooks=1 entries=1 init=1 returned=1 checks=1 accepted=1 invokes=1 injected=0 rc=1 state=3 reason=$',output,re.M))==32
    data[name]=read(w/(name+'-clips.json'))
    assert data[name]['cases']==32
    rows=re.findall(r'^closed placed=(\d+) wide=(\d+) ordinal=(\d+) tick=(\d+) delta=(\d+) command=(\d+) actual=(\d+) future=(\d+) selected=(\d+) record=(\d+) faceDelta=(\d+) stale=3 session=0 host=0$',output,re.M)
    expect=[(p,a,n,j,j*50,int(n!=0),4,9 if n else 4,0,0,0) for p in (1,0) for vm in (0,1) for a in (0,1) for n in (0,914,918,927) for j in (1,2)]
    assert [tuple(map(int,row)) for row in rows]==expect
    opened=re.findall(r'^opening queued=(\d+) adjacent=(\d+) closure=1 inspected=1 begin=0$',output,re.M)
    assert [tuple(map(int,row)) for row in opened]==[(q[5],int(q[3]==1)) for q in expect]
    logs[name]=output
    result.update(output=pin(output.encode()),calls=32,closed_frames=len(rows),with_queue=48,without_queue=16)
    cases[name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
assert logs['plain']==logs['asan'] and data['plain']==data['asan']
assert cases['plain']['inputs']==cases['asan']['inputs']
source=dict(before=proof['source']['after'],after=proof['source']['after'],changes={},revision_headers=proof['source']['revision_headers'])
summary=dict(experiment='E0608',base='E0607',source=source,abi=proof['abi'],protocol=proof['protocol'],
    artifacts=proof['artifacts'],components=cases,game_inputs=aggregate(g),witness=pin((w/'QUEUE.json').read_bytes()),
    reused_objects=aggregate(read(w/'objects.json')),base_rebuild=pin((prev/'REBUILT.json').read_bytes()),
    observed=dict(clips=data['plain'],owners=['placed','controlled factory return'],sessions_per_binary=32,
      scripted_queued=24,controls=8,vm_frames_per_session=2,clock_advance_ms=0,future_state=9,actual_state=4,
      controller_prefix_available=False,consumed=0,live_attempt=False,live_game_clock_measured=False))
write(w/'BUILD_INPUTS.json',summary)
print('E0608 confirmed',data['plain'])
