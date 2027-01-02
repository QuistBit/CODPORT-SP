"""Verify the map's synchronous GSC bucket with actual cursor and reader definitions."""
import argparse
from pathlib import Path
import subprocess
import tempfile

HOST = Path(__file__).resolve().parents[2] / "src/game/gsc_host"
FIXTURE = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define COD1_ACTOR_CAPACITY 4
#define GSC_FRAME_NATIVE 1
#define GSC53_CURRENT 2
typedef struct { uint64_t epoch,program,id; } cod1ActorBankOwner_t;
typedef struct { uint64_t epoch,program,runtime,catalog; } GscEntityClock;
typedef struct { unsigned slot,generation;uint64_t epoch; } GscEntityRef;
typedef struct { GscEntityRef entity;uint64_t serial; } cod1ActorLease_t;
typedef struct { uint64_t epoch; int (*current)(void); } GscMapExecutionCertificate;
typedef struct { int session,id,generation; } GscVehicleSessionFrame;
/* cursor */
static struct { int stage,sessionId,nativeStage; C1MCCursor mapClock; } gscFrameCursor;
static int gscMapClockCall,gscTestId=12,gscTestCompleted,gscTestStopRequested;
static struct { int restarted,spawning,previousTime,time,framenum; } level={0,0,500,550,11};
static C1MCBinding gscMapClockBinding={{1,2,3,4,5,6},{7,8,9},{7,8,21,31}};
static C1MCResources live;
static uint64_t gscVehicleBankEpoch=7;
static int current=1;
static int GscCampaignProgramCurrent(void){return current;}
static uint64_t G_Cod1EntityMapEpoch(void){return 7;}
C1MCResources G_Cod1ActorMapClockResources(void){return live;}
static int GscMapReceiverScope(const cod1ActorBankOwner_t*b,GscMapExecutionCertificate map){
 return b->epoch==map.epoch&&map.current();
}
static int GscProfilePhase53(int,int,int,int,void*,char*,size_t,int);
/* bucket */
static unsigned checks,visits;
static GscVehicleSessionFrame call={5,12,10};
static int result;
static C1MCPrepared owner={{{41,3,7},101},88};
#define NATIVE_BEGIN 0
#define GSC_MAP_COMBAT 5
#define GSC_MAP_REACQUIRE 6
#define GSC_MAP_DEATH 17
#define GSC_MAP_PAIN 18
#define GT_SINGLE_PLAYER 2
#define GSC_SESSION_RUNNING 3
typedef struct {int type;} GscStringCastValue;
typedef struct {int session_id,busy,has_error,state,last_host_ms,origin_host_ms,logical_ms;} GscSessionTiming;
static GscSessionTiming timing={12,1,0,GSC_SESSION_RUNNING,550,100,450};
static void*gscTestSession=&timing;
static int gscVehicleFramesSelected=1,entered=1;
static uint64_t gscTestMapEpoch=7;
static struct { int integer; } g_gametype={GT_SINGLE_PLAYER};
static int G_Cod1ScriptFrameEntered(void){return entered;}
static uint64_t GscActorMethodFrame(void){return gscFrameCursor.mapClock.q.generation;}
typedef struct {const void*instance;uint64_t epoch,session,generation;
 int now,previousTime,gameFrame;} cod1ActorReadPhase_t;
