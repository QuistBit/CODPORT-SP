from pathlib import Path
import sys,json,runpy,hashlib,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0620').resolve()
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
for name in ["QUESTION.txt","prepare.py","edits.json","gsc_vm_map_attachment.inc","gsc_session_map_attachment.inc","g_cod1_actor_map_attachment.inc","g_cod1_map_controller_attachment.inc","source.json","game.py","game.cmd","GAME.json","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","probe.c","map.c","row.c","world.c","world-sources.json","probe.cmd","vfs.py","plain-clips.json","asan-clips.json","plain.txt","asan.txt","check.py"]:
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
previous_proof=previous(619,'BUILD_INPUTS.json')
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
assert set(world)=={'src/server/'+n for n in ('sv_game.c','sv_world.c','sv_cod1_dobj.inc','sv_cod1_spatial.inc','sv_cod1_dobj_query.inc','sv_cod1_actor_model_apply.inc','sv_cod1_precache.inc')}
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
    expected=set('world-body.inc world-map.inc world-method.inc sv_cod1_model_collision.h world.c sv_cod1_dobj_pool.h cod1_dobj_topology.h gsc_vm_map_attachment.inc gsc_session_map_attachment.inc g_cod1_actor_map_attachment.inc g_cod1_map_controller_attachment.inc gsc_vm_r243_controller_driver.inc gsc_vm_map_step.inc gsc_vm_entity_methods.inc gsc_session_actor_bootstrap.inc g_cod1_actor_map_step_types.inc g_cod1_actor_script_fields.inc g_cod1_actor_controller_animation.inc g_cod1_actor_map_step.inc g_cod1_map_controller_step.inc g_cod1_actor_controller_animation.inc g_cod1_actor_map_record.inc gsc_vm_map_main.inc gsc_session_map_main.inc g_cod1_map_controller_start.inc gsc_vm_map_step.inc gsc_session_map_step.inc g_cod1_map_controller_step.inc g_cod1_actor_map_step.inc g_cod1_actor_map_step_types.inc gsc_vm_map_update.inc gsc_session_map_update.inc g_cod1_map_controller_update.inc g_cod1_actor_map_update.inc g_cod1_actor_map_finish.inc g_cod1_actor_map_finish_commit.inc g_cod1_actor_map_record_link.inc g_cod1_contact_world.h g_cod1_contact_world.inc g_cod1_actor_map_perception.inc g_cod1_actor_map_sight_pose.inc gsc_vm_map_attachment.inc gsc_session_map_attachment.inc g_cod1_actor_map_attachment.inc g_cod1_map_controller_attachment.inc gsc_vm_entity_entry.inc g_cod1_actor_scripted_record.inc gsc_vm_map_controller.inc gsc_session_map_controller_begin.inc gsc_session_map_controller_scope.inc gsc_session_map_controller_select.inc g_cod1_map_controller_select.inc g_cod1_actor_map_select.inc g_cod1_map_controller_frame.inc g_cod1_actor_map_ready.inc g_cod1_map_controller_bind.inc g_cod1_map_clock.h g_cod1_map_clock_driver.inc g_cod1_actor_map_clock.inc driver.inc probe.c map.c row.c g_spawn.c support.inc bridge.inc select.inc admit.inc filesystem.inc gsc_session.c gsc_fixture.c gsc_session_r237_frame_buckets.inc gsc_session_r243_controller.inc gsc_session_map_scripted_pair.inc gsc_vm_r243_controller_driver.inc g_cod1_entity_host.c g_cod1_actor_placed_init.inc g_cod1_actor_scripted_prefix.inc g_cod1_actor_scripted_controller.inc g_cod1_actor_bootstrap_host.inc g_cod1_actor_face_frame.inc g_cod1_turret_host.inc cod1_xanim_commands.h cod1_xanim_instance.h'.split())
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
    assert output.rstrip().endswith('PASS 209') and 'AddressSanitizer' not in output
    assert output.count('end wide=')==209
    assert len(re.findall(r'^vm=[01] case=2 constructed=1 hooks=1 entries=1 init=1 returned=1 checks=1 accepted=1 invokes=1 injected=0 rc=1 state=3 reason=$',output,re.M))==209
    data[name]=read(w/(name+'-clips.json'))
    assert data[name]['cases']==209
    complete_output=output
    output,methods=output.split('controller attachment begin\n')
    output+='PASS 165\n'
    assert output==event_text(618,'plain.txt')
    assert methods.endswith('PASS 209\n')
    model_blocks=methods.split('contacts records=')[1:]
    assert methods.count('contacts records=5 rejected=7 cases=20 accepted=3 boxes=18 areas=21 current=39 projected=1 edge=3 beyond=3\n')==44
    assert len(model_blocks)==44
    modes=[(0,k&1,(k>>1)&1,(k>>2)&1,leaf,2 if leaf==928 else 3)for k in range(8)for leaf in (918,919,928)]
    modes+=[(0,k>>1,k&1,k&1,928,1 if k<2 else 4)for k in range(4)]
    modes+=[(k+1,k&1,(k>>1)&1,(k>>2)&1,[918,919,928][k%3],3 if k==15 else 2)for k in range(16)]
    assert len(modes)==44
    model_frames=0
    method_heads={}
    registrations=[]
    for block,(fault,backend,width,late,leaf,kind) in zip(model_blocks,modes):
        model_frames+=1+late+int(not fault)
        assert f'vm={backend} case=2 ' in block and f'placed wide={width} variant={5+2*late} model=1 ' in block
        assert block.count('empty control\n')==late
        hand='none' if leaf==928 else 'left'
        part='0.0137333339' if leaf==918 else '0.0412000008'
        assert f'partial leaf={leaf} token=1 loop={int(leaf!=918)} count=2 expected=anim_gunhand = "{hand}" got=anim_gunhand = "{hand}" phase={part} cursor=1\n' in block
        before,after=block.split('partial leaf=')
        ready=[]if kind==1 else [(2,77),(3,78),(4,82),(5,86),(6,90)]
        issued={1:[(2,77),(1,73)],2:[(5,86)],3:[(5,86),(6,90)],4:[(1,73)]}[kind]
        if fault in (1,11,13):issued=[]
        if fault==16:issued=issued[:1]
        chain=ready+issued
        state,bones=chain[-1]
        assert before.count('apply=')==len(ready) and after.count('apply=')==len(issued)
        lines=[l for l in block.splitlines()if l.startswith('apply=')]
        assert lines==[f'apply={i} in={n} out={n} bones={b} serial={81+i} links=1'for i,(n,b)in enumerate(chain,1)]
        assert f'models={len(chain)} final={state} bones={bones} base=73 child=4 serial={81+len(chain)}\n' in block
        enters=1+int(kind in (1,3))
        exits=enters-int(fault in (1,11,12,13,16))
        denials=(20 if kind==4 else 21)*(enters+exits)
        assert f'attachment={kind} fault={fault} leaf={leaf} opened={enters} closed={exits} denied={denials} updates={int(not fault)} links={int(not fault)}\n'in block
        match=re.findall(r'^method=(\d+) phase=(\d+) args=(\d+) tag=(\S+) models=(\d+) attachments=(\d+) topology=(\d+) denials=(\d+)$',block,re.M)
        assert len(match)==enters+exits
        for j,(op,phase,argc,tag,n,parts,topology,denied) in enumerate(match):
            i=j//2
            op_expected=3 if kind==4 else 1 if fault==12 or (i==0 and kind==1)or(i==1 and kind==3)else 2
            assert (int(op),int(phase),int(argc))==(op_expected,j%2,0 if op_expected==3 else 2)
            assert tag==('-' if kind==4 else 'tag_weapon_left'if fault==11 else 'TAG_WEAPON_LEFT'if kind==3 and i else 'tag_weapon_right')
            processed=len(ready)+i+j%2
            assert int(n)==int(parts)+1==(chain[processed-1][0]if processed else 1)
            assert int(topology)==81+processed and int(denied)==(j+1)*(20 if kind==4 else 21)
        registers=[]if fault else [0,1]+(list(range(4,12))if kind in (2,3) else [])+([2,3]if kind==3 else [])
        registrations.append(registers)
        if fault:
            assert f'select ordinal={leaf} result=0 state=5 'in block and 'updated grant='not in block
            assert f'model refused={fault} edited={int(fault not in (11,12,13))} retired={int(fault==14)} parked={int(fault!=14)} steps=1 early={int(fault in (10,14))}\n' in block
            assert 'sight-trial=-1 current=144 boxes=0 masks=0' in block
            assert 'world links=0 position=0 angles=0 stale=0 outside=0 bounds=1 sectors=0 lost=0' in block
            if fault==11:assert 'failed to detach model' in block
            if fault==12:assert 'already attached to tag' in block
            if fault==15:assert 'actor method mutated borrowed input' in block
            continue
        assert f'select ordinal={leaf} result=2 state=3 actual=9 queue=0 source=4 serial=1 frame={1+late} record=1 why=\n'in block
        final_phase='0.0200000014'if leaf==918 else '0.0600000024'
        assert f'phase={final_phase} cursor=1 current=0.001 goal=1 rate=1 wake=1 partial={part} bytes=21\n'in block
        assert f'reference leaf={leaf} again=1 first=0.0343333334 last=0.0500000007 old=0\n'in block
        assert block.count('result=3 present=1')==2 and f'next clip={leaf} rc=2 state=3 attempt=1 select=1 start=0 step=0 update=1 'in block
        assert block.count(f'compare tree=6 retained=6 leaves=1 missing={leaf} bones={bones} slot=32\n')==2
        assert 'sight-trial=-1 current=144 boxes=2 masks=4' in block
        assert 'world links=2 position=2 angles=2 stale=2 outside=0 bounds=3 sectors=0 lost=2' in block
        for step in (0,1):
            stamp=(17150 if late else 1200)+step*50
            hit=re.search(fr'^vision=-1 step={step} leaf={leaf} sentient=1 seen=0 stamp={stamp} raw=0 enemy=0 deadline=0 timer=\d+ fog={2+step*2} read={len(registers)} (.+)$',block,re.M)
            assert hit and method_heads.setdefault((leaf,step),hit[1])==hit[1]
    assert len(method_heads)==len(set(method_heads.values()))==6 and model_frames==94
    assert sum(map(int,re.findall(r'^attachment=.+ denied=(\d+)',methods,re.M)))==2537
    assert len(re.findall(r'^apply=',methods,re.M))==269
    output,loops=output.split('controller loop begin\n')
    assert loops.endswith('PASS 165\n')
    original=event_text(616,'plain.txt')
    rest=re.sub(r'^partial leaf=.+\n','',output,flags=re.M)+'PASS 134\n'
    assert rest==original
    prior=event_text(618,'before.txt')
    assert prior.startswith('controller loop begin\n') and prior.endswith('PASS 31\n')
    baseline=prior.split('controller loop begin\n',1)[1]
    assert baseline.count('normal controller prefix refused:')==12
    assert baseline.count('actual phase6 animation service refused:')==3
    assert baseline.count('actual=0 open=1 up=')==12
    assert loops==baseline.replace('normal controller prefix refused:','actual phase6 animation service refused:').replace('actual=0 open=1 up=','actual=1 open=1 up=').replace('PASS 31\n','PASS 165\n')
    assert loops.count('phase6 animation service refused:')==15
    assert loops.count('contacts records=5 rejected=7 cases=20 accepted=3 boxes=18 areas=21 current=39 projected=1 edge=3 beyond=3\n')==31
    assert loops.count('world links=2 position=2 angles=2 stale=2 outside=0 bounds=3 sectors=0 lost=2\n')==16
    assert loops.count('world links=0 position=0 angles=0 stale=0 outside=0 bounds=1 sectors=0 lost=0\n')==15
    seen_loops={}
    plan_loops=[(0,vm,width,late,n)for vm in range(2) for width in range(2)for late in range(2)for n in (919,928)]
    plan_loops+=[(k,(k+j)&1,(k>>1)&1,int(bool((k+j)&2)),n)for k in range(1,6)for j,n in enumerate((918,919,928))]
    blocks=loops.split('contacts records=')[1:]
    assert len(blocks)==len(plan_loops)==31
    frame_loops=0
    for block,(fault,backend,width,late,leaf) in zip(blocks,plan_loops):
        frame_loops+=1+late+int(not fault)
        assert f'vm={backend} case=2 'in block and f'placed wide={width} variant={5+2*late} model=1 'in block
        assert block.count('empty control\n')==late
        hand='none' if leaf==928 else 'left'
        part='0.0137333339' if leaf==918 else '0.0412000008'
        assert f'partial leaf={leaf} token=1 loop={int(leaf!=918)} count=2 expected=anim_gunhand = "{hand}" got=anim_gunhand = "{hand}" phase={part} cursor=1\n' in block
        if fault:
            assert f'interrupted fault={fault} leaf={leaf} wakes=1 partial={part} actual=1 open={int(fault!=5)} up=0 links=0 reused={int(fault==5)}\n' in block
            assert 'sight-trial=-1 current=144 boxes=0 masks=0' in block and 'updated grant='not in block
            continue
        assert f'phase6 leaf={leaf} admits=1 permits=83 blocked=15 open=0 done=1 count=0 r=6 tree=3 phase=0.0600000024 cursor=1 current=0.001 goal=1 rate=1 wake=1 partial={part} bytes=21\n'in block
        assert f'reference leaf={leaf} again=1 first=0.0343333334 last=0.0500000007 old=0\n' in block
        assert 'sight-trial=-1 current=144 boxes=2 masks=4' in block and block.count('result=3 present=1')==2
        assert block.count(f'compare tree=6 retained=6 leaves=1 missing={leaf} bones=73 slot=32\n')==2
        for step in (0,1):
            stamp=(17150 if late else 1200)+step*50
            hit=re.search(fr'^vision=-1 step={step} leaf={leaf} sentient=1 seen=0 stamp={stamp} raw=0 enemy=0 deadline=0 timer=\d+ fog={2+step*2} read=2 (.+)$',block,re.M)
            assert hit and seen_loops.setdefault((leaf,step),hit[1])==hit[1]
    assert len(seen_loops)==len(set(seen_loops.values()))==4 and frame_loops==63
    output,vis_output=output.split('controller sight begin\n')
    assert vis_output.count('end wide=')==40 and vis_output.count('contacts records=5 rejected=7 cases=20 accepted=3 boxes=18 areas=21 current=39 projected=1 edge=3 beyond=3\n')==40
    trials=list(range(-1,-13,-1))+list(range(1,29))
    vis_matches=re.findall(r'^vision=(-?\d+) step=(\d+) leaf=(\d+) sentient=(\d+) seen=(\d+) stamp=(\d+) raw=(\d+) enemy=(\d+) deadline=(\d+) timer=(\d+) fog=(\d+) read=(\d+) head=([0-9a-f]{8},[0-9a-f]{8},[0-9a-f]{8}) axis=([0-9a-f]{8},[0-9a-f]{8})$',vis_output,re.M)
    expect_vis=[];accepted_vis=[];frames_vis=0
    reads_vis=[];expected_slot=[]
    for number in trials:
        positive=number<0
        k=abs(number)-1
        leaf=(914,918,927)[k%3] if positive else 914
        team=1+(k%2 if positive else 0)
        late=positive and k//3%2==1
        seen=int(number<=-7)
        selected=int(-10<=number<=-7)
        calls=2-selected if positive else 0
        frames_vis+=1+late+int(calls==2)
        reads=2 if positive or number in (21,22,23,27) else 1
        reads_vis.append(reads)
        expected_slot.append((number,calls,2*calls))
        for second in range(max(1,calls)):
            now=(17150 if late else 1200)+50*second
            timer=now+500 if number==-10 else 19050 if late else 3150
            fog=(2+second*2 if positive else 1 if number==21 else 2 if number in (22,27) else 0)
            expect_vis.append((number,second,leaf,team,seen,now if positive else 0,4660*seen,selected,(now+1000)*selected,timer,fog,reads))
            if positive:accepted_vis.append((leaf,second))
    assert [tuple(map(int,z[:-2])) for z in vis_matches]==expect_vis
    assert len(vis_matches)==48 and frames_vis==54
    heads={}
    for z in vis_matches:
        key=tuple(map(int,(z[2],z[1])))
        fields=z[-2]+','+z[-1]
        if int(z[0])>0:assert fields==','.join(['00000000']*5)
        else:
            assert heads.setdefault(key,fields)==fields
            assert '00000000' not in fields
    assert len(heads)==len(set(heads.values()))==6
    assert [int(z)for z in re.findall(r'^compare tree=6 retained=6 leaves=1 missing=(\d+) bones=73 slot=32$',vis_output,re.M)]==[p[0]for p in accepted_vis]
    assert [tuple(map(int,z))for z in re.findall(r'^sight-trial=(-?\d+) current=144 boxes=(\d+) masks=(\d+)$',vis_output,re.M)]==expected_slot
    assert vis_output.count('reused slot=0 generation=10 sentient=2 old=1 fresh=1\n')==1
    assert vis_output.count('world links=1 position=1 angles=1 stale=1 outside=0 bounds=2 sectors=0 lost=1\n')==32
    assert vis_output.count('world links=2 position=2 angles=2 stale=2 outside=0 bounds=3 sectors=0 lost=2\n')==8
    vis_errors=re.findall(r'^select ordinal=914 result=0 state=5 actual=9 queue=0 source=4 serial=1 frame=1 record=1 why=line 0: normal controller prefix refused: spawn native6A2B0 (.+)'+r': observer=144 target=0 index=1 now=1200$',vis_output,re.M)
    assert vis_errors==['head']*20+['fog','changed owner','ENGINE point sight raw result required','head','head','head','changed owner','head']
    assert vis_output.count('updated grant=1 reads=135 blocked=14 rc=2 session=3 ready=1 first=1')==12
    assert vis_output.count('start=0 step=0 update=1 read=99 changed=0 selection=1')==8
    assert vis_output.count('task=')==20 and vis_output.count('result=3 present=1')==20
    output,contact_extra=output.split('controller contacts begin\n')
    assert output.count('end wide=')==86 and contact_extra.count('end wide=')==8
    contact_rejected=[tuple(map(int,z))for z in re.findall(r'^contact-refusal=(\d+) leaf=914 boxes=1 areas=(\d+) pose=1 link=2$',contact_extra,re.M)]
    assert contact_rejected==[(2,1),(3,1),(4,1),(5,2),(6,2),(7,1),(8,0),(9,0)]
    assert len(re.findall(r'^select ordinal=914 result=0 state=5 actual=9 queue=0 source=4 serial=1 frame=1 record=1 why=line 0: normal controller prefix refused:\s*$',contact_extra,re.M))==8
    assert contact_extra.count('world links=1 position=1 angles=1 stale=1 outside=0 bounds=2 sectors=0 lost=1\n')==8
    assert contact_extra.count('observed links=0 position=0 angles=0 unchanged=0\n')==8
    assert len(re.findall(r'^map placed=1 wide=[01] ordinal=914 tick=1 delta=50 command=1 actual=4 future=9 ready=1 faceDelta=50 ',contact_extra,re.M))==8
    assert output.count('contacts records=5 rejected=7 cases=20 accepted=3 boxes=18 areas=21 current=39 projected=1 edge=3 beyond=3\n')==24
    cover=[tuple(map(int,z))for z in re.findall(r'^empty coverage=(\d+) maskcalls=(\d+) neighbor=(\d+)$',output,re.M)]
    assert Counter(cover)=={(201,402,3):8,(51,102,3):16}
    assert [sum(z[j]for z in cover)for j in range(3)]==[2424,4848,72]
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
    poses=re.findall(r'^updated grant=1 reads=52 blocked=14 rc=2 session=3 ready=1 first=1 changed=1 selection=1 task=(\d+) receipt=(\d+) result=3 present=1 now=(\d+) age=(\d+) revision=2 actor=(\S+) entity=(\S+)$',output,re.M)
    assert len(poses)==36 and output.count('physical boxes=1 areas=2 checksum=0\n')==36
    later=re.findall(r'^next clip=(\d+) rc=2 state=3 attempt=1 select=1 start=0 step=0 update=1 read=52 changed=0 selection=1 task=(\d+) receipt=(\d+) result=3 present=1 now=(\d+) revision=3 error=$',output,re.M)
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
    finishing=re.findall(r'^long clip=(\d+) step=(\d+) phase=1 prior=(\S+) time=(\d+) signals=(\d+) wakes=(\d+) payload=end changes=1 tree=1 name=0 available=1 rc=2 select=1 start=0 stepCall=0 update=1 read=58 blocked=14 result=3 now=0 error=$',output,re.M)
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
    first_clips=previous(614,'BUILD_INPUTS.json')['observed']['clips']
    models=data[name]['sight']
    cur=data[name]
    assert dict(cur['prior'],cases=94)==first_clips
    assert (cur['cases'],cur['reads'],cur['unique'],cur['bytes'])==(209,268,268,1491211)
    assert cur['sequence']=='c3e101b2d5d19dd79b199e3d23283f10fec6a0e91f3d6d65449b80a34ece4f3b'
    assert models['trials']==115 and models['counts']==reads_vis+[2]*16+[0]*15+list(map(len,registrations))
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
        assert cur['registrations']==[[inputs[i]for i in indices]for indices in registrations]
        assert all(method_heads[k]==v for k,v in seen_loops.items())
    output=complete_output
    frames+=len(contact_rejected)+frames_vis
    assert frames==3219
    frames+=frame_loops
    assert frames==3282
    frames+=model_frames
    assert frames==3376
    logs[name]=output
    result.update(output=pin(output.encode()),calls=209,closed_frames=frames,with_queue=201,without_queue=92)
    cases[name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
assert logs['plain']==logs['asan'] and data['plain']==data['asan']
assert cases['plain']['inputs']==cases['asan']['inputs']
summary=dict(experiment='E0622',base='E0620',diagnostic_parent='E0621',source=source,abi=record['abi'],protocol=record['protocol'],
    artifacts=record['artifacts'],components=cases,game_inputs=aggregate(g),game=record,reference=stock,
    reused_objects=aggregate(read(w/'objects.json')),base_rebuild=record['base_rebuild'],
    observed=dict(clips=data['plain'],owners=['placed'],sessions_per_binary=209,
      scripted_queued=201,controls=8,vm_frames=frames,before=4,actual_state=9,returned_state=4,
      empty_steps=92,records=193,start_invalidations=8,absent_model=8,phase6_grants=185,
      step_invalidations=8,interrupted_on_wake=31,phase6_completed=146,initial_partial_and_resume=62,initial_listener_wakes=93,
      update_refused=8,first_visit=92,second_visit=88,second_start=0,second_step=0,
      natural_sequences=24,poses_in_natural_sequences=2424,natural_clears=24,natural_frees=24,
      post_step2_deliveries=sum(z[3]for z in closing),post_step2_woken=sum(z[4]for z in closing),
      post_step2_yields=sum(z[5]for z in closing),resume4_held=24,
      registration_drift=4,stale_rejected=6,allocation_reuse=2,
      last_pose_ticks=[201,51,51],release_ticks=[202,52,52],leaves=[914,918,919,927,928],
      server_requests=422,engine_links=417,engine_refused=5,game_after_link_refused=5,
      retained_links=376,unchanged_visits=2787,sector_changes=8,edge_checks=417,world_sources=world,
      coverage=dict(records=5,rejected_records=7,runs=139,cases=2780,accepted=417,
        team_edge=417,projected_damage=139,box_checks=2502,native_calls=2919,receipts=5421,
        completed_empty=2532,mask_calls=5064,linked_neighbor_in_long_runs=72,controller_refusals=8),
      vision=dict(frames=54,controllers=40,continued=8,refused=28,selected=4,
        head_visits=20,sparse_comparisons=20,distinct_samples=len(heads),
        fog_independent_positive=0,threshold_zero=8,attacker_updates=4,timer_advanced=1,
        held_point_queries=1,slot_reused=1,enemy_filtered=4,alias_head_slot=32,
        approved_by_case=[[n,i,h]for (n,i),h in sorted(heads.items())]),
      wake=dict(baseline=pin(prior.encode()),observed=pin(loops.encode()),late_before=12,late_after=0,
        retired=3,completed=16,rejected=15,partial=31,callback_frames=63,
        ordinary_vision=32,distinct_samples=len(seen_loops),native_queries=64,initial_wakes=31),
      attachments=dict(cases=44,completed=28,negative=16,parked=15,retired=1,frames=model_frames,
          methods_entered=63,post_method_checks_passed=58,
          control_denials=2537,server_publishes=269,setup=210,publications_during_listener=59,
          links_from_model_changes=0,links_from_pose=56,head_checks=56,distinct_heads=len(method_heads),
          moved_left=16,detached=8,round_trip=2,detached_all=2,
          registration_cases=len(registrations),engine_reads=528,game_reads=280,prior_output=pin(event_text(618,'plain.txt').encode())),
      live_attempt=False,live_game_clock_measured=False))
write(w/'BUILD_INPUTS.json',summary)
print('E0622 confirmed',data['plain']['cases'],frames,record['artifacts']['qagamex86.dll']['sha256'])
