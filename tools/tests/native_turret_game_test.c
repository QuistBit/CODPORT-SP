/* Actual GAME binding include; observable authored services/entities. Does not
 * execute R234 ballistics or G_Damage, covered by module build + pending game. */
#include "../../src/game/g_cod1_gsc_combat.h"
#include "../../src/game/g_cod1_native_turret_events.h"
#include "../../src/game/cod1_gsc/gsc_session.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"GAME shot line %d: %s\n",__LINE__,#x);exit(1);}}while(0)
struct gentity_s {int unused;};
static struct gentity_s g_entities[16];
static GscSession*gscTestSession;
static uint64_t gscTestId,epoch;
static int gscTestBusy,gscTestEntityMode,gscTestStopRequested,gscTestCompleted;
static struct {int time,spawning,restarted;} level;
static uint64_t G_Cod1EntityMapEpoch(void){return epoch;}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){return r&&r->epoch==epoch&&r->slot<16&&r->generation==1;}
#include "../../src/game/gsc_host/g_cod1_native_turret_events.inc"
static GameNativeTurretScope operation;
static GscTurretRequest request;
static GscCombatEventTicket ticket,nested;
static int events,beginCalls,endCalls,retire;
static int service_current(void*p,uint64_t t){return p==(void*)1&&t==1;}
static int service_begin(void*p,uint64_t t,const GscEntityRef*v,const GscEntityRef*a){
 CHECK(service_current(p,t)&&G_Cod1EntitySameAllocation(v)&&G_Cod1EntitySameAllocation(a));++beginCalls;
 GscNativeTurretCapture(&g_entities[3],&g_entities[4],&nested);CHECK(!operation.ticket);
 return 1;
}
static int service_emit(void*p,uint64_t t,int kind,int amount){
 CHECK(service_current(p,t));CHECK((kind==GSC_NATIVE_TURRET_DAMAGE&&amount==12)||(kind==GSC_NATIVE_TURRET_DEATH&&!amount));
 if(retire==1){++gscTestId;return 0;}if(retire==2)return 0;
 ++events;return 1;
}
static int service_end(void*p,uint64_t t){CHECK(service_current(p,t));++endCalls;return 1;}
static void reset(void){
 memset(&operation,0,sizeof(operation));memset(&request,0,sizeof(request));memset(&ticket,0,sizeof(ticket));memset(&nested,0,sizeof(nested));
 gscTestSession=(GscSession*)1;gscTestId=epoch=1;gscTestBusy=1;gscTestEntityMode=43;gscTestStopRequested=gscTestCompleted=0;level.time=50;level.spawning=level.restarted=0;
 operation.session=gscTestSession;operation.id=1;operation.epoch=1;operation.now=50;operation.request=&request;operation.original=request;
 operation.services.context=(void*)1;operation.services.token=1;operation.services.current=service_current;operation.services.begin=service_begin;operation.services.emit=service_emit;operation.services.end=service_end;operation.expected=operation.services;gameNativeTurret=&operation;events=beginCalls=endCalls=retire=0;
 ticket.tracked=1;ticket.owner.epoch=1;ticket.owner.slot=3;ticket.owner.generation=1;ticket.attacker.kind=GSC_EVENT_ENTITY;ticket.attacker.entity.epoch=1;ticket.attacker.entity.slot=4;ticket.attacker.entity.generation=1;ticket.ownerAddress=&g_entities[3];ticket.attackerAddress=&g_entities[4];nested=ticket;
}
static void prepare(void){CHECK(G_Cod1NativeTurretHitBegin(&ticket.owner,&ticket.attacker.entity)==1);CHECK(beginCalls==1);CHECK(G_Cod1NativeTurretHitArm());GscNativeTurretCapture(ticket.ownerAddress,ticket.attackerAddress,&ticket);CHECK(operation.ticket==&ticket);}
int main(void){
 reset();gameNativeTurret=NULL;CHECK(!G_Cod1NativeTurretHitBegin(&ticket.owner,&ticket.attacker.entity));
 reset();prepare();GscNativeTurretCapture(ticket.ownerAddress,ticket.attackerAddress,&nested);CHECK(!GscNativeTurretCombat(&nested,&nested,12,1)&&!events);CHECK(GscNativeTurretCombat(&ticket,&ticket,12,1)==1);CHECK(GscNativeTurretCombat(&ticket,&ticket,0,0)==1);CHECK(events==2&&G_Cod1NativeTurretHitEnd()&&endCalls==1&&!operation.ticket);CHECK(!GscNativeTurretCombat(&ticket,&ticket,12,1));
 reset();prepare();retire=1;CHECK(GscNativeTurretCombat(&ticket,&ticket,12,1)==-1&&!gscTestStopRequested&&!events);
 reset();prepare();retire=2;CHECK(GscNativeTurretCombat(&ticket,&ticket,12,1)==-1&&gscTestStopRequested&&!events);
 reset();prepare();operation.services.token=2;CHECK(GscNativeTurretCombat(&ticket,&ticket,12,1)==-1&&gscTestStopRequested&&!events);
 reset();prepare();request.now_ms++;CHECK(GscNativeTurretCombat(&ticket,&ticket,12,1)==-1&&gscTestStopRequested&&!events);
 reset();prepare();nested=ticket;nested.attacker.entity.generation++;CHECK(GscNativeTurretCombat(&ticket,&nested,12,1)==-1&&gscTestStopRequested&&!events);
 reset();CHECK(G_Cod1NativeTurretHitBegin(&ticket.owner,&ticket.attacker.entity)==1);CHECK(G_Cod1NativeTurretHitEnd()&&endCalls==1); /* abandoned preflight */
 puts("PASS actual GAME shot ticket/phase/nesting/retirement");return 0;
}