static cod1ActorReadPhase_t trigger={&timing,7,12,10,550,500,11};
static int readOK,triggerOK;
static int G_Cod1GscActorReadPhase(cod1ActorReadPhase_t*p){*p=trigger;return readOK;}
int G_Cod1GscMapTriggerPhase(const cod1ActorReadPhase_t*p){return triggerOK;}
static int gsc_session_timing(void*session,GscSessionTiming*out){
 if(session!=&timing)return 0;*out=timing;return 1;
}
static int rootRequired;
static int MapSessionPoseWrite(const void*s,uint64_t id,int logical,const GscEntityRef*e,
 const GscStringCastValue*v,uint64_t runtime,uint64_t catalog,uint64_t serial,
 uint64_t selection,uint64_t frame,int source,uint64_t selected,int rootOnly){
 rootRequired=rootOnly;
 return s==&timing&&id==12&&logical==450&&e->slot==41&&v->type==1&&runtime==21&&catalog==31&&
    serial==101&&selection==3&&frame==10&&selected==9&&
    ((source==2&&!rootOnly)||(source>=1&&source<=3&&rootOnly==1)||(source==GSC_MAP_DEATH&&rootOnly)||
     (source==GSC_MAP_REACQUIRE&&rootOnly==1)||(source==GSC_MAP_PAIN&&rootOnly==1)||
     (source==GSC_MAP_COMBAT&&!rootOnly));
}
/* pose store */
static int stepped(void){
 GscStringCastValue v={1};
 return G_Cod1GscMapPoseStore(&owner.lease,80,&owner.lease.entity,&v,21,31,3,10,2,9,0);
}
static int drained(void){
 GscStringCastValue v={1};
 return G_Cod1GscMapPoseStore(&owner.lease,80,&owner.lease.entity,&v,21,31,3,10,GSC_MAP_DEATH,9,0);
}
static int pain(unsigned identity,int source,int partial){
 GscStringCastValue v={1};
 return G_Cod1GscMapPoseStore(&owner.lease,identity,&owner.lease.entity,&v,21,31,3,10,source,9,partial);
}
static int tagged(void){return G_Cod1GscMapPathStepped(&owner.lease,80,10);}
static int match(void){return G_Cod1GscMapPathPartial(&owner.lease,owner.identity,10);}
#define REJECT(x,val) do { \
 unsigned char keep[sizeof(x)];memcpy(keep,&(x),sizeof(x));(x)=(val);++checks; \
 assert(!match());memcpy(&(x),keep,sizeof(x));assert(match()); \
}while(0)
static int GscProfilePhase53(int s,int id,int gen,int exclusive,void*p,char*err,size_t cap,int phase){
 C1MCCursor*w=&gscFrameCursor.mapClock;C1MCRequest*q=&w->q;
 ++visits;
 assert(s==5&&id==12&&gen==10&&!exclusive&&!p&&!err&&!cap&&phase==GSC53_CURRENT);
 assert(!drained()&&stepped()&&!GscMapSteppedActor(&owner.lease,81,10,0,0)&&!GscMapSteppedActor(&owner.lease,88,10,0,0));
 {
  const C1MCCursor saved=*w;
  w->owners[0].lease.entity.slot=40;w->owners[1].lease.entity.slot=42;
  q->expected=w->owners[1];q->slot=42;
#define LATER pain(88,2,2)
  assert(LATER&&rootRequired==1&&!pain(88,2,1)&&!pain(88,2,0)&&!pain(80,2,2));
  assert(!pain(88,GSC_MAP_DEATH,2)&&!pain(88,GSC_MAP_COMBAT,2)&&!pain(88,GSC_MAP_PAIN,2));
#define DENY_LATER(x,y) do{unsigned char orig[sizeof(x)];memcpy(orig,&(x),sizeof(x)); \
     (x)=(y);assert(!LATER);memcpy(&(x),orig,sizeof(x));assert(LATER);}while(0)
  DENY_LATER(w->owners[0].lease.entity.slot,41);DENY_LATER(w->owners[2].body,1);
  DENY_LATER(w->owners[2].identity,99);DENY_LATER(w->owners[2].lease.serial,102);
  DENY_LATER(w->owners[2].lease.entity.generation,2);DENY_LATER(w->owners[2].lease.entity.epoch,8);
  DENY_LATER(w->next,2);DENY_LATER(w->next,3);DENY_LATER(q->stage,0);DENY_LATER(q->slot,41);
  DENY_LATER(q->expected.identity,1234);DENY_LATER(q->generation,11);DENY_LATER(gscMapClockBucket,NULL);
  DENY_LATER(timing.busy,0);DENY_LATER(timing.logical_ms,500);
#undef DENY_LATER
  *w=saved;assert(!LATER);
#undef LATER
 }
 {
  const C1MCCursor saved=*w;
  w->owners[1].lease.entity.slot=42;w->owners[2].lease.entity.slot=43;
  q->expected=w->owners[1];q->slot=42;
  assert(tagged()&&!G_Cod1GscMapPathStepped(&w->owners[1].lease,81,10));
  assert(!G_Cod1GscMapPathStepped(&w->owners[2].lease,88,10));
  assert(!G_Cod1GscMapPathStepped(NULL,80,10));
  assert(drained()&&!pain(80,GSC_MAP_DEATH,1)&&!pain(81,GSC_MAP_DEATH,0));
#define DENY_PRIOR(x,y) do{unsigned char orig[sizeof(x)];memcpy(orig,&(x),sizeof(x)); \
   (x)=(y);assert(!drained()&&!tagged());memcpy(&(x),orig,sizeof(x));assert(drained()&&tagged());}while(0)
  DENY_PRIOR(w->owners[2].lease.entity.slot,41);DENY_PRIOR(w->owners[0].identity,99);
  DENY_PRIOR(w->owners[0].body,1);DENY_PRIOR(w->owners[0].lease.serial,102);
  DENY_PRIOR(w->owners[0].lease.entity.generation,2);DENY_PRIOR(w->next,0);DENY_PRIOR(w->next,3);
  DENY_PRIOR(q->slot,41);DENY_PRIOR(q->expected.identity,1234);DENY_PRIOR(q->stage,0);
  DENY_PRIOR(gscMapClockBucket,NULL);DENY_PRIOR(gscMapClockCall,1);timing.busy=0;assert(!drained());timing.busy=1;
