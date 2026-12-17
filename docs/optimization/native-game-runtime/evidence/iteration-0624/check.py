from pathlib import Path
import sys,json,runpy,hashlib,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0624').resolve()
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
for name in ["QUESTION.txt","prepare.py","edits.json","g_cod1_actor_point_sight.inc","source.json","assemble.py","SET.json","rebuilt.py","REBUILT.json","abi.cmd","abi_pair.c","location_abi_probe.c","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","probe.c","map.c","row.c","world.c","geometry.c","world-sources.json","probe.cmd","vfs.py","plain-clips.json","asan-clips.json","plain.txt","asan.txt","check.py"]:
    assert '\n'.join(x.rstrip() for x in text(w/name).rstrip().splitlines())=='\n'.join(x.rstrip() for x in text(where/name).rstrip().splitlines()),name
prepared=runpy.run_path(str(where/'prepare.py'),run_name='verify')
pin=prepared['pin']
aggregate=prepared['aggregate']
fixture=runpy.run_path(str(where/'fixture.py'),run_name='verify')
build=runpy.run_path(str(where/'rebuilt.py'),run_name='verify')
record=build['final']
source=read(w/'source.json')
previous_proof=previous(623,'BUILD_INPUTS.json')
assert previous_proof['source']['after']==source['before']
assert len(fixture['objs'])==len(read(w/'objects.json'))==56
assert 'g_syscalls.obj' in read(w/'objects.json')
assert len(record['targets'])==7 and sum(t['tu'] for t in record['targets'].values())==299
assert record['tests']['PAIR']['stdout']=='GAME=86 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0'
assert len(record['consumers'])==76 and all(record['consumers'].values())
assert record['inputs']==read(w/'SET.json')['normalized']
g=read(w/'game-inputs.json')
wolf=read(w/'wolf-inputs.json')
assert record['targets']['game']['revision_aware_inputs']==aggregate(g)
assert record['targets']['wolf']['revision_aware_inputs']==aggregate(wolf)
assert 'src/game/g_syscalls.c' in record['consumers']['src/game/cod1_spatial.h']
assert 'src/server/sv_game.c' in record['consumers']['src/game/cod1_spatial.h']
assert len(g)==1107 and len(wolf)==304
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
world=read(w/'world-sources.json')
assert set(world)=={'src/server/'+n for n in ('sv_game.c','sv_world.c','sv_cod1_dobj.inc','sv_cod1_spatial.inc','sv_cod1_dobj_query.inc','sv_cod1_actor_model_apply.inc','sv_cod1_precache.inc')}|{'src/qcommon/vm.c'}
for k,v in world.items():
    assert wolf[k]==v==pin((w/'candidate-src'/k).read_bytes())
    assert pin((w/'paired-replay'/k).read_bytes())==build['seen'][k]
import struct,hashlib
from pathlib import Path
src=Path('build/native-campaign-runtime/e0340-original-wire/runtime/gamex86.dll')
assert hashlib.sha256(src.read_bytes()).hexdigest()=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
def originalRanges():
    data=src.read_bytes()
    off=struct.unpack_from('<L',data,60)[0]
    count=struct.unpack_from('<H',data,off+6)[0]
    base=struct.unpack_from('<L',data,off+52)[0]
    sect=off+24+struct.unpack_from('<H',data,off+20)[0]
    segments=[struct.unpack_from('<8s4L',data,sect+40*i)for i in range(count)]
    def raw(a):
        return next(f+a-base-v for name,n,v,c,f in segments if v<=a-base<v+c)
    def word(a):return struct.unpack_from('<L',data,raw(a))[0]
    for entry,label,call in ((0x2008a570,'trigger_friendlychain',0x20043b50),(0x2008a5f0,'script_vehicle_collmap',0x2003fc10),(0x2008a568,'trigger_multiple',0x20043a60)):
        assert data[raw(word(entry)):].startswith(label.encode()+b'\0') and word(entry+4)==call
    for site,call in ((0x20043b76,0x20043890),(0x20043b7d,0x20043910),(0x2005772c,0x20011e10),(0x2005773a,0x20011c10)):
        assert data[raw(site)]==232 and (site+5+word(site+1))&0xffffffff==call
    return {hex(a):hashlib.sha256(data[raw(a):raw(b)+1]).hexdigest()for a,b in (
        (0x20043b50,0x20043b8f),(0x20043890,0x20043905),(0x20043910,0x20043968),(0x2003fc10,0x2003fc21),
        (0x200576c3,0x20057745),(0x20011e10,0x20011ee2),(0x20011c10,0x20011c99))}
