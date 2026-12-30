/* Synthetic providers surround extracted GAME code. Stop before Moody end. */
#include "early.inc"
#include "policy.h"
#include "phases.inc"
#include "actor.inc"
#include "clock.inc"
#include "g_cod1_campaign_api47.h"

typedef struct { uint64_t ownerIdentity; struct {unsigned token;} flags[1648]; } Note;
typedef struct {int used,tick;uint64_t runtime,catalog;Note *notify;cod1ActorLease_t lease;
 struct {float goalWeight;} nodes[1648];} C1GARecord;
typedef struct {int selected,scripted,open,done,count,poisoned,tick,gameFrame;
 uint64_t runtime,catalog,frame,identity;cod1ActorLease_t lease;} C1FaceFrame;
static C1FaceFrame cod1FaceFrames[COD1_ACTOR_CAPACITY];
static C1GARecord cod1GenericActors[COD1_ACTOR_CAPACITY];
static Note notices[8];
static void *cod1NormalRecords[COD1_ACTOR_CAPACITY];
static uint64_t cod1GenericEpoch,cod1GenericReceipt=91,resource;
static struct {uint64_t epoch,instructorDeleteTransaction;int instructorResolved,instructorStopped,
 programSelected,nativeThreads,selected;uint64_t id,developerReceipt;GscEntityRef instructor;} gscTestTurret;
#include "frame.inc"
static struct {int selected;uint64_t id,epoch;} gscTestCarbine;
static int gscTestEntityMode=43,gscTestCompleted,resourcesReady,resumes;
static uint64_t gscTestActorPrefixEpoch;
static int gscVehicleFramesSelected,gscTestStopRequested;
static int sessionOpen,fresh,polls,stopAt,beginCount,closedCount,stepCount,deliveries,buckets;
static int advances,scans,reads,stall,afterCourse;
static unsigned pending;
static uint64_t generation,gscTestId=17;
static int cookie;
struct GscSession {int busy,abort_requested,actor_bootstrap_enabled;GscRuntime*runtime;GscSessionSnapshot view;};
static GscSession supplied,*gscTestSession=&supplied;