#undef DENY_PRIOR
  *w=saved;
 }
 {
  const C1MCCursor saved=*w;
  w->owners[0].lease.entity.slot=40;w->owners[2].lease.entity.slot=42;q->slot=41;
#define PAIN_HERE pain(81,GSC_MAP_PAIN,1)
#define DEATH_HERE pain(81,GSC_MAP_DEATH,1)
#define COMBAT_HERE pain(81,GSC_MAP_COMBAT,1)
  assert(DEATH_HERE&&!pain(80,GSC_MAP_DEATH,1)&&!pain(88,GSC_MAP_DEATH,1));
  assert(!pain(81,GSC_MAP_DEATH,0)&&!pain(81,GSC_MAP_DEATH,2));
  assert(PAIN_HERE&&!pain(80,GSC_MAP_PAIN,1)&&!pain(88,GSC_MAP_PAIN,1));
  assert(!pain(81,GSC_MAP_PAIN,0)&&!pain(81,GSC_MAP_PAIN,2));
  assert(pain(81,GSC_MAP_REACQUIRE,1)&&rootRequired==1);
  assert(!pain(80,GSC_MAP_REACQUIRE,1)&&!pain(88,GSC_MAP_REACQUIRE,1));
  assert(!pain(81,GSC_MAP_REACQUIRE,0)&&!pain(81,GSC_MAP_REACQUIRE,2));
  assert(COMBAT_HERE&&!pain(80,GSC_MAP_COMBAT,1)&&!pain(88,GSC_MAP_COMBAT,1));
  assert(!pain(81,GSC_MAP_COMBAT,0)&&!pain(81,GSC_MAP_COMBAT,2));
  for(int m=1;m<=3;++m)assert(pain(81,m,1)&&!pain(80,m,1)&&!pain(88,m,1));
#define OPAQUE(x,y) do{unsigned char orig[sizeof(x)];memcpy(orig,&(x),sizeof(x)); \
   (x)=(y);assert(!PAIN_HERE&&!DEATH_HERE&&!COMBAT_HERE);memcpy(&(x),orig,sizeof(x)); \
   assert(PAIN_HERE&&DEATH_HERE&&COMBAT_HERE);}while(0)
  OPAQUE(w->next,0);OPAQUE(w->next,3);OPAQUE(w->owners[0].lease.entity.slot,41);
  OPAQUE(w->owners[2].lease.entity.slot,41);OPAQUE(q->slot,40);OPAQUE(q->expected.identity,1234);
  OPAQUE(owner.lease.serial,102);OPAQUE(owner.lease.entity.generation,2);
  OPAQUE(gscMapClockCall,1);OPAQUE(gscMapClockBucket,NULL);OPAQUE(q->stage,0);
  OPAQUE(q->generation,11);OPAQUE(q->now,600);OPAQUE(q->gameFrame,12);
  OPAQUE(entered,0);OPAQUE(gscFrameCursor.nativeStage,1);OPAQUE(timing.busy,0);
  OPAQUE(timing.has_error,1);OPAQUE(timing.logical_ms,500);OPAQUE(timing.session_id,13);
  w->owners[1].body=1;q->expected=w->owners[1];assert(!PAIN_HERE&&!COMBAT_HERE);
  w->owners[1].body=0;q->expected=w->owners[1];assert(PAIN_HERE&&COMBAT_HERE);
  *w=saved;
  assert(!PAIN_HERE&&!COMBAT_HERE);
