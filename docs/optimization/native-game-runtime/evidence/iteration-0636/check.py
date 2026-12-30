from pathlib import Path
import sys,json,runpy,hashlib,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0636').resolve()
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
for name in ["QUESTION.txt","GROUND.json","original.py","prepare.py","edits.json","source.json","game.py","game.cmd","GAME.json","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","map.c","world-sources.json","probe.cmd","vfs.py","plain-prior.json","asan-prior.json","extend.py","probe_delta.json","plain-clips.json","stock-clips.json","asan-clips.json","stock.txt","plain.txt","check.py"]:
    assert '\n'.join(x.rstrip() for x in text(w/name).rstrip().splitlines())=='\n'.join(x.rstrip() for x in text(where/name).rstrip().splitlines()),name
prepared=runpy.run_path(str(where/'prepare.py'),run_name='verify')
pin=prepared['pin']
aggregate=prepared['aggregate']
fixture=runpy.run_path(str(where/'fixture.py'),run_name='verify')
build=runpy.run_path(str(where/'game.py'),run_name='verify')
record=build['record'];complete=build['complete'];replay=build['replay']
source=read(w/'source.json')
previous_proof=previous(634,'BUILD_INPUTS.json')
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
assert set(source['changes'])=={'src/game/gsc_host/g_cod1_actor_script_fields.inc'}
assert record['new_consumer']=={'src/game/gsc_host/g_cod1_entity_host.c':'src/game/bg_cod1_surface14.h'}
original_components=previous(628,'BUILD_INPUTS.json')
assert original_components['observed']['world_sources']==previous_proof['observed']['world_sources']==world
for k,f in ((628,'current.inc'),(628,'touch.inc')):
    assert event_text(k,f).strip()==text(w/f).strip()
runpy.run_path(str(where/'extend.py'),run_name='verify')
origin=w.parent/'iteration-0634'
stock_game=read(origin/'game-inputs.json')
assert aggregate(stock_game)==previous_proof['game_inputs']
assert set(g)==set(stock_game) and {k for k in g if g[k]!=stock_game[k]}==set(source['changes'])
original=read(w/'GROUND.json')
assert original['live']==previous(635,'ENTRY.json')['failed']
assert original['sequence']==dict(bytes=22336,sha256='d92790338eec29e6cfcb44333f54545dba215f58871466d299b3957e32810378')
assert original['material_table']==g['src/game/bg_cod1_surface14.h']
import subprocess
subprocess.run([sys.executable,'-B',str(where/'original.py'),*sys.argv[2:4],sys.argv[1]],check=True)
raw=text(w/'candidate-src/src/game/gsc_host/g_cod1_actor_script_fields.inc')
assert raw.index('const int groundType=!Q_stricmp(')<raw.index('if(groundType&&(ScriptSentientProtected(')<raw.index('if(!(runtime?ActorPoseLease')<raw.index('if(groundType){')<raw.index('C1Surface14_Name(material)')
assert 'if(runtime && !Q_stricmp(name,"groundtype"))' in text(origin/'candidate-src/src/game/gsc_host/g_cod1_actor_script_fields.inc')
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
    obj=previous_proof['components'][mode]
    names=('row','gsc_fixture','gsc_session')
    peer=deps([origin/mode/'deps'/(n+'.c.json') for n in names])
    original_inputs=read(origin/(mode+'-inputs.json'))
    assert aggregate(original_inputs)==obj['inputs']
    assert peer.items()<=original_inputs.items()
    for k,v in peer.items():
        if '/candidate-src/' in k:assert g[k.split('/candidate-src/')[1]]==v
    objects={n+'.obj':pin((origin/mode/(n+'.obj')).read_bytes())for n in names}
    assert objects.items()<=obj['objects'].items()
    prior=read(w/(mode+'-prior.json'))
    assert prior['files']==98 and prior['units']==len(prior['objects'])==8
    assert prior['objects'].items()<=original_components['components'][mode]['objects'].items()
    unchanged[mode]=dict(earlier=prior,closure=aggregate(peer),inputs=len(peer),objects=objects)
    write(w/(mode+'-frozen.json'),peer)
