"""Verify E0405 GAME inputs and component boundaries."""
from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0403')
e=Path('docs/optimization/native-game-runtime/evidence')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def write(name,obj):
    (w/name).write_bytes((json.dumps(obj,indent=2,ensure_ascii=False)+'\n').encode())
source=json.loads((w/'source.json').read_bytes())
stage=w/'candidate-src'
files={p.relative_to(stage).as_posix():pin(p.read_bytes()) for p in (stage/'src').rglob('*') if p.is_file()}
assert len(files)==source['source_count']==1907
assert aggregate(files)==source['source_hash_set']
assert len(source['changed'])==1
assert source['source_hash_set']['sha256']=='49ebef539d1e39684123997532225a0e6d45160fd63a0c6ea5a145609f4aae29'
game=w/'game-final'
root=(game/'obj/inputs').resolve()
inputs=set()
deps=list((game/'obj/game/dependencies').glob('*.json'))
assert len(deps)==60
for p in deps:
    data=json.loads(p.read_bytes())['Data']
    inputs.update(Path(k) for k in [data['Source'],*data['Includes']] if Path(k).is_relative_to(root))
used={p.relative_to(root).as_posix():pin(p.read_bytes()) for p in inputs}
assert all(used[k]==v==files[k] for k,v in source['changed'].items())
logs=list((game/'obj/game').glob('*.log'))
lines=[line for p in logs for line in p.read_bytes().splitlines() if b'warning C' in line]
assert not any(b'C4013' in line for line in lines)
assert b'PASS configured GAME ABI=78' in (w/'ABI_CHECKED.txt').read_bytes()
original=json.loads((w/'ORIGINAL.json').read_bytes())
assert len(original['cases'])==33 and original['game']['sha256']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
def text(name):return (w/name).read_text(encoding="utf-8")
for k in ('plain','asan','baseline'):
    assert text(k+'/result.txt').endswith('PASS\n')
    assert b'C4013' not in (w/k/'build.log').read_bytes()
for name in ['result.txt','records.inc','production.inc']:
    assert (w/'plain'/name).read_bytes()==(w/'asan'/name).read_bytes()
assert 'same definition preserved=1 advances=1 publishes=1' in text('plain/result.txt')
assert 'same definition preserved=0 advances=2 publishes=2' in text('baseline/result.txt')
assert 'empty detach accepted=1 advances=3 publishes=3' in text('plain/result.txt')
assert 'empty detach accepted=0 advances=5 publishes=4' in text('baseline/result.txt')
base=w.parent/'iteration-0402/candidate-src'
paths=['gsc_host/g_cod1_gsc_test.c','gsc_host/g_cod1_training_turret_host.inc','gsc_host/g_cod1_map_animation_namespace.inc',
       'cod1_gsc/gsc_fixture.c','cod1_gsc/gsc_session.c','cod1_gsc/gsc_session_modules.inc',
       'cod1_gsc/gsc_vm_r243_scripted_prefix.inc','cod1_gsc/gsc_vm_r243_scripted_start.inc',
       'gsc_host/g_cod1_actor_scripted_prefix.inc','gsc_host/g_cod1_actor_scripted_record.inc',
       'gsc_host/g_cod1_actor_scripted_controller.inc','g_cod1_actor_scripted_queue_core.h','g_cod1_actor_critical_core.h',
       'cod1_gsc/gsc_vm_animation_namespace.inc','cod1_gsc/gsc_session_r243_scripted_prefix.inc',
       'cod1_gsc/gsc_session_r243_scripted_start.inc','cod1_gsc/gsc_session_r232_turret_animations.inc']
paths=['src/game/'+n for n in paths]
assert all((base/k).read_bytes()==(stage/k).read_bytes() for k in paths)
def read(k):return (stage/paths[k]).read_text(encoding="latin1")
assert 'GscTestTurretEntryPath(path)' in read(0) and 'gsc_session_select_map_actor_animations' in read(0)
assert 'gsc_session_select_r243_scripted_prefix' in read(1) and 'gsc_session_select_r243_scripted_start' in read(1)
assert 'selection.names.count=6' in read(2)
assert 'if(!g->turret_animations_selected)return -1;' in read(3) and '"stopanimscripted"' not in read(3).lower()
assert 's->map_animation_names.count?gsc_runtime_select_map_animation_namespace' in read(4)
assert 's->map_animation_names.count?gsc_program_select_map_animation_namespace' in read(5)
assert 'training_rigs_selected&&argc==4' in read(6) and 'argc!=6' in read(7)
assert 'G_Cod1ActorScriptedQueuePush(' in read(8) and 'cod1NormalRecords[l.actorIndex]=record' in read(9)
assert 'G_Cod1ActorScriptedRecordUpdate(' in read(10)
assert 'g->map_animation_names.count||g->turret_animations_selected||g->training_rigs_selected' in read(13)
assert all('session_turret_animation_scope(&l->base)' in read(k) for k in (14,15))
assert 's->turret_animations_enabled&&s->animation_namespace_enabled' in read(16)
source.update({"parent":"3e703d724ed82d662f4b760911c71da2df865c0a","translation_units":len(deps),"compiler_input_count":len(used),"compiler_input_hash_set":aggregate(used),
            "compiler_warnings":len(lines),"C4013":0,"survey":{k:files[k] for k in paths},
            "logs":{p.name:pin(p.read_bytes()) for p in sorted(logs)},
            "artifacts":{k:pin((w/k).read_bytes()) for k in ['game-final/bin/qagamex86.dll','../iteration-0386/location_abi_probe.exe','fixture.c']
             +[family+'/'+n for family in ['baseline','plain','asan'] for n in ['records.inc','production.inc','probe.exe','result.txt']]}})
write('BUILD_INPUTS.json',source)
print('GAME',len(used),len(lines),source['artifacts']['game-final/bin/qagamex86.dll'])
