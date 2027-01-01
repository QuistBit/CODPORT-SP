"""Exercise ally sight, HUD, weapon gate, position request and trigger delivery."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdlib.h>
#include <stdio.h>
#include <limits.h>
#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "gsc_fixture.h"
#include "g_cod1_actor.h"
#include "bg_cod1_friendly14.h"
#include "bg_cod1_actor_cover14.h"
#include "cod1_actor_may_move14.h"
#include "cod1_gsc/gsc_map_ordinary_source.h"
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
vmCvar_t g_friendlyfireDist,g_friendlyfireUseDist,g_friendlyfireUseTime,g_debugMove;
static gclient_t client;
static pmove_t movement,*pm=&movement;
static int brushFault;
void QDECL G_Printf(const char*fmt,...){
 if(brushFault==9&&strstr(fmt,"[CoD1 R90 USE]"))g_entities[6].r.currentAngles[1]++;
}
#include "g_cod1_node_visibility.h"
#include "bg_cod1_path_navigation.h"
typedef struct {unsigned count;unsigned char*records;C1NTree*tree;C1NVisibility*visibility;} C1DPGraphCandidate;
static C1DPGraphCandidate*cod1GraphStaged;
static uint64_t cod1GraphReceipt=42,cod1NodeEpoch=3;
static int calls,stale;
static int Cod1PlacedGraphCurrent(void){return ++calls!=stale;}
#include "g_cod1_actor_cover_graph.inc"
#include "g_cod1_actor_state_consumer_core.h"

typedef struct {
 GscEntityRef owner,enemy;
 uint64_t serial,claimGraph,chainGraph;
 unsigned followPending;
 struct {int team;} defaults;
 struct {unsigned node0040,node004c;GscEntityRef entityGoal;} rawGoal;
} cod1SentientRecord_t;
typedef struct {int timer28,timer2c,timer34;} cod1ActorScriptedController_t;
typedef struct {
 uint64_t serial,goalGraphReceipt,pathGraphReceipt;
 GscEntityRef owner,grenade1164;
 unsigned sentientIndex;
 cod1ActorScriptedController_t scriptedController;
 struct {int coverRoot;} combat;
 struct {struct {uint32_t word[8];} row[3];} observations;
 struct {int claimedNode40Known,claimedNode40,currentStack[6],currentTop,blocker1164Known,blocker1164;} turretMount;
 cod1ActorCriticalState_t critical;
 struct {unsigned lifeWords[64];unsigned char pathWords[C1PF_BYTES];int cell0774;} defaults;
 int nativeDataInitialized,modelBusy,modelMethodBusy,alive;
 struct {struct {int health;} entity;struct {int dontavoidplayer;uint8_t useable;} actor;} nativeData;
 struct {int busy,linked;} spatial;
 struct {int busy,present;struct {unsigned topologySerial,modelCount,boneCount;} summary;} dobj;
} cod1ActorRecord_t;
static cod1SentientRecord_t cod1Sentients[COD1_SENTIENT_CAPACITY];
static cod1ActorRecord_t cod1Actors[1];
static int cod1SentientByEntity[MAX_GENTITIES],cod1ActorByEntity[MAX_GENTITIES];
static int actorValid,active,events,waiters,lastTick,traceMode,traces;
static cod1ActorLease_t player,ally;
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static cod1SentientRecord_t* ActorFollowTarget(const cod1SentientRecord_t*s){
 return ActorRefEqual(&s->rawGoal.entityGoal,&player.entity)&&
        s->followPending==(unsigned)!s->rawGoal.node004c?cod1Sentients:NULL;
}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 return !memcmp(l,&player,sizeof(player))||(actorValid&&!memcmp(l,&ally,sizeof(ally)));
}
static int SentientLeaseForEntity(const GscEntityRef*r,cod1ActorLease_t*l){
 if(ActorRefEqual(r,&player.entity))*l=player;
 else if(ActorRefEqual(r,&ally.entity))*l=ally;
 else return 0;
 return ActorLeaseValid(l);
}
int G_Cod1EntityCapture(const gentity_t*t,GscEntityRef*r){
 if(t!=g_entities&&t!=g_entities+7){
  if(!t->inuse)return 0;
  assert(t>=g_entities+4&&t<=g_entities+6);*r=ally.entity;r->slot=t->s.number;return 1;
 }
 *r=t==g_entities?player.entity:ally.entity;return 1;
}
int G_Cod1PlayerLifetimeOwnsSentient(const GscEntityRef*r,uint64_t serial){
 return ActorRefEqual(r,&player.entity)&&serial==player.serial;
}
int G_Cod1GscNativeCampaignActive(void){return active;}
static int initial;
int G_Cod1GscMapInitialTick(void){return initial;}
static cod1SpatialActorKey_t ActorSpatialKey(const cod1ActorLease_t*l){
 cod1SpatialActorKey_t k={0};k.slot=l->entity.slot;return k;
}
int G_Cod1FriendlyRay(gentity_t*e,cod1LocationTraceRequest_t*q){
 assert(e==g_entities);memset(q,0,sizeof(*q));q->start[2]=60;return 1;
}
int trap_Cod1LocationTrace(const cod1LocationTraceRequest_t*q,cod1LocationTraceResult_t*r){
 assert(q->start[2]==60);traces++;
 if(q->end[0])assert(q->end[0]==96&&q->end[2]==60&&q->owner==0&&q->mask==0x2280e001);
 r->version=COD1_LOCATION_TRACE_VERSION;r->bytes=sizeof(*r);
 r->trace.fraction=.125f;r->trace.entityNum=traceMode==1?ENTITYNUM_WORLD:7;
 r->trace.contents=traceMode==2?1:0x2004000;
 r->trace.surfaceFlags=traceMode==3?SURF_NOIMPACT:0;
 if(traceMode!=1){
  r->part.kind=1;r->part.actor=ActorSpatialKey(&ally);
  r->part.topology=traceMode==4?9:8;
 }
 if(traceMode==6)r->trace.entityNum=4;
 if(traceMode==7)ally.entity.generation++;
 if(traceMode==8)r->trace.startsolid=1;
 if(traceMode==9)r->part.kind=0;
 if(traceMode==10)r->trace.fraction=NAN;
 return traceMode==5?-2:COD1_SPATIAL_OK;
}
int G_Cod1GscTestEntityEventWithPayload(gentity_t*target,const char*event,const GscEventValue*v,
 size_t n,int*awakened){
 assert(target==g_entities+7&&!strcmp(event,"trigger")&&n==1&&v->kind==GSC_EVENT_ENTITY);
 assert(ActorRefEqual(&v->entity,&player.entity));events++;lastTick=level.time;
 *awakened=waiters;return 1;
}
static struct {int friendlyFire;} codHud;
static struct {int renderingThirdPerson;struct {int x,y,width,height;} refdef;} cg;
static struct {struct {int vidWidth,vidHeight;} glconfig;} cgs;
static int pictures;
static void trap_R_SetColor(const float*c){assert(!c);}
static void trap_R_DrawStretchPic(float x,float y,float w,float h,float a,float b,float c,float d,int shader){
 assert(!a&&!b&&c==1&&d==1&&shader==91&&x==608&&y==355&&w==80&&h==60);pictures++;
}
@FUNCTIONS@
/* Run the real selector and Cmd_Activate_f up to the legacy dispatch.
 * Slots 5, 6 and 7 are a pickup, a USE brush and an ally respectively. */
static trace_t firstUse,bodyUse;
static int bodyTraces,replaceBody;
static int pickupCalls,brushCalls,legacyCalls,replaceOnTrace;
static int vehicleReady,vehicleTrace,vehicleKeys,vehicleExit;
static int turretReady,turretKeys,turretExit;
static float turretLift;
int G_Cod1TurretUsePoint(const GscEntityRef*r,float point[3]){
 assert(r->slot==4&&G_Cod1EntitySameAllocation(r));
 VectorCopy(g_entities[4].r.currentOrigin,point);point[2]+=turretLift;
 return turretLift>=0;
}
int G_Cod1TurretUseKey(const GscEntityRef*p,const GscEntityRef*r,int post){
 assert(ActorRefEqual(p,&player.entity));
 if(r){assert(r->slot==4&&G_Cod1EntitySameAllocation(r));if(!turretReady)return 0;}
 else if(!turretExit)return 0;
 turretKeys+=post;return 1;
}
int G_Cod1VehicleUseKey(const GscEntityRef*p,const GscEntityRef*r,int post){
 assert(ActorRefEqual(p,&player.entity));
 if(!r){
  if(!vehicleExit)return 0;
  vehicleKeys+=post;return 1;
 }
 assert(r->slot==4&&G_Cod1EntitySameAllocation(r));
 if(!vehicleReady)return 0;
 vehicleKeys+=post;return 1;
}
vmCvar_t g_gametype;
#define G_Cod1GscTestUseSelectionActive() 1
#define G_Cod1GscTestEntityEventsEnabled() 1
#define G_Cod1GscFeature47(k) 6
#define G_Cod1GscTestUseSelectionModeCurrent(m) ((m)==6)
#define CW_WeaponDef(w) 0
#define G_Cod1HintIndex(e) 0
qboolean G_Cod1MapEntities(void){return qtrue;}
uint64_t G_Cod1EntityMapEpoch(void){return player.entity.epoch;}
int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 GscEntityRef live;
 return r->epoch&&r->slot<8&&G_Cod1EntityCapture(g_entities+r->slot,&live)&&ActorRefEqual(&live,r);
}
int G_Cod1TriggerUseEligible(const gentity_t*t){
 return t==g_entities+6&&t->inuse&&(!t->classname||!strcmp(t->classname,"trigger_use"));
}
static void useBrush(gentity_t*t,gentity_t*other,gentity_t*who){
 assert(t==g_entities+6&&other==g_entities&&who==other);brushCalls++;
}
qboolean G_Cod1NativeHealthItem(const gitem_t*item){return qfalse;}
gentity_t*G_Cod1AimedPickupCandidate(gentity_t*p,float*score){
 *score=40;return g_entities[5].inuse?g_entities+5:NULL;
}
qboolean G_Cod1ApplyAimedPickupCandidate(gentity_t*p,gentity_t*t,qboolean hint){
 assert(t==g_entities+5&&p==g_entities&&!hint);pickupCalls++;return qtrue;
}
qboolean G_Cod1TryAimedPickupUse(gentity_t*p,const trace_t*tr){return qfalse;}
vec_t VectorLength(const vec3_t v){return sqrtf(DotProduct(v,v));}
vec_t VectorNormalize(vec3_t v){float d=VectorLength(v);if(d)VectorScale(v,1.f/d,v);return d;}
void AngleVectors(const vec3_t angles,vec3_t f,vec3_t r,vec3_t u){
 VectorSet(f,1,0,0);VectorSet(r,0,-1,0);VectorSet(u,0,0,1);
}
void CalcMuzzlePointForActivate(gentity_t*p,vec3_t f,vec3_t r,vec3_t u,vec3_t eye){
 VectorSet(eye,0,0,60);
}
void trap_Trace(trace_t*out,const vec3_t start,const vec3_t mins,const vec3_t maxs,
                const vec3_t end,int pass,int mask){
 assert(start[2]==60&&end[2]==60&&pass==0&&!mins&&!maxs);
 if(mask&CONTENTS_TRIGGER){
  assert(end[0]==96);*out=firstUse;
  if(replaceOnTrace&&!--replaceOnTrace)ally.entity.generation++;
 }else if(end[0]==96){
  assert(mask==(CONTENTS_SOLID|CONTENTS_BODY|CONTENTS_CORPSE));
  *out=bodyUse;bodyTraces++;
  if(replaceBody)ally.entity.generation++;
 }else{
  memset(out,0,sizeof(*out));out->entityNum=ENTITYNUM_NONE;out->fraction=1;
  if(brushFault){
   gentity_t*t=g_entities+6;
   assert(mask==(CONTENTS_SOLID|CONTENTS_BODY|CONTENTS_CORPSE));
   assert(fabsf(end[0]-42)<1e-4f&&fabsf(end[1])<1e-4f);
   if(brushFault==1){out->entityNum=ENTITYNUM_WORLD;out->fraction=.3f;}
   if(brushFault==2){out->entityNum=7;out->fraction=.5f;}
   if(brushFault==3)t->r.currentAngles[1]++;
   if(brushFault==4)t->r.currentOrigin[1]++;
   if(brushFault==5)t->r.mins[1]++;
   if(brushFault==6)t->r.maxs[2]++;
   if(brushFault==7)t->s.modelindex++;
   if(brushFault==8)t->r.bmodel=qfalse;
  }
  if(end[0]==50){
   if(vehicleTrace==1){out->entityNum=ENTITYNUM_WORLD;out->fraction=.3f;}
   if(vehicleTrace==2){out->entityNum=7;out->fraction=.2f;}
   if(vehicleTrace==3)g_entities[4].r.currentOrigin[0]++;
   if(vehicleTrace==4)g_entities[4].r.absmax[2]++;
   if(vehicleTrace==5)vehicleReady=0;
   if(vehicleTrace==6)out->fraction=NAN;
   if(vehicleTrace==7)ally.entity.generation++;
   if(vehicleTrace==8)g_entities[4].r.currentOrigin[2]++;
   if(vehicleTrace==9)turretReady=0;
   if(vehicleTrace==10)turretLift++;
   if(vehicleTrace==11)turretLift=-1;
  }
 }
}
#include "g_cod1_use_select.inc"
@USE_COMMAND@
static int flags(void){return C1FF14Flags(pm->ps->stats[STAT_COD1_EDGES]);}
static void press(void){
 int n=events;
 for(int i=0;i<4;i++){pm->ps->weaponDelay=56;assert(PM_Cod1FriendlyGate()&&!pm->ps->weaponDelay);}
 assert(events==n&&G_Cod1FriendlyConsume(g_entities));
 assert(!(pm->ps->stats[STAT_COD1_EDGES]&C1FF14_REQUEST));
 assert(events<=n+1&&G_Cod1FriendlyConsume(g_entities)&&events<=n+1);
}
static void controls(void){
 int i,j,seen=0;
 int*edges=pm->ps->stats+STAT_COD1_EDGES;
 cg.refdef.x=8;cg.refdef.y=25;cg.refdef.width=1280;cg.refdef.height=720;
 cgs.glconfig.vidWidth=1280;cgs.glconfig.vidHeight=720;codHud.friendlyFire=91;
 for(i=0;i<2048;i++)for(j=0;j<4;j++){
  const int bits=j*C1FF14_BLOCK,blocked=j&1;
  *edges=C1FF14Pack(i|C1FF14_PACKED,bits);
  assert(flags()==bits&&(*edges&2047)==i&&!(*edges&C1FF14_REQUEST));
  seen+=j==1;CodHud_FriendlyFire(pm->ps);assert(pictures==seen);
  pm->ps->weaponDelay=27;
  assert(PredictGate()==blocked&&pm->ps->weaponDelay==(blocked?0:27));
  assert(!C1FF14Consume(edges));
  assert(PM_Cod1FriendlyGate()==blocked&&C1FF14Consume(edges)==blocked);
  assert(!C1FF14Consume(edges)&&flags()==bits&&(*edges&2047)==i);
 }
 *edges=C1FF14Pack(3,C1FF14_BLOCK);
 cg.renderingThirdPerson=1;CodHud_FriendlyFire(pm->ps);cg.renderingThirdPerson=0;
 pm->ps->stats[STAT_HEALTH]=0;CodHud_FriendlyFire(pm->ps);
 pm->ps->stats[STAT_HEALTH]=600;assert(pictures==2048);
 *edges=7;
}
static void commands(void){
 cod1ActorRecord_t*a=cod1Actors;
 gentity_t*t=g_entities+7;
 int i;
 level.time=500;assert(G_Cod1FriendlyFrame(g_entities)&&!traces);
 level.time=9000;initial=1;cod1Friendly.actor=ally;cod1Friendly.deadline=9123;
 g_entities->client->ps.stats[STAT_COD1_EDGES]=C1FF14_KEEP|7;
 assert(G_Cod1FriendlyFrame(g_entities)&&!traces&&!cod1Friendly.actor.serial&&!cod1Friendly.deadline);
 assert(g_entities->client->ps.stats[STAT_COD1_EDGES]==7);initial=0;
 level.time=550;t->r.currentOrigin[0]=256;t->r.currentOrigin[2]=60;
 assert(G_Cod1FriendlyFrame(g_entities)&&!flags()&&cod1Friendly.actor.serial==ally.serial);
 t->r.currentOrigin[0]=255;
 assert(G_Cod1FriendlyFrame(g_entities)&&flags()==C1FF14_BLOCK);
 press();assert(!events); /* eye is in range but player origin is outside */
 t->r.currentOrigin[0]=160;g_friendlyfireUseDist.value=160;
 t->r.currentOrigin[2]=0;
 assert(G_Cod1FriendlyFrame(g_entities)&&flags()==C1FF14_BLOCK);
 press();assert(events==1&&lastTick==550&&cod1Friendly.deadline==1050);
 level.time=1049;assert(G_Cod1FriendlyFrame(g_entities));press();assert(events==1);
 level.time=1050;a->nativeData.actor.dontavoidplayer=1;waiters=2;
 assert(G_Cod1FriendlyFrame(g_entities)&&flags()==C1FF14_BITS);
 press();assert(events==2&&lastTick==1050&&cod1Friendly.deadline==1550);
 level.time=1550;a->nativeData.actor.dontavoidplayer=0;
 a->defaults.lifeWords[25]=0;
 assert(G_Cod1FriendlyFrame(g_entities)&&flags()==C1FF14_BITS);
 a->nativeData.entity.health=0;press();assert(events==2);a->nativeData.entity.health=100;
 actorValid=0;press();assert(events==2);actorValid=1;
 a->defaults.lifeWords[25]=0x02000000;
 cod1Sentients[1].defaults.team=1;
 assert(G_Cod1FriendlyFrame(g_entities)&&!flags()&&!cod1Friendly.actor.serial);
 cod1Sentients[1].defaults.team=2;
 for(i=1;i<=3;i++){
  traceMode=i;assert(G_Cod1FriendlyFrame(g_entities)&&!flags()&&!cod1Friendly.actor.serial);
 }
 traceMode=4;assert(!G_Cod1FriendlyFrame(g_entities));
 traceMode=5;assert(!G_Cod1FriendlyFrame(g_entities));
 traceMode=0;assert(G_Cod1FriendlyFrame(g_entities)&&flags()==C1FF14_BLOCK);
 player.serial++;assert(G_Cod1FriendlyFrame(g_entities)&&!cod1Friendly.deadline);
 assert((pm->ps->stats[STAT_COD1_EDGES]&2047)==7);
}
static void row(unsigned char*p,unsigned kind,float x,float z){
 float xyz[4]={x,0,z,90};
 uint32_t none=UINT32_MAX;
 memcpy(p+0x24,&kind,4);memcpy(p+0x38,xyz,16);memcpy(p+0x4c,&none,4);
}
static void position(void){
 unsigned char data[2*116]={0};
 C1DPGraphCandidate g={2,data,NULL};
 C1AC14Node n;
 cod1ActorRecord_t*a=cod1Actors;
 cod1SentientRecord_t*s=cod1Sentients+1,*p=cod1Sentients;
 unsigned char*path=a->defaults.pathWords;
 cod1GraphStaged=&g;
 s->serial=a->serial=ally.serial;s->owner=a->owner=ally.entity;a->sentientIndex=1;
 a->goalGraphReceipt=42;a->turretMount.claimedNode40Known=1;
 for(int i=0;i<2;i++)row(data+116*i,6,30,0);
 for(int k=0;k<6;k++){
  int state=k==0?1:k<=2?2:k<=4?4:5;
  level.time+=500;
  a->turretMount.currentStack[0]=state;
  a->critical.stack[0]=state;a->critical.command_count=0;
  a->scriptedController.timer28=211;s->enemy=player.entity;
  a->observations.row[0].word[7]=level.time+(k==2);
  Cod1CoverRow(data+116*(k&1),k&1,&n);
  assert(ActorClaimChange(&ally,level.time,&n));
  a->combat.coverRoot=5;a->defaults.cell0774=100;
  a->pathGraphReceipt=42;memset(path,0,C1PF_BYTES);
  C1PFSetShort(path,0x380,1);C1PFSetShort(path,0x382,1);
  C1PFSetFloat(path,0x38c,k==3?29:30);
  assert(G_Cod1FriendlyFrame(g_entities));
  if(!k){
   calls=0;stale=1;
   assert(PM_Cod1FriendlyGate()&&!G_Cod1FriendlyConsume(g_entities));
   assert(!p->claimGraph&&s->rawGoal.node0040==1&&a->combat.coverRoot==5);
   assert(!a->critical.command_count&&events==2&&!cod1Friendly.deadline);stale=0;
  }
  if(k==3){
   s->rawGoal.entityGoal=player.entity;s->rawGoal.node004c=2;s->chainGraph=41;
   assert(!ActorFriendlyPosition(&cod1Friendly,level.time)&&s->rawGoal.node004c==2&&!s->followPending);
   s->chainGraph=42;++s->rawGoal.entityGoal.generation;
   assert(!ActorFriendlyPosition(&cod1Friendly,level.time)&&s->rawGoal.node0040&&!s->followPending);
   --s->rawGoal.entityGoal.generation;
  }
  press();assert(events==3+k&&!s->claimGraph&&!s->rawGoal.node0040&&!s->rawGoal.node004c);
  assert(s->followPending==(unsigned)(k>=3));
  if(k>=3)assert(ActorRefEqual(&s->rawGoal.entityGoal,&player.entity)&&s->chainGraph==42);
  assert(!a->combat.coverRoot&&!a->turretMount.claimedNode40&&p->claimGraph==42);
  assert(p->rawGoal.node0040==n.index+1&&p->rawGoal.node004c==n.index+1);
  assert(G_Cod1CoverOwned(42,2,level.time,player.serial,n.index+1).kind==6);
  assert(a->critical.command_count==(k==0||k==2));
  if(k==0||k==2)assert(a->critical.stack[0]==1&&a->critical.commands[0].state==1);
  if(state==2){
   assert(a->scriptedController.timer28==202&&a->scriptedController.timer2c==level.time+50);
   assert(!a->defaults.cell0774&&a->scriptedController.timer34==level.time+550);
  }
  assert(!!a->pathGraphReceipt==(state!=2&&k!=4));
  assert(C1PFShort(path,0x380)==!!a->pathGraphReceipt&&C1PFShort(path,0x382)==!!a->pathGraphReceipt);
 }
 traceMode=1;assert(G_Cod1FriendlyFrame(g_entities)&&p->rawGoal.node004c);
 assert(G_Cod1FriendlyFrame(g_entities)&&!p->rawGoal.node004c&&p->rawGoal.node0040);
}
static void rotatedBrush(gentity_t*p,gentity_t*brush){
 gentity_t saved=*brush,posed;
 trace_t previous=firstUse;
 int before=brushCalls,oldPickups=pickupCalls,i;
 firstUse=(trace_t){.entityNum=ENTITYNUM_NONE,.fraction=1};
 brush->r.bmodel=qtrue;brush->s.modelindex=2;
 VectorSet(brush->r.mins,16,-12,-28);VectorSet(brush->r.maxs,61,12,19);
 VectorSet(brush->r.currentAngles,0,90,0);
 VectorSet(brush->r.currentOrigin,42,-38.5f,64.5f);
 for(i=0;i<3;i++){
  brush->r.absmin[i]=brush->r.currentOrigin[i]-70;
  brush->r.absmax[i]=brush->r.currentOrigin[i]+70;
 }
 posed=*brush;
 /* The broad-phase pivot is outside the cone. The brush center is in front. */
 assert(G_Cod1UseSelect(p,qtrue)&&client.ps.serverCursorHint==HINT_ACTIVATE);
 assert(client.ps.serverCursorHintTrace.entityNum==6&&brushCalls==before);
 Cmd_Activate_f(p);assert(brushCalls==before+1&&pickupCalls==oldPickups);
 for(brushFault=1;brushFault<=9;brushFault++){
  *brush=posed;Cmd_Activate_f(p);assert(brushCalls==before+1);
 }
 brushFault=0;
 for(i=0;i<8;i++){
  *brush=posed;
  if(i==0)brush->r.currentAngles[1]=NAN;
  if(i==1)brush->r.currentOrigin[2]=NAN;
  if(i==2)brush->r.mins[2]=NAN;
  if(i==3)brush->r.mins[0]=62;
  if(i==4)brush->r.currentAngles[1]=-90;
  if(i==5)brush->r.absmax[1]=-5;
  if(i==6)brush->r.maxs[2]=NAN;
  if(i==7)brush->s.modelindex=0;
  Cmd_Activate_f(p);assert(brushCalls==before+1);
 }
 *brush=posed;
 for(i=72;i<=73;i++){
  brush->r.currentOrigin[0]=i;brush->r.absmin[0]=i-70;brush->r.absmax[0]=i+70;
  Cmd_Activate_f(p);assert(brushCalls==before+2);
 }
 /* Pitch and roll move the local midpoint (38.5,7,-4.5) to (7,4.5,-38.5). */
 *brush=posed;brush->r.mins[1]=-5;brush->r.maxs[1]=19;
 VectorSet(brush->r.currentAngles,90,0,90);VectorSet(brush->r.currentOrigin,35,-4.5f,98.5f);
 for(i=0;i<3;i++){
  brush->r.absmin[i]=brush->r.currentOrigin[i]-73;
  brush->r.absmax[i]=brush->r.currentOrigin[i]+73;
 }
 brushFault=10;Cmd_Activate_f(p);brushFault=0;assert(brushCalls==before+3);
 *brush=saved;firstUse=previous;pickupCalls=oldPickups;
}
static void activate(void){
 gentity_t*p=g_entities,*t=g_entities+7,*item=g_entities+5,*brush=g_entities+6;
 cod1ActorRecord_t*a=cod1Actors;
 int base=events,prior;
 cod1GraphStaged=NULL;g_gametype.integer=GT_SINGLE_PLAYER;
 t->inuse=t->r.linked=qtrue;t->s.number=7;t->classname="actor_ally";
 item->s.number=5;item->r.linked=qtrue;
 brush->s.number=6;brush->r.linked=qtrue;brush->classname="trigger_use";brush->use=useBrush;
 VectorSet(item->r.absmin,40,0,60);VectorCopy(item->r.absmin,item->r.absmax);
 VectorSet(brush->r.absmin,36,0,60);VectorCopy(brush->r.absmin,brush->r.absmax);
 firstUse.entityNum=7;firstUse.fraction=.65f;firstUse.contents=CONTENTS_BODY;
 level.time+=1000;client.ps.weapon=WP_NONE;client.pers.cmd.buttons=BUTTON_ACTIVATE;
 g_friendlyfireUseDist.value=72;t->r.currentOrigin[0]=72;
 traceMode=1;assert(G_Cod1FriendlyFrame(p)&&!cod1Friendly.actor.serial);
 Cmd_Activate_f(p);assert(events==base); /* not marked useable */
 a->nativeData.actor.useable=1;
 item->inuse=qtrue;Cmd_Activate_f(p);assert(pickupCalls==1&&events==base);
 brush->inuse=qtrue;Cmd_Activate_f(p);assert(brushCalls==1&&pickupCalls==1&&events==base);
 rotatedBrush(p,brush);assert(events==base);
 item->inuse=brush->inuse=qfalse;
 firstUse.entityNum=ENTITYNUM_WORLD;Cmd_Activate_f(p);
 firstUse.entityNum=7;firstUse.fraction=1;Cmd_Activate_f(p);
 firstUse.fraction=.65f;firstUse.startsolid=qtrue;Cmd_Activate_f(p);firstUse.startsolid=qfalse;
 firstUse.allsolid=qtrue;Cmd_Activate_f(p);firstUse.allsolid=qfalse;
 firstUse.surfaceFlags=SURF_NOIMPACT;Cmd_Activate_f(p);firstUse.surfaceFlags=0;
 prior=legacyCalls;p->active=qtrue;Cmd_Activate_f(p);p->active=qfalse;
 p->melee=t;Cmd_Activate_f(p);p->melee=NULL;
 client.ps.persistant[PERS_HWEAPON_USE]=1;Cmd_Activate_f(p);client.ps.persistant[PERS_HWEAPON_USE]=0;
 assert(legacyCalls==prior+3&&events==base);
 t->r.currentOrigin[0]=72.01f;Cmd_Activate_f(p);t->r.currentOrigin[0]=72;
 a->alive=0;Cmd_Activate_f(p);a->alive=1;
 a->nativeData.entity.health=0;Cmd_Activate_f(p);a->nativeData.entity.health=100;
 cod1Sentients[1].defaults.team=1;Cmd_Activate_f(p);cod1Sentients[1].defaults.team=2;
 actorValid=0;Cmd_Activate_f(p);actorValid=1;
 replaceOnTrace=2;Cmd_Activate_f(p);assert(!replaceOnTrace);ally.entity.generation--;
 assert(events==base);
 /* F can use the current unobstructed hit without a weapon or prior ally focus. */
 a->combat.coverRoot=5;a->turretMount.claimedNode40=1;
 cod1Sentients[1].rawGoal.node0040=1;
 Cmd_Activate_f(p);assert(events==base+1&&lastTick==level.time);
 level.time+=499;Cmd_Activate_f(p);assert(events==base+1);
 level.time++;traceMode=0;assert(G_Cod1FriendlyFrame(p)&&flags()==C1FF14_BLOCK);
 firstUse.entityNum=ENTITYNUM_WORLD;firstUse.fraction=.1f;Cmd_Activate_f(p);assert(events==base+1);
 /* Simultaneous attack was consumed in Pmove before the USE edge was latched. */
 client.buttons=0;client.pers.cmd.buttons=BUTTON_ACTIVATE|BUTTON_ATTACK;
 assert(PM_Cod1FriendlyGate()&&G_Cod1FriendlyConsume(p)&&events==base+1);
 firstUse.entityNum=7;firstUse.fraction=.25f;item->inuse=qtrue;
 Cmd_Activate_f(p);assert(events==base+2&&pickupCalls==1);
 assert(a->combat.coverRoot==5&&a->turretMount.claimedNode40&&cod1Sentients[1].rawGoal.node0040==1);
 assert(!client.ps.weapon&&!(client.ps.stats[STAT_COD1_EDGES]&C1FF14_REQUEST));
 /* Inside a passive volume, the 96-unit ray to a speaker still needs
  * direct line of sight. A visible item takes priority before the ray. */
 gentity_t*passive=g_entities+4;
 passive->s.number=4;passive->inuse=passive->r.linked=qtrue;passive->classname="trigger_multiple";
 firstUse=(trace_t){.entityNum=4,.startsolid=1,.allsolid=1,.contents=CONTENTS_TRIGGER};
 bodyUse=(trace_t){.entityNum=7,.fraction=.55f,.contents=CONTENTS_BODY};
 level.time+=500;
 Cmd_Activate_f(p);assert(pickupCalls==2&&events==base+2&&!bodyTraces);
 item->inuse=qfalse;
 G_Cod1UseSelect(p,qtrue);assert(events==base+2&&!bodyTraces);
 bodyUse.entityNum=ENTITYNUM_WORLD;bodyUse.fraction=.125f;Cmd_Activate_f(p);
 bodyUse.entityNum=7;bodyUse.fraction=.55f;
 bodyUse.startsolid=1;Cmd_Activate_f(p);bodyUse.startsolid=0;
 bodyUse.allsolid=1;Cmd_Activate_f(p);bodyUse.allsolid=0;
 bodyUse.surfaceFlags=SURF_NOIMPACT;Cmd_Activate_f(p);bodyUse.surfaceFlags=0;
 replaceBody=1;Cmd_Activate_f(p);assert(bodyTraces==5);ally.entity.generation--;replaceBody=0;
 assert(events==base+2);
 Cmd_Activate_f(p);
 assert(events==base+3&&bodyTraces==6&&lastTick==level.time);
 passive->classname="trigger_once";level.time+=500;Cmd_Activate_f(p);
 assert(events==base+4&&bodyTraces==7&&a->combat.coverRoot==5);
 /* The speaker is a physical Actor with no legacy contents. A wall, a
  * different first body, a stale lease or an invalid pose must block F. */
 level.time+=500;
 assert(!t->r.contents);
 bodyUse=(trace_t){.entityNum=4,.fraction=.08f,.contents=CONTENTS_BODY};
 Cmd_Activate_f(p);assert(events==base+4);
 bodyUse=(trace_t){.entityNum=ENTITYNUM_NONE,.fraction=1};
 for(traceMode=1;traceMode<=10;traceMode++){
  Cmd_Activate_f(p);assert(events==base+4);
  if(traceMode==7)ally.entity.generation--;
 }
 traceMode=0;Cmd_Activate_f(p);assert(events==base+5);
 level.time+=500;
 firstUse=(trace_t){.entityNum=ENTITYNUM_WORLD,.fraction=.75f};
 Cmd_Activate_f(p);assert(events==base+6&&a->combat.coverRoot==5);
 level.time+=500;
 firstUse=(trace_t){.entityNum=ENTITYNUM_NONE,.fraction=1};
 Cmd_Activate_f(p);assert(events==base+7);
 /* A long usable hull inside a damage trigger uses its carriage.
  * Items and use brushes retain priority. A hint never posts a key. */
 gentity_t*vehicle=g_entities+4;
 vehicle->classname="script_vehicle";vehicle->r.contents=0x202080;
 VectorSet(vehicle->r.currentOrigin,50,0,9);
 VectorSet(vehicle->r.absmin,-70,-90,1);VectorSet(vehicle->r.absmax,390,90,120);
 p->r.ownerNum=ENTITYNUM_NONE;
 vehicleReady=1;
 assert(G_Cod1UseSelect(p,qtrue)&&client.ps.serverCursorHint==HINT_ACTIVATE);
 assert(client.ps.serverCursorHintTrace.entityNum==4&&!vehicleKeys);
 int pc=pickupCalls,bc=brushCalls;
 item->inuse=qtrue;Cmd_Activate_f(p);item->inuse=qfalse;
 brush->inuse=qtrue;Cmd_Activate_f(p);brush->inuse=qfalse;
 assert(pickupCalls==pc+1&&brushCalls==bc+1&&!vehicleKeys);
 for(vehicleTrace=1;vehicleTrace<=7;vehicleTrace++){
  Cmd_Activate_f(p);assert(!vehicleKeys);
  if(vehicleTrace==7)ally.entity.generation--;
  vehicle->r.currentOrigin[0]=50;vehicle->r.absmax[2]=120;vehicleReady=1;
 }
 vehicleTrace=0;
 vehicle->r.currentOrigin[0]=73;Cmd_Activate_f(p);
 vehicle->r.currentOrigin[0]=-50;Cmd_Activate_f(p);
 vehicle->r.currentOrigin[0]=50;vehicle->r.contents=0x2080;Cmd_Activate_f(p);
 vehicle->r.contents=0x202080;vehicleReady=0;Cmd_Activate_f(p);vehicleReady=1;
 assert(!vehicleKeys);
 firstUse=(trace_t){.entityNum=7,.fraction=.1f};Cmd_Activate_f(p);assert(!vehicleKeys);
 brush->inuse=qtrue;brush->classname="trigger_damage";brush->s.number=6;
 firstUse=(trace_t){.entityNum=6,.contents=CONTENTS_TRIGGER,.startsolid=1,.allsolid=1};
 Cmd_Activate_f(p);assert(vehicleKeys==1);
 p->r.ownerNum=4;vehicleExit=1;
 G_Cod1UseSelect(p,qtrue);assert(vehicleKeys==1);
 Cmd_Activate_f(p);assert(vehicleKeys==2);
 /* Native emplacements can be non-solid. Passive volumes do not mask
  * the key, but a wall, body, lost owner or moved gun must reject it. */
 p->r.ownerNum=ENTITYNUM_NONE;vehicleExit=0;
 vehicle->classname="misc_turret";vehicle->r.contents=0;
 VectorSet(vehicle->r.currentOrigin,50,0,60);
 VectorSet(vehicle->r.absmin,49,-1,59);VectorSet(vehicle->r.absmax,51,1,61);
 brush->classname="trigger_multiple";
 Cmd_Activate_f(p);assert(!turretKeys);
 turretReady=1;
 /* The bipod base sits below cover. The visible sight is at eye level. */
 vehicle->r.currentOrigin[2]=48;turretLift=-1;
 Cmd_Activate_f(p);assert(!turretKeys);
 turretLift=12;
 assert(G_Cod1UseSelect(p,qtrue)&&client.ps.serverCursorHint==HINT_ACTIVATE);
 assert(client.ps.serverCursorHintTrace.entityNum==4&&!turretKeys);
 for(vehicleTrace=1;vehicleTrace<=11;vehicleTrace++){
  if(vehicleTrace==5)continue;
  Cmd_Activate_f(p);assert(!turretKeys);
  if(vehicleTrace==7)ally.entity.generation--;
  VectorSet(vehicle->r.currentOrigin,50,0,48);turretLift=12;
  vehicle->r.absmax[2]=61;turretReady=1;
 }
 vehicleTrace=0;
 vehicle->r.currentOrigin[0]=73;Cmd_Activate_f(p);
 vehicle->r.currentOrigin[0]=-50;Cmd_Activate_f(p);
 vehicle->r.currentOrigin[0]=50;assert(!turretKeys);
 Cmd_Activate_f(p);assert(turretKeys==1);
 p->r.ownerNum=4;turretExit=1;
 G_Cod1UseSelect(p,qtrue);assert(turretKeys==1);
 Cmd_Activate_f(p);assert(turretKeys==2&&vehicleKeys==2);
}
int main(void){
 cod1ActorRecord_t*a=cod1Actors;
 level.clients=&client;level.num_entities=8;pm->ps=&client.ps;
 g_entities[0].client=&client;g_entities[0].inuse=1;g_entities[0].health=600;
 client.ps.commandTime=1;client.ps.stats[STAT_HEALTH]=600;
 player.entity.epoch=ally.entity.epoch=51;
 player.kind=COD1_ACTOR_LEASE_PLAYER;player.serial=43;player.entity.generation=1;
 ally.kind=COD1_ACTOR_LEASE_ACTOR;ally.serial=58;ally.entity.slot=7;ally.sentientIndex=1;
 ally.entity.generation=2;cod1SentientByEntity[7]=2;cod1ActorByEntity[7]=1;
 g_friendlyfireDist.value=g_friendlyfireUseDist.value=256;g_friendlyfireUseTime.integer=500;
 cod1Sentients[0].defaults.team=cod1Sentients[1].defaults.team=2;
 a->alive=actorValid=active=a->nativeDataInitialized=a->dobj.present=a->spatial.linked=1;
 a->dobj.summary.topologySerial=8;a->dobj.summary.modelCount=1;a->dobj.summary.boneCount=23;
 a->nativeData.entity.health=100;a->defaults.lifeWords[25]=0x02000000;
 controls();commands();position();activate();
 puts("PASS 8192 flag combinations, HUD, prediction, range, cooldown, 6 claim transfers, direct ally USE, passive volumes and priority");
 return 0;
}
"""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    host = GAME / "gsc_host"
    registry = (host / "g_cod1_actor_registry.inc").read_text(encoding="utf-8")
    combat = (host / "g_cod1_actor_map_combat.inc").read_text(encoding="utf-8")
    hud = (ROOT / "src/cgame/cg_cod1_hud.h").read_text(encoding="utf-8")
    move = (GAME / "bg_pmove.c").read_text(encoding="utf-8")

    def extract(src, name):
        a = src.index(name)
        return src[a:src.index("\n}", a) + 2]

    gate = extract(move, "static int PM_Cod1FriendlyGate(")
    commands = (ROOT / "src/game/g_cmds.c").read_text(encoding="latin-1")
    begin = commands.index("void Cmd_Activate_f(")
    legacy = commands.index("if ( traceEnt->aiCharacter )", begin)
    use_command = "\n".join((
        extract(commands, "static int G_Cod1UseBegin("),
        extract(commands, "static int G_Cod1UseTraceCurrent("),
        extract(commands, "int G_Cod1UseSelect("),
        extract(commands, "int G_Cod1UseSelectionStable("),
        commands[begin:legacy] + "legacyCalls++;\n}",
    ))
    code = CHECK.replace("@USE_COMMAND@", use_command).replace("@FUNCTIONS@", "\n".join((
        extract(registry, "static cod1ActorCriticalState_t ActorStateQueueKernel("),
        extract(registry, "static void ActorStateQueueCommit("),
        extract(registry, "static int ActorCoverBinding("),
        extract(registry, "static int ActorClaimRead("),
        extract(registry, "static int ActorClaimChange("),
        extract(combat, "static void ActorMapCombatTimer(cod1ActorScriptedController_t*m,"),
        extract(hud, "static void CodHud_FriendlyFire("),
        "#undef GAMEDLL", gate.replace("PM_Cod1FriendlyGate", "PredictGate"),
        "#define GAMEDLL 1", gate,
        '#include "gsc_host/g_cod1_actor_friendly.inc"',
    )))
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME / "cod1_gsc"), "/I" + str(GAME),
                        "/I" + str(ROOT / "src/game/cod1_gsc"), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
