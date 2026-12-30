from pathlib import Path
import sys,json,runpy,hashlib,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0634').resolve()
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
for name in ["QUESTION.txt","CONTACT.json","original.py","prepare.py","edits.json","g_cod1_contact_item.inc","source.json","game.py","game.cmd","GAME.json","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","map.c","world-sources.json","probe.cmd","vfs.py","plain-prior.json","asan-prior.json","plain-clips.json","asan-clips.json","items_fixture.py","items.cmd","item_probe.c","item.c","context.c","trigger.c","stock.json","selected.json","stock.txt","selected.txt","checked.txt","tag_setup.py","named.c","named.cmd","tagged.txt","tagsafe.txt","check.py"]:
    assert '\n'.join(x.rstrip() for x in text(w/name).rstrip().splitlines())=='\n'.join(x.rstrip() for x in text(where/name).rstrip().splitlines()),name
prepared=runpy.run_path(str(where/'prepare.py'),run_name='verify')
pin=prepared['pin']
aggregate=prepared['aggregate']
fixture=runpy.run_path(str(where/'fixture.py'),run_name='verify')
build=runpy.run_path(str(where/'game.py'),run_name='verify')
record=build['record'];complete=build['complete'];replay=build['replay']
source=read(w/'source.json')
previous_proof=previous(632,'BUILD_INPUTS.json')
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
assert len(g)==1115 and len(wolf)==304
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
assert set(source['changes'])==set(["src/game/gsc_host/g_cod1_entity_links.inc","src/game/g_cod1_contact_world.h","src/game/g_cod1_contact_world.inc","src/game/gsc_host/g_cod1_contact_item.inc"])
assert previous_proof['observed']['repeat']['queued']==64
original_components=previous(628,'BUILD_INPUTS.json')
assert original_components['observed']['world_sources']==previous_proof['observed']['world_sources']==world
for k,f in ((628,'current.inc'),(628,'row.c'),(628,'touch.inc'),(632,'probe.c'),(628,'trigger.c')):
    assert event_text(k,f).strip()==text(w/f).strip()
gameplay=previous(633,'ENTRY.json')
assert gameplay['failed']['tick']==8400 and gameplay['failed']['slot']==178 and gameplay['failed']['last_overlap']==547
assert gameplay['failed']['line']<gameplay['failed']['terminal'] and not gameplay['failed']['neighbor_type_known']
assert gameplay['pathfinder']['replacement_checks']['committed']==12
with zipfile.ZipFile(Path(sys.argv[1])/'pak4.pk3') as z:
    k='maps/_anim.gsc'
    p,=[p for p in z.namelist()if p.lower().replace('\\','/')==k]
    raw=z.read(p)
assert pin(raw)['sha256']=='47ff164b8e5e3f65100129fd904058434bca13ec10eabc2f0216f5de07e879b7'
for line,sequence in [(570,b'gun = spawn'),(573,b'gun.origin'),(574,b'gun.angles'),(577,b'gun linkto'),(586,b'putGunInHand ("none")')]:
    assert sequence in raw.splitlines()[line-1]
