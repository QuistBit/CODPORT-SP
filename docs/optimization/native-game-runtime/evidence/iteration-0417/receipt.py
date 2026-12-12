"""Extract only scoped observations and exact file pins from a private run."""
import hashlib,json,sys
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0417')
root=Path(sys.argv[1])
r=json.loads((root/'report.json').read_bytes())
def pin(name):
    data=(root/name).read_bytes()
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
build=json.loads((w/'BUILD_INPUTS.json').read_bytes())
assert r['experiment']=='E0419' and r['source_head']==build['parent']
assert r['diagnostic_scope']['candidate_sources']==build['source']['source_hash_set']['sha256']
assert r['map']=='pathfinder' and r['status']=='executed'
assert r['termination_reason']=='owned supervisor request'
keys=['owned_child_reaped','original_assets_unchanged','original_runtime_unchanged',
      'runtime_unchanged','steam_inputs_unchanged','mesa_inputs_unchanged']
assert all(r[k] is True for k in keys)
modules={v['module']:v['sha256'] for v in r['loaded_modules']['modules']}
inputs={v['name']:{k:v[k] for k in ('bytes','sha256')} for v in r['runtime_inputs']}
assert inputs['qagamex86.dll']==build['artifacts']['game-final/bin/qagamex86.dll']
assert inputs['qagamex86.dll']['sha256']==modules['qagamex86.dll']
assert inputs['WolfSP.exe']==build['artifacts']['engine-paired/bin/WolfSP.exe']
lines=(root/'profile/main/console.log').read_bytes().decode('latin-1').splitlines()
markers=[{'line':i,'marker':line.strip()} for i,line in enumerate(lines,1) if any(s in line for s in
    ('native map profile=pathfinder','program compiled before BSP allocation','prefix intake:','runtime preparation failed:'))]
assert len(markers)==4 and 'animscripts/scripted line 14: unsupported receiver method/thread startscriptedanim' in markers[-1]['marker']
assert not any('ClientBegin' in line for line in lines)
result=dict(experiment='E0419',status='RUNTIME_PREPARATION_STOPPED_SCRIPTED_14',source_head=r['source_head'],
    active_src=r['production_src_tree'],candidate_set=build['source']['source_hash_set'],runtime_inputs=inputs,
    game_module_loaded=True,cgame_module_observed='cgamex86.dll' in modules,markers=markers,
    scope='Fresh direct map diagnostic. Old first stop moved. No original root start or natural transition witnessed.',
    unchanged_and_reaped={k:r[k] for k in keys},stop=r['termination_reason'],private_artifact_hashes={
    'console':pin('profile/main/console.log'),'supervisor':pin('report.json')})
(w/'ENTRY.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
print(markers[-1],result['cgame_module_observed'])
