from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0471')
prev=w.parent/'iteration-0469'
ev=Path('docs/optimization/native-game-runtime/evidence')
g=prev/'candidate-src/src/game/gsc_host'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
previous=json.loads((prev/'plain-inputs.json').read_bytes())
assert pin(json.dumps(previous,sort_keys=True,separators=(',',':')).encode())==json.loads(
    (ev/'iteration-0469/BUILD_INPUTS.json').read_bytes())['components']['plain']['inputs']
for file in ('enter.inc','session_fixture.inc','session_probe.c','inspect.c'):
    data=(prev/file).read_bytes()
    assert pin(data)==previous['iteration-0469/'+file]
    if file=='session_fixture.inc':
        start=data.index(b' if(strcmp(path,"diagnostic/tree.gsc"))')
        end=data.index(b' ++releases;',start) if b' ++releases;' in data[start:] else data.index(b'++releases;',start)
        data=data[:start]+b''' const char *txt=NULL;
 if(!strcmp(path,"maps/session_probe.gsc"))txt=source;
 if(!strcmp(path,"aitype/probe.gsc"))txt="main(){level.actor=self;level.constructed=level.seed+1;}precache(){}spawner(){}";
 if(!strncmp(path,"animscripts/",12))txt="main(){}init(){}";
 if(!txt){fprintf(stderr,"unbound %s\\n",path);return 0;}
 out->data=txt;out->size=strlen(txt);out->token=(void*)txt;++reads;return 1;
}
static void release_source(void*u,const GscSessionSource*s){CHECK(s->token==s->data);'''+data[end:]
    if file=='inspect.c':
        data=data.replace(b'    if(op==1)return',b'    if(op==20)return v.kind==V_STRING&&!strcmp(v.str,"head");\n    if(op==21)return v.kind==V_VECTOR&&v.vector[0]==.6f&&v.vector[1]==.8f&&v.vector[2]==0;\n    if(op==1)return')
    put(file,data)
data=(prev/'inputs.bin').read_bytes()
assert pin(data)==json.loads((ev/'iteration-0469/BUILD_INPUTS.json').read_bytes())['reference']['private_inputs']
put('inputs.bin',data)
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
s+=fn(reg,'static uint32_t ActorFloatBits')+fn(reg,'static float ActorFloatFromBits')
s+=part(reg,'int G_Cod1ActorInitializeLocalDefaults(', 'int G_Cod1ActorSetTeam(')
s+=fn('entity_host','static int EntityValidate( void *user, const GscEntityRef *ref ) {')
s+=part('entity_host','static uint32_t cod1EntityGeneration[','static unsigned char cod1EntityRetired[MAX_GENTITIES];')+'static unsigned char cod1EntityRetired[MAX_GENTITIES];\n'
s+=part('entity_host','int G_Cod1EntitySameAllocation(', '#include "g_cod1_damage_source.inc"')
s+=part('actor_critical','static int ActorCriticalReady','int G_Cod1ActorCriticalSetScriptLabel')
s+='#include "gsc_host/g_cod1_actor_damage_owner.inc"\n'
s+='#include "gsc_host/g_cod1_actor_damage_direction.inc"\n'
s+='static uint64_t cod1ActorEngineSceneBusyEpoch;\n'
s+=fn('actor_dobj','static int ActorTopologyStageValid')
s+=fn('actor_goal','static int ActorGoalLease')
s+=fn(fields,'static int ActorScriptClassify')
s+=fn(fields,'static int ActorScriptLease')
s+=fn(fields,'static int ActorPoseLease(const GscEntityRef*ref')
s+=fn(fields,'static void *ActorScriptInt32Cell')
s+=fn(fields,'static int ActorScriptInteger')
s+=part(fields,'static int ActorDamageFieldOwner(', '    if(!Q_stricmp(name,"lookforward")')+'    abort();\n}\n'
s+=part(fields,'static int ActorScriptFieldRead(void','static int ActorScriptFieldWrite(')
s+=part('entity_native_static','/* R175','static int NativeStaticUnreserved')+fn('entity_native_static','static void ActorNativeStaticInvalidateSource')
s+=part('actor_scripted_record','#include "../g_cod1_actor_scripted_record.h"','typedef struct {\n GscActorScriptedPrefixRequest q;')+fn('actor_scripted_record','static void ActorNormalReleaseOwned')
s+=fn('actor_scripted_lifecycle','static int FreshAuxConstruct')
s+=part(fields,'static int ActorScriptFieldWrite(', '    /* Plain maxsight storage')+'    abort();\n}\n'
s+=fn('actor_weapon_fields','static int ActorTrainingRead(').split('    if(!input||!out')[0]+'    abort();\n}\n'
s=part('actor_weapon_fields','static int cod1ActorWeaponFieldsBusy;','static void ActorWeaponFieldsReset')+s
put('registry.inc',s.encode())
def extract(name,starts):
    p=g.parent/name
    parts['../'+name]=pin(p.read_bytes())
    t=p.read_text(encoding="utf-8-sig")
    out=''
    for start in starts:
        i=t.index(start)
        out+=t[i:t.index('\n}',i)]+'\n}\n'
    return out
