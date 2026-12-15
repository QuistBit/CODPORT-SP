"""Extract only scoped observations and exact file pins from a private run."""
import hashlib,json,sys
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0544')
root=Path(sys.argv[1])
r=json.loads((root/'report.json').read_bytes())
def pin(name):
    data=(root/name).read_bytes()
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
build=json.loads((w/'BUILD_INPUTS.json').read_bytes())
assert r['experiment']=='E0546' and r['source_head']==build['parent']
assert r['diagnostic_scope']['candidate_sources']==build['source']['after']['sha256']
assert r['map']=='pathfinder' and r['status']=='executed'
assert r['termination_reason']=='owned supervisor request'
keys=['owned_child_reaped','original_assets_unchanged','original_runtime_unchanged',
      'runtime_unchanged','steam_inputs_unchanged','mesa_inputs_unchanged']
assert all(r[k] is True for k in keys)
modules={v['module']:v['sha256'] for v in r['loaded_modules']['modules']}
inputs={v['name']:{k:v[k] for k in ('bytes','sha256')} for v in r['runtime_inputs']}
assert inputs['qagamex86.dll']==build['artifacts']['qagamex86.dll']
snap=[json.loads(line) for line in (w/'plan.txt').read_text(encoding="utf-8-sig").splitlines()]
assert snap[0]['status']=='launched' and snap[-1]['status']=='executed' and len(snap)>=3 and all(x['status']=='running' for x in snap[1:-1])
assert snap[1]['owner']==snap[0]['owner'] and snap[1]['owner']['image'].lower()==str((root/'runtime/WolfSP.exe').resolve()).lower()
loaded={v['module']:v['sha256'] for v in snap[1]['loaded_modules']['modules']}
assert inputs['qagamex86.dll']['sha256']==loaded['qagamex86.dll']
assert inputs==build['artifacts']
for name,v in inputs.items():assert pin('runtime/'+name)==v
assert snap[1]['owner']['pid']>0
assert inputs['WolfSP.exe']==build['artifacts']['WolfSP.exe']
lines=(root/'profile/main/console.log').read_bytes().decode('latin-1').splitlines()
markers=[{'line':i,'marker':line.strip()} for i,line in enumerate(lines,1) if any(s in line for s in
    ('[OPT NAV]', 'CL_InitCGame:', '[GSC R203] ACTOR_PREFIX_COMPLETE', '[GSC R109]', 'map Actor providers selected with loaded damage table',"trigger_friendlychain doesn't have a spawn function",'native map profile=pathfinder','program compiled before BSP allocation','[Actor catalog]','[612 clip storage]','prefix intake:','runtime preparation failed:','[377 locomotion bank]','[GSC R77]','[GSC R110]','[GSC R104]','[GSC R66]','ClientBegin:','[Campaign] animation length','[GSC] stack VM compilation','[GSC] experimental stack VM','[377 general clock bank]','[377 locomotion resource] ordinal=242 '))]
assert markers[1]['marker'].startswith('[Campaign] map Actor providers selected')
assert markers[2]['marker'].startswith('[Actor catalog] selected')
assert sum(m['marker'].startswith('trigger_friendlychain') for m in markers)==4
assert any('sealed 5995648 bytes' in m['marker'] for m in markers)
assert any('ordinal=242 name=reload_cornerb_crouch_left_rifle frames=71 intervals=70 fps=30 notes=9' in m['marker'] for m in markers)
assert any('[377 general clock bank] root=149 clips=782 authored_notes=889 epoch=1 ready=1' in m['marker'] for m in markers)
assert any('resources=1 peer=1 verified=1 mapProgram=1 legacy=0 clips=782' in m['marker'] for m in markers)
import re
admitted=[int(m[1]) for line in lines if (m:=re.search(r'\[377 locomotion resource\] ordinal=(\d+)',line))]
assert sorted(set(admitted))==admitted and len(admitted)==782 and admitted[178]==242
assert admitted==json.loads(Path('docs/optimization/native-game-runtime/evidence/iteration-0518/ENTRY.json').read_bytes())['resource_ordinals']
def one(prefix):
    matches=[m for m in markers if m['marker'].startswith(prefix)]
    assert len(matches)==1,prefix
    return matches[0]['line']
steps=[one(p)for p in ('[GSC R76] program compiled before BSP allocation',
    '[Actor catalog] prepared=1','[GSC R77] prepared maps/pathfinder.gsc','[GSC R109] retained BSP runtime promoted in place',
    '[GSC R110] native constructors complete','[GSC R104] prepared startup awaits completed ClientBegin; no script executed',
    '[OPT NAV]')]
