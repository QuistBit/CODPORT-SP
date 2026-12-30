from pathlib import Path
import sys,json,runpy,hashlib,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0630').resolve()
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
for name in ["QUESTION.txt","prepare.py","edits.json","source.json","game.py","game.cmd","GAME.json","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","probe.c","map.c","world-sources.json","probe.cmd","vfs.py","plain-prior.json","asan-prior.json","plain-clips.json","asan-clips.json","plain.txt","asan.txt","check.py"]:
    assert '\n'.join(x.rstrip() for x in text(w/name).rstrip().splitlines())=='\n'.join(x.rstrip() for x in text(where/name).rstrip().splitlines()),name
prepared=runpy.run_path(str(where/'prepare.py'),run_name='verify')
pin=prepared['pin']
aggregate=prepared['aggregate']
fixture=runpy.run_path(str(where/'fixture.py'),run_name='verify')
build=runpy.run_path(str(where/'game.py'),run_name='verify')
record=build['record'];complete=build['complete'];replay=build['replay']
source=read(w/'source.json')
previous_proof=previous(628,'BUILD_INPUTS.json')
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
assert len(g)==1111 and len(wolf)==304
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
assert set(source['changes'])=={'src/game/gsc_host/g_cod1_'+name+'.inc' for name in ('map_clock_driver','native_thread_frame')}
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
    assert len(items)==2,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:
            relative=k.split('/candidate-src/')[1]
            assert g.get(relative,wolf.get(relative))==v,k
    expected=set('g_cod1_actor_map_clock.inc g_cod1_map_clock_driver.inc g_cod1_actor_scripted_prefix.inc g_cod1_actor_map_record.inc g_cod1_actor_placed_init.inc g_cod1_actor_scripted_record.inc g_cod1_actor_scripted_controller.inc g_cod1_actor_map_touch.inc g_cod1_actor_map_finish.inc driver.inc probe.c map.c touch.inc current.inc filesystem.inc support.inc admit.inc select.inc bridge.inc'.split())
    missing=expected-{Path(k).name for k in local}
    assert not missing,missing
    log=(folder/'compile.log').read_bytes()
    assert not any(b in log for b in (b'error C',b'error LNK',b'error D',b'C4013',b'C4098'))
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert log.count(b'warning C')==sum(counts.values())
    assert counts==dict(C4102=2070,C4101=2,C4090=2,C4005=1,C5287=1,C4405=1,**({'C4731':2,'C5073':2}if name=='asan'else{})),counts
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()))
    assert len(result['objects'])==2
    output=text(w/(name+'.txt'))
    assert output.rstrip().endswith('PASS 80') and 'AddressSanitizer' not in output
    assert output.count('end wide=')==80
    assert len(re.findall(r'^vm=[01] case=2 constructed=1 hooks=1 entries=1 init=1 returned=1 checks=1 accepted=1 invokes=1 injected=0 rc=1 state=3 reason=$',output,re.M))==80
    data[name]=read(w/(name+'-clips.json'))
    assert data[name]['cases']==80
    prior=read(w/(name+'-prior.json'))
    assert prior['files']==531 and prior['units']==len(prior['objects'])==11
    assert prior['objects'].items()<=previous_proof['components'][name]['objects'].items()
    catalog=previous(628,name+'-clips.json')
    assert all(data[name][k]==catalog[k]for k in ('reads','unique','bytes','sequence','idle','prior'))
    assert data[name]['resources']==[]
    target=output.split('repeat input ')
    assert len(target)==81 and not target[0]
    seen=Counter()
    for i,b in enumerate(target[1:]):
        k=i//10
        late=k>>2
        variant=7 if late else 5
        width=(k>>1)&1
        actor=928 if i%10>=5 else 919
        branch=1+i%5
        tick=3 if branch==5 else 17
        at=(17100 if late else 1150)+tick*50
        assert b.startswith(f'vm={k&1} wide={width} variant={variant} clip={actor} branch={branch}\n')
        assert b.count('map placed=1 ')==1+late
        assert f'map placed=1 wide={width} ordinal={actor} tick={1+late} ' in b
        assert f'select ordinal={actor} result=2 state=3 actual=9 queue=0 source=4 serial=1 frame={1+late} record=1 why=\n' in b
        assert b.count(f'phase6 leaf={actor} admits=1 ')==1
        assert ' wake=1 partial=0.0412000008 ' in b
        assert b.count(f'next clip={actor} rc=2 state=3 attempt=1 ')==1
        assert b.count(f'before end boxes={tick-1} areas={2*(tick-1)} ')==1
        assert 'earlier error' not in b
        seen.update(frames=tick+late,first_commands=1,updates_before_stop=tick-1)
        if branch==5:
            assert f'denial n={actor} tick=3 host={at} status=0 stage=2 current=0 state=3 text=map actor clock refused at step (host={at} cursor=144)\n' in b
            assert 'repeat trial=' not in b and 'end branch=' not in b and 'observed at=' not in b
            seen.update(bad_identity=1)
            continue
        n=1+(branch>1)
        assert f'end branch={branch} at={at} payload=end woken={n} ok=1\n' in b
        deny=int(branch>=3);ok=1-deny
        cause='' if ok else ('line 2: native scripted prefix refused: fresh scripted prefix requires current exclusive '
          f'normal/unattached Actor owner and selected resources (HELD) [maps/session_probe::loop_continue/{73+late}]')
        assert (f'repeat trial={branch} n={actor} tick=17 host={at} status={ok} stage={2*deny} current={ok} '
                f'state={3+2*deny} phase={2-deny} notes=1 matches={n} primary={ok} entered={n-1} resumed={int(branch==2)} '
                f'errors={deny} text={cause}\n') in b
        assert b.count(f'observed at={at} key=repeat_entry\n')==n-1
        assert b.count(f'observed at={at} key=repeat_return\n')==int(branch==2)
        assert b.count(f'observed at={at} key=end\n')==ok
        seen.update(ends=1,wakes=n,one=int(n==1),two=int(n==2),controls=ok,
            same=int(branch==3),changed=int(branch==4),preserved=deny)
    assert seen==dict(frames=1176,first_commands=80,updates_before_stop=1056,bad_identity=16,ends=64,wakes=112,
        one=16,two=48,controls=32,same=16,changed=16,preserved=32),seen
    logs[name]=output
    result.update(output=pin(output.encode()),calls=80,vm_frames=seen['frames'],reused=prior)
    cases[name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
assert logs['plain']==logs['asan'] and data['plain']==data['asan']
assert cases['plain']['inputs']==cases['asan']['inputs']
summary=dict(experiment='E0632',base='E0630',live_origin='E0631',source=source,abi=record['abi'],protocol=record['protocol'],
    artifacts=record['artifacts'],components=cases,game_inputs=aggregate(g),game=record,reference=stock,
    fixture_objects=aggregate(read(w/'objects.json')),base_rebuild=record['base_rebuild'],
    observed=dict(owners=['placed'],sessions_per_binary=80,vm_frames=seen['frames'],repeat=seen,
      clips_digest=pin((w/'plain-clips.json').read_bytes()),world_sources=world,previous_failure=failure,
      specific_live_inner_reason_proven=False,live_attempt=False,live_game_clock_measured=False))
write(w/'BUILD_INPUTS.json',summary)
print('E0632 confirmed',data['plain']['cases'],dict(seen),record['artifacts']['qagamex86.dll']['sha256'])
