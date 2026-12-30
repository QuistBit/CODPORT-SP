/* Genuine source pose/run clip + full Scripted bank; controlled clock inputs. */
#include "eye_head_face_fixture.inc"
static c1ar14Root_t*sourceRoot;static c1ab14Clip_t*sourceBody;static c1anm14Metadata_t sourceMetadata;
static unsigned sourceCases,lateReads,callbackRefusals;
static float expectedMatrix[16];
static void SourceAssets(void){unsigned i;size_t n;void*p;EFAssets();
 for(i=0;i<C1ASB14_COUNT;i++){char path[40];sprintf(path,"scripted-%u.clip",i);p=SAReadFile(path,&n);CHECK(C1ASB14_Add(&cod1ScriptedResources.bank,i,p,n));free(p);}
 CHECK(C1ASB14_COUNT==60&&C1ASB14_Ready(&cod1ScriptedResources.bank));cod1ScriptedResources.epoch=77;cod1ScriptedResources.revision=13;
 p=SAReadFile("source-166.clip",&n);CHECK(C1AB14_DecodePair(p,n,&sourceRoot,&sourceBody));CHECK(C1AGM14_Build(sourceRoot,&sourceMetadata));free(p);
 cod1LocoResources.leaf[166].root=sourceRoot;cod1LocoResources.leaf[166].body=sourceBody;cod1LocoResources.leaf[166].metadata=&sourceMetadata;cod1LocoResources.metadata[166]=&sourceMetadata;
}
static void SourceWorld(unsigned animation,unsigned native){C1GARecord*r;C1FaceFrame*f;unsigned i;
 ActorLookReset();EFWorld(2);cod1NativeAnimEnabled=animation;
 for(i=0;i<2;i++){r=cod1GenericActors+i;CHECK(C1AGT14_Clear(cod1GenericDefinitions,r->nodes,C1GA_COUNT,0,0));CHECK(C1AGT14_SetAnim(cod1GenericDefinitions,r->nodes,C1GA_COUNT,166,1,0,1,0));r->nodes[166].phase=.25f;ActorXAnimRetire(i);r->revision++;r->tick=i?1000:950;
  f=cod1FaceFrames+i;f->selected=f->scripted=1;f->open=i!=0;f->tick=r->tick;f->gameFrame=i?11:10;f->frame=i?3:2;}
 cod1LocoResources.root=ActorGenericOrdinal("walk_and_run_loops");cod1LocoResources.transitionRoot=ActorGenericOrdinal("crouch2crouchrun");CHECK(cod1LocoResources.root&&cod1LocoResources.transitionRoot);
 level.time=950;level.previousTime=900;level.framenum=10;
 CHECK(ActorScriptedReady(77)&&ActorGeneralClockActive(cod1GenericActors)&&ActorSourcePoseSelection(cod1GenericActors)==1);
 CHECK(EFQuery(0,native)&&efMatrixValid);memcpy(expectedMatrix,efMatrix,64);ActorFaceTagReset();memset(cod1ActorEyes,0,sizeof(cod1ActorEyes));
 level.time=1000;level.previousTime=950;level.framenum=11;
 gscTestSession=(GscSession*)&queryToken;gscTestId=9;gscTestStopRequested=gscTestCompleted=0;querySelected=1;
 memset(&querySession,0,sizeof(querySession));querySession.session_id=9;querySession.busy=1;querySession.state=GSC_SESSION_RUNNING;querySession.origin_host_ms=950;querySession.last_host_ms=1000;querySession.logical_ms=50;
 memset(&queryFrame,0,sizeof(queryFrame));queryFrame.frame_open=1;queryFrame.frame_generation=3;queryFrame.host_now_ms=50;
 gscFrameCursor.stage=GSC_FRAME_NATIVE;gscFrameCursor.nativeStage=NATIVE_COURSE;gscFrameCursor.sessionId=9;gscFrameCursor.generation=3;
 efExternal=efFaceFences=0;efFault=efFired=efInjectCurrent=efInjectFaceFence=0;efInjectFS=0;
}
static void SourceCheck(unsigned native,int expected){uint64_t world=EFWorldState();GscSpatialNativeResult sentinel;memset(&sentinel,0x6d,sizeof(sentinel));
 CHECK(EFQuery(0,native)==expected);CHECK(EFWorldState()==world&&!cod1ActorLookOperation.readStage);
 if(expected)CHECK(efMatrixValid&&!memcmp(expectedMatrix,efMatrix,64));
 else CHECK(!memcmp(&sentinel,&efReply,sizeof(sentinel))&&!cod1ActorEyes[0].valid);
 sourceCases++;
}
int main(void){const int stages[]={NATIVE_COURSE,NATIVE_CURRENT,NATIVE_EXCLUSIVE};unsigned config,i,k;
 SourceAssets();
 for(config=0;config<3;config++){unsigned animation=config!=0,native=config==2;
  for(i=0;i<3;i++){
   SourceWorld(animation,native);gscFrameCursor.nativeStage=stages[i];SourceCheck(native,QUERY_CONTEXT_CANDIDATE);lateReads+=QUERY_CONTEXT_CANDIDATE;
   SourceWorld(animation,native);gscFrameCursor.nativeStage=stages[i];cod1GenericActors[0].tick=1000;cod1FaceFrames[0].tick=1000;cod1FaceFrames[0].gameFrame=11;cod1FaceFrames[0].frame=3;cod1FaceFrames[0].open=1;SourceCheck(native,1);
  }
  if(QUERY_CONTEXT_CANDIDATE){SourceWorld(animation,native);cod1LocoResources.root=0;CHECK(!ActorGeneralClockActive(cod1GenericActors)&&ActorSourcePoseSelection(cod1GenericActors)==1);SourceCheck(native,1);}
 }
 if(QUERY_CONTEXT_CANDIDATE){
  for(k=0;k<4;k++){SourceWorld(1,1);
   if(k==0)cod1LocoResources.leaf[166].body=NULL;
   if(k==1)cod1LocoResources.busy=77;
   if(k==2)cod1ScriptedResources.busy=77;
   if(k==3)cod1FaceFrames[0].count=1;
   SourceCheck(1,0);cod1LocoResources.leaf[166].body=sourceBody;cod1LocoResources.busy=cod1ScriptedResources.busy=0;
  }
  for(k=6;k<=8;k++){SourceWorld(1,1);efFault=k;efInjectFS='R';CHECK(!EFQuery(0,1)&&efFired&&!cod1ActorEyes[0].valid);callbackRefusals++;sourceCases++;}
 }
 ActorFaceTagReset();SACleanup();C1AGO14_Retire(&cod1GenericSourceOrder);C1AFU14_Free(&efBank);C1ASB14_Free(&cod1ScriptedResources.bank);C1AR14_Free(sourceRoot);C1AB14_Free(sourceBody);
 memset(&cod1GenericUnmountedBank,0,sizeof(cod1GenericUnmountedBank));for(i=0;i<5;i++)C1AR14_Free(saRoots[i]);free(saATR);CHECK(!efLive);
 printf("QUERY_PROVIDER_RESULT source_pose=1 candidate=%d cases=%u late_previous_reads=%u callback_refusals=%u scripted_bank=60 source_clip=166 bones=104 tracked_live=0\n",QUERY_CONTEXT_CANDIDATE,sourceCases,lateReads,callbackRefusals);return 0;
}