#undef COMBAT_HERE
#undef OPAQUE
#undef DEATH_HERE
#undef PAIN_HERE
 }
#define CLOSED(x,y) do{unsigned char orig[sizeof(x)];memcpy(orig,&(x),sizeof(x)); \
 (x)=(y);assert(!stepped());memcpy(&(x),orig,sizeof(x));assert(stepped());}while(0)
 CLOSED(w->owners[0].body,1);CLOSED(w->owners[0].identity,99);CLOSED(w->owners[0].lease.serial,102);
 CLOSED(w->owners[0].lease.entity.generation,2);CLOSED(w->next,0);CLOSED(w->next,3);
 CLOSED(q->generation,11);CLOSED(q->stage,0);CLOSED(q->expected.identity,1234);
 CLOSED(entered,0);CLOSED(gscMapClockCall,1);CLOSED(gscFrameCursor.nativeStage,1);
 CLOSED(gscVehicleFramesSelected,0);CLOSED(g_gametype.integer,0);CLOSED(gscTestMapEpoch,6);
 CLOSED(timing.busy,0);CLOSED(timing.has_error,1);CLOSED(timing.logical_ms,500);
 CLOSED(timing.last_host_ms,555);CLOSED(timing.origin_host_ms,-1);CLOSED(timing.session_id,13);
 CLOSED(gscMapClockBinding.key.runtime,22);CLOSED(gscMapClockBinding.key.catalog,32);
