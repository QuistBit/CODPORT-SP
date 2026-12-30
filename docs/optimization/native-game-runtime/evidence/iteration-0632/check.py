from pathlib import Path
import sys,json,runpy,hashlib,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0632').resolve()
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text('utf-8-sig')
def write(p,m):
    buf=(json.dumps(m,indent=2,sort_keys=True)+'\n').encode()
    if where.resolve()==w and not p.exists():p.write_bytes(buf)
    assert p.read_bytes()==buf,p
ev=Path('docs/optimization/native-game-runtime/evidence')
def event_text(n,f):
    p=ev/f'iteration-{n:04d}'
    blob=(p/f).read_bytes().replace(b'\r\n',b'\n')
    assert pin(blob)==read(p/'MANIFEST.json')['files'][f],f
    return blob.decode('utf-8-sig')
def previous(n,f):
    p=ev/f'iteration-{n:04d}'
    blob=(p/f).read_bytes().replace(b'\r\n',b'\n')
    assert pin(blob)==read(p/'MANIFEST.json')['files'][f],f
    return json.loads(blob)
for name in ["QUESTION.txt","prepare.py","edits.json","g_cod1_actor_map_queued.inc","source.json","game.py","game.cmd","GAME.json","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","probe.c","map.c","world-sources.json","probe.cmd","vfs.py","plain-prior.json","asan-prior.json","plain-clips.json","asan-clips.json","plain.txt","asan.txt","check.py"]:
    assert '\n'.join(x.rstrip() for x in text(w/name).rstrip().splitlines())=='\n'.join(x.rstrip() for x in text(where/name).rstrip().splitlines()),name
prepared=runpy.run_path(str(where/'prepare.py'),run_name='verify')
pin=prepared['pin']
aggregate=prepared['aggregate']
fixture=runpy.run_path(str(where/'fixture.py'),run_name='verify')
build=runpy.run_path(str(where/'game.py'),run_name='verify')
record=build['record'];complete=build['complete'];replay=build['replay']
source=read(w/'source.json')
previous_proof=previous(631,'BUILD_INPUTS.json')
assert previous_proof['source']['after']==source['before']
assert record['base']=='E0626' and record['abi']==[86,61] and record['protocol']==61
assert len(fixture['objs'])==len(read(w/'objects.json'))==55
assert {**build['reused'],**record['rebuilt']}.items()>=read(w/'objects.json').items()
assert set(record['rebuilt'])&set(read(w/'objects.json'))=={'g_cod1_gsc_test.obj'}
assert 'g_syscalls.obj' in read(w/'objects.json')
assert len(replay['targets'])==7 and sum(t['tu'] for t in replay['targets'].values())==299
assert record['linked_old_objects']==55 and len(record['compiled'])==5
assert record['artifacts']['qagamex86.dll']==pin((w/'game-fields/bin/qagamex86.dll').read_bytes())
assert {k:v for k,v in record['artifacts'].items()if k!='qagamex86.dll'}=={k:v for k,v in replay['artifacts'].items()if k!='qagamex86.dll'}
g=read(w/'game-inputs.json')
wolf=read(w/'wolf-inputs.json')
assert record['revision_aware_inputs']==aggregate(g)
assert replay['targets']['wolf']['revision_aware_inputs']==aggregate(wolf)
assert len(g)==1114 and len(wolf)==304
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
world=read(w/'world-sources.json')
assert set(world)=={'src/server/'+n for n in ('sv_game.c','sv_world.c','sv_cod1_dobj.inc','sv_cod1_spatial.inc','sv_cod1_dobj_query.inc','sv_cod1_actor_model_apply.inc','sv_cod1_precache.inc')}|{'src/qcommon/vm.c'}
for k,v in world.items():
    assert wolf[k]==v==pin((w/'candidate-src'/k).read_bytes())
    assert pin((build['baseline']/k).read_bytes())==v
assert set(source['changes'])==set(["src/game/gsc_host/g_cod1_actor_generic_host.inc","src/game/gsc_host/g_cod1_actor_scripted_record.inc","src/game/gsc_host/g_cod1_actor_scripted_controller.inc","src/game/gsc_host/g_cod1_actor_placed_init.inc","src/game/gsc_host/g_cod1_actor_map_previous.inc","src/game/gsc_host/g_cod1_actor_map_update.inc","src/game/gsc_host/g_cod1_actor_map_record.inc","src/game/gsc_host/g_cod1_actor_map_finish.inc","src/game/gsc_host/g_cod1_actor_map_queued.inc"])
assert previous_proof['observed']['repeat']['queued']==64
original_components=previous(628,'BUILD_INPUTS.json')
assert original_components['observed']['world_sources']==previous_proof['observed']['world_sources']
assert world==previous_proof['observed']['world_sources']
for path in ('current.inc','touch.inc'):
    assert event_text(628,path).strip()==text(w/path).strip()
