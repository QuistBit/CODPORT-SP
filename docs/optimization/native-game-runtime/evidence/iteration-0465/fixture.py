from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0465')
prev=w.parent/'iteration-0464'
ev=Path('docs/optimization/native-game-runtime/evidence')
g=w/'candidate-src/src/game/gsc_host'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
previous=json.loads((prev/'plain-inputs.json').read_bytes())
assert pin(json.dumps(previous,sort_keys=True,separators=(',',':')).encode())==json.loads(
    (ev/'iteration-0464/BUILD_INPUTS.json').read_bytes())['components']['plain']['inputs']
for file in ('enter.inc','session_fixture.inc','session_probe.c','inspect.c'):
    data=(prev/file).read_bytes()
    assert pin(data)==previous['iteration-0464/'+file]
    put(file,data)
parts={}
def part(file,start,end):
    p=g/('g_cod1_'+file+('.c' if file=='entity_host' else '.inc'))
    parts[p.name]=pin(p.read_bytes())
    t=p.read_text(encoding="utf-8-sig")
    a=t.index(start)
    return t[a:t.index(end,a)]
def fn(file,start):
    return part(file,start,'\n}')+'\n}\n'
reg='actor_registry'
fields='actor_script_fields'
s=part(reg,'/* Included by','typedef struct {int known144')
s+=part(reg,'static cod1ActorCriticalState_t ActorStateQueueKernel','static int ActorSpatialUnlinkLease')
s+=part(reg,'static int ActorRefEqual','#include "g_cod1_actor_scripted_lifecycle.inc"')
s+=fn(reg,'static int ActorMapAvailable')
s+=part(reg,'static int ActorLeaseRecordsValid','#include "g_cod1_actor_observation.inc"')
s+=fn('entity_host','static void EntityError')
s+=part('entity_host','static uint32_t cod1EntityGeneration[','static unsigned char cod1EntityRetired[MAX_GENTITIES];')+'static unsigned char cod1EntityRetired[MAX_GENTITIES];\n'
s+=part('entity_host','int G_Cod1EntitySameAllocation(', '#include "g_cod1_damage_source.inc"')
s+=part('actor_critical','static int ActorCriticalReady','int G_Cod1ActorCriticalSetScriptLabel')
s+='#include "gsc_host/g_cod1_actor_damage_owner.inc"\n'
s+='#include "gsc_host/g_cod1_actor_damage_direction.inc"\n'
s+='static uint64_t cod1ActorEngineSceneBusyEpoch;\n'
s+=fn('actor_dobj','static int ActorTopologyStageValid')
s+=fn('actor_goal','static int ActorGoalLease')
s+=fn(fields,'static int ActorScriptLease')
s+=fn(fields,'static int ActorPoseLease(const GscEntityRef*ref')
s+=fn(fields,'static void *ActorScriptInt32Cell')
s+=fn(fields,'static int ActorScriptInteger')
s+=part(fields,'static int ActorScriptFieldWrite(', '    /* Plain maxsight storage')+'    abort();\n}\n'
put('registry.inc',s.encode())
put('parts.json',(json.dumps(parts,indent=2,sort_keys=True)+'\n').encode())
