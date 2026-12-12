
#include "gsc_session.h"
#include "cod1_actor_frame_weights14.h"
static GscSession *gscTestSession;
static uint64_t gscTestId;
static int useSparse,commitRefused;
void selectTree(int k){useSparse=k;}
static int sent,woken,roundId,accepted[2],awakenedAt[2];
static int GscTestTurretCurrent(void*ctx){return gscTestSession!=NULL&&level.time==17150;}
/* Controlled external host registries, no cohort construction. */
#define TRAINING_RUNNER_COUNT 7
typedef struct {GscEntityRef owner; int resolved,published,stopped;} TrainingRunner;
static struct {const char*first;} trainingRunnerProfiles[TRAINING_RUNNER_COUNT];
static struct {uint64_t epoch;int instructorResolved,instructorStopped;GscEntityRef instructor;TrainingRunner runners[TRAINING_RUNNER_COUNT];} gscTestTurret;
static struct {uint64_t epoch;int moodyCharacter;GscEntityRef moodyRef;} gscTestCarbine;
#define TrainingIsJumper(e) 0
#define G_Cod1EntitySameAllocation(e) ActorRefEqual(e,&lease.entity)
#include "role.inc"
int FoleySessionQueueFrameNote(const cod1ActorFaceNote_t*);
static int queue(const cod1ActorFaceNote_t*q){
 CHECK(roundId<2&&accepted[roundId]==0&&q->ordinal==target&&q->generation==1);
 CHECK(!strcmp(q->event,"act")&&!strcmp(q->payload,"end"));
 int ok=FoleySessionQueueFrameNote(q);if(!ok)return 0;
 ++accepted[roundId];return ok;
}
static int tap(GscSession*s,uint64_t id,const GscEntityRef*e,const char*name,const GscEventValue*v,size_t n,int*a,char*error,size_t cap){
 int ok=gsc_session_notify_entity_with_payload(s,id,e,name,v,n,a,error,cap);
 if(!ok)fprintf(stderr,"notify %s\n",error);
 CHECK(ok&&n==1&&*a>=0&&*a<=1);
 ++sent;woken+=*a;awakenedAt[roundId]+=*a;return ok;
}
#define gsc_session_notify_entity_with_payload tap
#define CourseClockQueue46 queue
#define ActorFaceFrameClosureInner ActorFaceFrameClosure
#define ActorOverlap C1ANC14_Overlap
static int ActorFaceFrameClosureNative(const C1GARecord*r,const c1XAnimTxn_t*tx){
 C1ActorXAnimView view;
 CHECK(ActorXAnimClosureView(r,tx,&view)&&ActorGeneralClockActiveView(r,&view));
 return ActorLocomotionClosureView(r,&view);
}

