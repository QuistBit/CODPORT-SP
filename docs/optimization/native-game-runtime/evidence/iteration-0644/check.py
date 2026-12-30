from pathlib import Path
import sys,json,runpy,hashlib,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0644').resolve()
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
for name in ["QUESTION.txt","prepare.py","edits.json","source.json","game.py","game.cmd","GAME.json","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","world-sources.json","probe.cmd","vfs.py","plain-prior.json","asan-prior.json","plain-vm.json","asan-vm.json","extend.py","stand.json","plain-clips.json","asan-clips.json","plain.txt","check.py"]:
    assert '\n'.join(x.rstrip() for x in text(w/name).rstrip().splitlines())=='\n'.join(x.rstrip() for x in text(where/name).rstrip().splitlines()),name
prepared=runpy.run_path(str(where/'prepare.py'),run_name='verify')
pin=prepared['pin']
aggregate=prepared['aggregate']
fixture=runpy.run_path(str(where/'fixture.py'),run_name='verify')
build=runpy.run_path(str(where/'game.py'),run_name='verify')
record=build['record'];replay=build['replay']
source=read(w/'source.json')
previous_proof=previous(641,'BUILD_INPUTS.json')
assert previous_proof['source']['after']==source['before']
assert record['base']=='E0643' and record['abi']==[86,61] and record['protocol']==61
assert len(fixture['objs'])==len(read(w/'objects.json'))==55
assert build['reused'].items()>=read(w/'objects.json').items()
assert record['linked_old_objects']==59 and set(record['rebuilt'])=={'g_cod1_entity_host.obj'}
assert set(record['compiled'])==set(record['uses']) and not record['new_consumer']
assert set().union(*record['uses'].values())==set(source['changes'])
assert len(replay['targets'])==7 and sum(t['tu'] for t in replay['targets'].values())==299
assert record['artifacts']['qagamex86.dll']==pin((w/'game-fields/bin/qagamex86.dll').read_bytes())
assert {k:v for k,v in record['artifacts'].items()if k!='qagamex86.dll'}=={k:v for k,v in replay['artifacts'].items()if k!='qagamex86.dll'}
g=read(w/'game-inputs.json')
wolf=read(w/'wolf-inputs.json')
assert record['revision_aware_inputs']==aggregate(g)
assert replay['targets']['wolf']['revision_aware_inputs']==aggregate(wolf)
assert len(g)==1117 and len(wolf)==304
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
    assert pin((build['prior_base']['baseline']/k).read_bytes())==v
original_components=previous(628,'BUILD_INPUTS.json')
assert original_components['observed']['world_sources']==world
for k,f in ((628,'current.inc'),(628,'touch.inc')):
    assert event_text(k,f).strip()==text(w/f).strip()
runpy.run_path(str(where/'extend.py'),run_name='verify')
origin=w.parent/'iteration-0641'
stock_game=read(origin/'game-inputs.json')
assert aggregate(stock_game)==previous_proof['game_inputs']
assert set(stock_game)==set(g) and {k for k in g if g[k]!=stock_game.get(k)}==set(source['changes'])
assert len(source['changes'])==2 and 'src/game/g_cod1_node_path_goal.h' in set(g)
assert set(record['new_consumer'].values())==set(g)-set(stock_game)
for k in source['changes']:
    assert pin((w/'candidate-src'/k).read_bytes())==g[k]
for k in ['game','botlib','cgame','renderer','splines','ui','wolf']:
    if k!='game':
        assert read(w/(k+'-inputs.json'))==read(origin/(k+'-inputs.json'))
for name,steps in read(w/'edits.json')['edits'].items():
    for _,code in steps:
        assert not any(term in code for term in ('pathfinder','Pathfinder','24700','1007','996','178','912','0x20000','"end"','TrainingJumperExitNode('))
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


unchanged={}
for mode in ('plain','asan'):
    prior=read(w/(mode+'-prior.json'))
    assert prior['files']==98 and prior['units']==len(prior['objects'])==8
    assert prior['objects'].items()<=original_components['components'][mode]['objects'].items()
    vm=read(w/(mode+'-vm.json'))
    assert vm['files']==348 and set(vm['objects'])=={'gsc_session.obj','gsc_fixture.obj'}
    unchanged[mode]=dict(support=prior,vm=vm)
