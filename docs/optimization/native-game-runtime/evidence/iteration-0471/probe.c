#include "g_local.h"
#include "gsc_session.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_gsc_combat.h"
#include <stdarg.h>
static int EntitySetModel(void*,const GscEntityRef*,const char*,char*,size_t);
#include "session_fixture.inc"
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
vmCvar_t g_gametype,g_reloading;
static int gscTestBusy,gscTestCompleted,gscTestStopRequested,gscTestEntityMode=43;
static int cod1EntityActive=1,cod1EntityReady=1;
static uint64_t cod1EntityEpoch=77;
static struct {int nativeThreads;} gscTestTurret={1};
static int observed,attempt;
static int EntitySpawn(void*u,const char*n,const float*x,GscEntityRef*r,char*e,size_t c){abort();return 0;}
static int EntitySpawnWithFlags(void*u,const char*n,const float*x,int32_t f,GscEntityRef*r,char*e,size_t c){abort();return 0;}
static int EntitySetModel(void*u,const GscEntityRef*q,const char*s,char*e,size_t c){abort();return 0;}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*r,char*e,size_t c,int(*f)(void*),void*p){abort();return 0;}
#include "shared.inc"
#include "gsc_host/g_cod1_damage_table.inc"
#include "registry.inc"
#include "filesystem.inc"
#define actorAmount cod1Actors[5].damageTaken21c
void G_Printf(const char *fmt,...){
    va_list ap;va_start(ap,fmt);
    CHECK(strstr(fmt,"combat event")!=NULL);
    CHECK(va_arg(ap,unsigned)==144);(void)va_arg(ap,unsigned);
    const char *event=va_arg(ap,const char*);
    observed=va_arg(ap,int);
    printf("notice vm=%d case=%d t=%d event=%s awakened=%d\n",backend,scenario,level.time,event,observed);
    va_end(ap);
}
static void GscTestDrop(void){abort();}
#include "enter.inc"
static int GscTestModuleReadCurrent(void);
qboolean G_Cod1MapEntities(void){return g_cod1MapEntities;}
static void GscNativeTurretCapture(gentity_t *e,gentity_t *a,GscCombatEventTicket*t){}
static int GscNativeTurretCombat(const GscCombatEventTicket *t,GscCombatEventTicket *s,int a,int b){abort();return 0;}
static int GscTestBlastEventsProducerActive(void){return 0;}
static int GscTestBlastEventsCapture(GscCombatEventTicket *s,int a,int b){abort();return 0;}
#include "gsc_host/g_cod1_damage_source.inc"
#include "gsc_host/g_cod1_combat_capture.inc"
#include "gsc_host/g_cod1_combat_events.inc"
GscRuntime *runtime_for_probe(GscSession *s);
int detail(GscRuntime*,const char *,int);
static GscRuntime *vm;
static uint64_t gen;
#include "gsc_host/g_cod1_damage_command.inc"
#include "controls.inc"
#include "gsc_host/g_cod1_actor_damage_finish.inc"
#include "gsc_world_event.h"
static void map_observe(void){}
static int GscTestModuleReadCurrent(void){
    ++attempt;
    if(attempt==1){
        ++calls;
        CHECK(gscTestBusy&&level.time==17100&&detail(vm,NULL,12)&&actorAmount==77);
        CHECK(G_Cod1ActorDamageIdentity(ref)==39);
    }
    return 1;
}
static int tick;
static int expire(void){return 1;}
static void begin(void){
    level.time=17000+(++tick)*50;level.framenum=tick;
    CHECK(gsc_session_r237_frame_begin(gscTestSession,gscTestId,level.time,&gen,error,sizeof(error)));
}
static void phase(void){
    CHECK(GscTestEnter());begin();
    CHECK(gsc_session_r237_frame_phase_slice(gscTestSession,gscTestId,gen,0,NULL,error,sizeof(error))==1);
    CHECK(gsc_session_r237_frame_phase_slice(gscTestSession,gscTestId,gen,1,NULL,error,sizeof(error)));GscTestLeave();
}
static void seed(void){
    cod1ActorRecord_t *a=cod1Actors+5;
    cod1SentientRecord_t *s=cod1Sentients+7;
    cod1ActorLease_t lease;
    gentity_t *entity=g_entities+144;
    unsigned mask=0;
    level.num_entities=200;
    entity->s.number=144;g_entities[145].s.number=145;
    cod1EntityGeneration[144]=cod1EntityGeneration[145]=ref.generation;
    memset(a,0,sizeof(*a));memset(s,0,sizeof(*s));
    cod1ActorByEntity[144]=6;cod1SentientByEntity[144]=8;
    s->kind=COD1_ACTOR_LEASE_ACTOR;s->actorIndex=5;a->sentientIndex=7;
    s->owner=a->owner=ref;s->serial=a->serial=a->turretMount.serial=39;
    a->turretMount.initialized=1;
    a->turretMount.currentStack[0]=2;
    a->motion.active=a->spatial.linked=1;
    entity->r.contents=CONTENTS_BODY;entity->r.linked=qtrue;entity->clipmask=MASK_PLAYERSOLID;
    a->critical.stack[0]=2;
    a->damageTaken21c=77;
    CHECK(!a->allowDeathCC&&!a->deathPendingD0&&ActorCriticalCapture(&ref,&lease));
    CHECK(FreshAuxConstruct(a,&lease));entity->targetname="actor";
    memset(cod1EntityNativeStatic+144,0,sizeof(cod1EntityNativeStatic[144]));
    cod1EntityNativeStatic[144].owner=ref;cod1EntityNativeStatic[144].sourceCertified=1;
    CHECK(G_Cod1ActorInitializeNativeData(&lease,0,mask,error,sizeof(error)));
    CHECK(a->nativeDataInitialized&&a->alive&&a->dataInitialized&&a->nativeData.entity.takedamage);
    CHECK(a->nativeData.entity.nativeEntityFlags==(0x28000u|mask)&&a->nativeData.entity.health==100);
    CHECK(a->nativeData.entity.nativeKind==11&&a->nativeData.entity.cell01bc==1&&a->nativeData.entity.cell01c0==1);
    entity->health=100;
    a->damageYaw220=17;
    const float prior[3]={1,2,3};const uint32_t bits[6]={1,2,3,4,5,6};
    memcpy(a->damageDirection224,prior,12);memcpy(a->damagePoint168,bits,12);memcpy(a->damageDirection228,bits+3,12);

    g_reloading.integer=0;
}
static int committed,prepared;
static int cert(const GscEntityRef*e,uint64_t serial){return committed&&serial==39&&map(e->epoch)&&G_Cod1ActorDamageIdentity(*e)==serial;}
static int commit(void*u,const GscEntityScriptEntry*e,char*why,size_t cap){
    CHECK(!committed&&!strcmp(e->module,"aitype/probe")&&!strcmp(e->function,"main"));
    committed=1;return cert(&e->entity,39);
}
static int prepare_actor(void*u,const GscEntityScriptEntry*e,GscEntityExecutionCertificate*out,char*why,size_t cap){
    CHECK(!prepared&&cert(&e->entity,39));
    out->owner=e->entity;out->serial=39;out->current=cert;
    ++prepared;return 1;
}
static int boot(void*u,const GscActorBootstrapServices*api,char*why,size_t cap){
    GscEntityHookBootstrapEntry root={0};GscEntityHookBootstrapResult result={0};
    root.kind=GSC_HOOK_ROOT_GLOBAL;root.map_certificate=(GscMapExecutionCertificate){ref.epoch,map};
    strcpy(root.module,"maps/session_probe");strcpy(root.function,"seed");
    CHECK(api->current(api->context));
    if(!api->start_entity_hooks(api->context,&root,1,NULL,&result,why,cap))return 0;
    CHECK(result.attempted==1&&result.runs[0].status==GSC_ENTITY_ENTRY_RETURNED);
    GscPreparedEntityEntry entry={0};entry.entry.entity=ref;
    strcpy(entry.entry.module,"aitype/probe");strcpy(entry.entry.function,"main");
    GscPreparedEntityEntryHost native={NULL,commit,prepare_actor};
    GscPreparedEntityEntryRun run={0};
    if(!api->execute_prepared_entity_entry(api->context,&entry,&native,&run,why,cap))return 0;
    CHECK(run.stage==GSC_PREPARED_ENTRY_ENTERED&&run.entry.status==GSC_ENTITY_ENTRY_RETURNED);
    return 1;
}
static int method(void*u,const GscEntityRef*e,uint32_t m,const GscStringCastValue*args,int argc,char*why,size_t cap){abort();return 0;}
static int team_valid(void*u,const GscEntityRef*e,char*why,size_t cap){abort();return 0;}
static int team_set(void*u,const GscEntityRef*e,const char*n,char*why,size_t cap){abort();return 0;}
static int attachment(void*u,const GscAttachmentQueryRequest*q,GscAttachmentQueryResult*out,char*why,size_t cap,int(*current)(void*),void*ctx){abort();return 0;}
static void admit(GscSession*s,GscMapExecutionCertificate cm){
    GscSessionActorBootstrapHost h={0};
    h.module_count=1;strcpy(h.module_roots[0],"aitype/probe");h.placed_count=1;h.placed[0]=ref;
    h.map_certificate=cm;
    h.access=(GscEntityAccessHost){NULL,EntitySetModel,noPose,noPose,noTurn};
    h.fields=(GscEntityFieldHost){NULL,ActorScriptClassify,ActorTrainingRead,ActorScriptFieldWrite};
    h.methods=(GscEntityMethodHost){NULL,method};h.attachments=(GscAttachmentQueryHost){NULL,attachment};
    h.spawner_team=(GscSpawnerTeamMethodHost){NULL,team_valid,team_set};h.run=boot;
    CHECK(gsc_session_select_r203_actor_bootstrap(s,&h,error,sizeof(error)));
}
static void setup(void){
    GscPlayerNativeHost p={NULL,player};
    boundary(0,0);
    CHECK(G_Cod1DamageTableCurrent(cod1EntityEpoch));
    ref.epoch=cod1EntityEpoch;
    GscMapExecutionCertificate cm={ref.epoch,map};
    tick=calls=observed=attempt=0;map_live=1;tailRef=kid=ref;kid.slot++;
    memset(g_entities,0,sizeof(g_entities));memset(&level,0,sizeof(level));
    level.time=17000;g_gametype.integer=GT_SINGLE_PLAYER;

    VectorSet(g_entities[144].r.currentOrigin,4,6,8);
    g_entities[144].inuse=g_entities[145].inuse=1;seed();
    g_entities[ENTITYNUM_WORLD].s.number=ENTITYNUM_WORLD;
    g_entities[ENTITYNUM_WORLD].classname="worldspawn";
    GscSession *s=gscTestSession=make();CHECK(s);
    CHECK(gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
    admit(s,cm);
    CHECK(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
    CHECK(gsc_session_select_r243_thread_start(s,error,sizeof(error)));
    CHECK(!GscTestSelectScriptDamage(s));
    CHECK(gsc_session_prepare_program(s,"maps/session_probe.gsc",1,&gscTestId,error,sizeof(error)));
    CHECK(gsc_session_prepare_runtime(s,gscTestId,error,sizeof(error)));
    if(backend)CHECK(gsc_session_select_stack_vm(s,gscTestId,error,sizeof(error)));
    vm=runtime_for_probe(s);CHECK(vm);
    if(backend==2)CHECK(detail(vm,NULL,8));
    committed=prepared=0;
    CHECK(GscTestEnter());CHECK(gsc_session_start(s,gscTestId,17000,error,sizeof(error)));GscTestLeave();
    CHECK(committed==1&&prepared==1&&detail(vm,"constructed",0)==42);
}
static void exercise(void){
    int dead=scenario&1,absent=scenario>=2&&scenario<8,fail=scenario>=4,rc;
    const char *consumer=scenario<2?"level.y=t.damageYaw;level.v=t.damageDir;":
        scenario<4?"":scenario<6?"level.y=t.damageYaw;":"level.v=t.damageDir;";
    snprintf(source,sizeof(source),"seed(){level.seed=41;}main(){t=level.actor;wait 0.05;"
        "level.amount=t.damageTaken;level.location=t.damageLocation;%slevel.returned=1;}",consumer);
    setup();phase();CHECK(detail(vm,"returned",0)==-1);
    C1ScriptDamage plan;
    int health;
    const float p[3]={absent?4:1,absent?6:2,8};
    uint64_t runtime=gsc_runtime_instance_identity(vm);
    CHECK(runtime&&G_Cod1ActorDamageApply(ref,39,runtime,dead?150:12,p,&plan)==C1_DAMAGE_APPLIED);
    CHECK(SDDeath(g_entities[144].health,&health)==dead);
    if(dead)g_entities[144].health=health;
    CHECK(G_Cod1ActorDamageComplete(ref,39,runtime,p,&plan,dead));
    CHECK(actorAmount==(dead?600:48));
    if(scenario==8)++cod1Sentients[7].serial;
    if(scenario==9)DamageTableReset();
    CHECK(GscTestEnter());begin();
    rc=gsc_session_r237_frame_phase_slice(gscTestSession,gscTestId,gen,0,NULL,error,sizeof(error));
    if(rc==1)CHECK(gsc_session_r237_frame_phase_slice(gscTestSession,gscTestId,gen,1,NULL,error,sizeof(error))==1);
    GscTestLeave();
    printf("vm=%d case=%d phase=%d health=%d amount=%d absent=%d reason=%s\n",
        backend,scenario,rc,g_entities[144].health,actorAmount,cod1Actors[5].damageDirectionUnavailable,rc?"ok":error);
    CHECK(reads==releases&&opened==1&&closed==1&&readOps==2);
    if(fail){
        CHECK(!rc&&!runtime_for_probe(gscTestSession));
        CHECK(strstr(error,scenario>=8?"field=damageTaken slot=144":scenario<6?"field=damageYaw slot=144":"field=damageDir slot=144"));
    }else{
        CHECK(rc==1&&detail(vm,"returned",0)==1&&detail(vm,"amount",0)==actorAmount&&detail(vm,"location",20));
        if(!absent)CHECK(detail(vm,"y",0)==53&&detail(vm,"v",21));
    }
    CHECK(gsc_session_destroy(gscTestSession,NULL,0));
}
int main(void){
    setvbuf(stdout,NULL,_IONBF,0);
    tables();
    for(backend=0;backend<3;backend++)
        for(scenario=0;scenario<10;scenario++)exercise();
    printf("PASS actors\n");
    return 0;
}
#include "gsc_postcohort_private.h"
int G_Cod1ActorPostCohortNative(GscSession*s,uint64_t i,uint64_t r,const void*l,char*e,size_t c){abort();return 0;}
int G_Cod1ActorPostCohortNativeCheck(GscSession*s,uint64_t i,uint64_t r,const void*l){abort();return 0;}
int G_Cod1ActorPostCohortNativeFinish(GscSession*s,uint64_t i,uint64_t r,const void*l,int ok){abort();return 0;}