int gsc_session_snapshot(const GscSession*s,GscSessionSnapshot*out){
 CHECK(s==gscTestSession);memset(out,0,sizeof(*out));
 out->session_id=gscTestId;out->origin_host_ms=950;out->last_host_ms=level.time;
 out->logical_ms=level.time-950;out->state=GSC_SESSION_RUNNING;return 1;
}
int gsc_session_r237_frame_view(const GscSession*s,uint64_t id,GscR237FrameView*out){
 CHECK(s==gscTestSession&&id==gscTestId);memset(out,0,sizeof(*out));
 out->frame_generation=generation;out->frame_open=sessionOpen;out->host_now_ms=level.time-950;return 1;
}
static int unexpected(void){abort();}
static int session_enter(GscSession*s,char*e,size_t n){
 CHECK(!e&&!n&&s==gscTestSession&&!s->busy);s->busy=1;++resumes;return 1;
}
static int session_id_matches(GscSession*s,uint64_t id){return s->view.session_id==id;}
static int session_animation_resources_current(GscSession*s){return s->busy&&resourcesReady;}
static int session_actor_map_current(GscSession*s){return s->busy&&cert(55);}
int gsc_runtime_r237_frame_view(const GscRuntime*r,GscR237FrameView*v){
 CHECK(r==supplied.runtime&&supplied.busy);
 return gsc_session_r237_frame_view(gscTestSession,gscTestId,v);
}
#define GscTestFrameSelectionRetired() unexpected()
#define GscTestEarlyCurrent() fresh
#define G_Cod1GscFeature47(f) ((f)==C1CP47_F_NATIVE_THREADS||(f)==C1CP47_F_CARBINE)
#define GscTestModuleReadCurrent() fresh
#define GscTestTurretDeveloperCurrent(n) ((n)==3)
#define gsc_session_is_running(s,id) (!(s)->busy&&(s)->view.state==GSC_SESSION_RUNNING&&session_id_matches(s,id))
#include "resume.inc"
static void ActorPhaseCommandResources(uint64_t *v){for(int i=0;i<5;i++)v[i]=resource+i;}
static int ActorScriptedClockSelected(unsigned i){return cod1FaceFrames[i].scripted;}
static int ActorOrdinaryClockOwner(const C1GARecord*r){return r->used;}
static int ActorGenericNamedActive(const C1GARecord*r){CHECK(r->used);++scans;return 1;}
static int ActorStandingBody(const C1GARecord*r){return r->used;}
static int ActorFaceFrameClosure(const C1GARecord*r){return r->used;}
#define ActorRunnerFaceOwner(...) unexpected()
#define TrainingJumperAllocation(...) unexpected()
#define MoodyIdleTree(...) unexpected()
#define CourseClockSample46(r,t,w,p,f,cur,ctx) ((void)(f),unexpected())
#define G_Cod1ActorGenericFrame(...) unexpected()
#define FoleyPrivateDispatch(...) unexpected()
#define FoleyPrivateSelectedBeforeVm(...) unexpected()
#define FoleySameBucketRetirement(...) unexpected()
static C1FaceFrame* member(const GscEntityRef*r,int now,uint64_t frame){
 cod1ActorLease_t l;CHECK(now==level.time&&frame==generation&&ActorGoalLease(r,&l));
 CHECK(l.actorIndex>=1&&l.actorIndex<=7);return cod1FaceFrames+l.actorIndex;
}
static int CourseClockBegin46(const GscEntityRef*r,int now,uint64_t frame,int(*fn)(void*),void*c){
 C1FaceFrame*f=member(r,now,frame);
 CHECK(fn(c)&&scans==7&&!f->open&&!f->done&&!closedCount);
 CHECK((int)f->lease.actorIndex==++beginCount);f->open=1;return 1;
}
static int CourseClockStep46(const GscEntityRef*r,int now,uint64_t frame,int*resume,int(*fn)(void*),void*c){
 C1FaceFrame*f=member(r,now,frame);
 CHECK(fn(c)&&beginCount==7&&f->open&&!f->done&&!pending);
 CHECK((int)f->lease.actorIndex==closedCount+1);++stepCount;
 if(f->lease.actorIndex==4&&!deliveries){*resume=1;pending=4;f->count=1;return 1;}
 *resume=0;f->open=0;f->done=1;++closedCount;return 1;
}
static int drain(const GscEntityRef*r,int now,uint64_t frame,int(*fn)(void*),void*c){
 C1FaceFrame*f=member(r,now,frame);
 CHECK(fn(c)&&pending==4&&f->lease.actorIndex==pending&&f->count==1&&!deliveries);
 f->count=0;pending=0;++deliveries;return 1;
}
#define CourseClockDrain46(r,n,g,f,cb,c) drain(r,n,g,f,c)
static int CourseClockBucket46(const GscEntityRef*r,int now,uint64_t frame,const cod1ActorLease_t*l,int*retired){
 C1FaceFrame*f=member(r,now,frame);
 CHECK(!*retired&&l&&l->actorIndex==4&&ActorLeaseValid(l)&&deliveries==1&&!buckets&&f->open);
 ++buckets;return 1;
}
#include "step.inc"
#include "cursor.inc"
/* Only the already resolved instructor is admissible in this test. */
#define trap_Cvar_VariableStringBuffer(name,dest,n) ((void)(dest),abort())
#define Q_stricmp(...) unexpected()
#define G_Cod1EntityHost() ((const GscEntityHost*)0)
#include "entry.inc"

/* Outer scheduler is entered at the course phase or at closed-frame SAME.
   No VM phase or unrelated actor phase is simulated as successful. */
