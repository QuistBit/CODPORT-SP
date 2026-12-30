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
    CHECK(gsc_session_select_root_map(s,&cm,error,sizeof(error)));
    GscEntityFieldHost fields={NULL,ActorScriptClassify,ActorScriptFieldRead,ActorScriptFieldWrite};
    CHECK(gsc_session_select_map_items(s,&fields,error,sizeof(error)));
    CHECK(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
    CHECK(gsc_session_select_r243_thread_start(s,error,sizeof(error)));
    CHECK(GscTestSelectScriptDamage(s)&&!GscTestSelectScriptDamage(s));
    CHECK(gsc_session_prepare_program(s,"diagnostic/tree.gsc",1,&gscTestId,error,sizeof(error)));
    CHECK(gsc_session_prepare_runtime(s,gscTestId,error,sizeof(error)));
    if(backend)CHECK(gsc_session_select_stack_vm(s,gscTestId,error,sizeof(error)));
    vm=runtime_for_probe(s);CHECK(vm);
    if(backend==2)CHECK(detail(vm,NULL,8));
    CHECK(GscTestEnter());CHECK(gsc_session_start(s,gscTestId,17000,error,sizeof(error)));GscTestLeave();
}

static int field(const char *n){return detail(vm,n,0);}

static void exercise(void){
    int dead=scenario&1,absent=scenario>=2,fail=scenario>=4,partial=0,rc;
    const char *consumer=scenario<2?"level.y=t.damageYaw;level.v=t.damageDir;":
        scenario<4?"":scenario<6?"level.y=t.damageYaw;":"level.v=t.damageDir;";
    snprintf(source,sizeof(source),"main(){t=getent(\"trigger\",\"targetname\");level.order=0;"
        "thread watcher(t);thread dead(t);wait 0.05;t doDamage(%d,%s);level.before=level.order;}"
        "watcher(t){t waittill(\"damage\",n,w);level.order=level.order*10+1;level.n=n;level.w=w;"
        "level.amount=t.damageTaken;level.location=t.damageLocation;%slevel.returned=1;}"
        "dead(t){t waittill(\"death\",v);level.order=level.order*10+2;level.z=v;}",
        dead?150:12,absent?"(4,6,8)":"(1,2,8)",consumer);
    setup();phase();CHECK(GscTestEnter());begin();
    do{
        rc=gsc_session_r237_frame_phase_slice(gscTestSession,gscTestId,gen,0,expire,error,sizeof(error));
        if(rc==2)++partial;
        if(partial==1&&rc==2)CHECK(field("before")==0&&field("order")==0);
    }while(rc==2&&partial<=3);
    if(rc==1)CHECK(gsc_session_r237_frame_phase_slice(gscTestSession,gscTestId,gen,1,NULL,error,sizeof(error))==1);
    GscTestLeave();
    cod1ActorRecord_t *a=cod1Actors+5;
    printf("vm=%d case=%d phase=%d health=%d amount=%d absent=%d order=%d partial=%d reason=%s\n",
        backend,scenario,rc,g_entities[144].health,actorAmount,a->damageDirectionUnavailable,
        rc?field("order"):-1,partial,rc?"ok":error);
    CHECK(calls==1&&reads==releases&&opened==1&&closed==1&&readOps==2);
    CHECK(a->damageWorldEpoch==ref.epoch&&a->damageDirectionUnavailable==absent);
    CHECK(actorAmount==(dead?600:48)&&a->critical.command_count==1);
    if(fail){
        CHECK(!rc&&!runtime_for_probe(gscTestSession)&&partial==1+dead);
        CHECK(strstr(error,scenario<6?"field=damageYaw slot=144":"field=damageDir slot=144"));
    }else{
        CHECK(rc==1&&field("before")==0&&field("returned")==1&&partial==2+dead);
        CHECK(!detail(vm,NULL,11)&&field("order")== (dead?21:1));
        CHECK(field("n")==actorAmount&&detail(vm,"w",1)&&(!dead||detail(vm,"z",1)));
        CHECK(field("amount")==actorAmount&&detail(vm,"location",20));
        if(!absent)CHECK(field("y")==53&&detail(vm,"v",21));
    }
    CHECK(gsc_session_destroy(gscTestSession,NULL,0));
}
int main(void){
    setvbuf(stdout,NULL,_IONBF,0);
    tables();
    for(backend=0;backend<3;backend++)
        for(scenario=0;scenario<8;scenario++)exercise();
    printf("PASS fields\n");
    return 0;
}
#include "gsc_postcohort_private.h"
int G_Cod1ActorPostCohortNative(GscSession*s,uint64_t i,uint64_t r,const void*l,char*e,size_t c){abort();return 0;}
int G_Cod1ActorPostCohortNativeCheck(GscSession*s,uint64_t i,uint64_t r,const void*l){abort();return 0;}
int G_Cod1ActorPostCohortNativeFinish(GscSession*s,uint64_t i,uint64_t r,const void*l,int ok){abort();return 0;}