stock[k]=pin(raw)
original=read(w/'CONTACT.json')
assert original['immediate']==84 and original['native']==0x407c0108 and original['raw_type']==2 and original['touch_handler']==7
assert original['game']==pin(Path(sys.argv[2]).read_bytes())['sha256']
assert original['engine']==pin(Path(sys.argv[3]).read_bytes())['sha256']
assert original['observed']=='61abf7febc3e1a4e25f38b4a590c2df69f46cd3a19381dd020ece2212187d364'
assert original['initial_inputs']==pin(event_text(600,'ORIGINAL.json').encode())['sha256']
import subprocess
subprocess.run([sys.executable,'-B',str(where/'original.py'),*sys.argv[2:4],sys.argv[1]],check=True)
runpy.run_path(str(where/'items_fixture.py'),run_name='verify')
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
        if '/candidate-src/' in k:
            relative=k.split('/candidate-src/')[1]
            assert g.get(relative,wolf.get(relative))==v,k
    expected=set('g_cod1_contact_item.inc g_cod1_contact_world.h g_cod1_contact_damage.inc g_cod1_contact_world.inc g_spawn.c row.c gsc_fixture.c gsc_session.c gsc_session_map_scripted_pair.inc gsc_vm_r243_scripted_prefix.inc gsc_vm_map_previous.inc g_cod1_actor_map_previous.inc g_cod1_actor_map_queued.inc g_cod1_actor_map_update.inc g_cod1_actor_generic_host.inc g_cod1_actor_map_clock.inc g_cod1_map_clock_driver.inc g_cod1_actor_scripted_prefix.inc g_cod1_actor_map_record.inc g_cod1_actor_placed_init.inc g_cod1_actor_scripted_record.inc g_cod1_actor_scripted_controller.inc g_cod1_actor_map_touch.inc g_cod1_actor_map_finish.inc driver.inc probe.c map.c touch.inc current.inc filesystem.inc support.inc admit.inc select.inc bridge.inc'.split())
    missing=expected-{Path(k).name for k in local}
    assert not missing,missing
    log=(folder/'vm.log').read_bytes()+b'\n'+(folder/'compile.log').read_bytes()
    assert not any(b in log for b in (b'error C',b'error LNK',b'error D',b'C4013',b'C4098'))
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert log.count(b'warning C')==sum(counts.values())
    assert counts==dict(C4102=2070,C4101=7,C4090=2,C4005=1,C5287=1,C4405=1,**({'C4731':2,'C5073':2}if name=='asan'else{})),counts
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()))
    assert len(result['objects'])==5
    output=text(w/(name+'.txt'))
    assert output.rstrip().endswith('PASS 384') and 'AddressSanitizer' not in output
    assert output.count('end wide=')==384
    assert len(re.findall(r'^vm=[01] case=2 constructed=1 hooks=1 entries=1 init=1 returned=1 checks=1 accepted=1 invokes=1 injected=0 rc=1 state=3 reason=$',output,re.M))==384
    data[name]=read(w/(name+'-clips.json'))
    assert data[name]['cases']==384
    prior=read(w/(name+'-prior.json'))
    assert prior['files']==98 and prior['units']==len(prior['objects'])==8
    assert prior['objects'].items()<=original_components['components'][name]['objects'].items()
    catalog=previous(632,name+'-clips.json')
    assert all(data[name][k]==catalog[k] for k in ('reads','unique','bytes','sequence','idle','prior'))
    assert data[name]['resources']==[]
    cases_a=event_text(632,name+'.txt').split('PASS 188')[0]
    cases_b=event_text(628,name+'.txt').split('controller trigger begin\n')[1].split('PASS 485')[0]
    assert output==cases_a+'controller trigger begin\n'+cases_b+'PASS 384\n'
    r0=previous_proof['observed']['repeat']
    r1=original_components['observed']['contacts']
    assert r0['frames']==3354 and r0['retained']==64 and r1['frames']==454 and r1['pairs']==240 and r1['negative']==36
    logs[name]=output
    result.update(output=pin(output.encode()),calls=384,vm_frames=r0['frames']+r1['frames'],reused=prior,
        controller=pin(cases_a.encode()),contacts=pin(cases_b.encode()))
    cases[name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
assert logs['plain']==logs['asan'] and data['plain']==data['asan']
assert cases['plain']['inputs']==cases['asan']['inputs']

items_by_mode={}
results={}
def filtered(out):
    return [l for l in out.splitlines() if l.startswith(('birth ','refused '))]
accepted=filtered(event_text(600,'plain.txt'))
assert len(accepted)==84 and len([t for t in accepted if t.startswith('birth ')])==78
slots=[int(z.split()[1])for z in accepted if z.startswith('birth ') and z.split()[2]=='0']
assert len(slots)==26
for name in ('stock','selected','checked'):
    prior=name=='stock'
    log=text(w/(name+'.txt'))
    assert 'AddressSanitizer' not in log and filtered(log)==accepted
    assert [int(r)for r in re.findall(r'^matrix (\d+) rows 12$',log,re.M)]==slots
    assert re.findall('^combination .*$',log,re.M)==[
        f'combination {a} {b} {t} {q}' for a in range(4)for b in range(3)for t in range(1,4)for q in range(2)]
    denials=re.findall(r'^denial (\d+) order (\d+) boxes (\d+) areas (\d+) capsule (\d+) sent (\d+) current (\d+) reuse (\d+)$',log,re.M)
    assert len(denials)==(0 if prior else 56)
    for i,fields in enumerate(denials):
        failure=1+i//2
        boxes=int(failure not in (1,2,3,4,24,28))
        areas=2 if failure in (8,21,22,23,27) else int(failure==7 or 13<=failure<=20)
        trigger=int(areas==2 or 17<=failure<=20)
        sent=int(areas==2 or failure in (19,20))
        reuse=int(failure in (9,18,20,23))
        assert list(map(int,fields))==[failure,i%2,boxes,areas,trigger,sent,int(areas==2),reuse]
    if prior:assert log.endswith('PASS contacts=384 accepted=0 refused=384 denied=0\n')
    else:assert log.endswith('PASS contacts=440 accepted=384 refused=0 denied=56\n')
    results[name]=log
    folder=w/name
    units=list((folder/'deps').glob('*.json'))
    assert {q.name for q in units}=={f+'.c.json' for f in ('context','item','item_probe','trigger')}
    local=deps(units)
    assert {'g_cod1_contact_world.inc','g_cod1_item_lifecycle.inc','g_cod1_navigation_world.inc','g_cod1_entity_links.inc',
       'register.inc','interaction.inc','g_cod1_trigger_damage.inc','g_items.c','g_spawn.c'}<={Path(f).name for f in local}
    assert ('g_cod1_contact_item.inc' in {Path(f).name for f in local})== (not prior)
    expected=read(w.parent/'iteration-0632/game-inputs.json') if prior else g
    if prior:assert aggregate(expected)==previous_proof['game_inputs']
    for k,v in local.items():
        if '/candidate-src/' in k:
            prefix,relative=k.split('/candidate-src/')
            assert prefix==('iteration-0632' if prior else 'iteration-0634')
            assert expected[relative]==v,relative
    raw=(folder/'units.log').read_bytes()+b'\n'+(folder/'compile.log').read_bytes()
    assert not any(b in raw for b in (b'error C',b'error LNK',b'error D',b'C4013',b'C4098'))
    counts=dict(Counter(re.findall(r'warning (C\d+)',raw.decode('ascii','ignore'))))
    assert raw.count(b'warning C')==sum(counts.values())
    assert counts==dict(C4102=2070,C4101=3,C4090=2,C4005=1,C5287=1,C4405=1,**({'C4731':2,'C5073':2}if name=='checked'else{})),counts
    peers=read(w/('stock.json' if prior else 'selected.json'))
    assert len(peers)==56
    origin=previous_proof['game'] if prior else record
    assert all(v==origin['rebuilt'].get(Path(path).name,build['reused'].get(Path(path).name))for path,v in peers.items())
    items_by_mode[name]=dict(output=pin(log.encode()),inputs=aggregate(local),count=len(local),peers=aggregate(peers),
        objects={p.name:pin(p.read_bytes())for p in folder.glob('*.obj')},warnings=sum(counts.values()),by_code=counts,
        binary=pin((folder/'test.exe').read_bytes()),compile=pin(raw))
    write(w/(name+'-inputs.json'),local)
    print(name,len(local),sum(counts.values()),log.splitlines()[-1])
assert results['selected']==results['checked']
assert items_by_mode['selected']['inputs']==items_by_mode['checked']['inputs']
tag_proofs={}
assert (w/'tags.py').read_bytes()==(w/'receive.py').read_bytes().replace(b"'stock','selected','checked'",b"'tagged','tagsafe'")
for name,source_mode in (('tagged','selected'),('tagsafe','checked')):
    log=text(w/(name+'.txt'))
    expected=[]
    for order in range(2):
        for bad in range(29,35):
            expected.append(f'denial {bad} order {order} boxes {int(bad>29)} areas {int(bad>30)+int(bad==34)} capsule {int(bad>31)} sent {int(bad>32)} current {int(bad==34)} reuse 0')
    expected.append('PASS named=36 pose=24 accepted=24 denied=12')
    assert log=='\n'.join(expected)+'\n',name
    folder=w/name
    assert {q.name for q in (folder/'deps').glob('*.json')}=={'named.c.json'}
    local=deps([folder/'deps/named.c.json'])
    prior=read(w/(source_mode+'-inputs.json'))
    assert {Path(f).name for f in local}>={'g_cod1_contact_item.inc','g_cod1_entity_links.inc','named.c'}
    for k,v in local.items():
        if k.endswith('/named.c'):assert pin((w/'named.c').read_bytes())==v
        else:assert prior[k]==v,k
        if '/candidate-src/' in k:assert g[k.split('/candidate-src/')[1]]==v
    raw=(folder/'compile.log').read_bytes()
    assert not any(b in raw for b in (b'error C',b'error LNK',b'error D',b'C4013',b'C4098'))
    counts=dict(Counter(re.findall(r'warning (C\d+)',raw.decode('ascii','ignore'))))
    assert raw.count(b'warning C')==sum(counts.values())
    assert counts==dict(C4102=2070,C4101=2,C4090=2,C4005=1,C5287=1,C4405=1,**({'C4731':2,'C5073':2}if name=='tagsafe'else{})),counts
    peers={p+'.obj':items_by_mode[source_mode]['objects'][p+'.obj']for p in ('trigger','context','item')}
    tag_proofs[name]=dict(output=pin(log.encode()),inputs=aggregate(local),count=len(local),peers=items_by_mode[source_mode]['peers'],
         inherited=peers,unit=pin((folder/'named.obj').read_bytes()),warnings=sum(counts.values()),by_code=counts,
         binary=pin((folder/'test.exe').read_bytes()),compile=pin(raw))
    write(w/(name+'-inputs.json'),local)
    print(name,len(local),sum(counts.values()),log.splitlines()[-1])
for k in ('inputs','output'):assert tag_proofs['tagged'][k]==tag_proofs['tagsafe'][k]

summary=dict(experiment='E0636',base='E0634',live_origin='E0635',source=source,abi=record['abi'],protocol=record['protocol'],
    artifacts=record['artifacts'],components=cases,game_inputs=aggregate(g),game=record,reference=stock,
    fixture_objects=aggregate(read(w/'objects.json')),base_rebuild=record['base_rebuild'],
    item_components=items_by_mode,named=tag_proofs,original=original,
    observed=dict(owners=['placed','independent_peer_clock','immediate_item'],sessions_per_binary=384,vm_frames=3808,
      contacts=r1,repeat=r0,items=dict(immediate=78,skipped_by_base=0,base_refusals=384,genuine_combinations=72,
        additional_cases=312,accepted=384,denied=56,slot_reuses=8,late_after_delivery=10,named=24,named_denied=12),
      clips_digest=pin((w/'plain-clips.json').read_bytes()),world_sources=world,previous_failure=gameplay['failed'],
      live_attempt=False,live_game_clock_measured=False))
write(w/'BUILD_INPUTS.json',summary)
print('E0636 confirmed',record['artifacts']['qagamex86.dll']['sha256'])
