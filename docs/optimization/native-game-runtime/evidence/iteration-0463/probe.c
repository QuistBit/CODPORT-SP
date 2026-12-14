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
static int field(const char *name){return detail(vm,name,0);}
static void compare(int late,int stop){
    scenario=1+late+stop;
    snprintf(source,sizeof(source),"main(){t=getent(\"trigger\",\"targetname\");level.order=0;"
        "thread watcher(t,1,%d);thread cancelled(t);thread watcher(t,2,0);%s"
        "thread fire(t);t notify(\"damage\",13,t);%slevel.before=level.order;}"
        "fire(t){x=3;t endon(\"damage\");t endon(\"stop\");t notify(\"damage\",48,t);"
        "x=x+1;level.live=x;t waittill(\"damage\",v,y);level.again=x+v;level.order=level.order*10+3;}"
        "watcher(t,d,late){if(late)t waittill(\"go\");t waittill(\"damage\",n,w);"
        "level.order=level.order*10+d;level.n=n;level.same=(w==t);}"
        "cancelled(t){t endon(\"damage\");t waittill(\"damage\",a,b);level.bad=1;}",
        late,late?"t notify(\"go\");wait 0.05;":"",stop?"t notify(\"stop\");":"");
    setup();
    if(late){phase();phase();}
    int o=field("order"),x=field("live"),a=field("again");
    printf("mode=%d late=%d stop=%d live=%d order=%d again=%d pending=%d archives=%d\n",
        backend,late,stop,x,o,a,detail(vm,NULL,11),detail(vm,NULL,5));
    CHECK(field("bad")==-1&&field("before")==0&&field("n")==48&&field("same")==1);
#ifdef BASELINE
    CHECK(o==21&&x==-1&&a==-1);
#else
    CHECK(o==(stop?21:late?321:312)&&x==4&&a==(stop?-1:17));
#endif
    CHECK(!detail(vm,NULL,11)&&!detail(vm,NULL,5));
    finish();
}
static void grouped(void){
    scenario=4;
    strcpy(source,"main(){t=getent(\"trigger\",\"targetname\");level.order=0;"
        "thread watcher(t,1,1);thread watcher(t,2,0);thread watcher(t,3,1);"
        "thread watcher(t,4,0);thread watcher(t,5,1);thread watcher(t,6,0);"
        "t notify(\"go\");wait 0.05;t waittill(\"other\");}"
        "watcher(t,d,late){if(late)t waittill(\"go\");t waittill(\"damage\",n,w);"
        "level.order=level.order*10+d;level.w=w;level.n=n;}");
    setup();phase();phase();
    GscCombatEventTicket ticket=capture(g_entities+ENTITYNUM_WORLD);
    deliver(&ticket,48,6);
    CHECK(field("order")==0&&detail(vm,NULL,11)==6);
    begin();
    int partial=0,rc;
    do{
        rc=gsc_session_r237_frame_phase_slice(gscTestSession,gscTestId,gen,0,expire,error,sizeof(error));
        if(rc==2)++partial;
        CHECK(detail(vm,NULL,11)==6-partial);
    }while(rc==2&&partial<=6);
    CHECK(rc==1&&partial==6);
    CHECK(gsc_session_r237_frame_phase_slice(gscTestSession,gscTestId,gen,1,NULL,error,sizeof(error))==1);
    printf("group mode=%d order=%d partial=%d archives=%d\n",backend,field("order"),partial,detail(vm,NULL,5));
    CHECK(field("n")==48&&detail(vm,"w",1)&&detail(vm,NULL,6)==1);
#ifdef BASELINE
    CHECK(field("order")==654321);
#else
    CHECK(field("order")==246135);
#endif
    finish();
}
static void mixed(void){
    scenario=5;
    strcpy(source,"main(){t=getent(\"trigger\",\"targetname\");level.order=0;"
        "thread matchone(t);thread anyvalue(t);thread matchtwo(t);"
        "t notify(\"signal\",\"one\");wait 0.05;level.first=level.order;"
        "t notify(\"signal\",\"two\");}"
        "matchone(t){t waittillmatch(\"signal\",\"one\");level.order=level.order*10+1;}"
        "anyvalue(t){t waittill(\"signal\",n);level.order=level.order*10+2;}"
        "matchtwo(t){t waittillmatch(\"signal\",\"two\");level.order=level.order*10+3;}");
    setup();phase();phase();
    printf("mixed mode=%d first=%d final=%d\n",backend,field("first"),field("order"));
#ifdef BASELINE
    CHECK(field("first")==21&&field("order")==213);
#else
    CHECK(field("first")==12&&field("order")==123);
#endif
    CHECK(!detail(vm,NULL,11)&&!detail(vm,NULL,5));
    finish();
}
int main(void){
    setvbuf(stdout,NULL,_IONBF,0);
    for(backend=0;backend<3;backend++){
        compare(0,0);compare(1,0);compare(1,1);grouped();mixed();
    }
    printf("PASS compare\n");
    return 0;
}
#include "gsc_postcohort_private.h"
int G_Cod1ActorPostCohortNative(GscSession*s,uint64_t i,uint64_t r,const void*l,char*e,size_t c){abort();return 0;}
int G_Cod1ActorPostCohortNativeCheck(GscSession*s,uint64_t i,uint64_t r,const void*l){abort();return 0;}
int G_Cod1ActorPostCohortNativeFinish(GscSession*s,uint64_t i,uint64_t r,const void*l,int ok){abort();return 0;}