assert unchanged['plain']['vm']['inputs']==unchanged['asan']['vm']['inputs']
def checkcase(name,log):
    count=48
    assert 'Assertion failed' not in log and 'AddressSanitizer' not in log
    assert log.endswith(f'PASS {count} goals\ndriver exit 0\nstep coverage 1 268\n')
    parts=log.split('test case=')
    assert not parts.pop(0) and len(parts)==count
    stats=Counter()
    for pos,body in enumerate(parts):
        n,k=divmod(pos,2)
        fault=max(0,n-11)
        clip=927 if n==5 else 912
        variant=5 if (k+n)&1 else 7
        first=f'{n} vm={k} wide={(k+n//2)&1} variant={variant} fault={fault} trial={3 if n==5 else 6}'
        assert body.splitlines()[0]==first
        assert body.count('vm='+str(k)+' case=2 constructed=1 hooks=1 entries=1 init=1 returned=1 checks=1 accepted=1 invokes=1 injected=0 rc=1 state=3 reason=\n')==1
        stats['vm'+str(k)]+=1
        assert body.count("end wide=")==body.count("counts before close case=")==1
        notes=re.findall(r'^end branch=0 at=(\d+) payload=(.+?) woken=(\d+) ok=1$',body,re.M)
        assert sum(int(x[2]) for x in notes)==1
        wake,=[x for x in notes if int(x[2])]
        assert wake[1]==('step' if n==1 else 'end')
        stats['notes']+=len(notes)
        stats['wakes']+=1
        command=re.findall(r'^node commit=(\d+) id=(\d+) changed=(\d+) raw=([-0-9,]+) near=(\d+) now=(\d+)$',body,re.M)
        assert len(command)==body.count('node commit=')
        expected_ids=[] if n==2 else [1] if n==3 else [1,1] if n==4 else [0,2] if n==6 else [0,1]
        assert [int(r[1]) for r in command]==expected_ids,(n,k,command)
        for j,(num,idx,changed,raw,near,now) in enumerate(command,1):
            assert int(num)==j and int(changed)==int(not(n==4 and j==2)) and int(near)==int(not(n==5 and j==2))
            assert raw==('256,-32,9' if idx=='1' else '32,7,11')
            assert now==wake[0] and int(now)>=(1150 if variant==5 else 17050)
            stats['command_returns']+=1
            if idx=='2':stats['non_pathnode_unchanged']+=1
            else:stats['ordinary']+=1
        ranges=re.findall(r'^range row=(\d+) id=(\d+) assigned=(\d+) nearby=(\d+)$',body,re.M)
        assert len(ranges)==body.count('range row=')
        if not n:
            assert body.count('atomic rejected=24 ranges=9 repeated=8\n')==1
            assert [tuple(map(int,r)) for r in ranges]==[(j,1 if j<7 else j-4,2 if j<8 else 3,v)
                for j,v in enumerate([1,0,0,1,0,1,0,1,0])]
            stats['rejected_commands']+=24
            stats['controlled_ranges']+=9
            stats['controlled_repeats']+=8
        else:assert not ranges and 'atomic rejected' not in body
        assigned=re.findall(r'^goal assigned=(\d+) changed=(\d+) node=(\d+) at=(\d+) clip=(\d+) phase=(\S+)$',body,re.M)
        if n==2:assert not assigned
        elif fault!=11:
            (amount,changed,node,tick,resource,phase),=assigned
            assert (int(amount),int(changed),int(node),int(resource))==(1 if n==3 else 2,int(n!=4),2 if n==6 else 1,clip)
            if n==1:assert int(tick)==12 and abs(float(phase)-0.15)<1e-6
            else:assert float(phase)==1 and (clip!=912 or int(tick)==81)
            stats['assignments']+=int(amount)
        closed=n<6
        if n<12 and not closed:
            assert f'goal refusal case={n} ' in body
            assert 'select=0 update=0 status=0 state=5' in body
            assert 'controller select prefix refused:' in body
            stats['refused_select']+=1
        if closed:
            assert body.count("closed n=")==1
            state,=re.findall(r'^preserved assignment=(\d+) final=(\d+) checks=(\d+) denied=(\d+) selection=(\d+) task=(\d+) receipt=(\d+)$',body,re.M)
            amount,node,checks,denied,selection,task,receipt=map(int,state)
            assert amount==(0 if n==2 else 1 if n==3 else 2) and node==(n!=2)
            assert denied==42*checks and selection==1 and task and receipt
            assert f'selection={selection} task={task} receipt={receipt} result=' in body
            stats['closed']+=1
            stats['preserved']+=int(n!=2)
            stats['domain_checks']+=checks
            stats['denied_variants']+=denied
            if n==1:stats['early_goal']+=1
            if n==4:stats['same_assignment_twice']+=1
        if fault in range(1,11):
            assert f'end-refusal fault={fault} ' in body and 'refused=0 state=5' in body
            stats['refused_update' if fault<=4 else 'refused_release']+=1
        if fault in (11,12):
            assert f'end-reuse fault={fault} ' in body and 'woken=1 calls=0' in body
            stats['reuse']+=1
        assert body.count("end-reuse fault=")+body.count("end-refusal fault=")+body.count("goal refusal case=")+body.count("closed n=")==1
    return dict(stats)
