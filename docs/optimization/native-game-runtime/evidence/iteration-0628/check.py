from pathlib import Path
import sys,json,runpy,hashlib,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0628').resolve()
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
for name in ["QUESTION.txt","prepare.py","edits.json","g_cod1_contact_damage.inc","g_cod1_actor_map_touch.inc","gsc_vm_map_touch.inc","source.json","shape_setup.py","shape-inputs.json","shape.c","shape_cm.c","shape.cmd","shape.py","ROUNDED.json","game.py","game.cmd","GAME.json","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","probe.c","touch.inc","current.inc","map.c","row.c","world.c","geometry.c","trigger.c","touch_cm.c","world-sources.json","probe.cmd","vfs.py","plain-clips.json","asan-clips.json","plain.txt","asan.txt","check.py"]:
    assert '\n'.join(x.rstrip() for x in text(w/name).rstrip().splitlines())=='\n'.join(x.rstrip() for x in text(where/name).rstrip().splitlines()),name
prepared=runpy.run_path(str(where/'prepare.py'),run_name='verify')
pin=prepared['pin']
aggregate=prepared['aggregate']
fixture=runpy.run_path(str(where/'fixture.py'),run_name='verify')
build=runpy.run_path(str(where/'game.py'),run_name='verify')
record=build['record'];complete=build['complete'];replay=build['replay']
source=read(w/'source.json')
previous_proof=previous(625,'BUILD_INPUTS.json')
assert previous_proof['source']['after']==source['before']
assert record['base']=='E0626' and record['abi']==[86,61] and record['protocol']==61
assert len(fixture['objs'])==len(read(w/'objects.json'))==55
assert {**build['reused'],**record['rebuilt']}.items()>=read(w/'objects.json').items()
assert set(record['rebuilt'])&set(read(w/'objects.json'))=={'g_cod1_gsc_test.obj'}
assert 'g_syscalls.obj' in read(w/'objects.json')
assert len(replay['targets'])==7 and sum(t['tu'] for t in replay['targets'].values())==299
assert record['linked_old_objects']==55 and len(record['compiled'])==5
assert record['artifacts']['qagamex86.dll']==pin((w/'game-final/bin/qagamex86.dll').read_bytes())
assert {k:v for k,v in record['artifacts'].items()if k!='qagamex86.dll'}=={k:v for k,v in replay['artifacts'].items()if k!='qagamex86.dll'}
g=read(w/'game-inputs.json')
wolf=read(w/'wolf-inputs.json')
assert record['revision_aware_inputs']==aggregate(g)
assert replay['targets']['wolf']['revision_aware_inputs']==aggregate(wolf)
assert len(g)==1111 and len(wolf)==304
native=previous(625,'CURRENT.json')
assert pin((w.parent/'iteration-0625/current.bin').read_bytes())==native['vectors']
import struct
vectors=(w.parent/'iteration-0625/current.bin').read_bytes()
v=struct.unpack('<%di'%(len(vectors)//4),vectors)
at=0;counts=Counter()
for case in range(400):
    args=v[at:at+10];at+=170
    st=v[at:at+7];n=v[at+7];at+=8
    called=v[at:at+n];values=v[at+n:at+2*n];delay=v[at+2*n:at+3*n];at+=3*n
    dif=v[at];at+=dif+2
    if not v[at-1]:
        event=args[3]!=0 and (args[2]>=args[3] or args[1]!=st[0])
        assert event==bool(st[6])
        counts.update(cases=1,scored=n,differences=dif,recipients_updated=st[6].bit_count(),
            changed=int(st[0]!=0 and args[1]!=st[0]),unchanged=int(args[1]==st[0]),cleared=int(st[0]==0),
            events=int(event),delay=sum(delay))
    else:
        assert v[at-1]==2 and args[0]==2 and args[4] in (19,21)
assert at==len(v)
assert counts==dict(cases=384,scored=486,differences=470,recipients_updated=738,changed=172,unchanged=188,cleared=24,events=246,delay=34),counts
fresh=previous(573,'RANK.json')
assert pin((w.parent/'iteration-0573/rank.bin').read_bytes())==fresh['vectors']
assert native['game']==fresh['game'] and native['engine']==fresh['engine']
assert native['counts']==dict(trials=400,events=254,expired=200,changed=172,exact=88,on_change=54,deferred=34,
    delivered=1270,updated=762,calls=502,comparisons=486,curves=422,retained=204,cleared=24,nearest=32,wrap=24)
if len(sys.argv)>3:
    arguments=sys.argv[:]
    sys.argv=[sys.argv[0],sys.argv[2],sys.argv[3],sys.argv[1]]
    runpy.run_path(str(where/'shape_setup.py'),run_name='verify')
    runpy.run_path(str(where/'shape.py'),run_name='verify')
    sys.argv=arguments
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
    assert pin((build['baseline']/k).read_bytes())==v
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

proof=read(w/'ROUNDED.json')
assert proof['map']==stock['maps/pathfinder.bsp'] and proof['models']==51
assert proof['tested']==dict(equal_hit=2087,equal_miss=1075,rounded_hit=2961,rounded_miss=1782)
assert proof['results']==dict(bytes=31620,sha256='fca5fe0c29d8fcd84d7fbf1aa76b5d3bcef8846cfa8b8ce07f44f6695eafa3b8')
assert proof['retail_radius_checks']==7905 and all(r['results']==proof['results'] for r in proof['server'].values())
geometry={};engine={k.lower():v for k,v in wolf.items()}
engine.update({k.lower():v for k,v in g.items() if k.lower() not in engine})
root=w/'candidate-src'
for k,v in read(w/'shape-inputs.json').items():
    assert pin((root/k).read_bytes())==engine[k.lower()]==v,k
for mode in ('shape','shape-asan'):
    folder=w/mode
    paths=list((folder/'deps').glob('*.json'))
    assert len(paths)==10
    files={}
    for path in paths:
        d=read(path)['Data']
        for k in [d['Source'],*d['Includes']]:
            p=Path(k).resolve()
            if p.is_relative_to(root):
                key=p.relative_to(root).as_posix().lower()
                assert pin(p.read_bytes())==engine[key]
            elif p.is_relative_to(w):
                key=p.relative_to(w).as_posix().lower()
                assert key in ('shape.c','shape_cm.c','contact.inc','state.inc')
            else:
                assert not p.is_relative_to(Path.cwd()),p
                continue
            files[key]=pin(p.read_bytes())
    assert len(files)==64 and 'src/qcommon/cm_trace.c'in files
    log=(folder/'compile.log').read_bytes()
    warnings=Counter(re.findall(r'warning (C\d+):',log.decode('latin1')))
    assert warnings=={'C4101':7,'C4244':1} and b'error 'not in log
    geometry[mode]=dict(dependencies=aggregate(files),local_files=len(files),units=len(paths),
        warnings=warnings,binary=pin((folder/'test.exe').read_bytes()),compile=pin(log),answers=proof['results'])
assert geometry['shape']['dependencies']==geometry['shape-asan']['dependencies']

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
    assert len(items)==13,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:
            relative=k.split('/candidate-src/')[1]
            assert g.get(relative,wolf.get(relative))==v,k
    expected=set('g_cod1_contact_damage.inc g_cod1_actor_map_touch.inc gsc_vm_map_touch.inc g_trigger.c state9_result.h cm_trace.c touch.inc trigger.c touch_cm.c trigger-state.inc contact.inc g_cod1_actor_threat_update.inc current.inc g_cod1_actor_point_sight.inc sv_cod1_point_sight.inc cm_cod1_point_sight.h cm_cod1_path_world_sight.inc v59_point_sight.h v59_narrow.c v59_query.c native.c point-dispatch.inc geometry.c world-body.inc world-map.inc world-method.inc sv_cod1_model_collision.h world.c sv_cod1_dobj_pool.h cod1_dobj_topology.h gsc_vm_map_attachment.inc gsc_session_map_attachment.inc g_cod1_actor_map_attachment.inc g_cod1_map_controller_attachment.inc gsc_vm_r243_controller_driver.inc gsc_vm_map_step.inc gsc_vm_entity_methods.inc gsc_session_actor_bootstrap.inc g_cod1_actor_map_step_types.inc g_cod1_actor_script_fields.inc g_cod1_actor_controller_animation.inc g_cod1_actor_map_step.inc g_cod1_map_controller_step.inc g_cod1_actor_controller_animation.inc g_cod1_actor_map_record.inc gsc_vm_map_main.inc gsc_session_map_main.inc g_cod1_map_controller_start.inc gsc_vm_map_step.inc gsc_session_map_step.inc g_cod1_map_controller_step.inc g_cod1_actor_map_step.inc g_cod1_actor_map_step_types.inc gsc_vm_map_update.inc gsc_session_map_update.inc g_cod1_map_controller_update.inc g_cod1_actor_map_update.inc g_cod1_actor_map_finish.inc g_cod1_actor_map_finish_commit.inc g_cod1_actor_map_record_link.inc g_cod1_contact_world.h g_cod1_contact_world.inc g_cod1_actor_map_perception.inc g_cod1_actor_map_sight_pose.inc gsc_vm_map_attachment.inc gsc_session_map_attachment.inc g_cod1_actor_map_attachment.inc g_cod1_map_controller_attachment.inc gsc_vm_entity_entry.inc g_cod1_actor_scripted_record.inc gsc_vm_map_controller.inc gsc_session_map_controller_begin.inc gsc_session_map_controller_scope.inc gsc_session_map_controller_select.inc g_cod1_map_controller_select.inc g_cod1_actor_map_select.inc g_cod1_map_controller_frame.inc g_cod1_actor_map_ready.inc g_cod1_map_controller_bind.inc g_cod1_map_clock.h g_cod1_map_clock_driver.inc g_cod1_actor_map_clock.inc driver.inc probe.c map.c row.c g_spawn.c support.inc bridge.inc select.inc admit.inc filesystem.inc gsc_session.c gsc_fixture.c gsc_session_r237_frame_buckets.inc gsc_session_r243_controller.inc gsc_session_map_scripted_pair.inc gsc_vm_r243_controller_driver.inc g_cod1_entity_host.c g_cod1_actor_placed_init.inc g_cod1_actor_scripted_prefix.inc g_cod1_actor_scripted_controller.inc g_cod1_actor_bootstrap_host.inc g_cod1_actor_face_frame.inc g_cod1_turret_host.inc cod1_xanim_commands.h cod1_xanim_instance.h'.split())
    missing=expected-{Path(k).name for k in local}
    assert not missing,missing
    log=b'\n'.join((folder/(s+'.log')).read_bytes() for s in ('native','geometry','collision','world','vm','compile'))
    assert not any(b in log for b in (b'error C',b'error LNK',b'error D',b'C4013',b'C4098'))
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert log.count(b'warning C')==sum(counts.values())
    assert counts==previous_proof['components'][name]['by_code'],counts
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()))
    assert len(result['objects'])==13
    output=text(w/(name+'.txt'))
    assert output.rstrip().endswith('PASS 485') and 'AddressSanitizer' not in output
    assert output.count('end wide=')==485
    assert len(re.findall(r'^vm=[01] case=2 constructed=1 hooks=1 entries=1 init=1 returned=1 checks=1 accepted=1 invokes=1 injected=0 rc=1 state=3 reason=$',output,re.M))==485
    data[name]=read(w/(name+'-clips.json'))
    assert data[name]['cases']==485
    before,tail=output.split('controller trigger begin\n')
    original=event_text(625,name+'.txt')
    assert before+'PASS 289\n'==original
    assert pin(original.encode())==previous_proof['components'][name]['output']
    assert previous_proof['observed']['vm_frames']==3644
    current=data[name];models=current['sight']
    regs=current['registrations']
    assert models['trials']==195 and len(models['counts'])==195
    assert dict(current,cases=289)==previous(625,name+'-clips.json')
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
    good,bad=tail.split('controller denial begin\n')
    accepted=good.split('vm=')
    denied=bad.split('vm=')
    assert len(accepted)==161 and len(denied)==37
    seen=Counter()
    for i,b in enumerate(accepted[1:]):
        order=(914,918,927,919,928)
        choice=i//40+1
        k=(i//5)%8
        clip=order[i%5]
        start=17150 if k&4 else 1200
        assert b.startswith(str(k&1)+' case=2 ')
        width=int(bool(k&2))
        step0=1+int(bool(k&4))
        assert b.count('map placed=1 ')==step0 and b.count('next clip=')==1
        assert f'map placed=1 wide={width} ordinal={clip} tick={step0} ' in b
        witness=re.findall(r'^capsule test=(\d+) call=(\d+) tick=(\d+) .* solid=(\d+)$',b,re.M)
        trace=re.findall(r'^brush contact=(\d+) step=(\d+) shape=(\d+) received=(\d+) result=(\d+) offers=(\d+) denied=(\d+) visits=(\d+)$',b,re.M)
        hit=int(choice!=2);awake=int(choice in (1,4))
        assert [[int(x) for x in row]for row in witness]==[[choice,j,start+50*(j-1),hit]for j in (1,2)]
        assert [[int(x) for x in row]for row in trace]==[
            [choice,j,j*hit,2*awake*(j-1),5 if hit else 3,j*hit,12*j*hit,24*j*hit]for j in (1,2)]
        assert re.findall('^touch script=.*$',b,re.M)==[
            f'touch script={side}_ok tick={start+50} index={j}'for j,side in enumerate(('actor','brush'),1)]*awake
        assert f'next clip={clip} rc=2 state=3 attempt=1 ' in b
        assert b.count('physical boxes=1 areas=2 checksum=0')==1
        seen.update(positive=1,frames=step0+1,checks=2,hits=2*hit,misses=2-2*hit,pairs=2*hit,
          observed=2*awake,unused=2*hit-awake,rejections=24*hit,visits=48*hit)
    for i,b in enumerate(denied[1:]):
        n=i//2+1
        assert b.startswith(str(i&1)+' case=2 ')
        assert b.count('map placed=1 ')==1+(i&1)
        assert not any(token in b for token in ('next clip=','touch script=','brush contact='))
        assert 'select ordinal=914 result=0 state=5 ' in b
        hit=int(n not in (13,14))
        auth=int(n>=15)
        pair=int(n in (15,16))
        changed=int(n in (12,15,17))
        visits=24 if pair else 3 if auth else 0
        assert f'fault touch={n} shape={hit} areas={1+pair} auth={auth} denied={12*auth} returned={pair} visits={visits} replaced={changed}\n' in b
        seen.update(negative=1,frames=1+(i&1),negative_checks=hit,
          interrupted=auth-pair,post=pair,replacements=changed,rejections=12*auth,visits=visits)
    assert seen==dict(positive=160,frames=454,checks=320,hits=240,misses=80,pairs=240,observed=160,unused=160,
      negative=36,negative_checks=32,interrupted=4,post=4,replacements=6,rejections=2976,visits=5868),seen
    frames=3644+seen['frames']
    logs[name]=output
    result.update(output=pin(output.encode()),calls=485,vm_frames=frames,prior=pin(original.encode()),contacts=pin(tail.encode()))
    cases[name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
assert logs['plain']==logs['asan'] and data['plain']==data['asan']
assert cases['plain']['inputs']==cases['asan']['inputs']
summary=dict(experiment='E0630',base='E0627',live_origin='E0628',source=source,abi=record['abi'],protocol=record['protocol'],
    artifacts=record['artifacts'],components=cases,game_inputs=aggregate(g),game=record,reference=stock,
    fixture_objects=aggregate(read(w/'objects.json')),base_rebuild=record['base_rebuild'],geometry=geometry,rounded=proof,
    observed=dict(owners=['placed'],sessions_per_binary=485,vm_frames=frames,prior_sessions=289,prior_frames=3644,
      contacts=seen,clips_digest=pin((w/'plain-clips.json').read_bytes()),world_sources=world,
      live_attempt=False,live_game_clock_measured=False))
write(w/'BUILD_INPUTS.json',summary)
print('E0630 confirmed',data['plain']['cases'],frames,record['artifacts']['qagamex86.dll']['sha256'])
