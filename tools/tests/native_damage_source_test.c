/* Actual source/capture/blast-queue includes with authored engine and Session
 * services. This tests the production boundary, not genuine G_Damage/VM. */
#define COD1_GSC_TEST_WIP 1
#include "../../src/game/g_cod1_gsc_combat.h"
#include "../../src/game/cod1_gsc/gsc_session.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"source line %d: %s\n",__LINE__,#x);exit(1);}}while(0)
enum {ENTITYNUM_WORLD=14,GT_SINGLE_PLAYER=2};
typedef struct gentity_s {struct {int number;} s;const char*classname;int inuse;} gentity_t;
static gentity_t g_entities[16];
static uint64_t cod1EntityEpoch;
static int cod1EntityActive,cod1EntityReady;
static uint32_t generations[16];
static struct {int spawning,restarted,time;} level;
static struct {int integer;} g_gametype;
static int allocationCaptures,allocationChecks,notifications,waiterCaptures,reentryRefusals,moduleRetireWorld;
int G_Cod1EntitySameAllocation(const GscEntityRef*r){++allocationChecks;return r&&cod1EntityActive&&r->epoch==cod1EntityEpoch&&r->slot<ENTITYNUM_WORLD&&generations[r->slot]==r->generation&&r->generation&&g_entities[r->slot].inuse;}
int G_Cod1EntityCapture(const gentity_t*e,GscEntityRef*out){
 ++allocationCaptures;memset(out,0,sizeof(*out));if(!e||e->s.number<0||e->s.number>=16||e!=&g_entities[e->s.number])return 0;
 out->epoch=cod1EntityEpoch;out->slot=e->s.number;out->generation=generations[out->slot];return G_Cod1EntitySameAllocation(out);
}
static uint64_t G_Cod1EntityMapEpoch(void){return cod1EntityActive?cod1EntityEpoch:0;}
static int G_Cod1MapEntities(void){return 1;}
#include "../../src/game/gsc_host/g_cod1_damage_source.inc"
static GscSession*gscTestSession;
static uint64_t gscTestId;
static int gscTestCompleted,gscTestEntityMode,gscTestBusy,gscTestStopRequested;
static struct {int nativeThreads;} gscTestTurret;
static void GscNativeTurretCapture(struct gentity_s*v,struct gentity_s*a,GscCombatEventTicket*t){(void)v;(void)a;(void)t;}
#include "../../src/game/gsc_host/g_cod1_combat_capture.inc"
static GscSessionSnapshot view;
static int GscTestModuleReadCurrent(void){if(moduleRetireWorld){moduleRetireWorld=0;g_entities[ENTITYNUM_WORLD].classname="retired";}return !gscTestStopRequested;}
static void GscTestError(char*out,size_t size,const char*s){if(out&&size){snprintf(out,size,"%s",s);}}
int gsc_session_snapshot(const GscSession*s,GscSessionSnapshot*out){CHECK(s==gscTestSession);*out=view;return 1;}
int gsc_session_blast_capture_waiters(const GscSession*s,uint64_t id,const GscEntityRef*owner,const char*event,GscBlastWaiterSet*out,char*e,size_t size){
 (void)e;(void)size;CHECK(s==gscTestSession&&id==gscTestId&&G_Cod1EntitySameAllocation(owner)&&!strcmp(event,"damage"));memset(out,0,sizeof(*out));++waiterCaptures;return 1;
}
int gsc_session_blast_notify_captured(GscSession*s,uint64_t id,const GscBlastWaiterSet*w,const GscEventValue*v,size_t n,int*awakened,char*e,size_t size){
 (void)w;(void)e;(void)size;CHECK(s==gscTestSession&&id==gscTestId&&n==2&&v[0].kind==GSC_EVENT_NUMBER&&v[0].number==12);CHECK(v[1].kind==GSC_EVENT_UNDEFINED||v[1].kind==GSC_EVENT_ENTITY);++notifications;*awakened=1;return 1;
}
#include "../../src/game/gsc_host/g_cod1_blast_events.inc"
static int GscNativeTurretCombat(const GscCombatEventTicket*t,const GscCombatEventTicket*s,int take,int damage){(void)t;(void)s;(void)take;(void)damage;return 0;}
static int GscTestEnter(void){CHECK(!gscTestBusy);gscTestBusy=1;return 1;}
static void GscTestLeave(void){CHECK(gscTestBusy);gscTestBusy=0;}
static void G_Printf(const char*fmt,...){(void)fmt;}
int gsc_session_notify_entity_with_payload(GscSession*s,uint64_t id,const GscEntityRef*owner,const char*event,const GscEventValue*v,size_t n,int*awakened,char*e,size_t size){
 (void)e;(void)size;CHECK(s==gscTestSession&&id==gscTestId);*awakened=0;
 if(!owner){++reentryRefusals;return 0;}
 CHECK(G_Cod1EntitySameAllocation(owner)&&!strcmp(event,"damage")&&n==2&&v[0].number==12);++notifications;*awakened=1;return 1;
}
#include "../../src/game/gsc_host/g_cod1_combat_events.inc"
static void reset(void){
 unsigned i;memset(g_entities,0,sizeof(g_entities));memset(generations,0,sizeof(generations));
 for(i=0;i<16;i++)g_entities[i].s.number=i;
 g_entities[3].inuse=g_entities[4].inuse=1;generations[3]=7;generations[4]=8;
 g_entities[ENTITYNUM_WORLD].classname="worldspawn"; /* no inuse or generation */
 cod1EntityEpoch=19;cod1EntityActive=cod1EntityReady=1;level.time=50;level.spawning=level.restarted=0;g_gametype.integer=GT_SINGLE_PLAYER;
 gscTestSession=(GscSession*)1;gscTestId=11;gscTestCompleted=gscTestStopRequested=0;gscTestBusy=1;gscTestEntityMode=43;gscTestTurret.nativeThreads=1;
 memset(&view,0,sizeof(view));view.session_id=11;view.state=GSC_SESSION_RUNNING;view.busy=1;view.logical_ms=0;
 allocationCaptures=allocationChecks=notifications=waiterCaptures=reentryRefusals=moduleRetireWorld=0;GscTestBlastEventsReset();
}
static GscCombatEventTicket capture(gentity_t*source){GscCombatEventTicket t;G_Cod1GscTestCombatCapture(&g_entities[3],source,&t);CHECK(t.tracked);return t;}
static void queue(GscCombatEventTicket*t){char error[256];CHECK(GscTestBlastEventsBegin(gscTestId,cod1EntityEpoch,0,error,sizeof(error)));CHECK(GscTestBlastEventsCapture(t,12,1));CHECK(gscTestBlastEvents.count==1&&waiterCaptures==1&&!notifications);}
static int flush(void){char error[256];gscTestBusy=view.busy=0;return GscTestBlastEventsFlush(error,sizeof(error));}
int main(void){
 cod1DamageSource_t s,copy;GscCombatEventTicket t;gentity_t lookalike;char error[256];unsigned cases=0;
 reset();memset(&s,0x55,sizeof(s));CHECK(G_Cod1DamageSourceCapture(&g_entities[ENTITYNUM_WORLD],&s));CHECK(s.kind==COD1_DAMAGE_SOURCE_WORLD&&s.worldEpoch==19&&!s.entity.epoch&&!s.entity.slot&&!s.entity.generation);CHECK(!allocationCaptures&&!allocationChecks&&G_Cod1DamageSourceCurrent(&s));++cases;
 copy=s;copy.entity.generation=1;CHECK(!G_Cod1DamageSourceCurrent(&copy));copy=s;copy.kind=COD1_DAMAGE_SOURCE_ENTITY;copy.entity.epoch=19;copy.entity.slot=ENTITYNUM_WORLD;copy.entity.generation=1;CHECK(!G_Cod1DamageSourceCurrent(&copy));++cases;
 copy=s;copy.worldEpoch=18;CHECK(!G_Cod1DamageSourceCurrent(&copy));cod1EntityActive=0;CHECK(!G_Cod1DamageSourceCurrent(&s));cod1EntityActive=1;cod1EntityReady=0;CHECK(!G_Cod1DamageSourceCurrent(&s));cod1EntityReady=1;level.spawning=1;CHECK(!G_Cod1DamageSourceCurrent(&s));level.spawning=0;level.restarted=1;CHECK(!G_Cod1DamageSourceCurrent(&s));++cases;
 reset();CHECK(G_Cod1DamageSourceCapture(&g_entities[4],&s)&&s.kind==COD1_DAMAGE_SOURCE_ENTITY&&!s.worldEpoch&&s.entity.generation==8&&G_Cod1DamageSourceCurrent(&s));generations[4]++;CHECK(!G_Cod1DamageSourceCurrent(&s));++cases;
 reset();CHECK(G_Cod1DamageSourceCapture(NULL,&s)&&s.kind==COD1_DAMAGE_SOURCE_NONE&&!s.worldEpoch&&G_Cod1DamageSourceCurrent(&s));s.worldEpoch=19;CHECK(!G_Cod1DamageSourceCurrent(&s));++cases;
 reset();memset(&s,0x55,sizeof(s));copy=s;lookalike=g_entities[ENTITYNUM_WORLD];CHECK(!G_Cod1DamageSourceCapture(&lookalike,&s)&&!memcmp(&copy,&s,sizeof(s)));g_entities[ENTITYNUM_WORLD].s.number=0;CHECK(!G_Cod1DamageSourceCapture(&g_entities[ENTITYNUM_WORLD],&s)&&!memcmp(&copy,&s,sizeof(s)));++cases;
 reset();t=capture(&g_entities[ENTITYNUM_WORLD]);CHECK(t.sourceTracked==1&&t.source.kind==COD1_DAMAGE_SOURCE_WORLD&&t.attacker.kind==GSC_EVENT_UNDEFINED&&allocationCaptures==1&&GscTestCombatSourceCurrent(&t));CHECK(G_Cod1GscTestCombatCurrent(&t));++cases;
 reset();t=capture(NULL);CHECK(t.sourceTracked==1&&t.source.kind==COD1_DAMAGE_SOURCE_NONE&&t.attacker.kind==GSC_EVENT_UNDEFINED&&GscTestCombatSourceCurrent(&t));++cases;
 reset();t=capture(&g_entities[4]);CHECK(t.sourceTracked==1&&t.source.kind==COD1_DAMAGE_SOURCE_ENTITY&&t.attacker.kind==GSC_EVENT_ENTITY);generations[4]++;CHECK(!GscTestCombatSourceCurrent(&t)&&G_Cod1GscTestCombatCurrent(&t));++cases;
 reset();lookalike=g_entities[4];t=capture(&lookalike);CHECK(t.sourceTracked==-1&&!GscTestCombatSourceCurrent(&t)&&G_Cod1GscTestCombatCurrent(&t));++cases;
 reset();gscTestTurret.nativeThreads=0;t=capture(&g_entities[ENTITYNUM_WORLD]);CHECK(!t.sourceTracked&&t.attacker.kind==GSC_EVENT_UNDEFINED&&allocationCaptures==2&&GscTestCombatSourceCurrent(&t));++cases;
 reset();gscTestEntityMode=20;t=capture(&g_entities[4]);CHECK(!t.sourceTracked&&t.attacker.kind==GSC_EVENT_ENTITY&&GscTestCombatSourceCurrent(&t));++cases;
 reset();t=capture(&g_entities[ENTITYNUM_WORLD]);queue(&t);CHECK(gscTestBlastEvents.entries[0].ticket.source.kind==COD1_DAMAGE_SOURCE_WORLD&&gscTestBlastEvents.entries[0].ticket.source.worldEpoch==19&&!gscTestBlastEvents.entries[0].ticket.attackerAddress);CHECK(GscTestBlastEventsEnd(error,sizeof(error))&&flush()&&notifications==1&&!gscTestStopRequested);++cases;
 reset();t=capture(NULL);queue(&t);CHECK(gscTestBlastEvents.entries[0].ticket.source.kind==COD1_DAMAGE_SOURCE_NONE);CHECK(GscTestBlastEventsEnd(error,sizeof(error))&&flush()&&notifications==1);++cases;
 reset();t=capture(&g_entities[ENTITYNUM_WORLD]);queue(&t);g_entities[ENTITYNUM_WORLD].classname="retired";CHECK(!GscTestCombatSourceCurrent(&t)&&G_Cod1GscTestCombatCurrent(&t));CHECK(!GscTestBlastEventsEnd(error,sizeof(error))&&gscTestStopRequested&&!notifications);++cases;
 reset();t=capture(&g_entities[4]);queue(&t);generations[4]++;CHECK(!GscTestBlastEventsEnd(error,sizeof(error))&&gscTestStopRequested&&!notifications&&G_Cod1GscTestCombatCurrent(&t));++cases;
 reset();t=capture(&g_entities[ENTITYNUM_WORLD]);queue(&t);CHECK(GscTestBlastEventsEnd(error,sizeof(error)));g_entities[ENTITYNUM_WORLD].classname="retired";CHECK(!flush()&&!notifications&&gscTestStopRequested);++cases;
 reset();t=capture(&g_entities[ENTITYNUM_WORLD]);queue(&t);cod1EntityEpoch++;CHECK(!GscTestBlastEventsEnd(error,sizeof(error))&&!gscTestStopRequested&&!notifications);++cases;
 reset();t=capture(&g_entities[4]);t.attacker.entity.generation++;CHECK(!GscTestCombatSourceCurrent(&t)&&G_Cod1GscTestCombatCurrent(&t));++cases;
 reset();t=capture(&g_entities[ENTITYNUM_WORLD]);gscTestBusy=0;CHECK(G_Cod1GscTestCombatDamageEvent(&t,12)&&notifications==1&&!gscTestBusy&&!gscTestStopRequested);++cases;
 reset();t=capture(&g_entities[ENTITYNUM_WORLD]);CHECK(G_Cod1GscTestCombatDamageEvent(&t,12)&&gscTestStopRequested&&reentryRefusals==1&&!notifications);++cases;
 reset();t=capture(&g_entities[ENTITYNUM_WORLD]);g_entities[ENTITYNUM_WORLD].classname="retired";CHECK(G_Cod1GscTestCombatDamageEvent(&t,12)&&gscTestStopRequested&&reentryRefusals==1&&!notifications); /* Invalid source cannot bypass unrelated busy guard. */++cases;
 reset();t=capture(&g_entities[ENTITYNUM_WORLD]);gscTestBusy=0;moduleRetireWorld=1;CHECK(G_Cod1GscTestCombatDamageEvent(&t,12)&&!notifications&&!gscTestBusy&&!gscTestStopRequested);++cases;
 reset();t=capture(&g_entities[4]);generations[4]++;gscTestBusy=0;CHECK(G_Cod1GscTestCombatDamageEvent(&t,12)&&!notifications&&!gscTestBusy&&G_Cod1GscTestCombatCurrent(&t));++cases;
 reset();t=capture(&g_entities[ENTITYNUM_WORLD]);CHECK(GscTestBlastEventsBegin(gscTestId,cod1EntityEpoch,0,error,sizeof(error)));CHECK(G_Cod1GscTestCombatDamageEvent(&t,12)&&waiterCaptures==1&&!notifications&&!reentryRefusals);CHECK(GscTestBlastEventsEnd(error,sizeof(error))&&flush()&&notifications==1);++cases;
 reset();t=capture(&g_entities[ENTITYNUM_WORLD]);CHECK(G_Cod1GscTestCombatDamageEvent(&t,0)&&!notifications&&!reentryRefusals&&!gscTestStopRequested);++cases;
 printf("PASS native damage source/capture/queue cases=%u\n",cases);return 0;
}