assert steps==sorted(steps)
assert snap[-1]['process']['owned_child_reaped'] and snap[-1]['process']['terminated']
assert snap[-1]['report']['sha256']==pin('report.json')['sha256']
assert r['process']==snap[-1]['process']
navline=next(x['marker']for x in markers if x['marker'].startswith('[OPT NAV]'))
fields=re.fullmatch(r'\[OPT NAV\] ok=([01]) total_ms=(\d+) place=(\d+)/(\d+) acquire=(\d+)/(\d+) prepared=(\d+)/(\d+) world=(\d+)/(\d+) ready=(\d+)/(\d+) trace=(\d+)/(\d+) backend=(\d+)/(\d+) \(calls/ms inclusive\)',navline)
assert fields,navline
numbers=[int(i)for i in fields.groups()]
nav=dict(ok=numbers[0],total_ms=numbers[1])
for i,name in enumerate(['place','acquire','prepared','world','ready','trace','backend']):
    nav[name]=dict(calls=numbers[2+i*2],inclusive_ms=numbers[3+i*2])
assert nav==dict(ok=1,total_ms=20712,place=dict(calls=2113,inclusive_ms=20685),acquire=dict(calls=4229,inclusive_ms=13288),
    prepared=dict(calls=4229,inclusive_ms=115),world=dict(calls=8459,inclusive_ms=13148),
    ready=dict(calls=12690,inclusive_ms=6794),trace=dict(calls=2113,inclusive_ms=7401),backend=dict(calls=2113,inclusive_ms=157))
steps+=[one(p)for p in ('[GSC R110] pre-player graph published receipt=1 nodes=1057 links=5655 BeginRefs=8; acquisition world consumed',
    'CL_InitCGame:', '[GSC R203] ACTOR_PREFIX_COMPLETE placed=1 returned=1 resources=7 hooks=99; controller/postinit/publication held',
    '[GSC R77] start failed: line 51: native field read refused: native field read requires a current owned actor in a ready map (field=health slot=0) [maps/_load::main/8964] [maps/pathfinder::main/3425]')]
assert steps==sorted(steps) and steps[-4:]==[1258,1988,1991,2005]
assert not any('pre-player graph refused' in line or 'runtime preparation failed:' in line for line in lines)
assert modules['cgamex86.dll']==inputs['cgamex86.dll']['sha256']
assert r['command'][-5:]==['+set','g_cod1OptNavProfile','1','+spmap','pathfinder']
assert not any('actor prefix hook collection exceeds' in line for line in lines)
assert build['observed']['original_hooks']==2181
import zipfile
assets=Path(sys.argv[2])
with zipfile.ZipFile(assets/'pak4.pk3') as z:
    gsc={k:z.read(k) for k in ('maps/pathfinder.gsc','maps/_load.gsc')}
pins={k:hashlib.sha256(v).hexdigest()for k,v in gsc.items()}
assert pins=={'maps/pathfinder.gsc':'7d42c29df4d94e5801984a5c0bf31f039bf31c03145d6e120b21a4164a36a984',
              'maps/_load.gsc':'b80902856e2e266fc7eecb9b7f5edcf2a7e3f0ed1ec3d22def8f454157e2daff'}
assert gsc['maps/pathfinder.gsc'].splitlines()[2].strip()==b'maps\\_load::main();'
loader=gsc['maps/_load.gsc'].splitlines()
assert b'star (4 + randomint(4))' in loader[3] and b'level.player.health' in loader[50]
def star(n):
    padding=[' '*9]*3
    return padding+[' '*(n-i-1)+'*'*(2*i+1)for i in list(range(n))+list(range(n-2,-1,-1))]+padding
assert [n for n in range(4,8) if lines[steps[-2]:steps[-1]-1]==star(n)]==[4]
effect=dict(original_root_on_stack=True,loader_star_size=4,first_line=1992,last_line=2004,root_returned=False,
    map_specific_sequence_after_loader=False,accepted_transition=False,archives=pins)
result=dict(experiment='E0546',status='PREFIX_COMPLETE_ROOT_ENTERED_LOADER_PLAYER_HEALTH_REFUSED',source_head=r['source_head'],
    active_src=r['production_src_tree'],candidate_set=build['source']['after'],runtime_inputs=inputs,
    game_module_observed_in_process=True,cgame_module_observed='cgamex86.dll' in modules or 'cgamex86.dll' in loaded,markers=markers,
    resource_ordinals=admitted,
    steps=steps,nav=nav,entity_hooks=99,graph=dict(nodes=1057,links=5655,begin_refs=8),effect=effect,scope="Direct Pathfinder entered the original root and printed the authored loader pattern, then failed at the player health read before the loader returned. No sustained mission startup or natural Training transition.",
    unchanged_and_reaped={k:r[k] for k in keys},stop=r['termination_reason'],private_artifact_hashes={
    'console':pin('profile/main/console.log'),'supervisor':pin('report.json'),'inventory_output':pin('../../native-game-runtime/iteration-0544/plan.txt')})
(w/'ENTRY.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
print(markers[-1],result['cgame_module_observed'])
