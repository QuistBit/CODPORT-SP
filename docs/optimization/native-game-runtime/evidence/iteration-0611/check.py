from pathlib import Path
import sys,json,runpy,hashlib,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0611').resolve()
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
for name in ["QUESTION.txt","prepare.py","edits.json","gsc_vm_map_update.inc","gsc_session_map_update.inc","g_cod1_map_controller_update.inc","g_cod1_actor_map_update.inc","source.json","game.py","game.cmd","GAME.json","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","probe.c","map.c","row.c","probe.cmd","vfs.py","plain-clips.json","asan-clips.json","plain.txt","asan.txt","check.py"]:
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
previous_proof=previous(610,'BUILD_INPUTS.json')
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
    expected=set('gsc_vm_map_update.inc gsc_session_map_update.inc g_cod1_map_controller_update.inc g_cod1_actor_map_update.inc gsc_vm_r243_controller_driver.inc gsc_session_r243_controller.inc g_cod1_map_controller_select.inc g_cod1_actor_placed_init.inc g_cod1_actor_scripted_record.inc g_cod1_actor_scripted_controller.inc g_cod1_actor_map_clock.inc g_cod1_actor_controller_animation.inc g_cod1_actor_map_record.inc gsc_vm_map_main.inc gsc_session_map_main.inc g_cod1_map_controller_start.inc gsc_vm_map_step.inc gsc_session_map_step.inc g_cod1_map_controller_step.inc g_cod1_actor_map_step.inc g_cod1_actor_map_step_types.inc gsc_vm_map_update.inc gsc_session_map_update.inc g_cod1_map_controller_update.inc g_cod1_actor_map_update.inc gsc_vm_entity_entry.inc g_cod1_actor_scripted_record.inc gsc_vm_map_controller.inc gsc_session_map_controller_begin.inc gsc_session_map_controller_scope.inc gsc_session_map_controller_select.inc g_cod1_map_controller_select.inc g_cod1_actor_map_select.inc g_cod1_map_controller_frame.inc g_cod1_actor_map_ready.inc g_cod1_map_controller_bind.inc g_cod1_map_clock.h g_cod1_map_clock_driver.inc g_cod1_actor_map_clock.inc driver.inc probe.c map.c row.c g_spawn.c support.inc bridge.inc select.inc admit.inc filesystem.inc gsc_session.c gsc_fixture.c gsc_session_r237_frame_buckets.inc gsc_session_r243_controller.inc gsc_session_map_scripted_pair.inc gsc_vm_r243_controller_driver.inc g_cod1_entity_host.c g_cod1_actor_placed_init.inc g_cod1_actor_scripted_prefix.inc g_cod1_actor_scripted_controller.inc g_cod1_actor_bootstrap_host.inc g_cod1_actor_face_frame.inc g_cod1_turret_host.inc cod1_xanim_commands.h cod1_xanim_instance.h'.split())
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
    assert output.rstrip().endswith('PASS 64') and 'AddressSanitizer' not in output
    assert output.count('end wide=')==64
    assert len(re.findall(r'^vm=[01] case=2 constructed=1 hooks=1 entries=1 init=1 returned=1 checks=1 accepted=1 invokes=1 injected=0 rc=1 state=3 reason=$',output,re.M))==64
    data[name]=read(w/(name+'-clips.json'))
    assert data[name]['cases']==64
    rows=re.findall(r'^map placed=(\d+) wide=(\d+) ordinal=(\d+) tick=(\d+) delta=(\d+) command=(\d+) actual=4 future=(\d+) ready=(\d+) faceDelta=(\d+) revisions=2 paused=1$',output,re.M)
    expect=[];selections=[];drifts=[];steps=[];refs=[];stage=[];fail=[]
    def case(target,wide,n):
        for j in range(1,target+1):
            queued=int(n>0 and j==target)
            expect.append((1,wide,n if queued else 0,j,50*j,queued,9 if queued else 4,queued,50*j))
    bank=(914,918,927)
    invalid=[];resets=[]
    for k in range(8):
        n=bank[k%3];target=1+(k>=4);case(target,(k>>1)&1,n)
        invalid.append((k+1,n,14+(k==4),int(k>=2),1+(k==2)))
        resets.append((n,target))
    for target in (1,2):
        for vm in (0,1):
            for wide in (0,1):
                for n in (0,*bank):
                    case(target,wide,n)
                    if n:
                        selections.append((n,target))
                        partial=n==918
                        steps.append((n,83 if partial else 38,6 if partial else 4,3 if partial else 2,'0.00500000035' if n==914 else '0.0200000014',
                                      int(partial),int(partial),'0.0137333339' if partial else '0',21 if partial else 0))
                        refs.append((n,int(partial),'0.0343333334' if partial else '0.0500000007','0.0500000007' if partial else '0'))
    for k in range(8):
        n=bank[k%3];case(1+(k>=4),(k>>1)&1,n);drifts.append((k+1,n))
    for k in range(16):
        n=bank[k%3];target=1+int(bool(k&4))
        case(target,(k>>1)&1,n)
        stage.append((-1,n,0,0,0)if k<8 else(k-7,n,1,15,1))
        fail.append((n,target))
    assert [tuple(map(int,z)) for z in rows]==expect
    assert output.count('empty control\n')==40 and len(rows)==96
    assert output.count('select ordinal=')==56
    hits=re.findall(r'^select ordinal=(\d+) result=0 state=5 actual=9 queue=0 source=4 serial=1 frame=([12]) record=1 why=line 0: normal controller prefix refused:\s*$',output,re.M)
    assert [tuple(map(int,z)) for z in hits]==resets
    rejected_update=re.findall(r'^update-refusal=(\d+) leaf=(\d+) select=1 start=1 step=1 grant=1 blocked=(\d+) changed=(\d+) revision=(\d+) first=0$',output,re.M)
    assert [tuple(map(int,z)) for z in rejected_update]==invalid
    passed=re.findall(r'^select ordinal=(\d+) result=2 state=3 actual=9 queue=0 source=4 serial=1 frame=([12]) record=1 why=$',output,re.M)
    assert [tuple(map(int,z))for z in passed]==selections
    poses=re.findall(r'^updated grant=1 reads=39 blocked=14 rc=2 session=3 ready=1 first=1 changed=1 selection=1 task=(\d+) receipt=(\d+) result=1 present=1 now=(\d+) age=(\d+) revision=2 actor=(\S+) entity=(\S+)$',output,re.M)
    assert len(poses)==24 and output.count('physical boxes=1 areas=0 checksum=1\n')==24
    later=re.findall(r'^next clip=(\d+) rc=2 state=3 attempt=1 select=1 start=0 step=0 update=1 read=39 changed=0 selection=1 task=(\d+) receipt=(\d+) result=1 present=1 now=(\d+) revision=3 error=$',output,re.M)
    assert len(later)==24
    for (n,j),(t,s,now,age,a,b),(m,task,receipt,after) in zip(selections,poses,later):
        assert now==age and a==b and int(now)==(1200 if j==1 else 17150)
        assert int(t)>0 and int(s)>0 and (t,s)==(task,receipt)
        assert int(m)==n and int(after)==int(now)+50
    hold=re.findall(r'^select ordinal=(\d+) result=0 state=5 actual=9 queue=0 source=4 serial=1 frame=([12]) record=1 why=line 0: actual phase6 animation service refused:\s*$',output,re.M)
    assert [tuple(map(int,z)) for z in hold]==fail
    late=re.findall(r'^step-refusal=(-?\d+) leaf=(\d+) granted=(\d+) denied=(\d+) changed=(\d+)$',output,re.M)
    assert [tuple(map(int,z))for z in late]==stage
    runs=re.findall(r'^phase6 leaf=(\d+) admits=1 permits=(\d+) blocked=15 open=0 done=1 count=0 r=(\d+) tree=(\d+) phase=(\S+) cursor=(\d+) current=0\.001 goal=1 rate=1 wake=(\d+) partial=(\S+) bytes=(\d+)$',output,re.M)
    assert runs==[tuple(map(str,x))for x in steps]
    reference=re.findall(r'^reference leaf=(\d+) again=(\d+) first=(\S+) last=(\S+) old=0$',output,re.M)
    assert reference==[tuple(map(str,x))for x in refs]
    named=re.findall(r'^record leaf=(\d+) start=1 read=1 denied=14 token=(\d+) serial=1 count=1 phase=0 weight=0\.001 goal=1 cursor=0 name=sample dense=2078 basis=104$',output,re.M)
    assert [(int(n),int(t))for n,t in named]==[(n,n+1)for n,_ in fail]
    drift=re.findall(r'^drift=(\d+) leaf=(\d+) start=1 denied=14 tree=0 record=0 names=0$',output,re.M)
    assert [tuple(map(int,z)) for z in drift]==drifts
    reject=re.findall(r'^select ordinal=(\d+) result=0 state=5 actual=9 queue=0 source=4 serial=1 frame=([12]) record=0 why=line 14: native normal scripted start refused:  \[animscripts/scripted::main/23\]$',output,re.M)
    assert [tuple(map(int,z))for z in reject]==[(n,1+(k>=5))for k,n in drifts]
    assert data[name]==dict(previous_proof['observed']['clips'],cases=64)
    logs[name]=output
    result.update(output=pin(output.encode()),calls=64,closed_frames=len(rows)+len(later),with_queue=56,without_queue=40)
    cases[name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
assert logs['plain']==logs['asan'] and data['plain']==data['asan']
assert cases['plain']['inputs']==cases['asan']['inputs']
summary=dict(experiment='E0613',base='E0612',source=source,abi=record['abi'],protocol=record['protocol'],
    artifacts=record['artifacts'],components=cases,game_inputs=aggregate(g),game=record,reference=stock,
    reused_objects=aggregate(read(w/'objects.json')),base_rebuild=record['base_rebuild'],
    observed=dict(clips=data['plain'],owners=['placed'],sessions_per_binary=64,
      scripted_queued=56,controls=8,vm_frames=120,clock_advance_ms=[50,100,150],before=4,actual_state=9,
      selected=80,negative_selector_queries=1040,negative_start_queries=784,empty_steps=40,
      records=48,start_invalidations=8,absent_model=8,phase6_grants=40,negative_step_queries=600,
      step_invalidations=8,phase6_completed=32,partial_and_resume=11,listener_wakes=11,
      positive_phase6_steps=32,extra_begin=0,partial_dt='0.0343333334',repeated_dt='0.0500000007',
      update_grants=56,invalid_update_probes=784,update_refused=8,pose_bytes_checked_per_record=104,
      poses_published=48,first_visit=24,retained_visit=24,second_start=0,second_step=0,
      checksum_requests=48,state9_tail_held=48,published_main_receipts=24,
      live_attempt=False,live_game_clock_measured=False))
write(w/'BUILD_INPUTS.json',summary)
print('E0613 confirmed',data['plain'],record['artifacts']['qagamex86.dll']['sha256'])