static int FoleyPrivateFrameNote(void*,const cod1ActorFaceNote_t*);
static int revoke(void*ctx,const cod1ActorFaceNote_t*note){
 CHECK(FoleyPrivateFrameNote(ctx,note)&&sent==1);
 if(scenario==71)++cod1Actors[1].scriptedController.revision;
 if(scenario==72){
  C1FaceFrame *f=cod1FaceFrames+1;
  ++lease.serial;++lease.entity.generation;
  memset(f,0,sizeof(*f));f->selected=1;f->identity=62;f->lease=lease;
 }
 return 1;
}
static int failCommit(void*ctx){
 if(!commitRefused&&cod1FaceFrames[1].nextNote==1){commitRefused=1;return 0;}
 return GscTestTurretCurrent(ctx);
}
#define ActorStandingBody(...) (abort(),0)
#define ActorRunnerFaceOwner(...) (abort(),0)
#define ActorScriptedFrameAdvance(...) (abort(),0)
#define ActorFaceLeafIndex(...) (abort(),0)
#define ActorFaceFrameAdvanceNode(a,b,c,d,step,e) ((void)(step),abort(),0)
#define C1PhaseProfile46 int
#define ActorPhaseProfileStart46(...) 0
#define ActorPhaseProfileEnd46(...) ((void)0)
#include "advance.inc"
#undef gsc_session_notify_entity_with_payload
typedef struct {unsigned next,count,stage;GscEntityRef instructor;cod1ActorLease_t instructorLease,speaking[COD1_ACTOR_CAPACITY];} CourseClockCursor;
#define ActorGenericNamedActive(...) (abort(),0)
#define FoleyPrivateDispatch(...) (abort(),0)
#define ActorGenericTransaction(...) ((void)row,abort(),0)
#include "runner.inc"
void advance(void*session,uint64_t id,uint64_t gen){
 C1GARecord*r=cod1GenericActors+1;C1FaceFrame*f=cod1FaceFrames+1;
 const c1anm14Metadata_t*m=cod1LocoResources.metadata[target];
 int now=17150,resume=-1;char error[512]={0};GscEntityRef e=lease.entity;
 gscTestSession=session;gscTestId=id;
 cod1NativeAnimEnabled=useSparse;commitRefused=0;
 printf("clock=%d sparse=%d\n",scenario,useSparse);
 sent=woken=0;memset(accepted,0,sizeof(accepted));memset(awakenedAt,0,sizeof(awakenedAt));
 memset(&gscTestTurret,0,sizeof(gscTestTurret));
 gscTestTurret.epoch=e.epoch;
 CHECK(!TrainingNoteOwner(&e));
 gscTestTurret.instructor=e;gscTestTurret.instructorResolved=1;
 CHECK(TrainingNoteOwner(&e));
 CHECK((first=cod1NormalRecords[1])&&first->revision==1&&ActorRecordClockState(r)==1);
 CHECK(target==899&&!m->loop&&r->notify->generation[target]==1);
 CHECK(C1AGC46_Prepare(cod1LocoResources.metadata,C1GA_COUNT,&cod1LocoResources.metadataRanges));
 for(unsigned i=target;;i=cod1GenericDefinitions[i].parent){
  r->nodes[i].goalWeight=r->nodes[i].currentWeight=1;r->nodes[i].remaining=0;if(!i)break;
 }
 r->nodes[target].phase=1-.015f*m->frequency;
 r->notify->flags[target].cursor=(int16_t)C1ANC14_Cursor(m->notes,m->count,r->nodes[target].phase);
 ++r->revision;level.previousTime=level.time;level.time=now;++level.framenum;
 if(scenario==66){
  CourseClockCursor cursor={0};uint64_t before=r->revision;
  GscActorControllerRequest req={0};
  req.locomotion_source=1;req.frame_generation=gen;req.actor_serial=lease.serial;
  cod1Actors[1].scriptedController.lastSelectionFrame=gen;
  CHECK(!ActorLocomotionAnimationScope(cod1Actors+1,&req));
  CHECK(G_Cod1ActorGenericPresent(&e)==1&&!G_Cod1ActorGenericFrame(&e,now,GscTestTurretCurrent,NULL));
  g_entities[e.slot].targetname="actor";
  CHECK(CourseClockRunner(&cursor,1,now,gen,GscTestTurretCurrent,NULL)&&!cursor.count&&r->revision==before);
  g_entities[e.slot].targetname="runner";
  CHECK(!CourseClockRunner(&cursor,1,now,gen,GscTestTurretCurrent,NULL)&&!cursor.count&&r->revision==before);
  g_entities[e.slot].targetname=NULL;
  printf("routing=66 generic=0 controller=0 skipped=1 refused=1 before=%u\n",(unsigned)before);
 }
 CHECK(G_Cod1ActorFaceFrameBegin(&e,now,gen,GscTestTurretCurrent,NULL));
 CHECK(!G_Cod1ActorFaceFrameBegin(&e,now,gen,GscTestTurretCurrent,NULL));
 for(roundId=0;roundId<2;roundId++){
  CHECK(G_Cod1ActorFaceFrameStep(&e,now,gen,&resume,GscTestTurretCurrent,NULL));
  CHECK(resume==!roundId);
  if(f->count){
   CHECK(f->count==1&&!G_Cod1ActorFaceFrameStep(&e,now,gen,&resume,GscTestTurretCurrent,NULL));
   CHECK(!G_Cod1ActorFaceFrameDrain(&e,now,gen+1,GscTestTurretCurrent,FoleyPrivateFrameNote,NULL));
   if(!roundId&&scenario==70){
    gscTestTurret.instructorResolved=0;
    CHECK(!G_Cod1ActorFaceFrameDrain(&e,now,gen,GscTestTurretCurrent,FoleyPrivateFrameNote,NULL));
    gscTestTurret.instructorResolved=1;
    CHECK(!sent&&!f->nextNote&&f->count==1&&!f->poisoned);
   }
   if(!roundId&&(scenario==71||scenario==72)){
    CHECK(!G_Cod1ActorFaceFrameDrain(&e,now,gen,GscTestTurretCurrent,revoke,NULL));
    CHECK(!G_Cod1ActorFaceFrameDrain(&e,now,gen,GscTestTurretCurrent,FoleyPrivateFrameNote,NULL));
    CHECK(!f->open&&!f->count&&sent==1&&woken==1);
    CHECK(scenario==71?f->poisoned:(!f->poisoned&&f->identity==62&&f->lease.serial==902));
    printf("invalid=%d accepted=%d woke=%d poison=%d identity=%u\n",scenario,sent,woken,f->poisoned,(unsigned)f->identity);
    return;
   }
   if(!roundId&&scenario==73){
    CHECK(!G_Cod1ActorFaceFrameDrain(&e,now,gen,failCommit,FoleyPrivateFrameNote,NULL));
    CHECK(commitRefused&&sent==1&&f->nextNote==1&&f->count==1&&!f->poisoned);
   }
   CHECK(G_Cod1ActorFaceFrameDrain(&e,now,gen,GscTestTurretCurrent,FoleyPrivateFrameNote,NULL));
  }
  CHECK(!f->count&&!f->poisoned);
  if(resume){
   CHECK(first==cod1NormalRecords[1]&&first->revision==1&&sent==1&&woken==1);
   int ok=gsc_session_r237_run_current_bucket(gscTestSession,id,gen,error,sizeof(error));
   if(!ok)fprintf(stderr,"resume error %s\n",error);CHECK(ok);
  }
  if(useSparse&&roundId){
   const C1ActorXAnim*owner=cod1ActorXAnim+1;
   const c1XAnimRow_t*row=C1XAnimGet(&owner->tree,target);
   CHECK(owner->importedRevision==r->revision&&row);
   CHECK(!memcmp(&row->server,r->nodes+target,sizeof(row->server)));
   CHECK(row->registrationGeneration==r->notify->generation[target]);
  }
  printf("drain=%d round=%d resume=%d sent=%d woke=%d revision=%u generation=%u phase=%.9g\n",
   scenario,roundId,resume,accepted[roundId],awakenedAt[roundId],(unsigned)r->revision,
   (unsigned)r->notify->generation[target],r->nodes[target].phase);
 }
 CHECK(f->done&&!f->open&&!f->count&&!f->poisoned);
 CHECK(!G_Cod1ActorFaceFrameDrain(&e,now,gen,GscTestTurretCurrent,FoleyPrivateFrameNote,NULL));
 CHECK(!G_Cod1ActorFaceFrameStep(&e,now,gen,&resume,GscTestTurretCurrent,NULL));
 CHECK(sent==1+(scenario<=67||scenario>=70)&&woken==1+(scenario==67));
 if(scenario==68)CHECK(!cod1NormalRecords[1]&&!r->notify->generation[target]&&ActorOrdinaryClockOwner(r));
 if(scenario==69)CHECK(cod1NormalRecords[1]==first&&r->notify->generation[target]==2&&r->nodes[target].phase<.1f);
}
void cleanup(void){
 CHECK(!cod1NormalOperation.busy&&!cod1GenericOperation.busy&&!actorFaceActive45);
 ActorXAnimRetire(1);cod1NativeAnimEnabled=0;
 ActorNormalReset();ActorGenericFreeOwned(cod1GenericActors+1);ActorClonePoolClear();ActorFaceFrameWorkspaceClear();
 gscTestSession=NULL;
}