assert unchanged['plain']['closure']==unchanged['asan']['closure']
def checkcase(name,log):
    previous_build=name=='stock'
    assert 'Assertion failed' not in log and 'AddressSanitizer' not in log
    assert log.endswith('PASS 56 ground\nstep coverage 1 268\n')
    assert log.count('fields ordinary=1320 runtime=1320 states=14 writes=2 overlaps=2\n')==1
    assert log.count('physics traces=32 indices=32\n')==1
    assert log.count('end wide=')==56 and log.count('map placed=')==84
    assert len(re.findall(r'^vm=[01] case=2 constructed=1 hooks=1 entries=1 init=1 returned=1 checks=1 accepted=1 invokes=1 injected=0 rc=1 state=3 reason=$',log,re.M))==56
    rows=re.findall(r'^surface ([0-9a-f]{8} [a-z-]+)$',log,re.M)
    planes=re.findall(r'^plane ([0-9a-f]{8}) (\d+) ([a-z-]+)$',log,re.M)
    if previous_build:assert not rows and not planes
    else:
        assert len(rows)==original['word_count']==1320
        assert pin(('\n'.join(rows)+'\n').encode())==original['sequence']
        assert len(planes)==32
        assert planes==[(f'{0xa4034201|(n<<20):08x}',str(n),rows[n].split()[1])for n in range(32)]
    parts=log.split('step input ')[1:]
    assert len(parts)==56
    outputs=[]
    for j,part in enumerate(parts):
        ordinal,b=divmod(j,2)
        value=(list(range(24))+[31,0x01600000,0x80000000,0xffffffff])[ordinal]
        variant=5 if (b+ordinal)%2 else 7
        stamp=1750 if variant==5 else 17700
        assert part.startswith(f'word={value:08x} vm={b} wide={(b+ordinal//2)%2} variant={variant} spelling={1+(ordinal+b)%2}\n')
        assert part.count('ordinal=912 tick=')==1
        assert f'end branch=0 at={stamp} payload=step woken=2 ok=1\n' in part
        lines=[l for l in part.splitlines()if l.startswith('ground tick=')]
        if previous_build:
            assert len(lines)==1 and lines[0].startswith(f'ground tick=12 host={stamp} status=0 stage=2 current=0 state=5 notes=1 matches=2 other=1 selected= reason=line 2: native field read refused: native actor field has no admitted readable provider')
            assert re.search(r'\(field=groundtype slot=144\) \[maps/session_probe::main/6[45]\]$',lines[0],re.I)
            assert 'continued material=' not in part
        else:
            surface=rows[min(value,23)].split()[1]
            word='undefined' if not value else 'step_run_'+surface
            assert lines==[f'ground tick={12+k} host={stamp+50*k} status=1 stage=0 current=1 state=3 notes=1 matches=2 other=1 selected={word} reason='for k in range(2)]
            assert f'continued material={value:08x} selected={word} at={stamp+50} poses=13\n' in part
            outputs.append(word)
        completed=11 if previous_build else 13
        assert f'empty coverage={completed} maskcalls={2*completed} neighbor=3\n' in part
    return dict(sessions=len(parts),frames_started=56*(12+int(not previous_build))+28,
                frames_completed=56*completed+28,woken=112,prior_refusals=56 if previous_build else 0,
                continued=len(outputs),undefined=outputs.count('undefined'),default=outputs.count('step_run_default'),
                named=sum(x not in ('undefined','step_run_default')for x in outputs))