#undef CLOSED
 assert(match()&&!GscMapRunCurrentBucket(&call,w,NULL,0)&&match());
 assert(G_Cod1GscMapPathPartial(&w->owners[1].lease,w->owners[1].identity,10));
 assert(!G_Cod1GscMapPathPartial(&w->owners[0].lease,w->owners[0].identity,10));
 assert(!G_Cod1GscMapPathPartial(NULL,88,10));
 assert(!G_Cod1GscMapPathPartial(&owner.lease,0,10));
 assert(!G_Cod1GscMapPathPartial(&owner.lease,88,0));
 REJECT(gscMapClockCall,1);REJECT(w->next,3);REJECT(w->count,2);REJECT(w->count,C1MC_CAPACITY+1);
 REJECT(w->owners[2].body,1);
 REJECT(gscFrameCursor.stage,2);REJECT(gscFrameCursor.sessionId,11);
 REJECT(gscTestCompleted,1);REJECT(gscTestStopRequested,1);
 REJECT(level.restarted,1);REJECT(level.spawning,1);REJECT(q->stage,C1MC_PREPARE);
 REJECT(q->generation,11);REJECT(q->now,600);REJECT(q->gameFrame,12);
 REJECT(q->previous,450);REJECT(q->expected.identity,1234);REJECT(live.loco,12);
 REJECT(q->binding.bank.id,99);REJECT(gscVehicleBankEpoch,8);REJECT(current,0);
 ++checks;gscMapClockBinding.key.program=q->binding.key.program=99;
 assert(!match());gscMapClockBinding.key.program=q->binding.key.program=8;assert(match());
 REJECT(owner.identity,89);REJECT(owner.lease.entity.slot,1);REJECT(owner.lease.entity.generation,33);
 REJECT(owner.lease.serial,102);REJECT(owner.lease.entity.epoch,8);
 return result;
}
int main(void){
 C1MCCursor*w=&gscFrameCursor.mapClock;C1MCRequest*q=&w->q;
 gscFrameCursor.stage=1;gscFrameCursor.sessionId=gscTestId;
 {
  GscSessionTiming old=timing;
  assert(!G_Cod1GscMapInitialTick());
  timing.busy=0;timing.origin_host_ms=level.time;timing.logical_ms=0;
  assert(G_Cod1GscMapInitialTick());
#define DENY_START(field) do{++(field);assert(!G_Cod1GscMapInitialTick());--(field);}while(0)
  DENY_START(timing.busy);DENY_START(timing.has_error);DENY_START(timing.origin_host_ms);
  DENY_START(timing.logical_ms);DENY_START(timing.last_host_ms);DENY_START(timing.session_id);
  DENY_START(timing.state);DENY_START(gscTestMapEpoch);DENY_START(gscTestCompleted);DENY_START(gscTestStopRequested);
#undef DENY_START
  assert(G_Cod1GscMapInitialTick());timing=old;
 }
 live=gscMapClockBinding.resources;
 readOK=triggerOK=1;
 for(int m=1;m<=3;++m)assert(pain(88,m,2)&&rootRequired&&!pain(88,m,1)&&!pain(88,m,0));
 assert(!pain(0,2,2)&&!pain(88,GSC_MAP_DEATH,2)&&!pain(88,GSC_MAP_PAIN,2)&&!pain(88,GSC_MAP_COMBAT,2));
#define BAD_TRIGGER(f,x) do {unsigned char orig[sizeof(f)];memcpy(orig,&(f),sizeof(f)); \
  (f)=(x);assert(!pain(88,2,2));memcpy(&(f),orig,sizeof(f));assert(pain(88,2,2));}while(0)
 BAD_TRIGGER(trigger.generation,9);BAD_TRIGGER(trigger.now,501);BAD_TRIGGER(trigger.previousTime,499);
 BAD_TRIGGER(trigger.gameFrame,12);BAD_TRIGGER(trigger.instance,NULL);BAD_TRIGGER(trigger.epoch,8);
 BAD_TRIGGER(trigger.session,13);BAD_TRIGGER(triggerOK,0);BAD_TRIGGER(readOK,0);BAD_TRIGGER(current,0);
 BAD_TRIGGER(q->stage,C1MC_PREPARE);BAD_TRIGGER(q->generation,10);BAD_TRIGGER(w->next,1);
 BAD_TRIGGER(w->count,1);BAD_TRIGGER(w->controller,1);BAD_TRIGGER(gscMapClockCall,1);
 BAD_TRIGGER(live.loco,12);BAD_TRIGGER(gscVehicleBankEpoch,8);BAD_TRIGGER(gscMapClockBucket,w);
 BAD_TRIGGER(timing.busy,0);BAD_TRIGGER(timing.has_error,1);BAD_TRIGGER(gscFrameCursor.nativeStage,1);