assert originalRanges()=={"0x20043b50":"b4d0b10856c3b340410c658cb1b4cde38895cd3558328b2dfcb0d027711e4a4e","0x20043890":"f0622273982aaa8cb5e8d5d7c74a2262442e2a8afc008dec4b6d770c52992428","0x20043910":"48448a4d3ce1260e6c09f69442fdb576337e48392c2c6ecbbdbe77b4acf2b01c","0x2003fc10":"9d3c1b44ba7ad13150674165467030b969f8b9ad0e19b40001be1bc6e156d255","0x200576c3":"c821eebb3dc749c1e8718fde8c6508d43e23994284e21f8683113b167f9bfe3a","0x20011e10":"52faa591d125eca47b9ab483a3b4939641e31a11b084c70e8de144503ce0554d","0x20011c10":"c56a6f48b95c6e33d8e54df72f45d8f90165b52b2eaea162aa992e4cf9b42387"}
stock['gamex86.dll']=pin(src.read_bytes())
def contactBsp():
    with zipfile.ZipFile(Path(sys.argv[1])/'pak4.pk3') as z:
        path,=[k for k in z.namelist()if k.replace('\\','/').lower()=='maps/pathfinder.bsp']
        data=z.read(path)
    digest=pin(data)
    assert digest==dict(bytes=12537132,sha256='64afbf1369e174745630af4688548558838302af2c68151b6bedebade6e125c0')
    assert data[:8]==b'IBSP'+struct.pack('<I',59)
    n,start=struct.unpack_from('<ii',data,8+29*8)
    blocks=re.findall(r'\{([^}]*)\}',data[start:start+n].decode('cp1252'))
    rows=[dict(re.findall(r'"([^"]*)"\s*"([^"]*)"',x))for x in blocks]
    assert len(rows)==4480 and rows[0]['classname']=='worldspawn'
    assert all(r.get('classname') and 'notsingle' not in r and 'notfree' not in r for r in rows)
    inline=[r for r in rows if r.get('model','').startswith('*')]
    assert all(r in inline for r in rows if r['classname'].startswith('trigger_'))
    assert Counter(r['classname']for r in inline)=={'script_brushmodel':74,'trigger_damage':51,'trigger_multiple':41,
      'trigger_use':8,'trigger_friendlychain':4,'func_door_rotating':2,'script_vehicle_collmap':2}
    for r in inline:
        if r['classname']=='trigger_friendlychain':
            assert not 'spawnflags'in r and r['target'] and len([t for t in rows if t.get('targetname')==r['target']])==1
    assert Counter(int(r.get('spawnflags','0'))for r in inline if r['classname']=='trigger_multiple')=={0:31,2:5,10:3,24:1,3:1}
    return digest
