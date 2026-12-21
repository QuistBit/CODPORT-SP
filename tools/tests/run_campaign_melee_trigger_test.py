"""Exercise the map trigger wave, melee cooldown and pre-start chain contact."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "gsc_fixture.h"
#include "g_cod1_trigger_queue.h"
#include "g_cod1_actor_read_phase.h"
typedef struct {int busy;} GscSession;
struct GscRuntime {int map_actor_look_enabled,event_payloads_enabled,endon_enabled,r237_frame_buckets_enabled;};
enum { V_NUMBER=1,V_ENTITY,GSC_SESSION_ERROR_CAP=256 };
typedef struct {int kind;float number;GscEntityRef entity;} Value;
typedef struct {
 GscRuntime *runtime;
 int checking,delivering,line;
 const GscActorLookRequest *melee,*expected;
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
 int nextthink,spawnflags,health;float wait,random;
 void(*think)(struct entity_s*);
} gentity_t;
typedef int qboolean;
typedef struct {int threshold,accumulate,threadModel,selected,retire,actor;} cod1NativeDamageTrigger_t;
typedef struct {GscEntityRef shot,source;float published[3];int now,damage,markedOnly;} cod1DamageSegment_t;
static struct {int time,restarted,spawning,previousTime,framenum;}level;
static GscSession session={1},*gscTestSession=&session;
static GscRuntime vm;
static uint64_t gscTestId=17;
static GscEntityRef brush={7,94,12},actor={7,71,24};
static gentity_t g_entities[128];
static cod1NativeDamageTrigger_t nativeDamageTriggers[128];
static int posted,legacy,draws,fault;
static C1TQ gscTriggerQueue;
#define queued (gscTriggerQueue.count+legacy)
static R232ActorLookLease call;
static SessionMapActorLookLease window;
static GscActorLookRequest input,original;
static int actor_look_current(void*ctx){return ctx==&call&&fault!=3&&(!posted||fault!=4);}
static int session_map_actor_look_current(void*ctx){
 return ctx==&window&&!memcmp(&window.q,&window.expected,sizeof(window.q))&&(!posted||fault!=5);
}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 return !memcmp(r,&brush,sizeof(brush))?fault!=6:!memcmp(r,&actor,sizeof(actor))&&(!posted||fault!=7);
}
static int state_entity_live(GscRuntime*r,const GscEntityRef*e){
 return r==&vm&&!memcmp(e,&brush,sizeof(brush))&&fault!=8&&(!posted||fault!=9);
}
static int payload_deliver(GscRuntime*r,const GscEntityRef*e,const char*name,Value*v,int n,int line){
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
int G_Cod1GscMapTriggerPhase(const cod1ActorReadPhase_t*);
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
static int Cod1NativeSegmentTrigger(const cod1DamageSegment_t*s,const GscEntityRef*t){
 return nativeDamageTriggers[t->slot].selected&&Cod1DamageTriggerSame(t);
}
static int Cod1NativeSegmentCurrent(const cod1DamageSegment_t*s){return s->now==level.time;}
static int G_Cod1NativeTriggerQueueOffer(const GscEntityRef*t,const GscEntityRef*s){
 assert(!posted&&!queued&&!draws);++legacy;return 1;
}
static int G_Cod1RngOwnerReady(void){return fault!=16;}
static int G_Cod1RngDraw15(uint32_t*draw){
 assert(queued==1&&!draws);++draws;*draw=8192;return fault!=17;
}
static void G_Cod1NativeDamageTriggerThink(gentity_t*e){assert(0);}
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
int main(void){
 int flag,i,blocked;
 gentity_t*t=g_entities+brush.slot;
 cod1NativeDamageTrigger_t*a=nativeDamageTriggers+brush.slot;
 for(flag=0;flag<512;++flag){
  cod1DamageSegment_t segment={0};
  reset(0);t->spawnflags=flag;
  blocked=(flag&32)!=0;
  assert(swing()&&posted==1&&queued==!blocked&&draws==!blocked&&!call.delivering);
  assert(t->nextthink==(blocked?0:17425)&&!!t->think==!blocked&&!a->retire);
  reset(0);t->spawnflags=flag;
  a->actor=0;a->selected=1;
  segment.now=level.time;segment.source=actor;segment.damage=40;blocked=(flag&4)!=0;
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
   session.busy=0;gscFrameCursor.generation=0;gscFrameCursor.nativeStage=NATIVE_BEGIN;
  }
  assert(GscMapTriggerFrame(&f,err,sizeof(err))&&notified==1&&ran==1);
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
 puts("PASS 1024 melee/grenade filters, two clocks, 29 stale or failed dispatches, 4 timers, trigger wave, prior pose and chain contact before/during/after VM");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    pieces = []
    for path, names in [
        ("cod1_gsc/gsc_vm_r232_actor_look.inc", ["int R232MapMeleeDamage"]),
        ("cod1_gsc/gsc_session_map_actor_look.inc", ["int MapSessionMeleeDamage"]),
        ("g_cod1_trigger_damage.inc", ["static int Cod1NativeDamageActivate", "int G_Cod1MeleeTriggerActivate"]),
        ("gsc_host/g_cod1_trigger_queue_host.inc", []),
        ("gsc_host/g_cod1_gsc_test.c", ["static int GscTestChainContact"]),
        ("gsc_host/g_cod1_native_thread_frame.inc", ["int G_Cod1GscActorReadPhase", "int G_Cod1GscMapTriggerPhase"]),
    ]:
        source = (GAME / path).read_text(encoding="utf-8")
        if not names:
            pieces.append(source[:source.index("static int GscTestTriggerQueueOffer(")] +
                          source[source.index("static int GscMapTriggerFrame("):])
        for name in names:
            start = source.index("\n" + name + "(") + 1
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