#undef BAD_TRIGGER
 readOK=triggerOK=0;
 puts("PASS interrupted gait in the unique pre-PREPARE trigger wave");
 w->owners[0]=w->owners[1]=w->owners[2]=owner;
 w->owners[0].identity=80;w->owners[1].identity=81;w->next=1;w->count=3;
 q->stage=C1MC_STEP;q->expected=w->owners[1];q->generation=10;
 q->now=550;q->previous=500;q->gameFrame=11;
 q->binding=gscMapClockBinding;live=gscMapClockBinding.resources;
 for(result=0;result<2;result++){
  assert(!tagged()&&!match()&&GscMapRunCurrentBucket(&call,w,NULL,0)==result&&!match());
  assert(!gscMapClockBucket&&visits==result+1&&!stepped());
 }
 puts("PASS pending pose on the completed prefix only during a live STEP callback");
 assert(!drained());
 w->owners[1].lease.entity.slot=42;w->owners[2].lease.entity.slot=43;
 w->next=w->count;q->expected=w->owners[2];q->slot=(int)q->expected.lease.entity.slot;
 assert(!drained()&&!tagged());q->stage=0;
 assert(tagged()&&!G_Cod1GscMapPathStepped(&w->owners[1].lease,88,10));
 assert(!G_Cod1GscMapPathStepped(&owner.lease,80,9));
 {const C1MCPrepared row=w->owners[1];
  w->owners[1]=w->owners[0];assert(!tagged());
  w->owners[1]=row;assert(tagged());
 }
 assert(drained()&&stepped()&&rootRequired==1&&!match()&&!pain(80,GSC_MAP_PAIN,1));
 for(int i=1;i<=3;i++)
  assert(pain(80,i,0)&&rootRequired==1&&!pain(81,i,0)&&!pain(80,i,1)&&!pain(80,i,2));
  assert(pain(80,GSC_MAP_PAIN,0)&&!pain(81,GSC_MAP_PAIN,0)&&!pain(80,6,0));
  assert(pain(80,GSC_MAP_COMBAT,0)&&!pain(81,GSC_MAP_COMBAT,0)&&!pain(80,GSC_MAP_COMBAT,1));
#define STALE(x,y) do{unsigned char orig[sizeof(x)];memcpy(orig,&(x),sizeof(x)); \
 (x)=(y);assert(!drained()&&!stepped()&&!pain(80,GSC_MAP_PAIN,0)&&!pain(80,GSC_MAP_COMBAT,0));memcpy(&(x),orig,sizeof(x)); \
 assert(drained()&&stepped()&&pain(80,GSC_MAP_PAIN,0)&&pain(80,GSC_MAP_COMBAT,0));}while(0)
 STALE(gscMapClockBucket,w);STALE(gscMapClockCall,1);STALE(gscFrameCursor.stage,2);
 STALE(w->next,2);STALE(w->count,2);STALE(w->count,0);STALE(q->slot,1);STALE(q->stage,C1MC_STEP);
 STALE(w->owners[0].body,1);STALE(w->owners[0].identity,99);STALE(w->owners[0].lease.serial,102);
 STALE(w->owners[1],w->owners[0]);STALE(w->owners[1].lease.entity.slot,41);
 STALE(w->owners[0].lease.entity.generation,2);STALE(q->generation,11);STALE(q->expected.identity,1234);
 STALE(entered,0);STALE(gscFrameCursor.nativeStage,1);STALE(timing.busy,0);STALE(timing.has_error,1);
 STALE(live.loco,12);STALE(current,0);STALE(q->gameFrame,12);STALE(timing.session_id,13);
#undef STALE
  puts("PASS death, interrupted pain and combat poses at the verified final drain");
 printf("PASS map partial mutations=%u, active, later, closed, nested and failed bucket\n",checks);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    header = (HOST / "g_cod1_map_clock.h").read_text(encoding="utf-8")
    source = (HOST / "g_cod1_map_clock_driver.inc").read_text(encoding="utf-8")
    declarations = header[header.index("typedef struct {"):header.index("int G_Cod1BodyNoteCurrent(")]
    bucket = source[source.index("static const C1MCCursor *gscMapClockBucket"):
                    source.index("static int GscMapClockAdvance(")]
    program = FIXTURE.replace("/* cursor */", declarations).replace("/* bucket */", bucket)
    active = HOST.parents[2] / "tools/source-revisions/campaign/src/game/gsc_host"
    native = (active / "g_cod1_native_thread_frame.inc").read_text(encoding="utf-8")
    a = native.index("int G_Cod1GscMapInitialTick(")
    b = native.index("int G_Cod1GscMapPoseStore(", a)
    program = program.replace("/* pose store */", native[a:native.index("\n}",b)+2])
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "partial.c").write_text(program, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3",
                        *flags, "partial.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "partial.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