assert (w/'plain.txt').read_bytes()==(w/'asan.txt').read_bytes()
for name in ('stock','plain','asan'):
    mode='asan' if name=='asan' else 'plain'
    folder=w/name
    files=list((folder/'deps').glob('*.json'))
    assert {q.name for q in files}=={'probe.c.json','map.c.json'}
    local=deps(files)
    bases={}
    for path,sig in local.items():
        if '/candidate-src/' not in path:continue
        parent,relative=path.split('/candidate-src/')
        assert parent in ('iteration-0634','iteration-0636')
        catalog=stock_game if name=='stock' else g
        assert catalog.get(relative,wolf.get(relative))==sig,relative
        if relative in source['changes']:assert parent==('iteration-0634'if name=='stock'else'iteration-0636')
        bases[relative]=sig
    required={'g_cod1_entity_host.c','g_cod1_actor_script_fields.inc','g_cod1_actor_weapon_fields.inc','g_cod1_actor_map_record.inc',
        'g_cod1_actor_locomotion_resources.inc','bg_cod1_actor_move.h','g_cod1_actor_map_update.inc','g_cod1_actor_map_clock.inc',
        'g_cod1_actor_map_finish.inc','touch.inc','current.inc','admit.inc','bridge.inc','driver.inc'}
    assert required<={Path(k).name for k in local},required-{Path(k).name for k in local}
    if name!='stock':assert bases['src/game/bg_cod1_surface14.h']==original['material_table']
    write(w/(name+'-inputs.json'),local)
    raw=(folder/'compile.log').read_bytes()
    assert not any(b in raw for b in (b'error C',b'error LNK',b'error D',b'C4013',b'C4098'))
    counts=dict(Counter(re.findall(r'warning (C\d+)',raw.decode('ascii','ignore'))))
    assert raw.count(b'warning C')==sum(counts.values())
    assert counts==dict(C4102=2070,C4101=2,C4090=2,C4005=1,C5287=1,C4405=1,**({'C4731':2,'C5073':2}if name=='asan'else{})),counts
    output=text(w/(name+'.txt'))
    cases[name]=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=sum(counts.values()),compile=pin(raw),
          objects={p.name:pin(p.read_bytes())for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),
          output=pin(output.encode()),reused=unchanged[mode],step=checkcase(name,output))
    assert set(cases[name]['objects'])=={'probe.obj','map.obj'}
    values=read(w/(name+'-clips.json'))
    assert values['cases']==56 and values['resources']==[] and values['reads']==values['unique']==269
    previous_clips=previous(634,mode+'-clips.json')
    assert all(v==previous_clips[k] for k,v in values['unchanged'].items())
    entry,=values['step']
    with zipfile.ZipFile(Path(sys.argv[1])/'pak0.pk3') as z:
        asset='xanim/pisser_casualturn'
        path,=[n for n in z.namelist()if n.lower().replace('\\','/')==asset]
        clip=z.read(path)
    assert entry==[pin(asset.encode())['sha256'],'pak0.pk3',len(clip),pin(clip)['sha256']]
    assert entry[-1]=='36c8721d024b70184ad406322d551e1faf087b7888ca8dcd6bb16e7f3b245510'
    data[name]=values
    print(name,len(local),len(unchanged[mode]['objects']),unchanged[mode]['inputs'],sum(counts.values()),cases[name]['step'])
assert data['stock']==data['plain']==data['asan']
assert cases['plain']['inputs']==cases['asan']['inputs']
assert cases['plain']['step']==cases['asan']['step']
assert cases['plain']['step']==dict(sessions=56,frames_started=756,frames_completed=756,woken=112,
    prior_refusals=0,continued=56,undefined=2,default=10,named=44)
summary=dict(experiment='E0638',base='E0636',live_origin='E0637',source=source,abi=record['abi'],protocol=record['protocol'],
    artifacts=record['artifacts'],components=cases,game_inputs=aggregate(g),game=record,reference=stock,
    fixture_objects=aggregate(read(w/'objects.json')),base_rebuild=record['base_rebuild'],original=original,
    observed=dict(owners=['placed'],sessions_per_binary=56,vm_frames=756,field='groundType',
      values=1320,states_denied=14,writes_denied=2,storage_denied=2,physics_queries=32,
      event=cases['plain']['step'],previous=cases['stock']['step'],previous_failure=original['live'],
      clips_digest=pin((w/'plain-clips.json').read_bytes()),world_sources=world,
      live_attempt=False,live_game_clock_measured=False))
write(w/'BUILD_INPUTS.json',summary)
print('E0638 confirmed',record['artifacts']['qagamex86.dll']['sha256'])
