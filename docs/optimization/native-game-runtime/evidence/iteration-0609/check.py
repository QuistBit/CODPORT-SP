from pathlib import Path
import sys,json,runpy,hashlib,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0609').resolve()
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
for name in ["QUESTION.txt","prepare.py","edits.json","gsc_vm_map_main.inc","gsc_session_map_main.inc","g_cod1_map_controller_start.inc","g_cod1_actor_map_record.inc","source.json","game.py","game.cmd","GAME.json","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","probe.c","map.c","row.c","probe.cmd","vfs.py","plain-clips.json","asan-clips.json","plain.txt","asan.txt","check.py"]:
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
previous_proof=previous(608,'BUILD_INPUTS.json')
assert previous_proof['source']['after']==source['before']
assert len(fixture['objs'])==len(read(w/'objects.json'))==56
assert record['abi']==[85,61] and record['protocol']==61 and proof['total_units']==299
g=read(w/'game-inputs.json')
assert record['revision_aware_inputs']==aggregate(g)
stock={}
for alias,k,digest in [
 ('scripted.txt','animscripts/scripted.gsc','f5142905752de4f837297e30142cfdb2f0439477ecf37fd4aa686564fd5b6558'),
 ('human.atr','animtrees/generic_human.atr','9c3f0585d21ddd196ee695f554c48ee432f4759c5104fba4b72e47d8b1ae774c'),
 ('other.atr','animtrees/animation_rig_parachute.atr','6be7cbc652b89cf8e5ee74c7b11ea9c1b9e746c5b149d2e3df462e35f21fb8f8')]:
    raw=(w.parent/'iteration-0418'/alias).read_bytes()
    assert pin(raw)['sha256']==digest
    if len(sys.argv)>1:
        import zipfile
        with zipfile.ZipFile(Path(sys.argv[1])/'pak5.pk3') as z:
            p,=[p for p in z.namelist()if p.lower().replace('\\','/')==k]
            assert raw==z.read(p)
    stock[k]=pin(raw)
    if alias=='scripted.txt':
        lines=raw.splitlines()
        assert b'trackScriptState' in lines[9] and b'startscriptedanim' in lines[13]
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
    expected=set('gsc_vm_map_main.inc gsc_session_map_main.inc g_cod1_map_controller_start.inc g_cod1_actor_map_record.inc gsc_vm_entity_entry.inc g_cod1_actor_scripted_record.inc gsc_vm_map_controller.inc gsc_session_map_controller_begin.inc gsc_session_map_controller_scope.inc gsc_session_map_controller_select.inc g_cod1_map_controller_select.inc g_cod1_actor_map_select.inc g_cod1_map_controller_frame.inc g_cod1_actor_map_ready.inc g_cod1_map_controller_bind.inc g_cod1_map_clock.h g_cod1_map_clock_driver.inc g_cod1_actor_map_clock.inc driver.inc probe.c map.c row.c g_spawn.c support.inc bridge.inc select.inc admit.inc filesystem.inc gsc_session.c gsc_fixture.c gsc_session_r237_frame_buckets.inc gsc_session_r243_controller.inc gsc_session_map_scripted_pair.inc gsc_vm_r243_controller_driver.inc g_cod1_entity_host.c g_cod1_actor_placed_init.inc g_cod1_actor_scripted_prefix.inc g_cod1_actor_scripted_controller.inc g_cod1_actor_bootstrap_host.inc g_cod1_actor_face_frame.inc g_cod1_turret_host.inc cod1_xanim_commands.h cod1_xanim_instance.h'.split())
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
    assert output.rstrip().endswith('PASS 40') and 'AddressSanitizer' not in output
    assert output.count('end wide=')==40
    assert len(re.findall(r'^vm=[01] case=2 constructed=1 hooks=1 entries=1 init=1 returned=1 checks=1 accepted=1 invokes=1 injected=0 rc=1 state=3 reason=$',output,re.M))==40
    data[name]=read(w/(name+'-clips.json'))
    assert data[name]['cases']==40
    rows=re.findall(r'^map placed=(\d+) wide=(\d+) ordinal=(\d+) tick=(\d+) delta=(\d+) command=(\d+) actual=4 future=(\d+) ready=(\d+) faceDelta=(\d+) revisions=2 paused=1$',output,re.M)
    expect=[];selections=[];receipts=[];drifts=[]
    def case(target,wide,n,drift=0):
        for j in range(1,target+1):
            queued=int(n>0 and j==target)
            expect.append((1,wide,n if queued else 0,j,50*j,queued,9 if queued else 4,queued,50*j))
        if drift:
            drifts.append((drift,n))
        elif n:
            selections.append((n,target))
            receipts.append(((1150 if target==1 else 17050)+50*target,n,target))
    for target in (1,2):
        for vm in (0,1):
            for wide in (0,1):
                for n in (0,914,918,927):
                    case(target,wide,n)
    for k in range(8):
        case(1+(k>=4),(k>>1)&1,(914,918,927)[k%3],k+1)
    assert [tuple(map(int,z)) for z in rows]==expect
    assert output.count('empty control\n')==28 and len(rows)==60
    assert output.count('select ordinal=')==32
    hits=re.findall(r'^select ordinal=(\d+) result=0 state=5 actual=9 queue=0 source=4 serial=1 frame=([12]) record=1 why=line 0: actual phase6 animation service refused:\s*$',output,re.M)
    assert [tuple(map(int,z)) for z in hits]==selections
    got=re.findall(r'^proof now=(\d+) grants=1 reads=5 rejected=13 scripted=-1 loco=1 leaf=(\d+) frame=([12])$',output,re.M)
    assert [tuple(map(int,z)) for z in got]==receipts
    named=re.findall(r'^record leaf=(\d+) start=1 read=1 denied=14 token=(\d+) serial=1 count=1 phase=0 weight=0\.001 goal=1 cursor=0 name=sample dense=2078 basis=104$',output,re.M)
    assert [(int(n),int(t))for n,t in named]==[(n,n+1)for n,_ in selections]
    drift=re.findall(r'^drift=(\d+) leaf=(\d+) start=1 denied=14 tree=0 record=0 names=0$',output,re.M)
    assert [tuple(map(int,z)) for z in drift]==drifts
    reject=re.findall(r'^select ordinal=(\d+) result=0 state=5 actual=9 queue=0 source=4 serial=1 frame=([12]) record=0 why=line 14: native normal scripted start refused:  \[animscripts/scripted::main/23\]$',output,re.M)
    assert [tuple(map(int,z))for z in reject]==[(n,1+(k>=5))for k,n in drifts]
    assert data[name]==dict(previous_proof['observed']['clips'],cases=40)
    logs[name]=output
    result.update(output=pin(output.encode()),calls=40,closed_frames=len(rows),with_queue=32,without_queue=28)
    cases[name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
assert logs['plain']==logs['asan'] and data['plain']==data['asan']
assert cases['plain']['inputs']==cases['asan']['inputs']
summary=dict(experiment='E0611',base='E0610',source=source,abi=record['abi'],protocol=record['protocol'],
    artifacts=record['artifacts'],components=cases,game_inputs=aggregate(g),game=record,reference=stock,
    reused_objects=aggregate(read(w/'objects.json')),base_rebuild=record['base_rebuild'],
    observed=dict(clips=data['plain'],owners=['placed'],sessions_per_binary=40,
      scripted_queued=32,controls=8,vm_frames=60,clock_advance_ms=[50,100],before=4,actual_state=9,
      selected=32,negative_selector_queries=416,negative_start_queries=448,empty_steps=28,
      positive_at_1200=12,positive_at_17150=12,tracking='Scripted Main',first_refusal='phase6 animation service',
      records=24,dense_comparisons=24,dense_nodes=2078,basis_bytes=104,registrations=24,
      callback_invalidations=8,record_without_valid_start=0,manual_release_checked=True,
      phase6_completed=0,published_main_receipts=0,live_attempt=False,live_game_clock_measured=False))
write(w/'BUILD_INPUTS.json',summary)
print('E0611 confirmed',data['plain'],record['artifacts']['qagamex86.dll']['sha256'])
