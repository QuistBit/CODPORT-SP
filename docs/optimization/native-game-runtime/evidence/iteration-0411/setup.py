from pathlib import Path
import shutil
w=Path('build/native-game-runtime/iteration-0411')
base=w.parent/'iteration-0410'
e=Path('docs/optimization/native-game-runtime/evidence')
stage=w/'candidate-src'
if not stage.exists():shutil.copytree(base/'candidate-src',stage)
g=stage/'src/game'
def read(p):return p.read_text(encoding="utf-8")
def part(name):return read(Path(__file__).with_name(name+'.inc')).strip()+'\n'
def save(name,t):(w/name).write_bytes(t.encode())
def between(text,start,stop):
    i=text.index(start)
    return text[i:text.index(stop,i+len(start))]
def func(data,a):return between(data,a,'\n}\n')+'\n}\n'
for p in ['basic.inc','frame.inc','model_fixture.inc','spatial.inc','first.atr','second.atr',*[p.relative_to(base) for p in (base/'vfs').rglob('*') if p.is_file()]]:
    dest=w/p
    dest.parent.mkdir(parents=True,exist_ok=True)
    data=(base/p).read_bytes()
    if dest.exists():assert dest.read_bytes()==data
    else:dest.write_bytes(data)
x=read(g/'gsc_host/g_cod1_entity_host.c')
u=read(g/'g_utils.c')
h=read(g/'g_cod1_entity_host.h')
sp=read(g/'g_spawn.c')
mp=read(g/'g_cod1_mapspawn.h')
sv=read(g.parent/'server/sv_game.c')
a=read(base/'extracted.inc')
a=between(h,'typedef struct {\n    cod1SpatialActorKey_t key;', '#include "g_cod1_actor.h"')+a[a.index('int G_Cod1EntitySameAllocation('):]
a=a.replace(between(a,'/* Allocation authority for models','/* Only a bound owner enters here.'),read(g/'gsc_host/g_cod1_script_model_thread.inc').split('/* Actual supported spawn(model/origin)')[0])
save('extracted.inc',a)
life=part('edges')+func(read(g/'gsc_host/g_cod1_actor_dobj.inc'),'static int ActorDObjSceneCleanup( void ) {')
life+=between(x,'static int ActorEngineSceneCleanup( void ) {','uint64_t G_Cod1EntityMapEpoch( void ) {')
life+=func(u,'void G_InitGentity( gentity_t *e ) {')+between(u,'static qboolean G_Cod1RngSpawnContext(', '/* R132 fresh-only end */').split('#endif')[0]
life+=func(u,'gentity_t *G_Spawn( void ) {')+func(u,'qboolean G_EntitiesFree( void ) {')+func(u,'void G_FreeEntity( gentity_t *ed ) {')
life+=func(mp,'static int G_Cod1ScriptModelIndex( ')+func(mp,'static void SP_cod1_script_model( ')+func(sp,'qboolean G_CallSpawn( gentity_t *ent ) {')
life+=func(x,'static int EntitySpawnWithFlags( void *user,')+func(x,'static int EntitySpawn( void *user,')
life+=func(x,'static int EntityVisibilityEligible( const gentity_t *ent ) {')+read(g/'gsc_host/g_cod1_entity_delete.inc')
life+='\n#undef COD1_GSC_TEST_WIP\n'
save('life.inc',life)
a=read(base/'session_fixture.inc')
a=a.replace('static void interruptOwner(void);','''static int EntityValidate(void*,const GscEntityRef*);
static int EntitySpawn(void*,const char*,const float*,GscEntityRef*,char*,size_t);
static int EntitySpawnWithFlags(void*,const char*,const float*,int32_t,GscEntityRef*,char*,size_t);''')
a=a.replace('return map_live&&epoch==77;', 'return map_live&&epoch==ref.epoch;')
a=a.replace('interruptOwner();return live&&!memcmp(r,&ref,sizeof(ref));','return EntityValidate(u,r);')
a=a.replace('lookup,record,valid','lookup,record,EntityValidate,EntitySpawn,EntitySpawnWithFlags')
a=a.replace('static GscSession *make(void){','''static int noPose(void*u,const GscEntityRef*r,float*out,char*e,size_t cap){abort();return 0;}
static int noTurn(void*u,const GscEntityRef*r,const float*in,char*e,size_t cap){abort();return 0;}
static GscSession *make(void){''').replace('access.setmodel=EntitySetModel;', 'access.setmodel=EntitySetModel;access.getorigin=access.getangles=noPose;access.setangles=noTurn;')
save('session_fixture.inc',a)
a=read(base/'host.c')
a=a[:a.index('extern void runEngine')]+between(a,'void QDECL G_Error','void retireDuringLoad')+'#include "life.inc"\n'+between(a,'#include "gsc_declaration_namespace.h"','static int intake,')+part('host')+between(a,'/* Execute the production stage machine.', 'static void run(void)')+part('run')
if 'G_Cod1ScriptTreeBeforeClear' in u:
    a=a.replace('session=NULL;resumeOwner();G_Cod1EntityMapEnd();endOwner();','''session=NULL;resumeOwner();
    if(scenario==1){
        CHECK(ScriptModelThreadCurrent(&ref,ref.generation));
        CHECK(G_Cod1ScriptTreeBeforeClear(NULL)==0);
        CHECK(scriptModelThreads[ref.slot].tree.key.lease);
        G_FreeEntity(g_entities+ref.slot);
        CHECK(!G_Cod1EntitySameAllocation(&ref)&&!scriptModelThreads[ref.slot].tree.key.lease);
    }
    if(scenario==3){
        extern void staleTable(int);
        staleTable(1);
        CHECK(!ActorEngineSceneCleanup()&&scriptModelScene==ref.epoch);
        staleTable(0);
    }
    G_Cod1EntityMapEnd();endOwner();
    CHECK(!scriptModelScene);''')
