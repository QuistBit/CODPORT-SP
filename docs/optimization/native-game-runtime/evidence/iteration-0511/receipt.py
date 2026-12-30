"""Extract only scoped observations and exact file pins from a private run."""
import hashlib,json,sys
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0511')
root=Path(sys.argv[1])
r=json.loads((root/'report.json').read_bytes())
def pin(name):
    data=(root/name).read_bytes()
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
build=json.loads((w/'BUILD_INPUTS.json').read_bytes())
assert r['experiment']=='E0513' and r['source_head']==build['parent']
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
assert [x['status'] for x in snap]==['launched','running','executed']
assert snap[1]['owner']==snap[0]['owner'] and snap[1]['owner']['image'].lower()==str((root/'runtime/WolfSP.exe').resolve()).lower()
loaded={v['module']:v['sha256'] for v in snap[1]['loaded_modules']['modules']}
assert inputs['qagamex86.dll']['sha256']==loaded['qagamex86.dll']
assert inputs==build['artifacts']
for name,v in inputs.items():assert pin('runtime/'+name)==v
assert snap[1]['owner']['pid']>0
assert inputs['WolfSP.exe']==build['artifacts']['WolfSP.exe']
lines=(root/'profile/main/console.log').read_bytes().decode('latin-1').splitlines()
markers=[{'line':i,'marker':line.strip()} for i,line in enumerate(lines,1) if any(s in line for s in
    ('map Actor providers selected with loaded damage table',"trigger_friendlychain doesn't have a spawn function",'native map profile=pathfinder','program compiled before BSP allocation','[Actor catalog]','[612 clip storage]','prefix intake:','runtime preparation failed:'))]
assert len(markers)==13 and markers[1]['marker'].startswith('[Campaign] map Actor providers selected')
assert markers[2]['marker'].startswith('[Actor catalog] selected')
assert sum(m['marker'].startswith('trigger_friendlychain') for m in markers)==4
assert 'sealed 5995648 bytes' in markers[7]['marker']
assert 'resources=1 peer=1 verified=1 mapProgram=1 legacy=0 clips=263' in markers[-4]['marker']
assert 'prepared=0 epoch=1 id=1 early=1 program=1 source=6 declared=2077 runtime=0 namespace=0 definition=0 nodes=0 rows=0' in markers[-3]['marker']
assert 'placed=1 declarations=1' in markers[-2]['marker']
assert 'animscripts/corner line 83: unsupported receiver method/thread SetAnimKnobRestart' in markers[-1]['marker']
assert 'other_unbound=enterCriticalSection@1111,leaveCriticalSection@1150,shellshock@943,setnormalhealth@98,allowedstances@303,useturret@968,setmode@969,settargetentity@976' in markers[-1]['marker']
assert not any('unsupported receiver method/thread DropWeapon' in line or 'unsupported receiver method/thread cantAttackFromCover' in line or 'unsupported receiver method/thread DoDamage' in line or 'unsupported receiver method/thread SetFriendlyChain' in line for line in lines)
assert any('authored node catalog: 1057 nodes; ready' in line for line in lines)
assert not any('ClientBegin' in line or 'prepared=1 ' in line for line in lines)
result=dict(experiment='E0513',status='RUNTIME_PREPARATION_STOPPED_KNOB_RESTART_83',source_head=r['source_head'],
    active_src=r['production_src_tree'],candidate_set=build['source']['after'],runtime_inputs=inputs,
    game_module_observed_in_process=True,cgame_module_observed='cgamex86.dll' in modules or 'cgamex86.dll' in loaded,markers=markers,
    scope='Isolated startup. No prepared Actor VM or root execution. No natural transition.',
    unchanged_and_reaped={k:r[k] for k in keys},stop=r['termination_reason'],private_artifact_hashes={
    'console':pin('profile/main/console.log'),'supervisor':pin('report.json'),'inventory_output':pin('../../native-game-runtime/iteration-0511/plan.txt')})
(w/'ENTRY.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
print(markers[-1],result['cgame_module_observed'])