for name in ('plain','asan'):
    mode='asan' if name=='asan' else 'plain'
    folder=w/name
    files=list((folder/'deps').glob('*.json'))
    assert {q.name for q in files}=={'probe.c.json','map.c.json','row.c.json'}
    local=deps(files)
    bases={}
    for path,sig in local.items():
        if '/candidate-src/' not in path:continue
        parent,relative=path.split('/candidate-src/')
        assert parent=='iteration-0644'
        catalog=g
        assert catalog.get(relative,wolf.get(relative))==sig,relative
        bases[relative]=sig
    required={'g_cod1_entity_host.c','g_cod1_actor_script_fields.inc','g_cod1_actor_weapon_fields.inc','g_cod1_actor_map_record.inc',
        'g_cod1_actor_locomotion_resources.inc','bg_cod1_actor_move.h','g_cod1_actor_map_update.inc','g_cod1_actor_map_clock.inc',
        'g_cod1_actor_map_finish.inc','g_cod1_node_registry.inc','g_cod1_actor_goal.inc','g_cod1_actor_map_select.inc','g_cod1_actor_scripted_controller.inc','foley_state9_tail.inc','touch.inc','current.inc','admit.inc','bridge.inc','driver.inc'}
    assert required<={Path(k).name for k in local},required-{Path(k).name for k in local}
    added='src/game/g_cod1_node_path_goal.h'
    assert set(source['changes'])<=set(bases)
    assert all(any(Path(k).name==Path(added).name for k in read(folder/'deps'/(n+'.c.json'))['Data']['Includes']) for n in ('probe','row'))
    write(w/(name+'-inputs.json'),local)
    final=(folder/'compile.log').read_bytes()
    original=b''
    if name=='plain':
        original=(w/'recovery/versions/51576a44be8a715cb841796e23d7a547c90ec913c3e4012e6538f5e8287883fe').read_bytes()
        assert b'map.c)' not in original and b'map.c' in final and b'warning ' not in final
    raw=original+final
    assert not any(b in raw for b in (b'error C',b'error LNK',b'error D',b'C4013',b'C4098',b'C4477',b'warning LNK'))
    counts=dict(Counter(re.findall(r'warning (C\d+)',raw.decode('ascii','ignore'))))
    assert raw.count(b'warning C')==sum(counts.values())
    # A corrected stand can relink an already verified map/row. The
    # row.c warning is present only when row.c was recompiled in this step.
    expected=dict(C4102=2070,C4101=2,C4090=2,C4005=1,C5287=1,C4405=1)
    if name=='asan':expected.update(C4731=2,C5073=2)
    if b'row.c' in raw and counts.get('C4101')==3:
        assert b'g_cod1_actor_bootstrap_host.inc(720): warning C4101:' in raw
        expected['C4101']+=1
    assert counts==expected,(name,counts)
    output=text(w/(name+'.txt'))
    cases[name]=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=sum(counts.values()),compile=pin(final),original_log=pin(original),
          objects={p.name:pin(p.read_bytes())for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),
          output=pin(output.encode()),reused=unchanged[mode],step=checkcase(name,output))
    assert set(cases[name]['objects'])=={'probe.obj','map.obj','row.obj'}
    values=read(w/(name+'-clips.json'))
    assert values['cases']==48 and values['resources']==[] and values['reads']==values['unique']==269
    expected=previous(636,mode+'-clips.json')
    assert all(v==expected[k] for k,v in values.items() if k not in ('cases','sequence_per_run'))
    assert values['sequence_per_run']==[expected['unchanged']['sequence'] if j//2==5 else expected['sequence'] for j in range(values['cases'])]
    data[name]=values
    print(name,len(local),counts,cases[name]['step'])
assert data['plain']==data['asan']
assert cases['plain']['inputs']==cases['asan']['inputs']
assert cases['plain']['step']==cases['asan']['step']
assert cases['plain']['output']==cases['asan']['output']
stats=cases['plain']['step']
prior=previous_proof['components']['plain']['step']
assert prior==previous_proof['components']['asan']['step']
control=event_text(641,'plain.txt')
assert pin(control.encode())==previous_proof['components']['plain']['output']==previous_proof['components']['asan']['output']
assert pin(text(origin/'probe.c').encode())==read(w/'stand.json')['origin']['probe']
assert text(origin/'probe.c').count('assert(!memcmp(rawStart,cod1Sentients[lease.sentientIndex].rawGoal.position,12));')==2
def comparable(data):
    data=re.sub(r'^(node commit|range row|atomic rejected).+?\n','',data,flags=re.M)
    return re.sub(r'denied=\d+ selection=','denied=X selection=',data)
assert comparable(control)==comparable(text(w/'plain.txt'))
assert prior['denied_variants']==40*prior['domain_checks']==12640
assert stats['denied_variants']==42*stats['domain_checks']==13272
assert all(stats[k]==v for k,v in prior.items() if k!='denied_variants')
assert [stats[k]for k in ('command_returns','ordinary','non_pathnode_unchanged','rejected_commands','controlled_ranges','controlled_repeats')]==[90,88,2,48,18,16]
assert (stats['closed'],stats['preserved'],stats['refused_select'],stats['refused_update'],stats['refused_release'],stats['reuse'])==(12,10,12,8,12,4)
# Keep first-try compiler provenance for the two untouched objects.
# The installed map adapter changed only map.c. The executable and full
# run must be the final ones. A failed trial is never the control.
initial=w/'recovery/plain'
revised=w/'recovery/plain-clock'
assert read(initial/'result.json')['exit_code']!=0 and read(revised/'result.json')['exit_code']==0
for f in ('inputs','outputs'):
    for job in (initial,revised):
        assert pin((job/(f+'.json')).read_bytes())['sha256']==read(job/'result.json')[f]['sha256']
def entry(job,kind,k):
    src=read(job/(kind+'.json'))
    return src[(w/k).relative_to(Path.cwd()).as_posix()]
for k in ('probe','row'):
    src=entry(initial,'inputs',k+'.c')
    obj=entry(initial,'outputs','plain/'+k+'.obj')
    assert src==entry(revised,'inputs',k+'.c')==pin((w/(k+'.c')).read_bytes())
    assert obj==entry(revised,'inputs','plain/'+k+'.obj')==cases['plain']['objects'][k+'.obj']
assert entry(initial,'inputs','map.c')!=entry(revised,'inputs','map.c')==pin((w/'map.c').read_bytes())
assert entry(revised,'outputs','plain/test.exe')==cases['plain']['binary']
assert entry(revised,'outputs','plain.txt')==pin((w/'plain.txt').read_bytes())
assert entry(initial,'outputs','plain/compile.log')==cases['plain']['original_log']
steps=text(w/'map.c')
assert 'gsc_session_select_entity_goal(s)' in steps and 'gsc_session_select_map_actor_goal(s,error,sizeof(error))' in steps
assert all(t in text(w/'candidate-src/src/game/gsc_host/g_cod1_gsc_test.c') for t in
           ('gsc_session_select_entity_goal(gscTestSession)','gsc_session_select_map_actor_goal(gscTestSession,error,sizeof(error))'))
assert (w/'GAME.json').is_file() and sum(record['compiled_warnings'].values())==2077
summary=dict(experiment='E0646',base='E0643',live_origin='E0644',original_order='E0645',source=source,abi=record['abi'],protocol=record['protocol'],
    artifacts=record['artifacts'],components=cases,game_inputs=aggregate(g),game=record,reference=stock,
    fixture_objects=aggregate(read(w/'objects.json')),base_rebuild=record['base_rebuild'],
    observed=dict(owners=['placed'],sessions_per_binary=48,old_sessions=48,controller='current record with pathnode',
      event=stats,previous=prior,world_sources=world,clips_digest=pin((w/'plain-clips.json').read_bytes()),
      previous_comparable=pin(comparable(control).encode()),
      live_attempt=False,live_game_clock_measured=False))
write(w/'BUILD_INPUTS.json',summary)
print('E0646 confirmed',record['artifacts']['qagamex86.dll']['sha256'])
