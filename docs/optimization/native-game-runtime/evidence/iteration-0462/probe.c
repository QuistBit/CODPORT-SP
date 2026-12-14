#include "g_local.h"
#include "gsc_session.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_gsc_combat.h"
#include <stdarg.h>
static int EntitySetModel(void*,const GscEntityRef*,const char*,char*,size_t);
#include "session_fixture.inc"
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
vmCvar_t g_gametype;
static int gscTestBusy,gscTestCompleted,gscTestStopRequested,gscTestEntityMode=43;
static int cod1EntityActive=1,cod1EntityReady=1;
static uint64_t cod1EntityEpoch=77;
static struct {int nativeThreads;} gscTestTurret={1};
static int observed,attempt,mutate;
static int EntitySpawn(void*u,const char*n,const float*x,GscEntityRef*r,char*e,size_t c){abort();return 0;}
static int EntitySpawnWithFlags(void*u,const char*n,const float*x,int32_t f,GscEntityRef*r,char*e,size_t c){abort();return 0;}
static int EntitySetModel(void*u,const GscEntityRef*q,const char*s,char*e,size_t c){abort();return 0;}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*r,char*e,size_t c,int(*f)(void*),void*p){abort();return 0;}
int G_Cod1EntitySameAllocation(const GscEntityRef *q){
    return q&&q->epoch==cod1EntityEpoch&&q->slot<MAX_GENTITIES&&g_entities[q->slot].inuse&&
        (!memcmp(q,&tailRef,sizeof(*q))||!memcmp(q,&kid,sizeof(*q)));
}
int G_Cod1EntityCapture(const gentity_t *e,GscEntityRef *out){
    if(e!=g_entities+144&&e!=g_entities+145)return 0;
    *out=e==g_entities+144?tailRef:kid;
    return G_Cod1EntitySameAllocation(out);
}
static int EntityValidate(void *u,const GscEntityRef *q){
    int ok=G_Cod1EntitySameAllocation(q);
    if(mutate&&mutate<=5){
        int kind=mutate;mutate=0;
        if(kind==1)++tailRef.generation;
        if(kind==2)map_live=0;
        if(kind==3)++level.framenum;
        if(kind==4)g_entities[ENTITYNUM_WORLD].classname=NULL;
        if(kind==5)++level.time;
    }
    return ok;
}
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
static int GscTestModuleReadCurrent(void){++attempt;
    if(mutate==6&&attempt==1){mutate=0;level.time++;}
    if(mutate==7&&attempt==3){mutate=0;level.framenum++;}
    return 1;}
