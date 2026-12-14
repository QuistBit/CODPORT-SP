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
#include "shared.inc"
#include "gsc_host/g_cod1_damage_table.inc"
#include "registry.inc"
#include "filesystem.inc"
#define actorAmount cod1Actors[5].damageTaken21c
static int EntityValidate(void *u,const GscEntityRef *q){
    int ok=G_Cod1EntitySameAllocation(q);
    if(mutate&&mutate<=5){
        int kind=mutate;mutate=0;
        if(kind==1)++cod1EntityGeneration[144];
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
static int fault,preDrop,observedFinal;
static void map_observe(void){
    if((scenario==17||scenario==31)&&fault==0&&calls&&detail(vm,NULL,13)){
        ++fault;if(scenario==17)++level.framenum;else DamageTableReset();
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
static int finished,killed,atfinish,seal;
static int acquire(GscEntityRef q,uint64_t serial){
    CHECK(G_Cod1EntitySameAllocation(&q)&&q.slot==144&&level.time==17100);
    CHECK(gscTestBusy&&detail(vm,NULL,12)&&actorAmount==77);
    CHECK(detail(vm,NULL,16)==(scenario!=0&&scenario!=9));
    ++calls;
    cod1ActorLease_t lease;
    cod1ActorCriticalSnapshot_t snapshot;
    CHECK(serial==39&&ActorCriticalCapture(&q,&lease)&&G_Cod1ActorCriticalRead(&lease,&snapshot,NULL,0));
    CHECK(snapshot.lease.serial==serial&&snapshot.native_cell02a4==1);
    CHECK(snapshot.stack[snapshot.top]==((scenario==3||scenario==4||scenario==5)?9:(scenario==6||scenario==8)?11:2));
    if(scenario==7){
        C1NormalRecord *n=calloc(1,sizeof(*n));CHECK(n&&!cod1NormalRecords[5]);
        n->lease=lease;n->runtime=gsc_runtime_instance_identity(vm);n->catalog=56;
        n->resources=cod1ScriptedResources.revision=9;n->present=1;n->revision=1;
        cod1ScriptedResources.epoch=q.epoch;
        cod1GenericActors[5]=(C1GARecord){1,lease,n->runtime,56};
        cod1Actors[5].scriptedAux.record=FRESH_AUX_OWNED;cod1NormalRecords[5]=n;
        CHECK(ActorDamageExitNineReady(&lease,n->runtime));
        ++n->catalog;CHECK(!ActorDamageExitNineReady(&lease,n->runtime));--n->catalog;
        ++n->resources;CHECK(!ActorDamageExitNineReady(&lease,n->runtime));--n->resources;
        ++n->lease.serial;CHECK(!ActorDamageExitNineReady(&lease,n->runtime));--n->lease.serial;
        ++n->clockSelection;CHECK(!ActorDamageExitNineReady(&lease,n->runtime));--n->clockSelection;
    }
    seal=39;
    if(scenario==22){++cod1Sentients[7].serial;++fault;}
    if(scenario==23){++cod1Actors[5].serial;++cod1Actors[5].turretMount.serial;++cod1Sentients[7].serial;++fault;}
    if(scenario==24){cod1Actors[5].criticalBusy=1;++fault;}
    if(scenario==25){cod1Actors[5].turretMount.currentTop=6;++fault;}
    if(scenario==26){cod1Actors[5].critical.top=6;++fault;}
    if(scenario==27){cod1Actors[5].turretMount.serial=38;++fault;}
    if(scenario==28){cod1SentientByEntity[144]=0;++fault;}
    if(scenario==29){cod1Actors[5].critical.stack[0]=9;cod1Actors[5].critical.top=0;CHECK(cod1DamageTable.values[2]==-0.25f);++fault;}
    if(scenario==30){DamageTableReset();++fault;}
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
        ++cod1EntityGeneration[144];g_entities[144].health=777;++fault;
    }
    if(!fault&&scenario==2&&detail(vm,NULL,14)&&detail(vm,NULL,11)==1){
        CHECK(g_entities[144].health==-1100);
        g_entities[144].health=25;++fault;
    }
    cod1ActorRecord_t *a=cod1Actors+5;
    if(!fault&&scenario==9&&detail(vm,NULL,14)&&detail(vm,NULL,11)==2){
        CHECK(actorAmount==77&&!a->damageWorldEpoch&&a->critical.top==0);
        a->critical.top=1;a->critical.stack[1]=11;a->turretMount.currentStack[0]=3;++fault;
    }
    if(!finished&&a->damageWorldEpoch==q.epoch){
        ++finished;observedFinal=g_entities[144].health;killed=observedFinal<=0;atfinish=detail(vm,NULL,11);
        CHECK(detail(vm,NULL,12)&&actorAmount==(scenario==0?48:scenario==9?30:scenario==4||scenario==8?99:1200));
        CHECK(a->damageYaw220==53&&a->damageLocation230==3&&a->turretMount.currentTop==0);
        CHECK(a->turretMount.currentStack[0]==(scenario==9?3:2));
        if(killed){
            CHECK(!a->alive&&!a->defaults.lifeWords[(0x2a4-0x26c)/4]&&a->critical.top==0&&a->critical.stack[0]==6);
            CHECK(a->critical.command_count==1&&a->critical.commands[0].operation==1&&a->critical.commands[0].state==6);
            CHECK(!g_entities[144].targetname&&!cod1EntityNativeStatic[144].sourceCertified&&!cod1NormalRecords[5]);
            CHECK(a->scriptedAux.record==FRESH_AUX_EMPTY&&a->scriptedAux.revision==(scenario==7?2:1));
        }else{
            GscStringCastValue v={0};
            CHECK(ActorScriptFieldReadSelected(1,NULL,&ref,"damagelocation",&v,NULL,0)&&v.type==1&&!strcmp(v.string,"head"));
            CHECK(a->damagePoint168[0]==1&&a->damagePoint168[1]==2&&a->damagePoint168[2]==8);
            CHECK(a->damageDirection228[0]==0.6f&&a->damageDirection228[1]==0.8f&&a->damageDirection228[2]==0);
            CHECK(a->alive&&g_entities[144].targetname&&cod1EntityNativeStatic[144].sourceCertified&&a->critical.top==1);
            if(scenario==4||scenario==8||scenario==9)CHECK(!a->critical.command_count&&a->critical.stack[1]==(scenario==4?9:11));
            else CHECK(a->critical.command_count==1&&a->critical.commands[0].operation==2&&a->critical.stack[1]==7);
        }
    }
    return serial==seal&&G_Cod1EntitySameAllocation(&q);
}
static C1DamageProvider provider={acquire,current};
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
    GscStringCastValue value={0};
    level.num_entities=200;
    entity->s.number=144;g_entities[145].s.number=145;
    cod1EntityGeneration[144]=cod1EntityGeneration[145]=ref.generation;
    memset(a,0,sizeof(*a));memset(s,0,sizeof(*s));
    cod1ActorByEntity[144]=6;cod1SentientByEntity[144]=8;
    s->kind=COD1_ACTOR_LEASE_ACTOR;s->actorIndex=5;a->sentientIndex=7;
    s->owner=a->owner=ref;s->serial=a->serial=a->turretMount.serial=39;
    a->turretMount.initialized=1;
    a->turretMount.currentStack[0]=2;
    a->motion.active=a->alive=a->nativeDataInitialized=a->spatial.linked=1;
    entity->r.contents=CONTENTS_BODY;entity->r.linked=qtrue;entity->clipmask=MASK_PLAYERSOLID;
    a->critical.stack[0]=2;a->defaults.lifeWords[(0x2a4-0x26c)/4]=1;
    a->damageTaken21c=77;
    CHECK(!a->allowDeathCC&&!a->deathPendingD0&&ActorCriticalCapture(&ref,&lease));
    CHECK(FreshAuxConstruct(a,&lease));entity->targetname="actor";
    memset(cod1EntityNativeStatic+144,0,sizeof(cod1EntityNativeStatic[144]));
    cod1EntityNativeStatic[144].owner=ref;cod1EntityNativeStatic[144].sourceCertified=1;
    if(scenario==3)a->critical.stack[0]=9;
    if(scenario==4||scenario==5||scenario==6||scenario==8){
        a->critical.top=1;a->critical.stack[1]=scenario==4||scenario==5?9:11;
    }
    if(scenario==7){
        a->turretMount.currentTop=2;a->turretMount.currentStack[1]=9;a->turretMount.currentStack[2]=8;
        a->critical.command_count=1;a->critical.commands[0].operation=3;
    }
    if(scenario==5||scenario==6){
        value.type=5;value.integer=scenario==5?-1:2;
        CHECK(ActorScriptFieldWrite(NULL,&ref,"allowdeath",&value,NULL,0));
        CHECK(*(int32_t*)ActorScriptInt32Cell(&lease,"allowdeath")==value.integer);
    }
    CHECK(G_Cod1ActorDamageIdentity(ref)==39&&G_Cod1ActorDamageIdentity(kid)==0);
}
static void deferred(void){
    cod1ActorRecord_t *a=cod1Actors+5;
    int32_t raw=-1;
    gentity_t *entity=g_entities+144;
    CHECK(a->deathPendingD0==(scenario==3||scenario==4||scenario==8));
    CHECK(G_Cod1ActorDamageDeferredRead(ref,39,&raw)&&!raw);
    if(!a->deathPendingD0)return;
    CHECK(a->turretMount.currentStack[0]==2&&entity->health==1);
    a->critical.stack[0]=2;a->critical.top=2;
    a->critical.stack[1]=11;a->critical.stack[2]=7;
    CHECK(G_Cod1ActorDamageDeferredRead(ref,39,&raw)&&!raw);
    a->critical.top=1;a->critical.stack[1]=9;
    CHECK(G_Cod1ActorDamageDeferredRead(ref,39,&raw)&&!raw);
    a->critical.top=0;
    for(int k=0;k<3;k++){
        int health=k==0?1:k==1?25:100;
        entity->health=health;
        if(k==2){
            GscStringCastValue v={0};v.type=4;v.number=-1.75f;
            CHECK(ActorScriptFieldWrite(NULL,&ref,"allowdeath",&v,NULL,0)&&a->allowDeathCC==-1);
        }
        CHECK(G_Cod1ActorDamageDeferredRead(ref,39,&raw)&&raw==health+1&&a->deathPendingD0);
        CHECK(entity->health==health&&a->critical.command_count==0&&a->turretMount.currentTop==0);
    }
    CHECK(!G_Cod1ActorDamageDeferredRead(ref,40,&raw)&&raw==101);
    entity->health=INT32_MAX;
    CHECK(!G_Cod1ActorDamageDeferredRead(ref,39,&raw)&&raw==101);
    printf("deferred mode=%d case=%d raw=2,26,101 flag=1\n",backend,scenario);
}
static void setup(void){
    GscPlayerNativeHost p={NULL,player};
    boundary(scenario==9?5:scenario==29?12:0,0);
    CHECK(G_Cod1DamageTableCurrent(cod1EntityEpoch));
    ref.epoch=cod1EntityEpoch;
    GscMapExecutionCertificate cm={ref.epoch,map};
    tick=calls=observed=mutate=attempt=0;map_live=1;tailRef=kid=ref;kid.slot++;
    memset(g_entities,0,sizeof(g_entities));memset(&level,0,sizeof(level));
    level.time=17000;g_gametype.integer=GT_SINGLE_PLAYER;
    fault=observedFinal=0;preDrop=-1;
    finished=killed=atfinish=0;
    g_entities[144].takedamage=qtrue;g_entities[144].health=scenario==3?1:100;
    VectorSet(g_entities[144].r.currentOrigin,4,6,8);
    g_entities[144].inuse=g_entities[145].inuse=1;seed();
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
    CHECK(reads==releases&&opened==1&&closed==1&&readOps==2);
}
static int field(const char *n){return detail(vm,n,0);}
static void positive(int alternate){
    scenario=alternate?9:0;
    int amount=alternate?30:48;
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
    CHECK(calls==1&&finished==1&&!killed&&actorAmount==amount&&atfinish==2&&g_entities[144].health==100-amount);
    CHECK(field("bad")==-1&&field("before")==0&&field("n")==amount&&field("live")==4&&field("again")==17);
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
        if(scenario==1||scenario==5||scenario==6||scenario==7)CHECK(killed&&observedFinal==-999&&actorAmount==1200&&field("order")==21&&detail(vm,"z",1));
        else CHECK(!killed&&observedFinal==(scenario==2?25:1)&&actorAmount==(scenario==2?1200:99)&&field("order")==1);
    }
    deferred();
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
    CHECK(fault==1&&preDrop==0&&!finished&&!cod1Actors[5].deathPendingD0&&actorAmount==77);
    if(scenario==11){
        CHECK(rc==1&&runtime_for_probe(gscTestSession)==vm&&field("bad")==-1);
        CHECK(detail(vm,NULL,10)>=1&&!detail(vm,NULL,11));
    }else CHECK(!rc&&!runtime_for_probe(gscTestSession));
    CHECK(g_entities[144].health==(scenario==16?777:(scenario==17||scenario==31)?52:100));
    finish();
}
static void directed(void){
    cod1ActorRecord_t *a=cod1Actors+5;
    cod1SentientRecord_t *s=cod1Sentients+7;
    gentity_t *e=g_entities+144;
    float point[3]={1,2,8};
    C1ScriptDamage p;
    scenario=0;boundary(0,0);ref.epoch=cod1EntityEpoch;
    g_entities[ENTITYNUM_WORLD].s.number=ENTITYNUM_WORLD;
    g_entities[ENTITYNUM_WORLD].classname="worldspawn";
    e->inuse=e->takedamage=qtrue;VectorSet(e->r.currentOrigin,4,6,8);
    for(int k=1;k<=20;k++){
        if(k==13||k==18||k==20)continue;
        seed();e->health=100;a->allowDeathCC=1;
        a->turretMount.currentStack[0]=k<=11?k:k==12?1:k==16?2:k==17?6:4;
        if(k==1||k==12){
            s->rawGoal.node0040=1;s->defaults.team=k==1?1:2;
            if(k==1){
                CHECK(!G_Cod1ActorDamageApply(ref,39,123,12,point,&p)&&e->health==100);
                continue;
            }
        }
        if(k==14||k==15){
            a->critical.stack[0]=4;a->critical.top=1;a->critical.stack[1]=k==14?9:8;
        }
        if(k==17){a->critical.stack[0]=6;a->damageLocation230=19;}
        if(k==19){
            a->critical.stack[0]=4;a->turretMount.currentTop=1;a->turretMount.currentStack[1]=9;
        }
        CHECK(G_Cod1ActorDamageApply(ref,39,123,k>=16?300:12,point,&p));
        if(e->health<=0)e->health=-999;
        CHECK(G_Cod1ActorDamageComplete(ref,39,123,point,&p,k>=16));
        CHECK(a->damageWorldEpoch==ref.epoch&&a->turretMount.currentTop==0&&a->critical.command_count<=1);
        CHECK(a->defaults.lifeWords[(0x2a4-0x26c)/4]==a->alive);
        CHECK(a->damageLocation230==(k==17?19:3));
        printf("direct %d %d %d %d %d %d %d %d %d %d %d %d\n",k,e->health,actorAmount,a->turretMount.currentStack[0],
            a->critical.top,a->critical.stack[0],a->critical.stack[a->critical.top],a->critical.command_count,
            a->critical.commands[0].operation,a->critical.commands[0].state,a->alive,!!e->targetname);
    }
    seed();e->health=100;
    CHECK(!G_Cod1ActorDamageApply(ref,39,123,12,e->r.currentOrigin,&p));
    a->turretMount.currentTop=1;a->turretMount.currentStack[1]=7;
    CHECK(!G_Cod1ActorDamageApply(ref,39,123,300,point,&p));
    CHECK(e->health==100&&actorAmount==77&&!a->damageWorldEpoch&&!a->critical.command_count);
}
int main(void){
    setvbuf(stdout,NULL,_IONBF,0);
    tables();directed();
    for(backend=0;backend<3;backend++){
        positive(0);positive(1);
        for(scenario=1;scenario<=8;++scenario)outcome();
        for(scenario=10;scenario<=31;++scenario)negative();
    }
    printf("PASS handlers\n");
    return 0;
}
#include "gsc_postcohort_private.h"
int G_Cod1ActorPostCohortNative(GscSession*s,uint64_t i,uint64_t r,const void*l,char*e,size_t c){abort();return 0;}
int G_Cod1ActorPostCohortNativeCheck(GscSession*s,uint64_t i,uint64_t r,const void*l){abort();return 0;}
int G_Cod1ActorPostCohortNativeFinish(GscSession*s,uint64_t i,uint64_t r,const void*l,int ok){abort();return 0;}