stock['maps/pathfinder.bsp']=contactBsp()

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
    assert len(items)==10,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:
            relative=k.split('/candidate-src/')[1]
            assert g.get(relative,wolf.get(relative))==v,k
    expected=set('g_cod1_actor_point_sight.inc sv_cod1_point_sight.inc cm_cod1_point_sight.h cm_cod1_path_world_sight.inc v59_point_sight.h v59_narrow.c v59_query.c native.c point-dispatch.inc geometry.c world-body.inc world-map.inc world-method.inc sv_cod1_model_collision.h world.c sv_cod1_dobj_pool.h cod1_dobj_topology.h gsc_vm_map_attachment.inc gsc_session_map_attachment.inc g_cod1_actor_map_attachment.inc g_cod1_map_controller_attachment.inc gsc_vm_r243_controller_driver.inc gsc_vm_map_step.inc gsc_vm_entity_methods.inc gsc_session_actor_bootstrap.inc g_cod1_actor_map_step_types.inc g_cod1_actor_script_fields.inc g_cod1_actor_controller_animation.inc g_cod1_actor_map_step.inc g_cod1_map_controller_step.inc g_cod1_actor_controller_animation.inc g_cod1_actor_map_record.inc gsc_vm_map_main.inc gsc_session_map_main.inc g_cod1_map_controller_start.inc gsc_vm_map_step.inc gsc_session_map_step.inc g_cod1_map_controller_step.inc g_cod1_actor_map_step.inc g_cod1_actor_map_step_types.inc gsc_vm_map_update.inc gsc_session_map_update.inc g_cod1_map_controller_update.inc g_cod1_actor_map_update.inc g_cod1_actor_map_finish.inc g_cod1_actor_map_finish_commit.inc g_cod1_actor_map_record_link.inc g_cod1_contact_world.h g_cod1_contact_world.inc g_cod1_actor_map_perception.inc g_cod1_actor_map_sight_pose.inc gsc_vm_map_attachment.inc gsc_session_map_attachment.inc g_cod1_actor_map_attachment.inc g_cod1_map_controller_attachment.inc gsc_vm_entity_entry.inc g_cod1_actor_scripted_record.inc gsc_vm_map_controller.inc gsc_session_map_controller_begin.inc gsc_session_map_controller_scope.inc gsc_session_map_controller_select.inc g_cod1_map_controller_select.inc g_cod1_actor_map_select.inc g_cod1_map_controller_frame.inc g_cod1_actor_map_ready.inc g_cod1_map_controller_bind.inc g_cod1_map_clock.h g_cod1_map_clock_driver.inc g_cod1_actor_map_clock.inc driver.inc probe.c map.c row.c g_spawn.c support.inc bridge.inc select.inc admit.inc filesystem.inc gsc_session.c gsc_fixture.c gsc_session_r237_frame_buckets.inc gsc_session_r243_controller.inc gsc_session_map_scripted_pair.inc gsc_vm_r243_controller_driver.inc g_cod1_entity_host.c g_cod1_actor_placed_init.inc g_cod1_actor_scripted_prefix.inc g_cod1_actor_scripted_controller.inc g_cod1_actor_bootstrap_host.inc g_cod1_actor_face_frame.inc g_cod1_turret_host.inc cod1_xanim_commands.h cod1_xanim_instance.h'.split())
    missing=expected-{Path(k).name for k in local}
    assert not missing,missing
    log=b'\n'.join((folder/(s+'.log')).read_bytes() for s in ('native','geometry','vm','compile'))
    assert not any(b in log for b in (b'error C',b'error LNK',b'error D',b'C4013',b'C4098'))
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert log.count(b'warning C')==sum(counts.values())
    assert counts==previous(620,'BUILD_INPUTS.json')['components'][name]['by_code']
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()))
    assert len(result['objects'])==10
    output=text(w/(name+'.txt'))
    assert output.rstrip().endswith('PASS 281') and 'AddressSanitizer' not in output
    assert output.count('end wide=')==281
    assert len(re.findall(r'^vm=[01] case=2 constructed=1 hooks=1 entries=1 init=1 returned=1 checks=1 accepted=1 invokes=1 injected=0 rc=1 state=3 reason=$',output,re.M))==281
    data[name]=read(w/(name+'-clips.json'))
    assert data[name]['cases']==281
    historical,point=output.split('controller point begin\n')
    query='ENGINE point sight query refused'
    assert historical.count(query)==1
    control=historical.replace(query,'ENGINE point sight raw result required')+'PASS 209\n'
    assert control==event_text(620,name+'.txt')
    prior=previous(620,'BUILD_INPUTS.json')
    assert pin(control.encode())==prior['components'][name]['output']
    assert prior['observed']['vm_frames']==3376
    current=data[name];models=current['sight']
    regs=current['registrations']
    assert models['trials']==187 and models['counts'][115:]==[2]*72
    assert dict(current,cases=209,sight=dict(models,trials=115,counts=models['counts'][:115]))==prior['observed']['clips']
    assert (current['reads'],current['unique'],current['bytes'])==(268,268,1491211)
    assert current['sequence']=='c3e101b2d5d19dd79b199e3d23283f10fec6a0e91f3d6d65449b80a34ece4f3b'
    cur=current
    originals=previous(617,'ENTRY.json')['pathfinder']['idle_inputs']
    actual={h:dict(bytes=size,sha256=sha)for h,pak,size,sha in cur['idle'] if pak=='pak0.pk3'}
    assert len(actual)==len(cur['idle'])==2
    for person,leaf in (('sit',928),('stand',919)):
        key=pin(('xanim/chess_'+person+'guy_thinkidle').encode())['sha256']
        clip=next(v for v in originals if v['ordinal']==leaf)
        assert clip['loop'] and clip['note_frame']==1 and actual[key]==clip['resource']
    assert len(models['inputs'])==2 and [r[2]for r in models['inputs']]==[999,4342]
    import zipfile
    with zipfile.ZipFile(Path(sys.argv[1])/'pak0.pk3') as z:
        by_digest={pin(u.filename.lower().replace('\\','/').encode())['sha256']:u for u in z.infolist()}
        for k,binding in actual.items():assert pin(z.read(by_digest[k]))==binding
        for (h,origin,length,checksum),prefix in zip(models['inputs'],('xmodel/','xmodelparts/')):
            entry=by_digest[h]
            assert entry.filename.lower().replace('\\','/').startswith(prefix)and origin=='pak0.pk3'
            assert pin(z.read(entry))==dict(bytes=length,sha256=checksum)
        inputs=cur['resources']
        assert len(inputs)==12 and inputs[:2]==models['inputs']
        names=['character_german_WehrmactA','weapon_MP40','gear_german_helmet','gear_german_mp40_w','gear_german_load1_w','gear_german_load2_w']
        for i,(h,archive,size,checksum) in enumerate(inputs):
            entry=by_digest[h]
            assert archive=='pak0.pk3' and entry.filename.lower().replace('\\','/').startswith('xmodelparts/'if i%2 else 'xmodel/')
            if not (i%2):assert entry.filename.lower()=='xmodel/'+names[i//2].lower()
            assert pin(z.read(entry))==dict(bytes=size,sha256=checksum)
        assert all(r in inputs for reg in regs for r in reg)
    assert point.endswith('PASS 281\n') and point.count('reused slot=0 generation=10 sentient=2 old=1 fresh=1\n')==1
    seq=[(n,0,k,k&1) for n in range(1,13) for k in range(4)]
    seq+=[(2,k+1,k,(k>>2)&1) for k in range(24)]
    frames=3376;reads=Counter();passes=0;fresh=0;dual=0
    anchors={};ends=set()
    blocks=point.split('contacts records=5 rejected=7 cases=20 accepted=3 boxes=18 areas=21 current=39 projected=1 edge=3 beyond=3\n')
    assert not blocks[0] and len(blocks)==73
    for block,(n,f,k,late) in zip(blocks[1:],seq):
        width=(k>>1)&1;backend=k&1;leaf=[914,918,927][k%3]
        assert f'vm={backend} case=2 ' in block
        assert f'placed wide={width} variant={5+2*late} model=1 now={17050 if late else 1150} ' in block
        assert block.count('empty control\n')==late
        assert f'map placed=1 wide={width} ordinal={leaf} tick={1+late} delta={50+50*late} command=1 actual=4 future=9' in block
        assert block.count('partial leaf=')==int(leaf==918)
        first=17150 if late else 1200
        count=1 if f or n==1 else 2
        frames+=late+count
        assert block.count('point-proof ')==count
        assert block.count('compare tree=6 retained=6 leaves=1 missing=')==(0 if f else count)
        assert f'world links={count} position={count} angles={count} stale={count} outside=0 bounds={count+1} sectors=0 lost={count}\n' in block
        contacts=0 if f else count
        assert f'current=144 boxes={contacts} masks={2*contacts}\n' in block
        if f:
            assert f'select ordinal={leaf} result=0 state=5 actual=9 queue=0 source=4 serial=1 frame={1+late} record=1 why=' in block
            why='changed owner' if f>=23 else query
            assert f'spawn native6A2B0 {why}: observer=144 target=0 index=1 now={first}\n' in block
        else:
            assert f'select ordinal={leaf} result=2 state=3 actual=9 queue=0 source=4 serial=1 frame={1+late} record=1 why=\n' in block
            assert 'blocked=14 rc=2 session=3 ready=1 first=1 changed=1 selection=1 task=6 receipt=1 result=3 present=1' in block
        proofs=[dict(x.split('=') for x in line.split()[1:]) for line in block.splitlines() if line.startswith('point-proof ')]
        for j,r in enumerate(proofs):
            t=first+50*j
            raw=2 if n in (3,5,9) else -1 if n in (4,10) else 1 if n==6 else 0
            ok=int((not raw and n!=11) or n in (9,10))
            if f:
                expected=[0,-2147483648 if f<=4 else 0,0,0,0,0,0,0,0,0,1+(f>=23)]
                assert r['value']=='00000000'
            else:
                expected=[raw if j else (1 if n==6 else 4660),raw,j,ok+(0x12340000 if n==2 else 0),
                    0 if raw else 0x3f800000,t,t if ok else 0,t if ok else first,0 if ok else 7,
                    int(n==1),0 if n==12 else 2*(j+1)]
                reads[raw]+=1;passes+=ok;dual+=j;fresh+=int(n==1)
                deadline=t+1000 if n==1 else 0
                assert f'enemy={int(n==1)} deadline={deadline} ' in block
            values=[int(r[x],16 if x=='value' else 10) for x in 'case fault frame t leaf old raw tried pass value row last body forget chosen fog'.split()]
            assert values==[n,f,j,t,leaf]+expected,(values,n,f,j,t,leaf,expected)
            key=leaf,j
            assert anchors.setdefault(key,r['from'])==r['from']
            ends.add(r['to'])
    assert len(anchors)==len(set(anchors.values()))==6 and ends=={'44021a24,c10688ff,4267e99e'}
    assert frames==3528 and sum(reads.values())==92 and dual==44 and fresh==4
    assert reads=={0:44,1:8,2:24,-1:16} and passes==52,(reads,passes)
    logs[name]=output
    result.update(output=pin(output.encode()),calls=281,closed_frames=frames,prior=pin(control.encode()),point_output=pin(point.encode()))
    cases[name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
assert logs['plain']==logs['asan'] and data['plain']==data['asan']
assert cases['plain']['inputs']==cases['asan']['inputs']
summary=dict(experiment='E0626',base='E0625',live_origin='E0623',source=source,abi=[86,61],protocol=61,
    artifacts=record['artifacts'],components=cases,game_inputs=aggregate(g),game=record['targets']['game'],reference=stock,
    reused_objects=aggregate(read(w/'objects.json')),rebuild=pin((w/'REBUILT.json').read_bytes()),inputs=record['inputs'],
    observed=dict(owners=['placed'],sessions_per_binary=281,vm_frames=frames,prior_sessions=209,prior_frames=3376,prior_diagnostic_change=1,
      shots=dict(cases=72,positive_cases=48,refused_cases=24,closed_frames=frames-3376,queries=116,current=92,
        tried_on_wrap=72,paired_denials=4,dispatch_probes=1,failed_after_service=20,reused=1,heads=len(anchors),
        results=dict(sorted(reads.items())),passed=passes,second_query=dual,fresh_enemy=fresh,
        clocks=[1200,1250,17150,17200],leaves=[914,918,927],fog_disabled=8,contact_checks=92),
      clips_digest=pin((w/'plain-clips.json').read_bytes()),world_sources=world,
      warnings=record['warnings'],targets=7,units=299,revision_files=len(record['consumers']),
      live_attempt=False,live_game_clock_measured=False))
write(w/'BUILD_INPUTS.json',summary)
print('E0626 confirmed',data['plain']['cases'],frames,record['artifacts']['qagamex86.dll']['sha256'])