shared=extract('q_shared.c',['int Q_islower( int c ) {','int Q_stricmpn( const char *s1, const char *s2, int n ) {',
    'int Q_stricmp( const char *s1, const char *s2 ) {','char *Info_ValueForKey( const char *s, const char *key ) {',
    'qboolean Info_Validate( const char *s ) {'])
shared+=extract('g_syscalls.c',['static int ( QDECL * syscall )','int     trap_FS_FOpenFile( const char *qpath, fileHandle_t *f, fsMode_t mode ) {',
    'int trap_FS_ReadCount( void *buffer, int len, fileHandle_t f ) {','void    trap_FS_FCloseFile( fileHandle_t f ) {'])
shared+=extract('q_math.c',['void AngleVectors( const vec3_t angles, vec3_t forward, vec3_t right, vec3_t up ) {'])
put('shared.inc',shared.encode())
lifecycle=part('entity_host','void G_Cod1EntityMapBegin( void ) {','void G_Cod1EntityBorn( gentity_t *ent ) {')
calls=['G_Cod1TurretFactoryMapCleanup','G_Cod1VehicleMapCleanup','G_Cod1LoopSoundMapCleanup','G_Cod1LoopFxMapCleanup','ActorEngineSceneCleanup',
    'G_Cod1GscCampaignRetire47','MoveDeltaBankReset','G_Cod1PlayerLifetimeMapReset','EntityLinksReset','ModelPartReset','ActorPoolReset',
    'TurretReset','StartOriginResourcesReset','DeleteTransactionOwnerReset','G_Cod1ItemLifecycleReset','G_Cod1DroppedItemsReset',
    'G_Cod1YawMotionReset','NativeStaticMapReset','G_Cod1NodeRegistryClear']
stubs='static char scriptModelThreads[1],scriptPlaying[1],cod1AmmoCandidates[1];\n'
for i,f in enumerate(calls):
    assert f+'()' in lifecycle
    stubs+='#define '+f+'() '+('1' if i<5 else '((void)0)')+'\n'
spawn=g.parent/'g_spawn.c'
parts['../g_spawn.c']=pin(spawn.read_bytes())
t=spawn.read_text(encoding="utf-8-sig")
start=t.index('\n',t.index('G_Cod1MapSpawnBegin(probedMap47);'))
fragment=t[start:t.index('Cod1GrenadeHintsBegin();',start)]
assert fragment.count('G_Cod1DamageTableBegin()')==1
put('maps.inc',(stubs+lifecycle+''.join('#undef '+f+'\n' for f in calls)+
    'static void spawn_fragment(void){'+fragment+'spawned=1;\n}\n').encode())
put('parts.json',(json.dumps(parts,indent=2,sort_keys=True)+'\n').encode())