gameplay=previous(629,'ENTRY.json')
path=gameplay['pathfinder']
controller=path['controller']
assert path['events']==[dict(line=2130+i,slot=536+i,payload='end',status=1,t=2000,wakes=i+1)for i in range(2)]
assert controller['slots']==[536,537] and controller['clips']==[928,919] and controller['wake_tick']==2000
assert not controller['specific_failed_actor_known'] and not controller['inner_reason_known']
failure=gameplay['failed']
assert failure['line']==2132 and failure['slot']==failure['tick']==None
assert failure['text']=='[GSC R77] frame failed: map actor clock refused'
for k,digest,rows in [
 ('maps/pathfinder.gsc','7d42c29df4d94e5801984a5c0bf31f039bf31c03145d6e120b21a4164a36a984',
   {1409:b'thread chess_think',1478:b'guy[0] thread anim_loop ( guy, "idle"'}),
 ('maps/_anim.gsc','47ff164b8e5e3f65100129fd904058434bca13ec10eabc2f0216f5de07e879b7',
   {100:b'anim_weight',101:b'idleanim != 0',107:b'for (i=0;i<guy.size;i++)',139:b'guy[i] animscripted(',
    140:b'scriptedAnimationIndex = i',146:b'animscriptDoNoteTracksThread',167:b'guy[scriptedAnimationIndex] waittillmatch ("looping anim", "end")'})]:
    with zipfile.ZipFile(Path(sys.argv[1])/'pak4.pk3') as z:
        p,=[p for p in z.namelist()if p.lower().replace('\\','/')==k]
        raw=z.read(p)
    assert pin(raw)['sha256']==digest
    assert all(v in raw.splitlines()[i-1]for i,v in rows.items())
    stock[k]=pin(raw)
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
    assert len(items)==4,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:
            relative=k.split('/candidate-src/')[1]
            assert g.get(relative,wolf.get(relative))==v,k
    expected=set('gsc_fixture.c gsc_session.c gsc_session_map_scripted_pair.inc gsc_vm_r243_scripted_prefix.inc gsc_vm_map_previous.inc g_cod1_actor_map_previous.inc g_cod1_actor_map_queued.inc g_cod1_actor_map_update.inc g_cod1_actor_generic_host.inc g_cod1_actor_map_clock.inc g_cod1_map_clock_driver.inc g_cod1_actor_scripted_prefix.inc g_cod1_actor_map_record.inc g_cod1_actor_placed_init.inc g_cod1_actor_scripted_record.inc g_cod1_actor_scripted_controller.inc g_cod1_actor_map_touch.inc g_cod1_actor_map_finish.inc driver.inc probe.c map.c touch.inc current.inc filesystem.inc support.inc admit.inc select.inc bridge.inc'.split())
    missing=expected-{Path(k).name for k in local}
    assert not missing,missing
    log=(folder/'vm.log').read_bytes()+b'\n'+(folder/'compile.log').read_bytes()
    assert not any(b in log for b in (b'error C',b'error LNK',b'error D',b'C4013',b'C4098'))
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert log.count(b'warning C')==sum(counts.values())
    assert counts==dict(C4102=2070,C4101=6,C4090=2,C4005=1,C5287=1,C4405=1,**({'C4731':2,'C5073':2}if name=='asan'else{})),counts
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()))
    assert len(result['objects'])==4
    output=text(w/(name+'.txt'))
    assert output.rstrip().endswith('PASS 188') and 'AddressSanitizer' not in output
    assert output.count('end wide=')==188
    assert len(re.findall(r'^vm=[01] case=2 constructed=1 hooks=1 entries=1 init=1 returned=1 checks=1 accepted=1 invokes=1 injected=0 rc=1 state=3 reason=$',output,re.M))==188
    data[name]=read(w/(name+'-clips.json'))
    assert data[name]['cases']==188
    prior=read(w/(name+'-prior.json'))
    assert prior['files']==199 and prior['units']==len(prior['objects'])==9
    assert prior['objects'].items()<=original_components['components'][name]['objects'].items()
    catalog=previous(631,name+'-clips.json')
    assert all(data[name][k]==catalog[k]for k in ('reads','unique','bytes','sequence','idle','prior'))
    assert data[name]['resources']==[]
    target=output.split('repeat input ')
    assert len(target)==189 and not target[0]
    seen=Counter()
    for i,b in enumerate(target[1:]):
        q=0
        if i<112:
            k=i//14
            vm=k&1;late=k>>2;width=(k>>1)&1
            actor=928 if i%14>=7 else 919
            pair=int(i%7>=4)
            branch=i%7-2 if pair else 1+i%7
            fault=0
        else:
            if i>=152:q=1+(i-152)//2
            fault=0 if q else 1+(i-112)//2
            late=vm=i&1;width=(vm+fault+q)&1
            actor=928 if width else 919
            branch=3+width;pair=0
        variant=7 if late else 5
        at=17950 if late else 2000
        qlabel=f' queued={q}'if q else ''
        assert b.startswith(f'vm={vm} wide={width} variant={variant} clip={actor} branch={branch} peer={pair} fault={fault}{qlabel}\n')
        assert b.count('map placed=1 ')==1+late
        assert f'map placed=1 wide={width} ordinal={actor} tick={1+late} ' in b
        assert f'select ordinal={actor} result=2 state=3 actual=9 queue=0 source=4 serial=1 frame={1+late} record=1 why=\n' in b
        assert b.count(f'phase6 leaf={actor} admits=1 ')==1 and ' wake=1 partial=0.0412000008 ' in b
        assert b.count(f'next clip={actor} rc=2 state=3 attempt=1 ')==1+int(branch==3 and not (fault or q))
        boxes=18 if branch>2 and not (fault or q)else 16
        assert b.count(f'before end boxes={boxes} areas={boxes*2} ')==1
        assert 'earlier error' not in b
        seen.update(frames=17+late,first_commands=1,updates_before_stop=16)
        n=1+(branch>1)+pair
        assert re.findall(fr'^end branch={branch} at={at} payload=end woken=(\d+) ok=1$',b,re.M)==(['1','2'] if pair else [str(n)])
        assert b.count('peer n=')==pair
        if pair:
            assert f'peer n={1847-actor} source={actor} previous={16+late} current=0.960000038 cursor=1' in b
        seen.update(ends=1+pair,wakes=n)
        ok=int(not fault)
        multiple=int(branch>1)
        if not fault:cause=''
        elif fault==20:cause=f'line 2: scripted native prefix context retired (committed prefix is preserved) [maps/session_probe::loop_continue/{73+late}]'
        else:cause=('line 2: native scripted prefix refused: fresh scripted prefix requires current exclusive '
             f'normal/unattached Actor owner and selected resources (HELD) [maps/session_probe::loop_continue/{73+late}]')
        assert (f'repeat trial={branch} n={actor} tick=17 host={at} status={ok} stage={2*(1-ok)} current={ok+pair} '
                f'state={5-2*ok} phase={1+ok+pair} notes={1+pair} matches={n} primary={ok} entered={multiple} resumed={ok*multiple} '
                f'errors={1-ok} text={cause}\n') in b,(i,b[-900:])
        assert b.count(f'observed at={at} key=repeat_entry\n')==multiple
        assert b.count(f'observed at={at} key=repeat_return\n')==ok*multiple
        assert b.count(f'observed at={at} key=end\n')==ok
        assert b.count(f'observed at={at} key=other_end\n')==pair
        assert b.count('return clip=')==ok*multiple
        assert b.count('\ndenied fault=')==1-ok
        if not ok:
            reads=0 if fault in (1,2,4,5,6) else 6 if fault==20 else 8
            assert f'denied fault={fault} changed=1 reads={reads} retired={int(fault==20)}\n' in b
            assert b.count('slot reuse prior=0 new=1 retained=0 released=2')==int(fault==20)
            seen.update(denied=1,reused=int(fault==20),during=int(fault>=7),reads=reads)
            continue
        change=int(branch>2)
        if multiple:
            phase='0.0200000405' if pair else '0.00120000402'
            assert (f'return clip={actor} next={actor-int(branch==4)} changed={change} peer={pair} done={pair} '
                    f'source={144+pair} reads={change*8} q={change} op={change} state={9*change} '
                    f'names={1-change} kept=1 revision=17 phase={phase}\n') in b
        assert b.count('replace clip=')==change
        assert b.count('queue-denied fault=')==bool(q)
        if q:
            after=int(q>=17)
            assert f'queue-denied fault={q} admitted={after} alive={1-after} grants=1 altered=1 start={after} signal=0 old=1 now={1+after}\n' in b
            assert 'rc=0 state=5 attempt=1 select=1 ' in b and ' step=0 update=0 read=0 changed=0 ' in b
            assert ('line 14: native normal scripted start refused:' if after else 'line 0: controller select prefix refused:')in b
            assert 'old_released' not in b and 'second-note ' not in b
            seen.update(queue_denied=1,before_exit=1-after,after_exit=after,during_select=int(q in (15,16)),reads=8)
            continue
        if change:
            same=int(branch==3)
            other=actor-(1-same)
            task=re.search(r'^next clip=\d+ .+ selection=1 task=(\d+) receipt=1 ',b,re.M)[1]
            m=re.search(fr'^replace clip={actor} next={other} rc=2 state=3 attempt=1 select=1 reads=\d+ start=1 step=1 update=1 read=\d+ changed=1 selection=2 task=(\d+) receipt=2 result=3 present=1 now={at} revision=2 error=$',b,re.M)
            assert m and int(m[1])>int(task)
            assert f'continued rc=1 count={1+pair} attempts=1 cursor={1+pair} error=\n' in b
            stage='0.0200000405' if same else '0'
            later='0.0200000405' if same else '0.0200000014'
            m2=re.search(fr'^changed from={actor} to={other} phase0={phase} before={stage} after={later} cycle={same} serial=2 generation=(\d+) oldslot=(\d+) aux=(\d+) delta=2 released=0$',b,re.M)
            assert m2 and int(m2[1])>0 and (m2[1]==m2[2])==bool(same)
            assert b.count('key=old_released')==1 and f'observed at={at+50} key=old_released\n' in b
            assert b.count('second-note ')==same
            if same:assert f'second-note clip={other} at={at+50} listeners=0\n' in b
            assert f'second-cadence pauses={1+same} current={1+same} exclusive=1 passes={1+same} revisions={2+2*same} notes={same} released=1\n' in b
            assert re.search(fr'^next clip={other} rc=2 state=3 attempt=1 select=1 start=0 step=0 update=1 read=\d+ changed=0 selection=2 task={m[1]} receipt=2 result=3 present=1 now={at+50} revision=3 error=$',b,re.M)
            assert f'kept next={other} notes={same} released=1 frame={18+late} time={at+50}\n' in b
            seen.update(frames=1,updates_after_replace=2,released=1,next_tick_notes=same,retained=1)
        else:
            assert b.count('key=old_released')==0 and b.count('second-note ')==0
        seen.update(controls=1-change,same=int(branch==3),changed=int(branch==4),
            peer=pair,queued=change,queued_peer=change*pair,reads=8*change)
    assert seen==dict(frames=3354,first_commands=188,updates_before_stop=3008,ends=236,wakes=408,reads=1036,
        updates_after_replace=128,released=64,next_tick_notes=32,retained=64,queue_denied=36,before_exit=32,after_exit=4,during_select=4,
        controls=48,same=32,changed=32,peer=48,queued=64,queued_peer=32,denied=40,reused=2,during=28),seen
    logs[name]=output
    result.update(output=pin(output.encode()),calls=188,vm_frames=seen['frames'],reused=prior)
    cases[name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
assert logs['plain']==logs['asan'] and data['plain']==data['asan']
assert cases['plain']['inputs']==cases['asan']['inputs']
summary=dict(experiment='E0634',base='E0633',live_origin='E0631',source=source,abi=record['abi'],protocol=record['protocol'],
    artifacts=record['artifacts'],components=cases,game_inputs=aggregate(g),game=record,reference=stock,
    fixture_objects=aggregate(read(w/'objects.json')),base_rebuild=record['base_rebuild'],
    observed=dict(owners=['placed','independent_peer_clock'],sessions_per_binary=188,vm_frames=seen['frames'],repeat=seen,
      clips_digest=pin((w/'plain-clips.json').read_bytes()),world_sources=world,previous_failure=failure,
      controller_replacement_consumed=True,live_attempt=False,live_game_clock_measured=False))
write(w/'BUILD_INPUTS.json',summary)
print('E0634 confirmed',data['plain']['cases'],dict(seen),record['artifacts']['qagamex86.dll']['sha256'])
