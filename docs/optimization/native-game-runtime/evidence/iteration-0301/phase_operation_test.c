/* Real context producer and row consumers, with controlled Session views.
 * Unchanged command transactions use the real original ATR/clip witnesses. */
#include "later_operation_support.inc"
#include "pose_read_actual.inc"
static unsigned mixedCases,lateAccepted,phaseCallbacksRejected;
static int changePhase;
static void MixedWorld(int nativeStage,int currentRow,int open){
 C1GARecord*r;C1FaceFrame*f;
 OperationWorld(1,GSC_ACTOR_ANIMATION_KNOB_ALL,166,1000,!currentRow);
 gscTestSession=(GscSession*)&contextToken;gscTestId=9;
 contextSelected=contextSnapshotOk=contextFrameOk=1;gscTestStopRequested=gscTestCompleted=0;
 memset(&contextSnapshot,0,sizeof(contextSnapshot));contextSnapshot.session_id=9;
 contextSnapshot.state=GSC_SESSION_RUNNING;contextSnapshot.busy=1;
 contextSnapshot.origin_host_ms=950;contextSnapshot.last_host_ms=1000;contextSnapshot.logical_ms=50;
 memset(&contextFrame,0,sizeof(contextFrame));contextFrame.host_now_ms=50;contextFrame.frame_open=1;contextFrame.frame_generation=3;
 gscFrameCursor.stage=GSC_FRAME_NATIVE;gscFrameCursor.nativeStage=nativeStage;gscFrameCursor.sessionId=9;gscFrameCursor.generation=3;
 /* The other actor is already prepared at the same host time. */
 r=cod1GenericActors+1;r->tick=1000;f=cod1FaceFrames+1;f->selected=1;f->scripted=1;f->open=1;
 f->frame=3;f->gameFrame=11;f->tick=1000;f->lease=r->lease;f->runtime=r->runtime;f->catalog=r->catalog;f->identity=r->notify->ownerIdentity;
 cod1FaceFrames[0].open=open;beforeFace=cod1FaceFrames[0];changePhase=0;
}
static int MixedCurrent(void*u){int result=CommandCurrent(u);
 if(changePhase&&callbacks==2){gscFrameCursor.nativeStage=NATIVE_EXCLUSIVE;phaseCallbacksRejected++;}
 return result;
}
static void MixedCommand(int expected){
 C1GARecord other=cod1GenericActors[1];C1GANotifyState otherNotify=*other.notify;static c1atl14Node_t otherNodes[C1GA_COUNT];
 C1GARecord*r=cod1GenericActors;uint64_t revision=r->revision;int tick=r->tick;
 memcpy(otherNodes,other.nodes,sizeof(otherNodes));CommandExpected();
 CHECK(ActorGenericInvoke(NULL,&commandRequest,saError,sizeof(saError),MixedCurrent,NULL)==expected);
 CHECK(!cod1GenericOperation.busy&&!cod1GenericOperation.proposalStage);
 if(expected){CHECK(r->tick==tick&&r->revision==revision+1&&!memcmp(r->nodes,expectedNodes,sizeof(expectedNodes))&&!memcmp(r->notify,&expectedNotify,sizeof(expectedNotify)));}
 else CHECK(r->tick==tick&&r->revision==revision&&!memcmp(r->nodes,beforeNodes,sizeof(beforeNodes))&&!memcmp(r->notify,&beforeNotify,sizeof(beforeNotify)));
 CHECK(!memcmp(&other,cod1GenericActors+1,sizeof(other))&&!memcmp(&otherNotify,other.notify,sizeof(otherNotify))&&!memcmp(otherNodes,other.nodes,sizeof(otherNodes)));
 CHECK(!memcmp(cod1FaceFrames,&beforeFace,sizeof(beforeFace)));mixedCases++;
}
int main(void){
 const int phases[]={NATIVE_TRIGGERS,NATIVE_COURSE,NATIVE_CURRENT,NATIVE_EXCLUSIVE};unsigned i,k;
 OperationAssets();
 for(i=0;i<4;i++){
  int allowed=i==0||LATER_PHASE_CANDIDATE;C1ActorPoseRead read;
  MixedWorld(phases[i],0,0);MixedCommand(allowed);lateAccepted+=i>0&&allowed;
  MixedWorld(phases[i],0,0);CHECK(ActorPoseReadBegin(&commandRequest.entity,1000,&read)==allowed);
  if(allowed){CHECK(ActorPoseReadAllowed(cod1GenericActors,1000,&read));CHECK(read.header.tick==950&&level.time==1000);}
  CHECK(ActorPoseReadAllowed(cod1GenericActors+1,1000,NULL));mixedCases++;
  /* Prepared/partial row stays a different authority from the previous row. */
  MixedWorld(phases[i],1,1);MixedCommand(1);
 }
 /* Row-state refusal survives the broader VM context. */
 for(k=0;k<4;k++){
  MixedWorld(NATIVE_COURSE,0,0);
  if(k==0)cod1FaceFrames[0].open=1;
  if(k==1)cod1FaceFrames[0].count=1;
  if(k==2)cod1FaceFrames[0].poisoned=1;
  if(k==3)cod1GenericActors[0].tick=900;
  beforeFace=cod1FaceFrames[0];MixedCommand(0);
 }
 /* An ambient busy bit, POST/AI work, or retired frame is not a VM receipt. */
 for(k=0;k<8;k++){
  cod1ActorReadPhase_t out,before;MixedWorld(NATIVE_TRIGGERS,0,0);
  if(k==0)gscFrameCursor.nativeStage=NATIVE_BEGIN;
  if(k==1)gscFrameCursor.stage=GSC_FRAME_POST;
  if(k==2)gscFrameCursor.stage=GSC_FRAME_ACTORS;
  if(k==3)contextSnapshot.busy=0;
  if(k==4)contextFrame.frame_open=0;
  if(k==5)contextFrame.frame_generation++;
  if(k==6)contextSnapshot.logical_ms++;
  if(k==7)gscFrameCursor.sessionId++;
  memset(&out,0x55,sizeof(out));before=out;CHECK(!G_Cod1GscActorReadPhase(&out)&&!memcmp(&out,&before,sizeof(out)));MixedCommand(0);
 }
 if(LATER_PHASE_CANDIDATE){
  C1ActorPoseRead read;C1ActorPhaseCommand command;
  MixedWorld(NATIVE_COURSE,0,0);CHECK(ActorPoseReadBegin(&commandRequest.entity,1000,&read));CHECK(ActorPhaseCommandBegin(cod1GenericActors,1000,&command));
  gscFrameCursor.nativeStage=NATIVE_CURRENT;CHECK(!ActorPoseReadAllowed(cod1GenericActors,1000,&read)&&!ActorPhaseCommandCurrent(cod1GenericActors,1000,&command));mixedCases++;
  MixedWorld(NATIVE_COURSE,0,0);changePhase=1;MixedCommand(0);CHECK(phaseCallbacksRejected==1);
 }
 SACleanup();C1AUT14_Free(&cod1GenericUnmountedBank);for(i=0;i<5;i++)C1AR14_Free(saRoots[i]);for(i=0;i<11;i++)C1AR14_Free(operationRoots[i]);free(saATR);C1AGO14_Retire(&cod1GenericSourceOrder);
 printf("MIXED_PHASE_RESULT candidate=%d cases=%u late_previous_commands=%u unchanged_other_actor=1 no_extra_clock=1 stage_callback_refusal=%u\n",LATER_PHASE_CANDIDATE,mixedCases,lateAccepted,phaseCallbacksRejected);return 0;
}
