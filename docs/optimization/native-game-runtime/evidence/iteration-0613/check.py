from pathlib import Path
import sys,json,runpy,hashlib,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0613').resolve()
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
for name in ["QUESTION.txt","prepare.py","edits.json","g_cod1_actor_map_record_link.inc","source.json","game.py","game.cmd","GAME.json","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","probe.c","map.c","row.c","world.c","world-sources.json","probe.cmd","vfs.py","plain-clips.json","asan-clips.json","plain.txt","asan.txt","check.py"]:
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
previous_proof=previous(612,'BUILD_INPUTS.json')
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
d=w.parents[2]/'docs/optimization/native-game-runtime/evidence'
stopped=d/'iteration-0457/ORIGINAL.json'
uninterrupted=d/'iteration-0412/uninterrupted.json'
assert pin(stopped.read_bytes())['sha256']=='c402547118c6fe51c92f4e3b8ae7199ab696892252a453c6d2bffa8cdeaf48dd'
assert pin(uninterrupted.read_bytes())['sha256']=='6f65721eae4d78aaaa50e0e3d184b452d62213714d562dcd93f915ec773efc60'
signals=read(uninterrupted)
assert signals['dispatch_returns']==['0x47b3c5','0x47b3c5','0x47b742']
assert signals['events']==[[99,0,36107,42,63],[134,0,36107,42,64],[134,1,36107,42,64]]
assert signals['no_waiter_lookup_ticks']==[99,134,134]
sequences=[r for r in read(stopped)['rows']if r['mode']=='retire']
assert [r['type']for r in sequences]==[7,4]
for r in sequences:
    assert [(t['frame'],t['events'])for t in r['ticks']]==[(61,[111,66]),(62,[111,134,66]),(63,[111,134,109,66]),(64,['free',66,66]),(65,[66])]
    assert all(t['entries']==2 and t['body']==t['think']==1 for t in r['ticks'])
for p in (uninterrupted,stopped):
    stock[p.relative_to(d).as_posix()]=pin(p.read_bytes())