save('host.c',a)
a=read(base/'dispatch.inc')
a=a.replace('extern void treeDispatched(void);','extern void treeDispatched(void);\nextern void onUnlink(void);')
a=a.replace('    case G_LINKENTITY:',between(sv,'\tcase G_COD1_DOBJ_SCENE_RESET:','case G_COD1_LOCATION_TRACE:')+'''
    case G_UNLINKENTITY: ((sharedEntity_t*)VMA(1))->r.linked=qfalse;onUnlink();return 0;
    case G_LINKENTITY:''')
save('dispatch.inc',a)
a=read(base/'engine.c')
a=a[:a.index('void runEngine(int mode)')]
a=a.replace('extern void retireDuringLoad(void);','static void retireDuringLoad(void){abort();}')
a=a.replace(between(a,'    if(ent->s.density==COD1_VEHICLE_NET_MARKER)','    ent->r.linked=qtrue; ++links;'),'''    assert(ent==SV_GentityNum(slot)&&ent->s.density==COD1_SCRIPT_MODEL_NET_MARKER);
    if(!s->script)assert(!s->owner&&!ent->s.modelindex);
    else assert(s->owner&&s->server.model&&s->script==ent);
''')
a+=part('engine')
if 'G_Cod1ScriptTreeBeforeClear' in u:
    a=a.replace('assert(resets==1);','assert(resets==1+(mode==3));if(mode==1)assert(drops==1&&unlinks==2);')
    a+='\nvoid staleTable(int active){sv.num_entities=active?144:256;}\n'
save('engine.c',a)
cmd=read(base/'probe.cmd').replace('0410','0411')
if 'G_Cod1ScriptTreeBeforeClear' in u:cmd=cmd.replace('/DWIN32','/DWIN32 /DCHECK_COMMIT')
save('probe.cmd',cmd)