#define GscVehicleSessionAdvance(...) unexpected()
#define gsc_session_r237_frame_buckets_selected(s) ((s)==gscTestSession)
#define gsc_session_advance(...) unexpected()
#define gsc_session_r237_frame_begin(...) unexpected()
#define GscTestTriggerQueueSelected() unexpected()
#define GscTestTriggerQueueFrame(...) unexpected()
#define G_Cod1TrainingStationaryGoals(...) unexpected()
#define TrainingRigFrame(...) unexpected()
#define TrainingJumperClock(...) unexpected()
#define TrainingMoodyBeforeVm(...) unexpected()
#define TrainingMoodyEndBeforeVm(...) unexpected()
#define TrainingJumperClockEndSlice(...) unexpected()
#define GscProfilePhase53(...) unexpected()
typedef int c1fp35Token;
#define C1FP35_Begin(n) (n)
#define C1FP35_End(x,t,r) CHECK((t)==level.time&&(r)>=0)
#include "advance.inc"

static int activeCert(uint64_t n){++reads;return cert(n);}
static int expired(void){
 if(gscFrameCursor.nativeStage==NATIVE_MOODY_END){++afterCourse;return 1;}
 CHECK(gscFrameCursor.nativeStage==NATIVE_COURSE);
 ++polls;return stopAt==-1||polls==stopAt;
}
static void prepare(int cut){
 setup(SUCCESS);
 level.previousTime=level.time-50;level.framenum=25;
 level.num_entities=MAX_CLIENTS+18;
 cod1ActorPrefix.accountedRows=cod1ActorPrefix.returnedRows=cod1ActorPrefix.placedRows=8;
 memset(cod1FaceFrames,0,sizeof(cod1FaceFrames));memset(cod1GenericActors,0,sizeof(cod1GenericActors));
 memset(&gscTestTurret,0,sizeof(gscTestTurret));memset(&gscFrameCursor,0,sizeof(gscFrameCursor));
 memset(&supplied,0,sizeof(supplied));supplied.runtime=(GscRuntime*)&cookie;
 supplied.actor_bootstrap_enabled=1;resourcesReady=1;resumes=0;
 CHECK(gsc_session_snapshot(gscTestSession,&supplied.view));
 gscTestCarbine.selected=gscTestTurret.selected=1;gscTestTurret.developerReceipt=3;
 gscTestTurret.id=gscTestCarbine.id=gscFrameCursor.sessionId=gscTestId;
 gscTestCarbine.epoch=gscTestActorPrefixEpoch=cod1EntityEpoch;
 gscFrameCursor.stage=GSC_FRAME_NATIVE;
 sessionOpen=fresh=1;generation=40;resource=3;cod1GenericEpoch=cod1EntityEpoch;
 gscFrameCursor.generation=generation;gscFrameCursor.nativeStage=NATIVE_COURSE;
 gscTestTurret.nativeThreads=gscTestTurret.programSelected=gscTestTurret.instructorResolved=1;
 gscTestTurret.epoch=cod1EntityEpoch;gscTestTurret.instructor=target.entity;
 for(unsigned i=1;i<=7;++i){
  cod1ActorLease_t l=peer;
  if(i>1)place(i,&l);
  CHECK(l.actorIndex==i);
  g_entities[l.entity.slot].targetname="runner";
  cod1ActorScriptedController_t*a=&cod1Actors[i].scriptedController;
  C1FaceFrame*f=cod1FaceFrames+i;C1GARecord*r=cod1GenericActors+i;
  a->entered=1;a->actorSerial=l.serial;a->initTask=1;a->runtime=f->runtime=r->runtime=10+i;
  a->catalog=f->catalog=r->catalog=20+i;
  r->used=f->selected=f->scripted=1;r->tick=f->tick=level.time;f->gameFrame=level.framenum;
  f->lease=r->lease=l;f->frame=generation;r->notify=notices+i;r->notify->ownerIdentity=f->identity=40+i;
 }
 CHECK(Cod1ActorPrefixCoverage(cod1EntityEpoch));
 CHECK(invoke()&&calls==1&&retires==1&&observedCommit==1&&unlinks==1);
 CHECK(!G_Cod1EntitySameAllocation(&target.entity)&&!ActorLeaseValid(&target));
 gscTestCarbineActors.map_certificate.current=activeCert;
 polls=beginCount=closedCount=stepCount=deliveries=buckets=advances=scans=reads=stall=afterCourse=0;
 stopAt=cut;
}
static int nextSlice(void){
 if(stall){
  int admitted=GscTestResumeFrame(level.time);
  CHECK(!supplied.busy);if(!admitted)return 0;
 }
 int advanced=0,rc=GscTestNativeFrameAdvance(level.time,&advanced,expired,NULL,0);
 CHECK(advanced&&++advances<=24);
 CHECK(calls==1&&unlinks==1&&retires==1&&observedCommit==1&&reads==1);
 CHECK(gscTestTurret.instructorDeleteTransaction==cod1ActorDeletes[0].receipt.transaction);
 if(rc==2&&gscFrameCursor.nativeStage==NATIVE_COURSE){
  CHECK(gscFrameCursor.actorClockPaused&&!afterCourse);++stall;
 }
 return rc;
}
static void complete(int cut){
 prepare(cut);
 do{CHECK(nextSlice()==2);}while(gscFrameCursor.nativeStage==NATIVE_COURSE);
 CHECK(gscFrameCursor.nativeStage==NATIVE_MOODY_END&&afterCourse==1&&!gscFrameCursor.actorClockPaused);
 CHECK(resumes==stall&&polls==22&&stall==(cut==-1?22:cut>0&&cut<=22));
 CHECK(scans==7&&beginCount==7&&closedCount==7&&stepCount==8&&deliveries==1&&buckets==1);
 for(int i=1;i<=7;++i)CHECK(!cod1FaceFrames[i].open&&cod1FaceFrames[i].done&&ActorLeaseValid(&cod1FaceFrames[i].lease));
 /* Separate duplicate test with an already closed synthetic Session. */
 gscFrameCursor.nativeStage=NATIVE_BEGIN;sessionOpen=0;
 int advanced=1;
 CHECK(GscTestNativeFrameAdvance(level.time,&advanced,expired,NULL,0)==1&&!advanced);
 CHECK(reads==1&&calls==1&&scans==7&&stepCount==8&&buckets==1&&afterCourse==1);
}
int main(void){
 CHECK(sizeof(void*)==4);
 for(int i=0;i<=23;++i)complete(i);
 complete(-1);
 for(int i=0;i<11;++i){
  prepare(19);CHECK(nextSlice()==2&&stall==1&&closedCount==3&&deliveries==1&&buckets==1&&stepCount==4);
  switch(i){
   case 0:++resource;break;
   case 1:++level.previousTime;break;
   case 2:++generation;break;
   case 3:sessionOpen=0;break;
   case 4:fresh=0;break;
   case 6:resourcesReady=0;break;
   case 7:supplied.abort_requested=1;break;
   case 8:++gscFrameCursor.sessionId;break;
   case 9:++supplied.view.last_host_ms;break;
   case 10:++gscTestCarbine.epoch;break;
   case 5:++cod1EntityGeneration[cod1FaceFrames[4].lease.entity.slot];break;
  }
  CHECK(nextSlice()==0&&gscFrameCursor.nativeStage==NATIVE_COURSE);
  CHECK(!afterCourse&&stepCount==4&&closedCount==3&&buckets==1&&deliveries==1);
 }
 puts("M79 x86 schedules=25 cursors=22 runners=7 steps=8 controlled_note=1 bucket=1 early_delete=1 same_skip=1 refusals=11");
 return 0;
}