wolf=read(build['base']/'wolf-inputs.json')
assert aggregate(wolf)==replay['targets']['wolf']['revision_aware_inputs']==proof['targets']['wolf']['revision_aware_inputs']
world=read(w/'world-sources.json')
assert set(world)=={'src/server/'+n for n in ('sv_game.c','sv_world.c','sv_cod1_dobj.inc','sv_cod1_spatial.inc','sv_cod1_dobj_query.inc','sv_cod1_actor_model_apply.inc')}
for k,v in world.items():
    assert wolf[k]==v==pin((w/'candidate-src'/k).read_bytes())
    assert pin((build['baseline']/k).read_bytes())==v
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
    assert len(items)==6,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:
            relative=k.split('/candidate-src/')[1]
            assert g.get(relative,wolf.get(relative))==v,k
    expected=set('world-body.inc world-map.inc world.c sv_cod1_dobj_pool.h cod1_dobj_topology.h g_cod1_actor_map_record_link.inc g_cod1_actor_scripted_controller.inc foley_state9_tail.inc g_cod1_actor_controller_animation.inc g_cod1_actor_map_record.inc gsc_vm_map_main.inc gsc_session_map_main.inc g_cod1_map_controller_start.inc gsc_vm_map_step.inc gsc_session_map_step.inc g_cod1_map_controller_step.inc g_cod1_actor_map_step.inc g_cod1_actor_map_step_types.inc gsc_vm_map_update.inc gsc_session_map_update.inc g_cod1_map_controller_update.inc g_cod1_actor_map_update.inc g_cod1_actor_map_finish.inc g_cod1_actor_map_finish_commit.inc g_cod1_actor_map_record_link.inc gsc_vm_entity_entry.inc g_cod1_actor_scripted_record.inc gsc_vm_map_controller.inc gsc_session_map_controller_begin.inc gsc_session_map_controller_scope.inc gsc_session_map_controller_select.inc g_cod1_map_controller_select.inc g_cod1_actor_map_select.inc g_cod1_map_controller_frame.inc g_cod1_actor_map_ready.inc g_cod1_map_controller_bind.inc g_cod1_map_clock.h g_cod1_map_clock_driver.inc g_cod1_actor_map_clock.inc driver.inc probe.c map.c row.c g_spawn.c support.inc bridge.inc select.inc admit.inc filesystem.inc gsc_session.c gsc_fixture.c gsc_session_r237_frame_buckets.inc gsc_session_r243_controller.inc gsc_session_map_scripted_pair.inc gsc_vm_r243_controller_driver.inc g_cod1_entity_host.c g_cod1_actor_placed_init.inc g_cod1_actor_scripted_prefix.inc g_cod1_actor_scripted_controller.inc g_cod1_actor_bootstrap_host.inc g_cod1_actor_face_frame.inc g_cod1_turret_host.inc cod1_xanim_commands.h cod1_xanim_instance.h'.split())
    missing=expected-{Path(k).name for k in local}
    assert not missing,missing
    log=(folder/'vm.log').read_bytes()+b'\n'+(folder/'compile.log').read_bytes()
    assert not any(b in log for b in (b'error C',b'error LNK',b'error D',b'C4013',b'C4098'))
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()))
    assert len(result['objects'])==6
    output=text(w/(name+'.txt'))
    assert output.rstrip().endswith('PASS 86') and 'AddressSanitizer' not in output
    assert output.count('end wide=')==86
    assert len(re.findall(r'^vm=[01] case=2 constructed=1 hooks=1 entries=1 init=1 returned=1 checks=1 accepted=1 invokes=1 injected=0 rc=1 state=3 reason=$',output,re.M))==86
    data[name]=read(w/(name+'-clips.json'))
    assert data[name]['cases']==86
    rows=re.findall(r'^map placed=(\d+) wide=(\d+) ordinal=(\d+) tick=(\d+) delta=(\d+) command=(\d+) actual=4 future=(\d+) ready=(\d+) faceDelta=(\d+) revisions=2 paused=1$',output,re.M)
    expect=[];selections=[];drifts=[];steps=[];refs=[];stage=[];fail=[]
    def case(target,wide,n):
        for j in range(1,target+1):
            queued=int(n>0 and j==target)
            expect.append((1,wide,n if queued else 0,j,50*j,queued,9 if queued else 4,queued,50*j))
    bank=(914,918,927)
    invalid=[];resets=[]
    for k in range(10):
        target=1+int(bool(k&4));n=bank[k%3]
        case(target,(k>>1)&1,n);resets.append((n,target))
    for k in range(12):
        target=1+int(bool(k&4))
        case(target,(k>>1)&1,927)
        selections.append((927,target))
        steps.append((927,38,4,2,'0.0200000014',0,0,'0',0))
        refs.append((927,0,'0.0500000007','0'))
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
    assert output.count('empty control\n')==48 and len(rows)==126
    assert output.count('select ordinal=')==78
    hits=re.findall(r'^select ordinal=(\d+) result=0 state=5 actual=9 queue=0 source=4 serial=1 frame=([12]) record=1 why=line 0: normal controller prefix refused:\s*$',output,re.M)
    assert [tuple(map(int,z)) for z in hits]==resets
    rejected_update=re.findall(r'^update-refusal=(\d+) leaf=(\d+) select=1 start=1 step=1 grant=1 blocked=(\d+) changed=(\d+) revision=(\d+) first=0$',output,re.M)
    assert [tuple(map(int,z)) for z in rejected_update]==invalid
    passed=re.findall(r'^select ordinal=(\d+) result=2 state=3 actual=9 queue=0 source=4 serial=1 frame=([12]) record=1 why=$',output,re.M)
    assert [tuple(map(int,z))for z in passed]==selections
    poses=re.findall(r'^updated grant=1 reads=44 blocked=14 rc=2 session=3 ready=1 first=1 changed=1 selection=1 task=(\d+) receipt=(\d+) result=1 present=1 now=(\d+) age=(\d+) revision=2 actor=(\S+) entity=(\S+)$',output,re.M)
    assert len(poses)==36 and output.count('physical boxes=1 areas=0 checksum=1\n')==36
    later=re.findall(r'^next clip=(\d+) rc=2 state=3 attempt=1 select=1 start=0 step=0 update=1 read=44 changed=0 selection=1 task=(\d+) receipt=(\d+) result=1 present=1 now=(\d+) revision=3 error=$',output,re.M)
    assert len(later)==36
    for (n,j),(t,s,now,age,a,b),(m,task,receipt,after) in zip(selections,poses,later):
        assert now==age and a==b and int(now)==(1200 if j==1 else 17150)
        assert int(t)>0 and int(s)>0 and (t,s)==(task,receipt)
        assert int(m)==n and int(after)==int(now)+50
    rejected=re.findall(r'^end-refusal fault=(\d+) step=(\d+) select=1 grant=(\d+) refused=0 state=5 old=(\d+) names=(\d+) closed=(\d+)$',output,re.M)
    assert [tuple(map(int,x))for x in rejected]==[(k,51,1,927,1,0)if k<=4 else (k,52,0,0,0,1) for k in range(1,11)]
    recycled=re.findall(r'^end-reuse fault=(\d+) step=(\d+) events=(\d+) woken=1 calls=0$',output,re.M)
    assert recycled==[('11','51','1'),('12','52','2')]
    closed=re.findall(r'^closed n=(\d+) poses=(\d+) release=(\d+) events=(\d+) woken=(\d+) pauses=(\d+) final=(\d+)$',output,re.M)
    closing=[]
    for n,j in selections[12:]:
        count=201 if n==914 else 51
        closing.append((n,count,count+1,2+(n==914),int(n!=918),1+(n==914),count+j))
    assert [tuple(map(int,x))for x in closed]==closing
    finishing=re.findall(r'^long clip=(\d+) step=(\d+) phase=1 prior=(\S+) time=(\d+) signals=(\d+) wakes=(\d+) payload=end changes=1 tree=1 name=0 available=1 rc=2 select=1 start=0 stepCall=0 update=1 read=50 blocked=14 result=1 now=0 error=$',output,re.M)
    freeing=re.findall(r'^long clip=(\d+) step=(\d+) phase=1 prior=1 time=(\d+) signals=(\d+) wakes=(\d+) payload=end changes=0 tree=0 name=0 available=0 rc=2 select=1 start=0 stepCall=0 update=1 read=15 blocked=14 result=2 now=0 error=$',output,re.M)
    assert len(finishing)==len(freeing)==len(closing)==24
    for z,stop,free in zip(closing,finishing,freeing):
        n,count,release,events,wakes,_,frame=z
        now=(1200 if frame==release else 17150)+50*(count-1)
        prior='0.999999225' if n==914 else '0.999999642'
        assert stop==tuple(map(str,(n,count,prior,now,events,wakes)))
        assert free==tuple(map(str,(n,release,now+50,events,wakes)))
    frames=len(rows)-len(later)+sum(z[2]for z in closing)+sum(int(x[1]) for x in rejected+recycled)
    assert frames==3157 and sum(z[1] for z in closing)==2424
    assert output.count('long clip=')==80
    assert output.count('step=50 phase=0.999999642 prior=0.979999661 ')==16
    assert output.count('step=200 phase=0.999999225 prior=0.99499923 ')==8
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
    refused=re.findall(r'^link-refusal=(\d+) leaf=(\d+) entered=1 drift=(\d+) count=(\d+) boxes=0 committed=1$',output,re.M)
    assert [tuple(map(int,z)) for z in refused]==[(k+1,bank[k%3],int(k>=5),1+(k>=5)+(k==7))for k in range(10)]
    watches=[tuple(map(int,z))for z in re.findall(r'^observed links=(\d+) position=(\d+) angles=(\d+) unchanged=(\d+)$',output,re.M)]
    snapshots=[tuple(map(int,z))for z in re.findall(r'^world links=(\d+) position=(\d+) angles=(\d+) stale=(\d+) outside=(\d+) bounds=(\d+) sectors=(\d+) lost=(\d+)$',output,re.M)]
    assert len(snapshots)==len(watches)==73
    assert Counter(watches)==Counter({(0,0,0,0):37,(9,9,2,193):8,(7,7,6,45):8,(7,7,2,45):8,(7,7,2,44):7,(7,7,2,43):5})
    for k,((calls,pos,ang,still),(n,a,b,stale,out,bounds,moved,lost)) in enumerate(zip(watches,snapshots)):
        assert n==a==calls+(5<=k<10)==pos+(5<=k<10)
        assert b==ang+(5<=k<10) and stale==calls+(k<10) and out==0 and bounds==n+1
        assert moved==(n==9) and lost==n
    assert [sum(z[j] for z in watches)for j in range(4)]==[268,268,104,2787]
    assert [sum(z[j] for z in snapshots)for j in (0,3,5,6,7)]==[273,278,346,8,273]
    assert data[name]==dict(previous_proof['observed']['clips'],cases=86)
    logs[name]=output
    result.update(output=pin(output.encode()),calls=86,closed_frames=frames,with_queue=78,without_queue=48)
    cases[name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
assert logs['plain']==logs['asan'] and data['plain']==data['asan']
assert cases['plain']['inputs']==cases['asan']['inputs']
summary=dict(experiment='E0615',base='E0614',source=source,abi=record['abi'],protocol=record['protocol'],
    artifacts=record['artifacts'],components=cases,game_inputs=aggregate(g),game=record,reference=stock,
    reused_objects=aggregate(read(w/'objects.json')),base_rebuild=record['base_rebuild'],
    observed=dict(clips=data['plain'],owners=['placed'],sessions_per_binary=86,
      scripted_queued=78,controls=8,vm_frames=frames,before=4,actual_state=9,returned_state=4,
      empty_steps=48,records=70,start_invalidations=8,absent_model=8,phase6_grants=62,
      step_invalidations=8,phase6_completed=54,initial_partial_and_resume=14,initial_listener_wakes=14,
      update_refused=8,first_visit=36,second_visit=36,second_start=0,second_step=0,
      natural_sequences=24,poses_in_natural_sequences=2424,natural_clears=24,natural_frees=24,
      post_step2_deliveries=sum(z[3]for z in closing),post_step2_woken=sum(z[4]for z in closing),
      post_step2_yields=sum(z[5]for z in closing),resume4_held=24,
      registration_drift=4,stale_rejected=6,allocation_reuse=2,
      last_pose_ticks=[201,51,51],release_ticks=[202,52,52],leaves=[914,918,927],
      server_requests=278,engine_links=273,engine_refused=5,game_after_link_refused=5,
      retained_links=268,unchanged_visits=2787,sector_changes=8,edge_checks=273,world_sources=world,
      live_attempt=False,live_game_clock_measured=False))
write(w/'BUILD_INPUTS.json',summary)
print('E0615 confirmed',data['plain'],record['artifacts']['qagamex86.dll']['sha256'])
