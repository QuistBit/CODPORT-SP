/* Genuine SourcePoseSelection==0, real ASB/FrameRead/closure/pose path. */
#include "source_support.inc"
static unsigned asbCases,lateAsbReads,frameRefusals;
static float asbExpected[16];static unsigned innerCalls,innerFault;
static void AsbWorld(unsigned animation,unsigned native){unsigned i;C1GARecord*r;C1FaceFrame*f;
 ActorLookReset();EFWorld(2);cod1NativeAnimEnabled=animation;
 memset(&cod1ControllerOperation,0,sizeof(cod1ControllerOperation));memset(&cod1ControllerProviderGate,0,sizeof(cod1ControllerProviderGate));memset(&cod1ControllerAnimation,0,sizeof(cod1ControllerAnimation));
 for(i=0;i<2;i++){r=cod1GenericActors+i;CHECK(C1AGT14_Clear(cod1GenericDefinitions,r->nodes,C1GA_COUNT,0,0));CHECK(C1AGT14_SetAnim(cod1GenericDefinitions,r->nodes,C1GA_COUNT,1647,1,0,1,0));r->nodes[1647].phase=.25f;ActorXAnimRetire(i);r->revision++;r->tick=i?1000:950;
  f=cod1FaceFrames+i;f->selected=f->scripted=1;f->open=i!=0;f->tick=r->tick;f->gameFrame=i?11:10;f->frame=i?3:2;}
 cod1LocoResources.root=ActorGenericOrdinal("walk_and_run_loops");cod1LocoResources.transitionRoot=ActorGenericOrdinal("crouch2crouchrun");
 level.time=950;level.previousTime=900;level.framenum=10;
 CHECK(ActorScriptedReady(77)&&!ActorGeneralClockActive(cod1GenericActors)&&ActorSourcePoseSelection(cod1GenericActors)==0);CHECK(ActorFaceFrameClosure(cod1GenericActors));
 CHECK(EFQuery(0,native)&&efMatrixValid);memcpy(asbExpected,efMatrix,64);ActorFaceTagReset();memset(cod1ActorEyes,0,sizeof(cod1ActorEyes));
 level.time=1000;level.previousTime=950;level.framenum=11;
 gscTestSession=(GscSession*)&queryToken;gscTestId=9;gscTestStopRequested=gscTestCompleted=0;querySelected=1;
 memset(&querySession,0,sizeof(querySession));querySession.session_id=9;querySession.busy=1;querySession.state=GSC_SESSION_RUNNING;querySession.origin_host_ms=950;querySession.last_host_ms=1000;querySession.logical_ms=50;
 memset(&queryFrame,0,sizeof(queryFrame));queryFrame.frame_open=1;queryFrame.frame_generation=3;queryFrame.host_now_ms=50;gscFrameCursor.stage=GSC_FRAME_NATIVE;gscFrameCursor.nativeStage=NATIVE_COURSE;gscFrameCursor.sessionId=9;gscFrameCursor.generation=3;
 efExternal=efFaceFences=0;efFault=efFired=efInjectCurrent=efInjectFaceFence=0;efInjectFS=0;innerCalls=innerFault=0;
}
static void AsbCheck(unsigned native,int expected){uint64_t world=EFWorldState();GscSpatialNativeResult sentinel;memset(&sentinel,0x6d,sizeof(sentinel));
 CHECK(EFQuery(0,native)==expected);CHECK(EFWorldState()==world&&!cod1ActorLookOperation.readStage&&!cod1FaceFrameOperation&&!actorFaceActive45);
 if(expected)CHECK(efMatrixValid&&!memcmp(asbExpected,efMatrix,64));else CHECK(!memcmp(&sentinel,&efReply,sizeof(sentinel))&&!cod1ActorEyes[0].valid);
 asbCases++;
}
static int AsbInnerCurrent(void*u){(void)u;++innerCalls;if(innerFault==1&&innerCalls==1)cod1FaceFrames[0].identity++;if(innerFault==2&&innerCalls==2)gscFrameCursor.nativeStage=NATIVE_EXCLUSIVE;return 1;}
int main(void){const int stages[]={NATIVE_COURSE,NATIVE_CURRENT,NATIVE_EXCLUSIVE};unsigned config,i,k;SourceAssets();
 for(config=0;config<3;config++){unsigned animation=config!=0,native=config==2;
  for(i=0;i<3;i++){AsbWorld(animation,native);gscFrameCursor.nativeStage=stages[i];AsbCheck(native,QUERY_CONTEXT_CANDIDATE);lateAsbReads+=QUERY_CONTEXT_CANDIDATE;
   AsbWorld(animation,native);gscFrameCursor.nativeStage=stages[i];cod1GenericActors[0].tick=1000;cod1FaceFrames[0].tick=1000;cod1FaceFrames[0].gameFrame=11;cod1FaceFrames[0].frame=3;cod1FaceFrames[0].open=1;AsbCheck(native,1);}
 }
 if(QUERY_CONTEXT_CANDIDATE){
  for(k=0;k<4;k++){AsbWorld(1,1);if(k==0)cod1ScriptedResources.busy=77;if(k==1)cod1FaceFrames[0].count=1;if(k==2)cod1FaceFrames[0].poisoned=1;if(k==3)cod1GenericActors[0].notify->pending[1647]=1;AsbCheck(1,0);cod1ScriptedResources.busy=0;}
  for(k=6;k<=8;k++){GscSpatialNativeResult sentinel;AsbWorld(1,1);efFault=k;efInjectFS='R';memset(&sentinel,0x6d,sizeof(sentinel));CHECK(!EFQuery(0,1)&&efFired&&!cod1ActorEyes[0].valid&&!memcmp(&sentinel,&efReply,sizeof(sentinel))&&!cod1FaceFrameOperation&&!actorFaceActive45);asbCases++;}
  for(k=0;k<2;k++){AsbWorld(1,1);if(k==0)cod1ControllerOperation.busy=1;else cod1ControllerAnimation.busy=1;AsbCheck(1,0);CHECK(k?cod1ControllerAnimation.cancelled:cod1ControllerOperation.cancelled);}
  for(k=1;k<=2;k++){C1ActorPoseRead read;float weights[98],times[2][21],face[2][25];AsbWorld(1,1);CHECK(ActorPoseReadBegin(&cod1Actors[0].owner,1000,&read));innerFault=k;memset(weights,0x6d,sizeof(weights));memset(times,0x6d,sizeof(times));memset(face,0x6d,sizeof(face));
   CHECK(!ActorScriptedSampleFullRead(&cod1Actors[0].owner,1000,weights,times,face,AsbInnerCurrent,NULL,&read)&&!cod1FaceFrameOperation&&!actorFaceActive45);for(i=0;i<sizeof(weights);i++)CHECK(((unsigned char*)weights)[i]==0x6d);for(i=0;i<sizeof(times);i++)CHECK(((unsigned char*)times)[i]==0x6d);for(i=0;i<sizeof(face);i++)CHECK(((unsigned char*)face)[i]==0x6d);frameRefusals++;asbCases++;}
 }
 ActorFaceFrameWorkspaceClear();ActorFaceTagReset();SACleanup();C1AGO14_Retire(&cod1GenericSourceOrder);C1AFU14_Free(&efBank);C1ASB14_Free(&cod1ScriptedResources.bank);C1AR14_Free(sourceRoot);C1AB14_Free(sourceBody);memset(&cod1GenericUnmountedBank,0,sizeof(cod1GenericUnmountedBank));for(i=0;i<5;i++)C1AR14_Free(saRoots[i]);free(saATR);CHECK(!efLive);
 printf("QUERY_PROVIDER_RESULT ASB=1 candidate=%d cases=%u late_previous_reads=%u inner_frame_refusals=%u scripted_bank=60 bones=104 tracked_live=0\n",QUERY_CONTEXT_CANDIDATE,asbCases,lateAsbReads,frameRefusals);return 0;
}
