#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_gsc_combat.h"
#include "g_cod1_gsc_test.h"
#include "gsc_session.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define CHECK(v) do{if(!(v)){printf("FAIL %d %s %s\n",__LINE__,label,#v);exit(1);}}while(0)
static const char *label="start";
#include "registry.inc"
#include "damage_plan.h"
static cod1ActorRecord_t cod1Actors[COD1_ACTOR_CAPACITY];
static unsigned char cod1ActorByEntity[MAX_GENTITIES];
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
vmCvar_t g_gametype;
static int cod1EntityActive=1,cod1EntityReady=1;
static uint64_t cod1EntityEpoch=13;
static GscEntityRef ref={13,155,4};
static GscSession *gscTestSession=(GscSession *)&level;
static uint64_t gscTestId=17;
static int gscTestBusy=1,gscTestCompleted,gscTestEntityMode=43,gscTestStopRequested;
static struct {int nativeThreads;} gscTestTurret={1};
static int notifications,seenAmount,seenHealth,mutate;
static gentity_t *target;
static cod1ActorRecord_t *actor=cod1Actors;
int G_Cod1EntitySameAllocation(const GscEntityRef *q){
    return q&&target->inuse&&!memcmp(q,&ref,sizeof(ref));
}
int G_Cod1EntityCapture(const gentity_t *e,GscEntityRef *out){
    if(e!=target||!e->inuse)return 0;
    *out=ref;return 1;
}
static int EntityValidate(void *u,const GscEntityRef *q){return G_Cod1EntitySameAllocation(q);}
static int ActorPoseLease(const GscEntityRef *q,cod1ActorLease_t *out){
    if(!G_Cod1EntitySameAllocation(q))return 0;
    memset(out,0,sizeof(*out));out->entity=*q;out->serial=actor->serial;return 1;
}
#include "gsc_host/g_cod1_actor_damage_direction.inc"
#include "gsc_host/g_cod1_damage_source.inc"
static void GscNativeTurretCapture(gentity_t *e,gentity_t *a,GscCombatEventTicket*t){}
#include "gsc_host/g_cod1_combat_capture.inc"
static int GscNativeTurretCombat(const GscCombatEventTicket *t,GscCombatEventTicket *s,int a,int b){return 0;}
static int GscTestBlastEventsProducerActive(void){return 0;}
static int GscTestBlastEventsCapture(GscCombatEventTicket *s,int a,int b){abort();return 0;}
static int GscTestEnter(void){return 1;}
static void GscTestLeave(void){}
static int GscTestModuleReadCurrent(void){return 1;}
qboolean G_Cod1MapEntities(void){return qtrue;}
int gsc_session_notify_entity_with_payload(GscSession*s,uint64_t id,const GscEntityRef*owner,const char *event,
    const GscEventValue *v,size_t n,int *awakened,char *error,size_t cap){
    CHECK(s==gscTestSession&&id==gscTestId&&((!owner&&gscTestBusy&&gscTestStopRequested)||
          (!gscTestBusy&&G_Cod1EntitySameAllocation(owner))));
    CHECK(n==(notifications?1:2)&&!strcmp(event,notifications?"death":"damage")&&v[n-1].kind==GSC_EVENT_UNDEFINED);
    if(!notifications){
        seenAmount=actor->damageTaken21c;seenHealth=target->health;
        CHECK(v[0].kind==GSC_EVENT_NUMBER&&v[0].number==(float)seenAmount);
        if(mutate)++ref.generation;
    }
    ++notifications;*awakened=0;
    return !gscTestBusy;
}
void G_Printf(const char *fmt,...){abort();}
#include "gsc_host/g_cod1_combat_events.inc"
void G_ArmorDamage(gentity_t *e){}
#define G_Script_ScriptEvent(e,n,v) ((void)0)
#include "tail.inc"
typedef struct {
    int top,stack[6],n;
    cod1ActorStateCommand_t cmds[13];
} Queue;
typedef struct {
    const char *name;int kind;float amount,point[3];int health,allow;float scale;
    int alive,actualTop,current;Queue before;
    int integer,directed;float request[3];
    int take,subtracted,protectedHit,restore,death,after;Queue result;
    float direction[3];int yaw;
} Case;
static const Case tests[]={
#include "cases.inc"
};
static void setup(int life,int current,int actualTop){
    memset(actor,0,sizeof(*actor));
    target=g_entities+ref.slot;
    memset(target,0,sizeof(*target));target->s.number=ref.slot;target->inuse=1;target->health=100;
    cod1ActorByEntity[ref.slot]=1;
    actor->damageTaken21c=77;
    actor->serial=actor->turretMount.serial=23;
    actor->turretMount.initialized=1;
    actor->turretMount.currentTop=actualTop;
    actor->turretMount.currentStack[actualTop]=current;
    actor->defaults.lifeWords[(0x2a4-0x26c)/4]=life;
}
static void legacy(int busy,int directed,int take,int retire){
    float point[3]={1,2,8},dir[3]={0.6f,0.8f,0};
    gentity_t *world=g_entities+ENTITYNUM_WORLD;
    GscCombatEventTicket ticket;
    world->s.number=ENTITYNUM_WORLD;world->classname="worldspawn";
    g_gametype.integer=GT_SINGLE_PLAYER;
    setup(1,2,0);
    mutate=retire;gscTestBusy=busy;
    notifications=seenAmount=seenHealth=gscTestStopRequested=0;
    G_Cod1GscTestCombatCapture(target,world,&ticket);
    CHECK(ticket.tracked&&ticket.sourceTracked==1&&ticket.source.kind==COD1_DAMAGE_SOURCE_WORLD&&
          ticket.attacker.kind==GSC_EVENT_UNDEFINED&&GscTestCombatSourceCurrent(&ticket));
    port_commit(target,world,world,directed?dir:NULL,point,take,0,ticket);
    CHECK(target->health==100-take&&actor->damageStateUnavailable==!directed);
    CHECK(gscTestStopRequested==(busy&&directed));
    CHECK(notifications==(!directed?0:retire?1:take>=100?2:1));
    if(directed)CHECK(seenAmount==take&&seenHealth==100-take);
    CHECK(G_Cod1GscTestCombatCurrent(&ticket)==!retire);
    printf("port busy=%d direction=%d take=%d health=%d before_notify=%d notify_attempts=%d stop=%d unavailable=%d retire=%d\n",
        busy,directed,take,target->health,seenAmount,notifications,gscTestStopRequested,actor->damageStateUnavailable,retire);
}
static int queueMatches(const cod1ActorCriticalState_t *q,const Queue *expect){
    return q->top==expect->top && q->command_count==expect->n &&
        !memcmp(q->stack,expect->stack,(expect->top+1)*sizeof(int))&&
        !memcmp(q->commands,expect->cmds,expect->n*sizeof(*expect->cmds));
}
static int directions,unknown,queues,exitRequired,unchanged;
static void checkCase(const Case *c){
    C1ScriptDamage p;
    cod1ActorCriticalState_t q,next={0};
    const float origin[]={4,6,8};
    int died,after,result;
    label=c->name;
    setup(c->alive,c->current,c->actualTop);
    actor->critical.top=c->before.top;actor->critical.command_count=c->before.n;
    memcpy(actor->critical.commands,c->before.cmds,sizeof(c->before.cmds));
    memcpy(actor->critical.stack,c->before.stack,sizeof(c->before.stack));
    q=ActorStateQueueKernel(actor);
    CHECK(SDPlan(c->kind,c->amount,origin,c->point,c->health,c->allow,c->scale,c->kind==SD_ACTOR?&q:NULL,&p));
    CHECK(p.amount==c->integer&&p.hasDirection==c->directed&&p.take==c->take&&p.after==c->subtracted&&p.prevented==c->protectedHit);
    if(p.hasDirection)CHECK(!memcmp(p.request,c->request,12));
    if(!p.take){CHECK(!c->death&&p.after==c->after);return;}
    died=SDDeath(c->restore?25:p.after,&after);
    CHECK(died==c->death&&after==c->after);
    if(c->kind!=SD_ACTOR){
        if(c->kind==SD_PLAYER&&c->directed)CHECK(!memcmp(c->direction,p.direction,12));
        return;
    }
    if(!p.hasDirection)++unknown;
    else{
        CHECK(!memcmp(p.direction,c->direction,12));
        CHECK(G_Cod1ActorRecordDamageState(&ref,p.direction,p.take,died));
        if(died&&c->current==6)CHECK(actor->damageTaken21c==77);
        else CHECK(actor->damageTaken21c==p.take&&actor->damageYaw220==c->yaw&&!memcmp(actor->damageDirection224,p.direction,12));
        ++directions;
    }
    result=SDQueuePlan(&q,died,c->current,c->actualTop,&next);
    if(died&&c->actualTop){
        CHECK(result==SD_EXIT_REQUIRED&&!next.command_count);
        ++exitRequired;
        return;
    }
    if(result==SD_PENDING){++queues;ActorStateQueueCommit(actor,&next);}
    else {CHECK(result==SD_NO_CHANGE);++unchanged;}
    q=ActorStateQueueKernel(actor);
    CHECK(queueMatches(&q,&c->result)&&q.native_cell02a4==c->alive);
}
static void refused(void){
    cod1ActorCriticalState_t q={0},out={0},baseline;
    C1ScriptDamage p={0},old;
    float origin[3]={0},src[3]={1,2,3};
    int k;
    label="refusal";q.stack[0]=4;
    out.command_count=42;baseline=out;p.take=33;old=p;
    CHECK(!SDPlan(1,NAN,origin,src,20,0,4,&q,&p)&&!SDPlan(1,2147483648.f,origin,src,20,0,4,&q,&p));
    CHECK(!SDPlan(1,1e9f,origin,src,20,0,4,&q,&p)&&!SDPlan(1,1,origin,src,20,0,4,NULL,&p));
    src[0]=INFINITY;CHECK(!SDPlan(1,1,origin,src,20,0,4,&q,&p)&&!memcmp(&old,&p,sizeof(p)));
    q.top=5;for(k=1;k<=5;k++)q.stack[k]=3;
    CHECK(SDQueuePlan(&q,0,4,0,&out)==SD_INVALID);
    q.top=0;q.command_count=13;for(k=0;k<13;k++)q.commands[k].operation=3;
    CHECK(SDQueuePlan(&q,0,4,0,&out)==SD_INVALID);
    q.command_count=14;CHECK(SDQueuePlan(&q,1,4,0,&out)==SD_INVALID);
    q.command_count=0;CHECK(SDQueuePlan(&q,0,4,6,&out)==SD_INVALID&&!memcmp(&baseline,&out,sizeof(out)));
}
int main(void){
    unsigned i;
    setvbuf(stdout,NULL,_IONBF,0);
    legacy(0,1,48,0);legacy(1,1,48,0);legacy(1,0,600,0);legacy(1,1,600,0);legacy(0,1,600,1);
    for(i=0;i<sizeof(tests)/sizeof(*tests);i++)checkCase(&tests[i]);
    refused();
    printf("PASS damage plans=%u known_actor_vectors=%d indeterminate=%d queues=%d no_change=%d exit_required=%d\n",i,directions,unknown,queues,unchanged,exitRequired);
    return 0;
}