qboolean G_Cod1MapEntities(void){return qtrue;}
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
static int tick;
static int expire(void){return 1;}
static void begin(void){
    level.time=17000+(++tick)*50;level.framenum=tick;
    CHECK(gsc_session_r237_frame_begin(gscTestSession,gscTestId,level.time,&gen,error,sizeof(error)));
}
static void phase(void){
    begin();
    CHECK(gsc_session_r237_frame_phase_slice(gscTestSession,gscTestId,gen,0,NULL,error,sizeof(error))==1);
    CHECK(gsc_session_r237_frame_phase_slice(gscTestSession,gscTestId,gen,1,NULL,error,sizeof(error)));
}
static void setup(void){
    GscPlayerNativeHost p={NULL,player};
    GscMapExecutionCertificate cm={ref.epoch,map};
    tick=calls=observed=mutate=attempt=0;map_live=1;tailRef=kid=ref;kid.slot++;
    memset(g_entities,0,sizeof(g_entities));memset(&level,0,sizeof(level));
    level.time=17000;g_gametype.integer=GT_SINGLE_PLAYER;
    g_entities[144].inuse=g_entities[145].inuse=1;
    g_entities[ENTITYNUM_WORLD].s.number=ENTITYNUM_WORLD;
    g_entities[ENTITYNUM_WORLD].classname="worldspawn";
    GscSession *s=gscTestSession=make();CHECK(s);
    CHECK(gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
    CHECK(gsc_session_select_root_map(s,&cm,error,sizeof(error)));
    CHECK(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
    CHECK(gsc_session_select_r243_thread_start(s,error,sizeof(error)));
    CHECK(gsc_session_prepare_program(s,"diagnostic/tree.gsc",1,&gscTestId,error,sizeof(error)));
    CHECK(gsc_session_prepare_runtime(s,gscTestId,error,sizeof(error)));
    if(backend)CHECK(gsc_session_select_stack_vm(s,gscTestId,error,sizeof(error)));
    vm=runtime_for_probe(s);CHECK(vm);
    if(backend==2)CHECK(detail(vm,NULL,8));
    CHECK(gsc_session_start(s,gscTestId,17000,error,sizeof(error)));
    phase();
}
static void finish(void){
    CHECK(gsc_session_destroy(gscTestSession,NULL,0));
    CHECK(reads==releases);
}
static GscCombatEventTicket capture(gentity_t *a){
    GscCombatEventTicket t;
    G_Cod1GscTestCombatCapture(g_entities+144,a,&t);
    CHECK(t.tracked&&t.sourceTracked==1);
    return t;
}
static void deliver(GscCombatEventTicket *t,int amount,int count){
    observed=0;++calls;
    int ok=amount?G_Cod1GscTestCombatDamageEvent(t,amount):G_Cod1GscTestCombatDeathEvent(t);
    if(observed!=count)printf("attempt=%d ok=%d actual=%d expected=%d issued=%d err=%s\n",
        attempt,ok,observed,count,detail(vm,NULL,6),gsc_runtime_error(vm));
    CHECK(ok==G_Cod1GscTestCombatCurrent(t)&&observed==count);
}
static void positive(void){
    scenario=0;
    strcpy(source,"main(){t=getent(\"trigger\",\"targetname\");t waittill(\"damage\",n,w);"
       "level.n=n;level.w=w;level.d=isdefined(w);x=spawnstruct();level.separate=(x!=w);"
       "t waittill(\"damage\",m,v);level.alias=(w==v);"
       "t waittill(\"death\",z);level.z=z;level.old=(w==level.w);level.changed=(z!=w);wait 0.05;level.done=isdefined(w);}");
    setup();
    GscCombatEventTicket t=capture(g_entities+ENTITYNUM_WORLD);
    CHECK(t.source.kind==COD1_DAMAGE_SOURCE_WORLD&&t.attacker.kind==GSC_EVENT_UNDEFINED);
    CHECK(!detail(vm,NULL,6));
    CHECK(detail(vm,NULL,5)==(backend==2));
    printf("archives=%d\n",detail(vm,NULL,5));
    begin();
    deliver(&t,48,1);deliver(&t,79,0);
    CHECK(detail(vm,"n",0)==-1);
    CHECK(gsc_session_r237_frame_phase_slice(gscTestSession,gscTestId,gen,0,expire,error,sizeof(error))==2);
    CHECK(detail(vm,"n",0)==48&&detail(vm,NULL,5)==(backend==2));
    printf("partial mode=%d frame=%d t=%d n=48\n",backend,tick,level.time);
    CHECK(gsc_session_r237_frame_phase_slice(gscTestSession,gscTestId,gen,0,NULL,error,sizeof(error))==1);
    CHECK(gsc_session_r237_frame_phase_slice(gscTestSession,gscTestId,gen,1,NULL,error,sizeof(error))==1);
    CHECK(detail(vm,"n",0)==48&&detail(vm,"n",9)&&detail(vm,"d",0)==1&&detail(vm,"separate",0)==1);
    CHECK(detail(vm,"w",1)&&detail(vm,NULL,6)==1);
    deliver(&t,13,1);phase();
    CHECK(detail(vm,"alias",0)==1&&detail(vm,NULL,6)==1);
    CHECK(detail(vm,NULL,7));deliver(&t,0,1);phase();
    CHECK(detail(vm,"changed",0)==1&&detail(vm,"old",0)==1&&detail(vm,"z",3)&&detail(vm,NULL,6)==2);
    phase();phase();
    CHECK(detail(vm,"done",0)==1);
    finish();
}
static void negative(void){
    strcpy(source,"main(){t=getent(\"trigger\",\"targetname\");t waittill(\"damage\",n,w);level.n=n;wait 0.05;}");
    setup();CHECK(detail(vm,NULL,4));
    GscCombatEventTicket t=capture(g_entities+ENTITYNUM_WORLD);
    switch(scenario){
    case 1:case 2:case 3:case 4:case 5:case 6:case 7:mutate=scenario;break;
    case 8:t.attackerAddress=g_entities+145;break;
    case 9:t.ownerAddress=g_entities+145;break;
    case 10:++t.source.worldEpoch;break;
    case 11:t.attacker.kind=GSC_EVENT_ENTITY;t.attacker.entity=kid;break;
    case 12:++gscTestId;break;
    case 13:++t.owner.generation;break;
    case 14:case 15:break;
    case 16:level.restarted=1;break;
    case 17:gscTestTurret.nativeThreads=0;break;
    case 18:map_live=0;break;
    default:abort();
    }
    if(scenario==15)CHECK(G_Cod1GscTestCombatDamageEvent(&t,0));
    else deliver(&t,scenario==14?-2:48,0);
    CHECK(!mutate&&!observed&&!detail(vm,NULL,6)&&detail(vm,"n",0)==-1&&!gscTestBusy);
    if(scenario==12)--gscTestId;
    gscTestTurret.nativeThreads=1;
    finish();
}
static void controls(void){
    scenario=19;
    strcpy(source,"main(){t=getent(\"trigger\",\"targetname\");t waittill(\"damage\",n,w);"
       "level.n=n;level.d=isdefined(w);t waittill(\"death\",v);level.a=(v==getent(\"actor\",\"targetname\"));wait 0.05;}");
    setup();
    GscCombatEventTicket t=capture(NULL);
    CHECK(t.source.kind==COD1_DAMAGE_SOURCE_NONE);deliver(&t,48,1);phase();
    CHECK(detail(vm,"n",0)==48&&detail(vm,"d",0)==0);
    t=capture(g_entities+145);
    CHECK(t.source.kind==COD1_DAMAGE_SOURCE_ENTITY);deliver(&t,0,1);phase();
    CHECK(detail(vm,"a",0)==1&&detail(vm,NULL,6)==0);
    finish();
    scenario=20;
    strcpy(source,"main(){t=getent(\"trigger\",\"targetname\");t endon(\"death\");t waittill(\"death\",w);level.bad=1;}");
    setup();t=capture(g_entities+ENTITYNUM_WORLD);
    deliver(&t,0,0);
    CHECK(detail(vm,NULL,6)==1&&!detail(vm,NULL,5));
    CHECK(detail(vm,"bad",0)==-1&&detail(vm,NULL,10)==1);
    finish();
}
int main(void){
    setvbuf(stdout,NULL,_IONBF,0);
    for(backend=0;backend<3;backend++){
        positive();
        for(scenario=1;scenario<=18;++scenario)negative();
        controls();
        printf("PASS mode=%d refusals=18 none=1 entity=1 endon=1\n",backend);
    }
    printf("PASS world\n");
    return 0;
}
#include "gsc_postcohort_private.h"
int G_Cod1ActorPostCohortNative(GscSession*s,uint64_t i,uint64_t r,const void*l,char*e,size_t c){abort();return 0;}
int G_Cod1ActorPostCohortNativeCheck(GscSession*s,uint64_t i,uint64_t r,const void*l){abort();return 0;}
int G_Cod1ActorPostCohortNativeFinish(GscSession*s,uint64_t i,uint64_t r,const void*l,int ok){abort();return 0;}
