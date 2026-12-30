/* Actual Generic Core and ActorProneApply over original clip resources.
 * The reused fixture supplies the Session view and allocation/clock leaves. */
#include "phase_retained.inc"
#include "../qcommon/cod1_actor_aim_weight14.h"
#include "prone_apply_actual.inc"

static c1ar14Root_t *proneRoots[3];
static c1anm14Metadata_t proneMeta[3];
static const unsigned proneAssets[]={280,282,284};
static unsigned cases;

static void ProneAssets(void){
 unsigned i;
 CommandAssets();
 for(i=0;i<3;i++){
  char path[40];size_t bytes;void *p;
  sprintf(path,"prone-%u.clip",proneAssets[i]);p=SAReadFile(path,&bytes);
  CHECK(C1AR14_Decode(p,bytes,proneRoots+i)&&C1AGM14_Build(proneRoots[i],proneMeta+i));free(p);
  cod1LocoResources.leaf[proneAssets[i]].root=proneRoots[i];
  cod1LocoResources.metadata[proneAssets[i]]=proneMeta+i;
 }
}

static void ProneWorld(unsigned mode,int previous){
 CommandWorld(mode,GSC_ACTOR_ANIMATION_SET,1000);
 gscTestSession=(GscSession*)&contextToken;gscTestId=9;
 contextSelected=contextSnapshotOk=contextFrameOk=1;gscTestStopRequested=gscTestCompleted=0;
 memset(&contextSnapshot,0,sizeof(contextSnapshot));contextSnapshot.session_id=9;
 contextSnapshot.state=GSC_SESSION_RUNNING;contextSnapshot.busy=1;
 contextSnapshot.origin_host_ms=950;contextSnapshot.last_host_ms=1000;contextSnapshot.logical_ms=50;
 memset(&contextFrame,0,sizeof(contextFrame));contextFrame.host_now_ms=50;contextFrame.frame_open=1;contextFrame.frame_generation=3;
 gscFrameCursor.stage=GSC_FRAME_NATIVE;gscFrameCursor.nativeStage=NATIVE_TRIGGERS;
 gscFrameCursor.sessionId=9;gscFrameCursor.generation=3;
 if(!previous){
  cod1GenericActors[0].tick=1000;cod1FaceFrames[0].tick=1000;
 }
}

typedef struct {int calls,fault;} ProneFenceInput;
static int ProneCurrent(void *context){
 ProneFenceInput *test=context;
 if(++test->calls==2 && test->fault)gscFrameCursor.nativeStage=NATIVE_EXCLUSIVE;
 return 1;
}

static void ProneCase(unsigned mode,int previous,int scriptCall,int fault,int expected){
 C1ProneMutation change={0};
 C1GARecord *row=cod1GenericActors;
 C1GANotifyState notify;
 C1FaceFrame frame;
 ProneFenceInput callback={0,fault==2};
 float parameters[3]={.7f,.1f,1};
 int tick;
 uint64_t revision;
 ProneWorld(mode,previous);
 if(fault==1)cod1FaceFrames[0].open=1;
 if(fault==3)row->notify->pending[282]=1;
 change.q=SARequest(0,282,.7f);change.q.method=GSC_ACTOR_ANIMATION_UPDATE_PRONE;
 change.q.animation[1]=SARequest(0,284,.7f).animation[0];
 memcpy(change.q.scalar_bits,parameters,sizeof(parameters));
 change.state.start=950;change.state.duration=100;change.state.feetPitch=22.5f;
 CHECK(C1APR14_Nodes(&change.state,proneAssets,-45,45));
 change.update=C1APR14_Active(&change.state,1000);
 CHECK(change.update);change.weightsChanged=C1APR14_Weights(&change.state,1,change.weights);
 CHECK(change.weightsChanged);
 tick=row->tick;revision=row->revision;notify=*row->notify;frame=cod1FaceFrames[0];
 memcpy(beforeNodes,row->nodes,sizeof(beforeNodes));memcpy(expectedNodes,row->nodes,sizeof(expectedNodes));
 CHECK(C1AGT14_SetAnim(cod1GenericDefinitions,expectedNodes,C1GA_COUNT,282,.7f,.1f,1,0));
 CHECK(C1AGT14_SetAnim(cod1GenericDefinitions,expectedNodes,C1GA_COUNT,284,.7f,.1f,1,0));
 for(unsigned i=0;i<3;i++)
  CHECK(C1AAW14_SetWeight(cod1GenericDefinitions,expectedNodes,C1GA_COUNT,proneAssets[i],change.weights[i],.05f,1));
 CHECK(ActorGenericTransactionCore(&change.q.entity,71,73,1000,&change.q,sizeof(change.q),
       saError,sizeof(saError),ProneCurrent,&callback,ActorProneApply,&change,scriptCall)==expected);
 CHECK(row->tick==tick && row->revision==revision+(unsigned)expected);
 CHECK(!memcmp(row->nodes,expected?expectedNodes:beforeNodes,sizeof(beforeNodes)));
 CHECK(!memcmp(row->notify,&notify,sizeof(notify))&&!memcmp(cod1FaceFrames,&frame,sizeof(frame)));
 CHECK(!cod1GenericOperation.busy&&!cod1GenericOperation.proposalStage);
 if(fault==2)CHECK(callback.calls==2);
 ++cases;
}

int main(void){
 unsigned mode;
 ProneAssets();
 for(mode=1;mode<=2;mode++){
  ProneCase(mode,1,1,0,1);
  ProneCase(mode,0,0,0,1);
  ProneCase(mode,1,0,0,0);
  ProneCase(mode,1,1,1,0);
  ProneCase(mode,1,1,2,0);
  ProneCase(mode,1,1,3,0);
 }
 SACleanup();
 C1AUT14_Free(&cod1GenericUnmountedBank);
 for(mode=0;mode<5;mode++)C1AR14_Free(saRoots[mode]);
 for(mode=0;mode<3;mode++)C1AR14_Free(proneRoots[mode]);
 free(saATR);C1AGO14_Retire(&cod1GenericSourceOrder);
 printf("PRONE_COMMAND_RESULT cases=%u frame_and_notify_unchanged=1 late_revocation_atomic=1\n",cases);
 return 0;
}
