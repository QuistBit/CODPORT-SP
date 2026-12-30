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
#include "gsc_host/g_cod1_damage_command.inc"
#include "gsc_world_event.h"
static int fault,preDrop,observedFinal;
static void map_observe(void){
    if(scenario==17&&fault==0&&calls&&detail(vm,NULL,13)){
        ++fault;++level.framenum;
    }
}
static int forbidden(const void *p,GscWorldEvent e){abort();return 0;}
static int testgate(void *p){return 1;}
static uintptr_t previous;
static GscDamageGate seen;
static GscDamageRequest copy;
static int wrapper(void *u,const GscDamageRequest *q,GscDamageGate gate,uintptr_t token){
    int ok;
    CHECK(q->session==gscTestId&&q->now_ms==level.time&&q->owner.generation==3);
    if(previous)CHECK(!gate(previous,q,DD_CHECK,0,testgate,&fault));
    previous=token;seen=gate;copy=*q;
    if(scenario==19||scenario==20){
        CHECK(!gate(token,scenario==19?&copy:q,scenario==19?DD_CHECK:DD_DEATH,0,testgate,&fault));
        ++fault;ok=0;
    }else ok=GscTestDamageDispatch(u,q,gate,token);
    preDrop=detail(vm,NULL,11);
    return ok;
}
static int finished,killed,atfinish,actorAmount,seal;
static int acquire(GscEntityRef q,C1DamageInputs *in){
    CHECK(G_Cod1EntitySameAllocation(&q)&&q.slot==144&&level.time==17100);
    CHECK(gscTestBusy&&detail(vm,NULL,12)&&actorAmount==77);
    CHECK(detail(vm,NULL,16)==(scenario!=0));
    ++calls;
    in->serial=seal=39;in->coefficient=4;in->prospective.stack[0]=(scenario==3||scenario==4)?9:2;
    if(scenario>=10&&scenario<=14){fault=1;mutate=scenario-9;}
    if(scenario==15){fault=1;++seal;}
    if(scenario==18){
        GscWorldEvent e={q,q.epoch,1,1};
        CHECK(gsc_session_world_event(gscTestSession,gscTestId,e,forbidden,&fault)==-1);
        ++fault;
    }
    if(scenario==21){CHECK(detail(vm,NULL,15));++fault;}
    return 1;
}
static int current(GscEntityRef q,uint64_t serial){
    if(!fault&&scenario==16&&g_entities[144].health!=100){
        ++tailRef.generation;g_entities[144].health=777;++fault;
    }
    if(!fault&&scenario==2&&detail(vm,NULL,14)&&detail(vm,NULL,11)==1){
        CHECK(g_entities[144].health==-1100);
        g_entities[144].health=25;++fault;
    }
    return serial==seal&&G_Cod1EntitySameAllocation(&q);
}
static int complete(GscEntityRef q,uint64_t serial,const C1ScriptDamage *p,int dead){
    CHECK(current(q,serial)&&detail(vm,NULL,12)&&actorAmount==77);
    observedFinal=g_entities[144].health;
    CHECK(p->hasDirection&&p->direction[0]==0.6f&&p->direction[1]==0.8f&&p->direction[2]==0);
    ++finished;atfinish=detail(vm,NULL,11);killed=dead;actorAmount=p->take;
    return 1;
}
static C1DamageProvider provider={acquire,current,complete};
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
static void setup(void){
    GscPlayerNativeHost p={NULL,player};
    GscMapExecutionCertificate cm={ref.epoch,map};
    tick=calls=observed=mutate=attempt=0;map_live=1;tailRef=kid=ref;kid.slot++;
    memset(g_entities,0,sizeof(g_entities));memset(&level,0,sizeof(level));
    level.time=17000;g_gametype.integer=GT_SINGLE_PLAYER;
    fault=observedFinal=0;preDrop=-1;
    finished=killed=atfinish=0;actorAmount=77;
    g_entities[144].takedamage=qtrue;g_entities[144].health=scenario==3?1:100;
    VectorSet(g_entities[144].r.currentOrigin,4,6,8);
    g_entities[144].inuse=g_entities[145].inuse=1;
    g_entities[ENTITYNUM_WORLD].s.number=ENTITYNUM_WORLD;
    g_entities[ENTITYNUM_WORLD].classname="worldspawn";
    GscSession *s=gscTestSession=make();CHECK(s);
    CHECK(gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
    CHECK(gsc_session_select_root_map(s,&cm,error,sizeof(error)));
    CHECK(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
    CHECK(gsc_session_select_r243_thread_start(s,error,sizeof(error)));
    if(scenario>=10){
        GscDamageHost h={&provider,wrapper};
        CHECK(gsc_session_select_damage(s,&h));
    }else CHECK(GscTestSelectScriptDamage(s,&provider));
    CHECK(!GscTestSelectScriptDamage(s,&provider));
    CHECK(gsc_session_prepare_program(s,"diagnostic/tree.gsc",1,&gscTestId,error,sizeof(error)));
    CHECK(gsc_session_prepare_runtime(s,gscTestId,error,sizeof(error)));
    if(backend)CHECK(gsc_session_select_stack_vm(s,gscTestId,error,sizeof(error)));
    vm=runtime_for_probe(s);CHECK(vm);
    if(backend==2)CHECK(detail(vm,NULL,8));
    CHECK(GscTestEnter());CHECK(gsc_session_start(s,gscTestId,17000,error,sizeof(error)));GscTestLeave();
}

static void finish(void){
    if(previous)CHECK(!seen(previous,&copy,DD_DAMAGE,1,testgate,&fault));
    CHECK(gsc_session_destroy(gscTestSession,NULL,0));
    CHECK(reads==releases);
}
static int field(const char *n){return detail(vm,n,0);}
static void positive(void){
    scenario=0;
    strcpy(source,"main(){t=getent(\"trigger\",\"targetname\");level.order=0;"
        "thread watcher(t,1);thread cancelled(t);thread watcher(t,2);wait 0.05;"
        "thread fire(t);t notify(\"damage\",13,t);level.before=level.order;}"
        "fire(t){x=3;t endon(\"damage\");t endon(\"stop\");t DoDamage(12,(1,2,8));"
        "x=x+1;level.live=x;t waittill(\"damage\",v,y);level.again=x+v;level.order=level.order*10+3;}"
        "watcher(t,d){t waittill(\"damage\",n,w);level.order=level.order*10+d;level.n=n;level.w=w;}"
        "cancelled(t){t endon(\"damage\");t waittill(\"damage\",a,b);level.bad=1;}");
    setup();phase();phase();
    printf("mode=%d health=%d calls=%d finish=%d queued=%d order=%d again=%d n=%d live=%d\n",
        backend,g_entities[144].health,calls,finished,atfinish,field("order"),field("again"),field("n"),field("live"));
    CHECK(calls==1&&finished==1&&!killed&&actorAmount==48&&atfinish==2&&g_entities[144].health==52);
    CHECK(field("bad")==-1&&field("before")==0&&field("n")==48&&field("live")==4&&field("again")==17);
    CHECK(field("order")==312&&detail(vm,"w",1)&&!detail(vm,NULL,11)&&!detail(vm,NULL,5));
    finish();
}
static void outcome(void){
    strcpy(source,"main(){t=getent(\"trigger\",\"targetname\");level.order=0;"
        "thread watcher(t);thread dead(t);wait 0.05;t endon(\"damage\");t endon(\"death\");"
        "t doDamage(300,(1,2,8));level.live=1;level.before=level.order;}"
        "watcher(t){t waittill(\"damage\",n,w);level.order=level.order*10+1;level.n=n;level.w=w;}"
        "dead(t){t waittill(\"death\",v);level.order=level.order*10+2;level.z=v;}");
    setup();phase();CHECK(GscTestEnter());begin();
    int partial=0,rc;
    do{
        rc=gsc_session_r237_frame_phase_slice(gscTestSession,gscTestId,gen,0,expire,error,sizeof(error));
        if(rc==2)++partial;
        if(partial==1)CHECK(field("live")==1&&field("order")==0);
    }while(rc==2&&partial<=3);
    CHECK(rc==1&&gsc_session_r237_frame_phase_slice(gscTestSession,gscTestId,gen,1,NULL,error,sizeof(error))==1);
    GscTestLeave();
    printf("mode=%d case=%d health=%d finish=%d killed=%d queued=%d order=%d n=%d partial=%d\n",
        backend,scenario,g_entities[144].health,finished,killed,atfinish,field("order"),field("n"),partial);
    CHECK(calls==1&&field("before")==0&&partial==1+atfinish);
    if(scenario==3)CHECK(!finished&&actorAmount==77&&g_entities[144].health==1&&field("order")==0&&detail(vm,NULL,6)==0);
    else{
        CHECK(finished==1&&field("n")==actorAmount&&detail(vm,"w",1)&&detail(vm,NULL,6)==1);
        if(scenario==1)CHECK(killed&&observedFinal==-999&&actorAmount==1200&&field("order")==21&&detail(vm,"z",1));
        else CHECK(!killed&&observedFinal==(scenario==2?25:1)&&actorAmount==(scenario==2?1200:99)&&field("order")==1);
    }
    finish();
}
static void negative(void){
    strcpy(source,"main(){t=getent(\"trigger\",\"targetname\");thread watcher(t);wait 0.05;"
        "t DoDamage(12,(1,2,8));level.bad=1;}"
        "watcher(t){t waittill(\"damage\",n,w);level.bad=n;}");
    setup();phase();CHECK(GscTestEnter());begin();
    int rc=gsc_session_r237_frame_phase_slice(gscTestSession,gscTestId,gen,0,NULL,error,sizeof(error));
    GscTestLeave();
    printf("reject mode=%d case=%d phase=%d fault=%d queue=%d health=%d calls=%d finish=%d\n",
        backend,scenario,rc,fault,preDrop,g_entities[144].health,calls,finished);
    CHECK(fault==1&&preDrop==0&&!finished);
    if(scenario==11){
        CHECK(rc==1&&runtime_for_probe(gscTestSession)==vm&&field("bad")==-1);
        CHECK(detail(vm,NULL,10)>=1&&!detail(vm,NULL,11));
    }else CHECK(!rc&&!runtime_for_probe(gscTestSession));
    CHECK(g_entities[144].health==(scenario==16?777:scenario==17?52:100));
    finish();
}
int main(void){
    setvbuf(stdout,NULL,_IONBF,0);
    for(backend=0;backend<3;backend++){
        positive();
        for(scenario=1;scenario<=4;++scenario)outcome();
        for(scenario=10;scenario<=21;++scenario)negative();
    }
    printf("PASS command\n");
    return 0;
}
#include "gsc_postcohort_private.h"
int G_Cod1ActorPostCohortNative(GscSession*s,uint64_t i,uint64_t r,const void*l,char*e,size_t c){abort();return 0;}
int G_Cod1ActorPostCohortNativeCheck(GscSession*s,uint64_t i,uint64_t r,const void*l){abort();return 0;}
int G_Cod1ActorPostCohortNativeFinish(GscSession*s,uint64_t i,uint64_t r,const void*l,int ok){abort();return 0;}
