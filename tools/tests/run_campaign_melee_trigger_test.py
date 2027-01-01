"""Exercise player bullets, melee, the map trigger wave and chain contacts."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <limits.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "gsc_fixture.h"
#include "gsc_actor_hit14.h"
#include "g_cod1_trigger_queue.h"
#include "gsc_world_event.h"
#include "g_cod1_damage_source.h"
#include "g_cod1_world_shot.h"
#include "g_cod1_actor_read_phase.h"
typedef struct GscSession {int busy;} GscSession;
struct GscRuntime {int map_actor_look_enabled,event_payloads_enabled,endon_enabled,r237_frame_buckets_enabled;char error[2];};
enum { V_NUMBER=1,V_ENTITY,GSC_SESSION_ERROR_CAP=256 };
typedef struct {int kind;float number;GscEntityRef entity;} Value;
typedef struct {
 GscRuntime *runtime;
 int checking,delivering,line;
 const GscActorLookRequest *melee,*shot,*expected;
 GscEntityRef hull;
 int hullDamage,hullLethal;
    /* One record per trace, including the initial ray (depth 0..12).
     * This list belongs to one VM invocation and never crosses the public ABI. */
    struct { GscEntityRef owner,released; int amount,lethal,afterPlayer; unsigned segment; } struck[13];
    unsigned strikes;
    int strikeMethod;
 GscEntityRef entity;
} R232ActorLookLease;
typedef struct {
 GscSession*s;uint64_t id;
 int hostNow,now,checking;
 GscActorLookRequest q,expected;
 const GscActorLookRequest*borrowed;
 int(*current)(void*);void*context;
 GscEntityRef owner;
} SessionMapActorLookLease;
typedef struct entity_s {
 int nextthink,spawnflags,health,takedamage,flags;float wait,random;
 struct {int modelindex,eType;} s;
 struct {float currentOrigin[3],currentAngles[3];int ownerNum;}r;
 int client,damage,methodOfDeath;
 struct entity_s*parent;
 void(*think)(struct entity_s*);
} gentity_t;
typedef int qboolean;
typedef struct {int threshold,accumulate,threadModel,selected,retire,actor;} cod1NativeDamageTrigger_t;
typedef struct {GscEntityRef shot,source;float published[3];int now,damage,markedOnly,bulletMask,mod;const cod1WorldShot_t *world;const cod1ActorShot_t *actor;} cod1DamageSegment_t;
static struct {int time,restarted,spawning,previousTime,framenum;}level;
static GscSession session={1},*gscTestSession=&session;
static GscRuntime vm;
static uint64_t gscTestId=17;
static GscEntityRef brush={7,94,12},actor={7,71,24};
static gentity_t g_entities[128];
static cod1NativeDamageTrigger_t nativeDamageTriggers[128];
static int posted,legacy,draws,fault;
static int shooting,instant,brushAmount;
static C1TQ gscTriggerQueue;
#define queued (gscTriggerQueue.count+legacy)
static R232ActorLookLease call;
static SessionMapActorLookLease window;
static GscActorLookRequest input,original;
static int actor_look_current(void*ctx){return ctx==&call&&fault!=3&&(!posted||fault!=4);}
static int session_map_actor_look_current(void*ctx){
 return ctx==&window&&!memcmp(&window.q,&window.expected,sizeof(window.q))&&(!posted||fault!=5);
}
typedef float vec3_t[3];
typedef struct {int version,bytes,contentsMask;vec3_t mins,maxs;} cod1SpatialAreaQuery_t;
typedef struct {float fraction;int startsolid,allsolid;}trace_t;
enum {MAX_GENTITIES=128,ENTITYNUM_WORLD=127,COD1_SPATIAL_VERSION=4,
      CONTENTS_TRIGGER=0x400000,COD1_SPATIAL_OK=1,MOD_GRENADE=3,MOD_ROCKET=5,FL_GODMODE=1,ET_MISSILE=1};
#define VectorCopy(a,b) memcpy((b),(a),sizeof(vec3_t))
#define VectorCompare(a,b) (!memcmp((a),(b),sizeof(vec3_t)))
static int gscTestBusy,bulletFault,bulletCalls,oldLane;
static GscEntityRef cod1DamageTriggerRefs[MAX_GENTITIES],player={7,0,9};
static int touchMarked,roundMode,roundPosts,roundDeaths,roundDraws,roundInline;
static GscEntityRef hull={7,89,13};
static int ScriptGrenadeTouch(const GscEntityRef*t){assert(roundMode);return touchMarked;}
static int trap_Cod1SpatialArea(const cod1SpatialAreaQuery_t*q,int*slots,int count,int*out){
 assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q)&&q->contentsMask==CONTENTS_TRIGGER);
 assert(count==MAX_GENTITIES&&q->mins[0]==-9&&q->maxs[0]==5&&q->mins[1]==2&&q->maxs[1]==3);
 slots[0]=17;slots[1]=bulletFault==1?ENTITYNUM_WORLD:brush.slot;*out=2;
 if(bulletFault==2)level.time++;
 return bulletFault==3?0:COD1_SPATIAL_OK;
}
static void trap_TraceUseEntity(trace_t*t,const vec3_t from,const vec3_t to,int n){
 assert(n==brush.slot&&from[0]==5&&to[0]==-9);
 if(bulletFault==4)return;
 if(bulletFault==5)t->startsolid=1;
 else t->fraction=.75f;
 if(bulletFault==6)g_entities[n].s.modelindex++;
 if(bulletFault==7)g_entities[0].health=0;
}
static void G_Cod1BulletDamageTriggers(const vec3_t from,const vec3_t to,gentity_t*e,int amount){
 assert(e==g_entities&&amount==96);++oldLane;
}
static int G_Cod1GscTestEntityEventWithPayload(gentity_t*e,const char*n,const GscEventValue*v,
                                              int count,int*woken){
 if(roundMode){
  const GscEntityRef*source=roundMode==1||roundMode==6?&hull:roundMode>=7?&player:&actor;
  assert(!gscTestBusy&&e==g_entities+brush.slot&&count>=1&&count<=2);
  assert(v[count-1].kind==GSC_EVENT_ENTITY&&!memcmp(&v[count-1].entity,source,sizeof(*source)));
  if(count==2){assert(!strcmp(n,"damage")&&v[0].number==96);++roundPosts;}
  else{assert(!strcmp(n,"death")&&roundPosts);++roundDeaths;}
  if(bulletFault==12)level.time++;
  return bulletFault!=11;
 }
 assert(!gscTestBusy&&!strcmp(n,"damage")&&count==2&&e==g_entities+brush.slot);
 assert(v[0].kind==GSC_EVENT_NUMBER&&v[0].number==96&&v[1].kind==GSC_EVENT_ENTITY&&
   !memcmp(&v[1].entity,&player,sizeof(player)));
 ++bulletCalls;*woken=0;
 if(bulletFault==8)level.time++;
 if(bulletFault==9)e->r.currentOrigin[1]++;
 return bulletFault!=10;
}
int G_Cod1MapPlayerTriggerMode(void);
int G_Cod1MapPlayerTriggerOffer(const GscEntityRef*,const GscEntityRef*);
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 if(!memcmp(r,&player,sizeof(player))||(roundMode&&!memcmp(r,&hull,sizeof(hull))))return 1;
 return !memcmp(r,&brush,sizeof(brush))?fault!=6:!memcmp(r,&actor,sizeof(actor))&&(!posted||fault!=7);
}
static int penetration,order[28];
static int state_entity_live(GscRuntime*r,const GscEntityRef*e){
 if(penetration==2&&e->slot>=100&&e->slot<=133)
  return r==&vm&&e->generation==3&&e->epoch==7&&fault!=8&&(!posted||fault!=9);
 if(penetration)return r==&vm&&(!memcmp(e,&player,sizeof(player))||
    (!memcmp(e,&hull,sizeof(hull))&&fault!=8&&(!posted||fault!=9)));
 return r==&vm&&!memcmp(e,&brush,sizeof(brush))&&fault!=8&&(!posted||fault!=9);
}
static int entity_notify_internal(GscRuntime*r,const GscEntityRef*g,const char*name){
 assert(posted&&posted<28&&penetration==2&&!call.delivering);
 assert(state_entity_live(r,g)&&!strcmp(name,"turretownerchange"));
 assert(g->slot>=120&&g->slot<133&&order[posted-1]==2*(g->slot-20));
 order[posted++]=1000+g->slot;
 return fault==13?-1:0;
}
static int payload_deliver(GscRuntime*r,const GscEntityRef*e,const char*name,Value*v,int n,int line){
 if(shooting){
  assert(call.delivering&&session.busy&&r==&vm&&line==88&&!memcmp(&brush,e,sizeof(brush)));
  assert(v[n-1].kind==V_ENTITY&&!memcmp(&v[n-1].entity,&actor,sizeof(actor)));
  if(!strcmp(name,"damage")){
   assert(n==2&&v[0].kind==V_NUMBER&&v[0].number==brushAmount);
   posted++;
  }else{
   assert(n==1&&!strcmp(name,"trigger")&&posted&&queued==C1TQ_CAPACITY&&!instant);
   instant++;
  }
  return fault==12?-1:0;
 }
 if(penetration){
  int vehicle=e->slot==hull.slot;
  assert(posted<28&&line==88&&r==&vm&&!call.delivering);
  assert(n==1||n==2);
  assert(!strcmp(name,n==1?"death":"damage")&&v[n-1].kind==V_ENTITY);
  assert(!memcmp(&v[n-1].entity,&actor,sizeof(actor)));
  if(penetration==2&&e->slot>=100){
   if(n==2)assert(v->kind==V_NUMBER&&v->number==e->slot-90);
   order[posted++]=e->slot*2+(n==1);
   return fault==12?-1:0;
  }
  if(n==2)assert(v->kind==V_NUMBER&&v->number==(vehicle?62:125));
  order[posted++]=vehicle?(n==2?3:4):(n==2?1:2);
  return fault==12?-1:0;
 }
 assert(!posted&&!queued&&!draws&&call.delivering&&session.busy&&line==88&&r==&vm);
 assert(n==2&&!strcmp(name,"damage")&&!memcmp(e,&brush,sizeof(brush)));
 assert(v[0].kind==V_NUMBER&&v[0].number==40&&v[1].kind==V_ENTITY&&!memcmp(&v[1].entity,&actor,sizeof(actor)));
 ++posted;
 if(fault==10)input.method++;
 if(fault==11)window.q.entity.generation++;
 return fault==12?-1:0;
}
static int GscCampaignProgramCurrent(uint64_t receipt){return receipt==7;}
typedef struct {GscSession*session;uint64_t id,epoch,generation;int now;} GscVehicleSessionFrame;
typedef struct {uint64_t session_id;int busy,has_runtime,state,active_threads;char error[2];int origin_host_ms,last_host_ms,logical_ms;} GscSessionSnapshot;
enum {NATIVE_BEGIN,NATIVE_TRIGGERS,NATIVE_EXCLUSIVE=12,GSC_FRAME_NATIVE=2};
/* These calls are inside the VM bucket, outside vehicle aiming. */
#define gscVehicleAimTrace NULL
#define GscVehicleAimReadPhase(...) (abort(),0)
static struct {
 int stage,nativeStage;
 uint64_t sessionId,generation;
 struct {struct {int stage;}q;} mapClock;
} gscFrameCursor={GSC_FRAME_NATIVE,NATIVE_BEGIN,17,0};
static int gsc_session_r237_frame_buckets_selected(GscSession*s){return s==&session;}
static GscR237FrameView view={15100,15050,1,42};
static int gsc_session_r237_frame_view(GscSession*s,uint64_t id,GscR237FrameView*out){
 *out=view;return s==&session&&id==gscTestId;
}
enum {GSC_SESSION_RUNNING=1,GSC_SESSION_COMPLETED,GSC53_CURRENT,GSC_SESSION_PREPARED};
static int sessionState=GSC_SESSION_RUNNING,chainCalls;
static struct {int published,cancelled,probe,started;uint64_t epoch,id;}gscTestGraph={1,0,0,1,7,17};
static int G_Cod1SentientTouchChain(GscSession*s,uint64_t id,const GscEntityRef*t,const GscEntityRef*p){
 assert(s==&session&&id==gscTestId&&t==&brush&&p==&actor);
 ++chainCalls;return !fault;
}
static int gscTestEntityMode=43,gscVehicleFramesSelected=1,gscOrdinaryBspSelected=1;
static int gscTestStopRequested,gscTestCompleted,notified,ran;
static struct {int bank;} gscMapClockBinding;
static struct {int nativeThreads;} gscTestTurret;
static uint64_t gscVehicleBankEpoch=7;
static uint64_t G_Cod1EntityMapEpoch(void){return 7;}
static int GscMapReceiverScope(const int*bank,GscMapExecutionCertificate m){
 return bank==&gscMapClockBinding.bank&&m.receipt==7&&m.current==GscCampaignProgramCurrent&&fault!=13;
}
typedef struct {uint64_t session_id;int64_t origin_host_ms,last_host_ms;int state,busy,logical_ms,has_error;} GscSessionTiming;
static int gsc_session_timing(const GscSession*s,GscSessionTiming*snap){
 *snap=(GscSessionTiming){gscTestId,2000,17100,sessionState,s->busy,15100,0};
 return s==&session;
}
static int gsc_session_snapshot(GscSession*s,GscSessionSnapshot*snap){
 *snap=(GscSessionSnapshot){gscTestId,s->busy,1,sessionState,sessionState==GSC_SESSION_RUNNING,{0},2000,17100,15100};
 return s==&session;
}
static int gsc_session_notify_entity_with_payload(GscSession*s,uint64_t id,const GscEntityRef*t,
 const char*n,const GscEventValue*v,int count,int*woken,char*error,size_t size){
 assert(!s->busy&&id==gscTestId&&count==1&&!strcmp(n,"trigger")&&v->kind==GSC_EVENT_ENTITY);
 assert(!memcmp(t,&brush,sizeof(brush))&&!memcmp(&v->entity,&actor,sizeof(actor)));
 ++notified;*woken=1;return 1;
}
static int worldNotes,worldStale;
int G_Cod1DamageSourceCurrent(const cod1DamageSource_t*world){
 return !worldStale&&world->kind==COD1_DAMAGE_SOURCE_WORLD&&world->worldEpoch==7&&
        !world->entity.slot&&!world->entity.epoch&&!world->entity.generation;
}
int gsc_session_world_trigger(GscSession*s,uint64_t id,GscWorldEvent e,GscWorldCurrent current,const void*p){
 assert(s==&session&&!s->busy&&id==gscTestId&&!memcmp(&e.owner,&brush,sizeof(brush)));
 assert(!e.damage&&!e.take&&e.epoch==7&&current(p,e));
 ++worldNotes;return 0;
}
int G_Cod1GscMapTriggerPhase(const cod1ActorReadPhase_t*);
typedef struct {
 int selected,scripted,poisoned,count,nextNote,open,done,tick,gameFrame;
 uint64_t frame;
 struct {GscEntityRef entity;} lease;
} C1FaceFrame;
static struct {uint64_t id;} cod1GenericMapOwner={17};
static uint64_t ActorMapPrefixFrame(const C1FaceFrame*);
static void prefixFrames(int active){
 C1FaceFrame f={1,1,0,0,0,0,1,17050,155,41,{{7,71,24}}},bad;
 assert(ActorMapPrefixFrame(&f)==(active?42:0));
 if(!active)return;
#define REJECT(field,x) do{bad=f;bad.field=(x);assert(!ActorMapPrefixFrame(&bad));}while(0)
 REJECT(selected,0);REJECT(scripted,0);REJECT(poisoned,1);REJECT(count,1);
 REJECT(nextNote,1);REJECT(open,1);REJECT(done,0);REJECT(tick,17000);
 REJECT(gameFrame,154);REJECT(frame,40);REJECT(frame,42);REJECT(frame,UINT64_MAX);
 REJECT(lease.entity.epoch,8);
#undef REJECT
 ++cod1GenericMapOwner.id;assert(!ActorMapPrefixFrame(&f));--cod1GenericMapOwner.id;
 f.tick=17100;f.gameFrame=156;f.frame=42;assert(ActorMapPrefixFrame(&f)==42);
 f.open=1;assert(!ActorMapPrefixFrame(&f));f.done=0;assert(ActorMapPrefixFrame(&f)==42);
}
static int GscProfilePhase53(GscSession*s,uint64_t id,uint64_t frame,int exclusive,int(*expired)(void),
 char*error,size_t n,int phase){
 assert(!s->busy&&id==gscTestId&&frame==42&&!exclusive&&!expired&&phase==GSC53_CURRENT);
 {
  cod1ActorReadPhase_t out={0},before;
  assert(!G_Cod1GscActorReadPhase(&out));
  s->busy=1;level.previousTime=level.time-50;level.framenum=156;
  assert(G_Cod1GscActorReadPhase(&out)&&out.now==17100&&out.previousTime==17050&&
    out.logical==15100&&out.generation==frame&&out.gameFrame==156&&out.nativeStage==NATIVE_TRIGGERS);
  assert(G_Cod1GscMapTriggerPhase(&out));
  prefixFrames(1);
  ++out.now;assert(!G_Cod1GscMapTriggerPhase(&out));--out.now;
  ++out.generation;assert(!G_Cod1GscMapTriggerPhase(&out));--out.generation;
  ++out.session;assert(!G_Cod1GscMapTriggerPhase(&out));--out.session;
  ++out.epoch;assert(!G_Cod1GscMapTriggerPhase(&out));--out.epoch;
  ++out.nativeStage;assert(!G_Cod1GscMapTriggerPhase(&out));--out.nativeStage;
  before=out;
  view.frame_generation++;assert(!G_Cod1GscActorReadPhase(&out));view.frame_generation--;
  view.frame_open=0;assert(!G_Cod1GscActorReadPhase(&out));view.frame_open=1;
  ++gscFrameCursor.mapClock.q.stage;assert(!G_Cod1GscActorReadPhase(&out));--gscFrameCursor.mapClock.q.stage;
  ++gscFrameCursor.generation;assert(!G_Cod1GscActorReadPhase(&out));--gscFrameCursor.generation;
  gscTriggerQueue.phase=1;assert(!G_Cod1GscActorReadPhase(&out));gscTriggerQueue.phase=2;
  gscTriggerQueue.draining=0;assert(!G_Cod1GscActorReadPhase(&out));gscTriggerQueue.draining=1;
  ++gscVehicleBankEpoch;assert(!G_Cod1GscActorReadPhase(&out));--gscVehicleBankEpoch;
  assert(!memcmp(&out,&before,sizeof(out)));
  s->busy=0;
 }
 ++ran;return 1;
}
static int Cod1DamageTriggerSame(const GscEntityRef*t){return fault!=15&&!memcmp(t,&brush,sizeof(brush));}
static int G_Cod1NativeTriggerQueueOffer(const GscEntityRef*t,const GscEntityRef*s){
 assert(!posted&&!queued&&!draws);++legacy;return 1;
}
static int linkThink;
static int G_Cod1TriggerLinkEnabled(const GscEntityRef*q){return linkThink&&q->slot==brush.slot;}
static int G_Cod1RngOwnerReady(void){return fault!=16&&!linkThink;}
static int G_Cod1RngDraw15(uint32_t*draw){
 assert(queued==1&&!draws);++draws;*draw=8192;return fault!=17;
}
int G_Cod1MapTriggerRandom(uint32_t*draw){
 assert(roundPosts&&(roundInline||queued==1));++roundDraws;*draw=8192;return 1;
}
int G_Cod1GscBlastTriggerCurrent(void){return gscTestBusy&&roundMode==5;}
int G_Cod1GscBlastTriggerInline(const GscEntityRef*t){
 assert(!memcmp(t,&brush,sizeof(brush))&&roundPosts&&queued==C1TQ_CAPACITY);++roundInline;return 1;
}
int G_Cod1GscBlastBrushEvent(const GscEntityRef*t,int take,int death){
 assert(G_Cod1GscBlastTriggerCurrent()&&!memcmp(t,&brush,sizeof(brush)));
 if(death){assert(roundPosts&&!take);++roundDeaths;}else{assert(take==96);++roundPosts;}
 return 1;
}
static void G_Cod1NativeDamageTriggerThink(gentity_t*e){assert(0);}
static int G_Cod1NativeTurretBrush(const GscEntityRef*s,const GscEntityRef*t,int kind,int amount){
 assert(!memcmp(s,&actor,sizeof(*s))&&!memcmp(t,&brush,sizeof(*t)));
 if(kind==SH_DAMAGE){assert(amount==brushAmount);posted++;}
 else {assert(kind==SH_TRIGGER&&!amount&&posted);instant++;}
 return 1;
}
@BRIDGE@
static void reset(int mode){
 gentity_t*t=g_entities+brush.slot;
 cod1NativeDamageTrigger_t*a=nativeDamageTriggers+brush.slot;
 memset(t,0,sizeof(*t));memset(a,0,sizeof(*a));memset(&call,0,sizeof(call));
 memset(&window,0,sizeof(window));memset(&input,0,sizeof(input));
 vm=(GscRuntime){1,1,1,1};
 C1TQ_Clear(&gscTriggerQueue);session.busy=1;
 notified=ran=posted=legacy=draws=0;fault=mode;level.time=17050;
 if(mode==14)gscTriggerQueue.session=31;
 t->health=32000;t->wait=.5f;t->random=.25f;a->actor=1;
 input.method=GSC_ACTOR_LOOK_MELEE;input.entity=actor;input.now_ms=15050;original=input;
 call.runtime=&vm;call.line=88;call.melee=&input;call.expected=&original;call.entity=actor;
 window.s=&session;window.id=gscTestId;window.q=input;
 window.hostNow=window.q.now_ms=level.time;window.expected=window.q;
 window.now=input.now_ms;window.borrowed=&input;window.owner=actor;
 window.current=actor_look_current;window.context=&call;
}
static int swing(void){
 return G_Cod1MeleeBrushHit(session_map_actor_look_current,&window,&window.q,&brush,40);
}
static int shot(int rifle){
 const vec3_t from={5,2,-14},to={-9,3,7};
 return G_Cod1PlayerDamageTriggers(&player,from,to,96,rifle);
}
static int playerSwing(void){
 const vec3_t from={5,2,-14},to={-9,3,7};
 return G_Cod1PlayerMeleeTriggers(&player,from,to,96);
}
static void testShots(void){
 int flag,rifle,blocked;
 gentity_t*t=g_entities+brush.slot;
 cod1NativeDamageTrigger_t*a=nativeDamageTriggers+brush.slot;
 cod1DamageTriggerRefs[brush.slot]=brush;g_entities[0].client=1;
 for(flag=0;flag<512;flag++)for(rifle=0;rifle<=1;rifle++){
  reset(0);session.busy=0;g_entities[0].health=100;t->spawnflags=flag;
  blocked=(flag&(rifle?2:1))!=0;
  bulletCalls=0;assert(shot(rifle)&&bulletCalls==1&&!legacy&&queued==!blocked);
  assert(draws==!blocked&&t->nextthink==(blocked?0:17425));
  assert(shot(rifle)&&bulletCalls==2&&queued==!blocked&&draws==!blocked);
  if(!blocked)assert(!memcmp(&gscTriggerQueue.records[0].source,&player,sizeof(player)));
 }
 for(flag=0;flag<512;flag++){
  reset(0);session.busy=0;g_entities[0].health=100;t->spawnflags=flag;
  blocked=(flag&32)!=0;
  bulletCalls=0;assert(playerSwing()&&bulletCalls==1&&!legacy&&queued==!blocked);
  assert(draws==!blocked&&t->nextthink==(blocked?0:17425));
  assert(playerSwing()&&bulletCalls==2&&queued==!blocked&&draws==!blocked);
  if(!blocked)assert(!memcmp(&gscTriggerQueue.records[0].source,&player,sizeof(player)));
 }
 puts("PASS 512 player melee trigger filters, source, repeat hit and cooldown");
 for(bulletFault=1;bulletFault<=10;bulletFault++){
  reset(0);session.busy=0;g_entities[0].health=100;bulletCalls=0;
  assert(shot(1)==(bulletFault==4||bulletFault==5||bulletFault==6||bulletFault==9));
  assert(queued==(bulletFault==5)&&draws==queued);
  assert(bulletCalls==(bulletFault==5||bulletFault>=8));
 }
 bulletFault=0;reset(0);session.busy=0;bulletCalls=0;
 a->threshold=97;assert(shot(1)&&bulletCalls==1&&!queued);
 a->threshold=0;a->accumulate=100;assert(shot(1)&&bulletCalls==2&&!queued);
 a->accumulate=0;gscTestBusy=1;assert(!shot(0)&&!playerSwing()&&bulletCalls==2);gscTestBusy=0;
 level.restarted=1;assert(!shot(1)&&!queued);level.restarted=0;
 gscOrdinaryBspSelected=0;assert(shot(1)&&playerSwing()&&oldLane==1&&!queued);gscOrdinaryBspSelected=1;
}
static int stageHull(void){
 return MapSessionVehicleBullet(&session,17,session_map_actor_look_current,&window,&window.q,&hull,62,1);
}
static int stageGun(unsigned slot,int lethal,int after,const GscEntityRef*gun){
 GscEntityRef victim={7,slot,3};
 return MapSessionActorBullet(session_map_actor_look_current,&window,&window.q,
   &victim,(int)slot-90,lethal,after,gun,call.shot?call.strikes+1:0);
}
static int stageActor(unsigned slot,int lethal,int after){
 return stageGun(slot,lethal,after,NULL);
}
static void beginShot(void){
 reset(0);
 call.melee=NULL;call.shot=&input;
 window.q.method=window.expected.method=input.method=original.method=GSC_ACTOR_LOOK_SHOOT;
}
static uint32_t roundDraw(uint32_t*seed){
 assert(posted&&(*seed)==13&&!draws&&(queued==1||instant));
 ++draws;*seed=15;return 8192;
}
static void testActorTriggers(void){
 const vec3_t from={5,2,-14},to={-9,3,7};
 gentity_t*t=g_entities+brush.slot;
 cod1NativeDamageTrigger_t*a=nativeDamageTriggers+brush.slot;
 uint32_t seed;
 cod1ActorShot_t b={actor,17050,&window.q,session_map_actor_look_current,&window,&seed,roundDraw};
 shooting=gscTestBusy=1;bulletFault=0;
 for(int hand=0;hand<=1;hand++){
  b.look=hand?&window.q:NULL;
  for(int rifle=0;rifle<=1;rifle++)for(int flag=0;flag<512;flag++){
   int block=(flag&(1+rifle))!=0;
   beginShot();seed=13;instant=0;brushAmount=96;t->spawnflags=flag;
   assert(G_Cod1ActorShotTriggers(&b,from,to,brushAmount,rifle));
   assert(posted==1&&!legacy&&!instant&&queued==!block&&draws==!block);
   assert(t->nextthink==(block?0:17425)&&seed==(block?13:15));
   if(!block)assert(!memcmp(&gscTriggerQueue.records[0].source,&actor,sizeof(actor)));
   brushAmount=48;
   assert(G_Cod1ActorShotTriggers(&b,from,to,brushAmount,rifle));
   assert(posted==2&&!instant&&queued==!block&&draws==!block);
  }
  beginShot();seed=13;brushAmount=36;instant=0;
  assert(C1TQ_Bind(&gscTriggerQueue,7,17));gscTriggerQueue.count=C1TQ_CAPACITY;
  assert(G_Cod1ActorShotTriggers(&b,from,to,36,1));
  assert(posted==1&&instant==1&&draws==1&&queued==C1TQ_CAPACITY&&!ran&&!notified);
  instant=0;
  beginShot();seed=13;a->threshold=37;
  assert(G_Cod1ActorShotTriggers(&b,from,to,36,0)&&posted==1&&!draws&&!queued);
  beginShot();seed=13;linkThink=1;
  assert(G_Cod1ActorShotTriggers(&b,from,to,36,1)&&posted==1&&!draws&&queued==1);
  linkThink=0;
 }
 for(int i=1;i<=16;i++){
  beginShot();seed=13;cod1ActorShot_t bad=b;
  switch(i){
   case 1:bad.now++;break;
   case 2:bad.source.generation++;break;
   case 3:bad.current=NULL;break;
   case 4:bad.context=NULL;break;
   case 5:call.shot=NULL;break;
   case 6:call.delivering=1;break;
   case 7:window.now++;break;
   case 8:window.q.entity.generation++;break;
   case 9:bad.seed=NULL;break;
   case 10:bad.draw=NULL;break;
   case 11:call.strikes=1;break;
   case 12:call.hullDamage=1;break;
   case 13:vm.event_payloads_enabled=0;break;
   case 14:call.checking=1;break;
   case 15:input.method=GSC_ACTOR_LOOK_MELEE;break;
   case 16:gscTestBusy=0;break;
  }
  assert(!G_Cod1ActorShotTriggers(&bad,from,to,36,1)&&!posted&&!queued&&!draws&&seed==13);
 }
 shooting=gscTestBusy=0;
 puts("PASS 2048 hand and mounted trigger filters, repeat damage, 2 inline overflows and 16 stale owners");
}
static void actorChain(void){
 penetration=2;
 {
  GscActorLookReply reply={0};reply.kind=GSC_ACTOR_LOOK_RESULT_VOID;
  beginShot();
  assert(stageActor(100,0,0)&&!stageActor(100,0,0));
  assert(stageActor(101,0,0)&&stageActor(100,0,0)&&!posted);
  call.shot=call.expected=NULL;
  assert(actor_look_hits(&call,&reply,GSC_ACTOR_LOOK_SHOOT,88)==1);
  assert(posted==3&&order[0]==200&&order[1]==202&&order[2]==200);
 }
 int trials=0;
 for(int mounted=0;mounted<2;mounted++)for(int n=1;n<=13;n++)for(int playerAt=-1;playerAt<=n;playerAt++)
 for(int hullAtEnd=0;hullAtEnd<=1;hullAtEnd++)for(int parity=0;parity<=1;parity++){
  GscActorLookReply reply={0};int expected[2*(13+2)],k=0;
  beginShot();
  reply.kind=GSC_ACTOR_LOOK_RESULT_VOID;
  for(int j=0;j<=n;j++){
   if(j==playerAt){
    GscActorHit14Write(&reply,&player,125,1);
    expected[k++]=1;expected[k++]=2;
   }
   if(j==n)break;
   int lethal=(j+parity)&1;
   GscEntityRef gun={7,120+j,3};
   assert(stageGun(100+j,lethal,playerAt>=0&&j>=playerAt,mounted&&!lethal?&gun:NULL));
   expected[k++]=2*(100+j);
   if(lethal)expected[k++]=2*(100+j)+1;
   else if(mounted)expected[k++]=1120+j;
  }
  if(n==13)assert(!stageActor(113,0,1));
  if(hullAtEnd){assert(stageHull());expected[k++]=3;expected[k++]=4;}
  assert(!posted);
  call.shot=call.expected=NULL;
  int ok=actor_look_hits(&call,&reply,GSC_ACTOR_LOOK_SHOOT,88);
  if(n+(playerAt>=0)+hullAtEnd>13)assert(!ok&&!posted);
  else assert(ok==1&&posted==k&&!memcmp(expected,order,k*sizeof(int)));
  ++trials;
 }
 for(int i=1;i<=16;i++){
  GscActorLookReply reply={0};reply.kind=GSC_ACTOR_LOOK_RESULT_VOID;
  beginShot();
  switch(i){
  case 1:++window.hostNow;break;
  case 2:++original.now_ms;break;
  case 3:call.checking=1;break;
  case 4:call.shot=NULL;break;
  case 5:call.delivering=1;break;
  case 6:window.id=0;break;
  case 7:fault=8;break;
  case 8:vm.endon_enabled=0;break;
  case 9:assert(stageHull());break;
  }
  if(i<=9){assert(!stageActor(100,0,0)&&!posted&&!call.strikes);continue;}
  assert(stageActor(100,1,i==10)&&!posted);
  assert(!stageActor(100,0,1)&&call.strikes==1);
  if(i==10)assert(!stageActor(101,0,0));
  else assert(stageActor(101,1,0));
  if(i==11)call.struck[1].owner.generation++;
  if(i==12)fault=9;
  if(i==13)fault=12;
  if(i==14)fault=4;
  if(i==15)call.strikes=14;
  call.shot=call.expected=NULL;
  int ok=actor_look_hits(&call,&reply,i==16?GSC_ACTOR_LOOK_MELEE:GSC_ACTOR_LOOK_SHOOT,88);
  if(i==12||i==13||i==14)assert(ok<0&&posted==(i==13?1:2));
  else assert(!ok&&!posted);
 }
 for(int i=0;i<10;i++){
  GscActorLookReply reply={0};reply.kind=GSC_ACTOR_LOOK_RESULT_VOID;
  reset(0);
  if(i==2)call.melee=NULL;
  if(i==3)call.shot=&input;
  if(i==4)++window.hostNow;
  if(i==5)input.method=GSC_ACTOR_LOOK_SHOOT;
  assert(!stageActor(100,0,1)&&!call.strikes);
  if(i>=2&&i<=5){assert(!stageActor(100,0,0)&&!call.strikes&&!posted);continue;}
  assert(stageActor(100,i==1,0)&&!posted&&call.strikes==1);
  assert(!stageActor(101,0,0)&&call.strikes==1);
  if(i==6)GscActorHit14Write(&reply,&player,125,1);
  if(i==7)call.struck->owner.generation++;
  if(i==8)call.strikes=2;
  call.melee=call.expected=NULL;
  int ok=actor_look_hits(&call,&reply,i==9?GSC_ACTOR_LOOK_SHOOT:GSC_ACTOR_LOOK_MELEE,88);
  if(i>=6)assert(!ok&&!posted);
  else assert(ok==1&&posted==1+i&&order[0]==200&&(!i||order[1]==201));
 }
 puts("PASS actor melee staged once, damage before death, stale or mixed contact refused");
 penetration=0;
 for(int mode=0;mode<5;mode++){
  GscEntityRef gun={7,120,3},same={7,100,3};
  GscActorLookReply reply={0};reply.kind=GSC_ACTOR_LOOK_RESULT_VOID;
  penetration=2;beginShot();
  assert(!stageGun(100,1,0,&gun)&&!stageGun(100,0,0,&same));
  gun.generation++;assert(!stageGun(100,0,0,&gun));gun.generation--;
  assert(stageGun(100,0,0,&gun)&&!stageGun(101,0,0,&gun)&&!stageActor(120,1,0));
  assert(!stageGun(101,0,0,&same)&&!posted&&call.strikes==1);
  call.shot=call.expected=NULL;
  if(mode==0)call.struck->released.generation++;
  if(mode==1)call.struck->lethal=1;
  if(mode==2)fault=9;
  if(mode==3)fault=13;
  if(mode==4)fault=4;
  int ok=actor_look_hits(&call,&reply,GSC_ACTOR_LOOK_SHOOT,88);
  if(mode<=1)assert(!ok&&!posted);else assert(ok<0&&posted==(mode==3?2:1));
 }
 penetration=0;
 printf("PASS %d penetration orders including mounted releases and 21 rejected or interrupted Actor deliveries\n",trials);
}
static void vehicleChain(void){
 penetration=1;
 for(int i=0;i<15;i++){
  GscActorLookReply reply={0};
  reset(0);
  call.melee=NULL;call.shot=&input;
  window.q.method=window.expected.method=input.method=original.method=GSC_ACTOR_LOOK_SHOOT;
  switch(i){
  case 1:++window.q.now_ms;break;
  case 2:++original.now_ms;break;
  case 3:call.checking=1;break;
  case 4:call.shot=NULL;break;
  case 5:call.delivering=1;break;
  case 6:window.id++;break;
  case 7:fault=8;break;
  case 8:vm.endon_enabled=0;break;
  }
  if(i>=1&&i<=8){assert(!stageHull()&&!posted&&!call.hullDamage);continue;}
  assert(stageHull()&&!posted&&call.hullDamage==62&&call.hullLethal);
  assert(!stageHull()&&!posted);
  call.shot=call.expected=NULL;
  if(i==9)reply.kind=GSC_ACTOR_LOOK_RESULT_VOID;
  else GscActorHit14Write(&reply,&player,125,1);
  if(i==10)call.hull.generation++;
  if(i==11)reply.vector_bits[0]=hull.slot;
  if(i==12)fault=9;
  if(i==13)fault=12;
  int ok=actor_look_hits(&call,&reply,i==14?GSC_ACTOR_LOOK_MELEE:GSC_ACTOR_LOOK_SHOOT,88);
  if(i==10||i==11||i==14){assert(!ok&&!posted);continue;}
  if(i==12||i==13){assert(ok<0&&posted==(i==12?2:1));continue;}
  assert(ok==1&&posted==(i==9?2:4));
  for(int n=0;n<posted;n++)assert(order[n]==n+(i==9?3:1));
 }
 penetration=0;
 puts("PASS ordered player and vehicle damage/death, single terminal contact and stale callbacks");
}
static int worldCalls,worldInline,worldDraws,worldFault;
static const vec3_t wsStart={5,2,-14},wsEnd={-9,3,7};
static GscShotRequest wsRequest;
static int worldShotLive(void*user){
 return user==&session&&session.busy&&gscTestBusy&&gscVehicleBankEpoch==7&&
        level.time==17050&&worldFault!=1;
}
static int worldShotDraw(void*user,uint32_t*draw){
 assert(worldShotLive(user)&&worldCalls>0&&!draws&&(queued==1||worldInline==1));
 *draw=8192;worldDraws++;
 return worldFault!=5;
}
static int worldShotGate(uintptr_t token,const GscShotRequest*q,int action,GscEntityRef ref,
                         int32_t take,GscDamageFence current,void*user){
 assert(token==8&&q==&wsRequest&&current==worldShotLive&&user==&session);
 if(!current(user))return 0;
 if(action==SH_CHECK){assert(!ref.slot&&!ref.epoch&&!ref.generation&&!take);return 1;}
 assert(!memcmp(&ref,&brush,sizeof(brush)));
 if(action==SH_DAMAGE){
  ++worldCalls;assert(take==96);
  if(worldFault==3)level.time++;
  return worldFault!=2;
 }
 assert(action==SH_TRIGGER&&!take&&queued==C1TQ_CAPACITY&&worldCalls==1&&!worldDraws);
 ++worldInline;return worldFault!=4;
}
static void resetWorld(int bad){
 reset(0);gscTestBusy=1;worldFault=bad;
 worldCalls=worldInline=worldDraws=bulletFault=0;
 memset(&wsRequest,0,sizeof(wsRequest));
 wsRequest.epoch=7;wsRequest.session=17;wsRequest.now_ms=17050;
}
static void testWorldShots(void){
 cod1WorldShot_t w={&wsRequest,worldShotGate,8,worldShotLive,&session,worldShotDraw};
 gentity_t*t=g_entities+brush.slot;
 cod1NativeDamageTrigger_t*a=nativeDamageTriggers+brush.slot;
 for(int flag=0;flag<512;flag++)for(int rifle=0;rifle<=1;rifle++){
  resetWorld(0);t->spawnflags=flag;
  int blocked=(flag&(1<<rifle))!=0;
  assert(G_Cod1WorldShotTriggers(&w,wsStart,wsEnd,96,rifle)&&worldCalls==1&&queued==!blocked);
  assert(!worldInline&&worldDraws==!blocked&&t->nextthink==(blocked?0:17425));
  if(!blocked)assert(gscTriggerQueue.records[0].worldEpoch==7&&!gscTriggerQueue.records[0].source.epoch);
  assert(G_Cod1WorldShotTriggers(&w,wsStart,wsEnd,96,rifle)&&worldCalls==2&&queued==!blocked&&worldDraws==!blocked);
 }
 resetWorld(0);a->threshold=97;
 assert(G_Cod1WorldShotTriggers(&w,wsStart,wsEnd,96,1)&&worldCalls==1&&!queued&&!worldDraws);
 resetWorld(0);a->accumulate=41;t->health=31960;
 assert(G_Cod1WorldShotTriggers(&w,wsStart,wsEnd,96,0)&&worldCalls==1&&!queued&&!worldDraws);
 resetWorld(0);t->wait=0;
 assert(G_Cod1WorldShotTriggers(&w,wsStart,wsEnd,96,0)&&queued==1&&!worldDraws&&a->retire&&t->nextthink==17150);
 resetWorld(0);bulletFault=4;
 assert(G_Cod1WorldShotTriggers(&w,wsStart,wsEnd,96,0)&&!worldCalls&&!queued&&!worldDraws);
 resetWorld(0);bulletFault=5;
 assert(G_Cod1WorldShotTriggers(&w,wsStart,wsEnd,96,0)&&worldCalls&&queued==1&&worldDraws==1);
 for(int bad=0;bad<=5;bad++){
  resetWorld(bad);
  if(!bad||bad==4){assert(C1TQ_Bind(&gscTriggerQueue,7,17));gscTriggerQueue.count=C1TQ_CAPACITY;}
  assert(G_Cod1WorldShotTriggers(&w,wsStart,wsEnd,96,0)==!bad);
  if(!bad||bad==4)assert(queued==C1TQ_CAPACITY&&worldInline==1&&worldDraws==!bad);
  else assert(queued==(bad==5)&&!worldInline&&worldDraws==(bad==5));
  if(bad)assert(!t->nextthink);
 }
 for(int full=0;full<=1;full++){
  resetWorld(0);
  wsRequest.vehicle=actor;wsRequest.program=15;
  if(full){assert(C1TQ_Bind(&gscTriggerQueue,7,17));gscTriggerQueue.count=C1TQ_CAPACITY;}
  assert(G_Cod1WorldShotTriggers(&w,wsStart,wsEnd,96,0)&&worldCalls==1&&worldDraws==1);
  assert(worldInline==full);
  if(!full)assert(queued==1&&!gscTriggerQueue.records[0].worldEpoch&&
                  !memcmp(&actor,&gscTriggerQueue.records[0].source,sizeof(actor)));
 }
 resetWorld(0);wsRequest.vehicle=actor;wsRequest.vehicle.generation++;wsRequest.program=15;
 assert(!G_Cod1MapWorldTriggerOffer(&w,&brush)&&!queued&&!worldInline);
 resetWorld(0);gscTestBusy=0;
 assert(!G_Cod1WorldShotTriggers(&w,wsStart,wsEnd,96,0)&&!worldCalls&&!queued);
 reset(0);
 puts("PASS 1024 WORLD bullet filters, damage before activation, repeat, cooldown and inline overflow");
}
static void roundSetup(int mode){
 gentity_t*t=g_entities+brush.slot,*m=g_entities+hull.slot;
 reset(0);roundMode=mode;gscTestBusy=session.busy=mode==5;
 bulletFault=roundPosts=roundInline=roundDraws=roundDeaths=0;
 t->takedamage=1;touchMarked=1;
 m->damage=96;m->s.eType=ET_MISSILE;m->methodOfDeath=MOD_ROCKET;
 m->r.ownerNum=actor.slot;m->parent=g_entities+actor.slot;
 VectorCopy((mode==1?wsEnd:wsStart),m->r.currentOrigin);
}
static void roundTriggers(void){
 gentity_t*t=g_entities+brush.slot;
 cod1NativeDamageTrigger_t*a=nativeDamageTriggers+brush.slot;
 for(int m=1;m<=9;m++)for(int flag=0;flag<512;flag++){
  roundSetup(m);t->spawnflags=flag;
  int enabled=!(flag&(m==5?8:m==4||m==9?20:4));
  if(m>=6){
   gentity_t*grenade=g_entities+hull.slot;
   grenade->methodOfDeath=MOD_GRENADE;grenade->parent=g_entities;grenade->r.ownerNum=0;
   VectorCopy((m==6?wsEnd:wsStart),grenade->r.currentOrigin);
  }
  if(m<=2)assert(G_Cod1VehicleRoundTriggers(&hull,m==1?NULL:&actor,wsStart,wsEnd));
  else if(m==6)assert(G_Cod1NativeGrenadeSegment(&hull,wsStart,wsEnd));
  else if(m==7)assert(G_Cod1NativeGrenadeImpactBrush(&hull,&player,wsStart,wsEnd));
  else assert(G_Cod1MapBlastTriggerHit(&brush,m==5?NULL:m>=8?&player:&actor,96,m!=3&&m!=8)==1);
  assert(roundPosts==1&&!roundDeaths&&queued==enabled&&roundDraws==enabled&&t->health==32000);
  assert(t->nextthink==(enabled?17425:0));
  if(enabled){
   const C1TQRecord*p=gscTriggerQueue.records;
   if(m==5)assert(p->worldEpoch==7&&!p->source.epoch);
   else assert(!p->worldEpoch&&!memcmp(&p->source,m==1||m==6?&hull:m>=7?&player:&actor,sizeof(hull)));
  }
 }
 roundSetup(1);touchMarked=0;
 assert(G_Cod1VehicleRoundTriggers(&hull,NULL,wsStart,wsEnd)&&!roundPosts&&!queued);
 roundSetup(2);g_entities[hull.slot].methodOfDeath=MOD_GRENADE;
 assert(!G_Cod1VehicleRoundTriggers(&hull,&actor,wsStart,wsEnd)&&!roundPosts&&!queued);
 for(int m=3;m<=5;m++){
  const GscEntityRef*owner=m==5?NULL:&actor;
  roundSetup(m);a->accumulate=160;
  assert(G_Cod1MapBlastTriggerHit(&brush,owner,96,m!=3)==1&&roundPosts==1&&!queued&&t->health==31904);
  assert(G_Cod1MapBlastTriggerHit(&brush,owner,96,m!=3)==1&&roundPosts==2&&queued==1&&t->health==32000);
  roundSetup(m);t->health=30;
  assert(G_Cod1MapBlastTriggerHit(&brush,owner,96,m!=3)==1&&roundDeaths==1&&queued==1);
  roundSetup(m);a->threshold=97;
  assert(G_Cod1MapBlastTriggerHit(&brush,owner,96,m!=3)==1&&roundPosts==1&&!queued&&t->health==32000);
 }
 roundSetup(5);assert(C1TQ_Bind(&gscTriggerQueue,7,17));gscTriggerQueue.count=C1TQ_CAPACITY;
 assert(G_Cod1MapBlastTriggerHit(&brush,NULL,96,1)==1&&roundInline==1&&roundDraws==1);
 for(int f=11;f<=12;f++){
  roundSetup(4);bulletFault=f;
  assert(G_Cod1MapBlastTriggerHit(&brush,&actor,96,1)==-1&&!queued&&t->health==31904);
 }
 roundMode=gscTestBusy=bulletFault=0;reset(0);
 puts("PASS 4608 grenade, rocket touch, contact, direct, splash and script filters, accumulation, overflow and lost leases");
}
int main(void){
 vehicleChain();
 actorChain();
 int flag,i,blocked;
 gentity_t*t=g_entities+brush.slot;
 cod1NativeDamageTrigger_t*a=nativeDamageTriggers+brush.slot;
 testShots();testActorTriggers();testWorldShots();roundTriggers();
 for(flag=0;flag<512;++flag){
  cod1DamageSegment_t segment={0};
  reset(0);t->spawnflags=flag;
  blocked=(flag&32)!=0;
  assert(swing()&&posted==1&&queued==!blocked&&draws==!blocked&&!call.delivering);
  assert(t->nextthink==(blocked?0:17425)&&!!t->think==!blocked&&!a->retire);
  reset(0);t->spawnflags=flag;
  linkThink=1;
  assert(swing()&&posted==1&&queued==!blocked&&!draws&&!t->nextthink&&!t->think&&!a->retire);
  reset(0);t->spawnflags=flag;t->wait=-1;
  assert(swing()&&posted==1&&queued==!blocked&&!draws&&!t->nextthink&&!t->think&&!a->retire);
  linkThink=0;
  reset(0);t->spawnflags=flag;
  a->actor=0;a->selected=1;
  segment.now=level.time;segment.shot=actor;segment.source=player;segment.damage=40;
  g_entities[actor.slot].s.eType=ET_MISSILE;g_entities[actor.slot].damage=40;
  g_entities[actor.slot].methodOfDeath=MOD_GRENADE;g_entities[actor.slot].parent=g_entities;
  blocked=(flag&4)!=0;
  assert(Cod1NativeDamageActivate(&segment,&brush,NULL));
  assert(!posted&&queued==!blocked&&draws==!blocked&&t->nextthink==(blocked?0:17425));
 }
 for(i=1;i<=29;++i){
  reset(i);
  if(i==1)window.id++;
  if(i==2)window.now++;
  if(i==18)window.hostNow++;
  if(i==19)call.melee=&original;
  if(i==20)window.q.precision_bits++;
  if(i==21)vm.r237_frame_buckets_enabled=0;
  if(i==22)vm.event_payloads_enabled=0;
  if(i==23)vm.endon_enabled=0;
  if(i==24)vm.map_actor_look_enabled=0;
  if(i==25)call.entity.generation++;
  if(i==26)window.checking=1;
  if(i==27)call.checking=1;
  if(i==28)original.now_ms++;
  if(i==29)call.delivering=1;
  assert(!swing()&&!t->nextthink&&!t->think);
  assert(queued==(i==17)&&draws==(i==17));
 }
 reset(0);t->nextthink=123;t->health=31890;
 assert(swing()&&posted&&!queued&&!draws&&t->nextthink==123&&t->health==32000);
 reset(0);a->threshold=41;assert(swing()&&posted&&!queued&&!draws);
 reset(0);a->accumulate=41;t->health=31960;assert(swing()&&posted&&!queued&&t->health==31960);
 reset(0);t->wait=-1;a->threshold=a->accumulate=40;t->health=31960;
 assert(swing()&&posted&&queued&&!draws&&a->retire&&t->nextthink==17150);
 {
  GscVehicleSessionFrame f={&session,17,7,42,17100};
  char err[32]={0};
  assert(!GscTestTriggerQueueSelected()&&GscMapTriggerSelected());
  assert(!notified&&!ran);
  level.time=f.now;session.busy=0;
  assert(GscMapTriggerFrame(&f,err,sizeof(err))&&notified==1&&ran==1&&!queued);
  {
   cod1ActorReadPhase_t p;
   assert(!gscMapTriggerBucket);session.busy=1;assert(!G_Cod1GscActorReadPhase(&p));
   gscFrameCursor.generation=f.generation;gscFrameCursor.nativeStage=NATIVE_EXCLUSIVE;
   assert(G_Cod1GscActorReadPhase(&p)&&p.nativeStage==NATIVE_EXCLUSIVE&&!G_Cod1GscMapTriggerPhase(&p));
   prefixFrames(0);
   session.busy=0;gscFrameCursor.generation=0;gscFrameCursor.nativeStage=NATIVE_BEGIN;
  }
  assert(GscMapTriggerFrame(&f,err,sizeof(err))&&notified==1&&ran==1);
  {
   GscTriggerContext c={&session,17,7,0,17050,NULL,NULL,0,1};
   C1TQHost h=GscTestTriggerHost(&c);
   for(int bad=0;bad<6;++bad){
    reset(0);worldNotes=0;
    assert(C1TQ_Bind(&gscTriggerQueue,7,17));
    assert(!C1TQ_OfferWorld(&gscTriggerQueue,&brush,8,&h));
    assert(C1TQ_OfferWorld(&gscTriggerQueue,&brush,7,&h));
    assert(C1TQ_Offer(&gscTriggerQueue,&brush,&actor,&h)&&queued==2);
    C1TQRecord *row=gscTriggerQueue.records;
    assert(row->worldEpoch==7&&!row->source.epoch&&!row[1].worldEpoch);
    if(bad==1)row->source.slot=1;
    if(bad==2)row->source.generation=1;
    if(bad==3)row->source.epoch=7;
    if(bad==4)row->worldEpoch=8;
    worldStale=bad==5;
    level.time=f.now;session.busy=0;
    if(!bad){
     assert(GscMapTriggerFrame(&f,err,sizeof(err))&&worldNotes==1&&notified==1&&ran==2&&!queued);
    }else{
     assert(!GscMapTriggerFrame(&f,err,sizeof(err))&&!worldNotes&&!notified&&!ran);
    }
    worldStale=0;
   }
   reset(0);assert(C1TQ_Bind(&gscTriggerQueue,7,17));gscTriggerQueue.count=C1TQ_CAPACITY;
   assert(!C1TQ_OfferWorld(&gscTriggerQueue,&brush,7,&h)&&!worldNotes&&queued==C1TQ_CAPACITY);
   puts("PASS WORLD and entity activation on separate waves, stale, mixed and full queue");
  }
  reset(0);gscVehicleFramesSelected=0;assert(!swing()&&!posted);gscVehicleFramesSelected=1;
  reset(0);gscOrdinaryBspSelected=0;assert(!swing()&&!posted);gscOrdinaryBspSelected=1;
  reset(0);gscVehicleBankEpoch=8;assert(!swing()&&!posted);gscVehicleBankEpoch=7;
  reset(0);a->actor=0;a->selected=1;assert(!swing()&&!queued&&!draws);
  reset(0);assert(C1TQ_Bind(&gscTriggerQueue,7,17));gscTriggerQueue.count=C1TQ_CAPACITY;
  assert(!GscTestMeleeOffer(&brush,&actor)&&!notified&&!ran);
  session.busy=0;
  assert(GscTestChainContact(&brush,&actor)&&notified==1&&!ran&&queued==C1TQ_CAPACITY);
  reset(0);session.busy=0;gscVehicleBankEpoch=0;gscTestGraph.started=0;
  sessionState=GSC_SESSION_PREPARED;chainCalls=0;
  assert(GscTestChainContact(&brush,&actor)&&chainCalls==1&&!queued&&!notified);
  gscTestGraph.started=1;assert(!GscTestChainContact(&brush,&actor)&&chainCalls==1);
  sessionState=GSC_SESSION_COMPLETED;
  assert(GscTestChainContact(&brush,&actor)&&chainCalls==2&&!queued&&!notified);
  sessionState=GSC_SESSION_RUNNING;
  assert(!GscTestChainContact(&brush,&actor)&&chainCalls==2);
  gscVehicleBankEpoch=7;
  gscTestGraph.cancelled=1;assert(!GscTestChainContact(&brush,&actor));gscTestGraph.cancelled=0;
  fault=2;assert(!GscTestChainContact(&brush,&actor)&&!queued&&chainCalls==3);fault=0;
  assert(GscTestChainContact(&brush,&actor)&&queued==1&&!notified&&chainCalls==4);
  level.time=f.now;
  assert(GscMapTriggerFrame(&f,err,sizeof(err))&&notified==1&&ran==1&&!queued);
  reset(0);assert(swing());fault=6;level.time=f.now;session.busy=0;
  assert(GscMapTriggerFrame(&f,err,sizeof(err))&&!notified&&!queued);
 }
 puts("PASS 1024 player bullet filters, 10 contact failures or edge cases, 1024 melee/grenade filters, two clocks, 29 stale or failed dispatches, 4 timers, trigger wave, prior pose, scripted replacement and chain contact before/during/after VM");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    pieces = []
    for path, names in [
        ("cod1_gsc/gsc_vm_r232_actor_look.inc", ["static int actor_look_brush", "int R232MapShotBrush", "int R232MapMeleeDamage", "int R232MapVehicleBullet", "int R232MapActorBullet",
                                                  "static int actor_look_hit", "static int actor_look_hits"]),
        ("cod1_gsc/gsc_session_map_actor_look.inc", ["int MapSessionShotBrush", "int MapSessionMeleeDamage", "int MapSessionVehicleBullet", "int MapSessionActorBullet"]),
        ("g_cod1_trigger_damage.inc", [
            "static int Cod1NativeSegmentCurrent", "static int Cod1NativeSegmentTrigger",
            "static int Cod1NativeDamageActivate", "int G_Cod1MeleeTriggerActivate",
            "static int Cod1NativeDamageSegment", "int G_Cod1ActorShotTriggers", "int G_Cod1WorldShotTriggers", "int G_Cod1PlayerDamageTriggers",
            "int G_Cod1PlayerMeleeTriggers",
            "int G_Cod1VehicleRoundTriggers", "static int Cod1BlastBrushNotify", "int G_Cod1MapBlastTriggerHit",
            "int G_Cod1NativeGrenadeSegment", "int G_Cod1NativeGrenadeImpactBrush"]),
        ("gsc_host/g_cod1_trigger_queue_host.inc", []),
        ("gsc_host/g_cod1_gsc_test.c", ["static int GscPlayerTriggerPhase", "static int GscTestChainContact"]),
        ("gsc_host/g_cod1_native_thread_frame.inc", ["int G_Cod1GscActorReadPhase", "int G_Cod1GscMapTriggerPhase"]),
        ("gsc_host/g_cod1_actor_map_previous.inc", ["static uint64_t ActorMapPrefixFrame"]),
    ]:
        root = ROOT / "src/game" if path == "gsc_host/g_cod1_actor_map_previous.inc" else GAME
        source = (root / path).read_text(encoding="utf-8")
        if not names:
            source = source.replace('#include "../cod1_gsc/gsc_world_event.h"', '')
            source = source.replace('#include "../g_cod1_world_shot.h"', '')
            pieces.append(source[:source.index("static int GscTestTriggerQueueOffer(")] +
                          source[source.index("static int GscMapTriggerFrame("):])
        for name in names:
            # The map trigger phase also has a forward declaration.
            start = source.rindex("\n" + name + "(") + 1
            pieces.append(source[start:source.index("\n}", start) + 2])
    code = CHECK.replace("@BRIDGE@", "\n".join(pieces))
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "bridge.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/I" + str(GAME / "cod1_gsc"), "/I" + str(ROOT / "src/game/cod1_gsc"),
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "bridge.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "bridge.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
