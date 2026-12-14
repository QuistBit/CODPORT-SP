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
static gclient_t controlled_client;
static int fault;
static int masks[]={0,1,0,1,0,1,32,16,0,1,0,0};
static int reloads[]={0,4,1,4,-1,0,0,0,0,0,0,0};
static void map_observe(void){
    if(scenario==29&&!fault&&calls&&detail(vm,NULL,13)){
        ++fault;DamageTableReset();
    }
}
static int GscTestModuleReadCurrent(void){
    cod1ActorRecord_t *a=cod1Actors+5;
    ++attempt;
    if(attempt==1){
        ++calls;
        CHECK(gscTestBusy&&level.time==17100&&detail(vm,NULL,12)&&actorAmount==77);
        CHECK(G_Cod1ActorDamageIdentity(ref)==39);
    }
    if(!fault&&attempt==2){
        switch(scenario){
        case 17:++cod1Sentients[7].serial;break;
        case 18:++a->serial;++a->turretMount.serial;++cod1Sentients[7].serial;break;
        case 19:a->nativeDataInitialized=0;break;
        case 20:a->nativeData.entity.nativeKind=4;break;
        case 21:a->nativeData.entity.cell01bc=0;break;
        case 22:a->nativeData.entity.cell01c0=0;break;
        case 23:++level.framenum;break;
        case 24:g_entities[144].client=&controlled_client;break;
        case 25:a->criticalBusy=1;break;
        case 26:cod1ActorByEntity[144]=0;break;
        case 27:++level.time;break;
        case 28:case 29:case 30:case 31:case 32:return 1;
        case 33:CHECK(detail(vm,NULL,15));break;
        case 34:DamageTableReset();break;
        case 35:++cod1EntityGeneration[144];break;
        default:return 1;
        }
        ++fault;
    }
    if(!fault&&attempt==3){
        if(scenario==28){++cod1EntityGeneration[144];g_entities[144].health=777;++fault;}
        if(scenario==30){CHECK(!detail(vm,NULL,6));++cod1Sentients[7].serial;++fault;}
        if(scenario==31){CHECK(!detail(vm,NULL,6));++level.framenum;++fault;}
        if(scenario==32){CHECK(!detail(vm,NULL,6));DamageTableReset();++fault;}
    }
    if(!fault&&scenario>=14&&scenario<=16&&detail(vm,NULL,14)&&detail(vm,NULL,11)==1){
        CHECK(actorAmount==77&&!a->damageWorldEpoch);
        if(scenario==14){CHECK(g_entities[144].health==-1100);g_entities[144].health=25;}
        if(scenario==15){a->critical.top=1;a->critical.stack[1]=11;a->turretMount.currentStack[0]=3;}
        if(scenario==16){g_reloading.integer=4;a->nativeData.entity.nativeEntityFlags|=1;}
        ++fault;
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
    unsigned mask=scenario<12?masks[scenario]:0;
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
    entity->health=scenario==10?0:scenario==11?-8:scenario==12?1:100;
    entity->takedamage=qfalse;entity->flags=FL_GODMODE;
    if(scenario==1||scenario==8){
        a->nativeData.entity.takedamage=0;entity->takedamage=qtrue;
    }
    if(scenario==12)a->critical.stack[0]=9;
    if(scenario==30||scenario==31||scenario==32)a->nativeData.entity.nativeEntityFlags|=1;
    g_reloading.integer=scenario<12?reloads[scenario]:0;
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
    fault=0;
    VectorSet(g_entities[144].r.currentOrigin,4,6,8);
    g_entities[144].inuse=g_entities[145].inuse=1;seed();
    g_entities[ENTITYNUM_WORLD].s.number=ENTITYNUM_WORLD;
    g_entities[ENTITYNUM_WORLD].classname="worldspawn";
    GscSession *s=gscTestSession=make();CHECK(s);
    CHECK(gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
    CHECK(gsc_session_select_root_map(s,&cm,error,sizeof(error)));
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
    int partial=0,rc,amount=(scenario==9||scenario==12||scenario==13||scenario==14)?300:12;
    int ignored=(scenario>=1&&scenario<=5)||scenario==8||scenario==9;
    int signal=!ignored&&scenario!=12;
    int dead=scenario==10||scenario==11||scenario==13;
    cod1ActorRecord_t *a=cod1Actors+5;
    gentity_t *entity=g_entities+144;
    snprintf(source,sizeof(source),"main(){t=getent(\"trigger\",\"targetname\");level.order=0;"
        "thread watcher(t);thread dead(t);wait 0.05;t endon(\"damage\");t endon(\"death\");"
        "t doDamage(%d,(1,2,8));level.live=1;level.before=level.order;}"
        "watcher(t){t waittill(\"damage\",n,w);level.order=level.order*10+1;level.n=n;level.w=w;}"
        "dead(t){t waittill(\"death\",v);level.order=level.order*10+2;level.z=v;}",amount);
    setup();phase();CHECK(GscTestEnter());begin();
    do{
        rc=gsc_session_r237_frame_phase_slice(gscTestSession,gscTestId,gen,0,expire,error,sizeof(error));
        if(rc==2)++partial;
        if(partial==1&&rc==2&&scenario<17)CHECK(field("live")==1&&field("order")==0);
    }while(rc==2&&partial<=3);
    if(rc==1)CHECK(gsc_session_r237_frame_phase_slice(gscTestSession,gscTestId,gen,1,NULL,error,sizeof(error))==1);
    GscTestLeave();
    printf("vm=%d case=%d phase=%d fault=%d health=%d pending=%d amount=%d world=%d order=%d partial=%d\n",
        backend,scenario,rc,fault,entity->health,a->deathPendingD0,actorAmount,
        rc?detail(vm,NULL,6):-1,rc?field("order"):-1,partial);
    CHECK(calls==1&&reads==releases&&opened==1&&closed==1&&readOps==2);
    if(scenario>=17){
        CHECK(fault==1&&!rc&&!runtime_for_probe(gscTestSession));
        CHECK(!a->deathPendingD0&&actorAmount==77&&!a->damageWorldEpoch&&!a->critical.command_count);
        CHECK(entity->health==(scenario==28?777:scenario==29?52:100));
    }else{
        CHECK(rc==1&&field("before")==0&&field("live")==1&&partial==1+signal+dead);
        CHECK(detail(vm,NULL,6)==signal&&!detail(vm,NULL,11)&&fault==(scenario>=14));
        CHECK(field("order")==(!signal?0:dead?21:1)&&a->deathPendingD0==(scenario==12));
        CHECK(a->alive==!dead&&!!entity->targetname==!dead);
        if(!signal){
            CHECK(!a->critical.command_count&&!a->damageWorldEpoch&&actorAmount==77);
            CHECK(entity->health==(ignored?100:1)&&field("n")==-1);
        }else{
            CHECK(actorAmount==amount*4&&field("n")==actorAmount&&detail(vm,"w",1));
            CHECK(entity->health==(scenario==10?-48:scenario==11?-56:scenario==13?-999:scenario==14?25:52));
            CHECK(a->damageWorldEpoch==ref.epoch&&a->damageLocation230==3);
            if(dead)CHECK(detail(vm,"z",1)&&a->critical.stack[0]==6&&a->critical.command_count==1);
            else if(scenario==15)CHECK(a->critical.stack[1]==11&&!a->critical.command_count);
            else CHECK(a->critical.stack[1]==7&&a->critical.command_count==1);
        }
    }
    CHECK(gsc_session_destroy(gscTestSession,NULL,0));
}
static void limits(void){
    C1ScriptDamage p={0};
    cod1ActorCriticalState_t q={0};
    float origin[]={4,6,8},point[]={1,2,8};
    q.stack[0]=2;
    CHECK(!SDPlan(SD_ACTOR,12,origin,point,INT32_MIN+47,0,4,&q,&p));
    CHECK(SDPlan(SD_ACTOR,12,origin,point,INT32_MIN+48,0,4,&q,&p)&&p.after==INT32_MIN);
    q.stack[0]=9;
    CHECK(!SDPlan(SD_ACTOR,12,origin,point,0,0,4,&q,&p));
    CHECK(!SDPlan(SD_ACTOR,12,origin,point,-8,0,4,&q,&p));
}
int main(void){
    setvbuf(stdout,NULL,_IONBF,0);
    tables();limits();
    for(backend=0;backend<3;backend++)
        for(scenario=0;scenario<=35;scenario++)exercise();
    printf("PASS admission\n");
    return 0;
}
#include "gsc_postcohort_private.h"
int G_Cod1ActorPostCohortNative(GscSession*s,uint64_t i,uint64_t r,const void*l,char*e,size_t c){abort();return 0;}
int G_Cod1ActorPostCohortNativeCheck(GscSession*s,uint64_t i,uint64_t r,const void*l){abort();return 0;}
int G_Cod1ActorPostCohortNativeFinish(GscSession*s,uint64_t i,uint64_t r,const void*l,int ok){abort();return 0;}
