/* Actual context -> Look/GetEye -> resource/sample/head matrix composition.
 * Clock row states are controlled inputs; no synthetic matrix is returned. */
#include "eye_head_face_fixture.inc"
static unsigned queryCases,lateReads,cacheHits,callbackRefusals;
static float expectedMatrix[16],expectedEye[3];
static void QueryWorld(unsigned animation,unsigned native){
 ActorLookReset();EFWorld(2);cod1NativeAnimEnabled=animation;
 level.time=950;level.previousTime=900;level.framenum=10;
 cod1GenericActors[0].tick=950;cod1FaceFrames[0].tick=950;
 CHECK(EFQuery(0,native)&&efMatrixValid);memcpy(expectedMatrix,efMatrix,64);memcpy(expectedEye,efReply.vector,12);
 /* Each phase gets a cold genuine resource path, including real callbacks. */
 ActorFaceTagReset();memset(cod1ActorEyes,0,sizeof(cod1ActorEyes));
 level.time=1000;level.previousTime=950;level.framenum=11;
 gscTestSession=(GscSession*)&queryToken;gscTestId=9;gscTestStopRequested=gscTestCompleted=0;querySelected=1;
 memset(&querySession,0,sizeof(querySession));querySession.session_id=9;querySession.busy=1;querySession.state=GSC_SESSION_RUNNING;
 querySession.origin_host_ms=950;querySession.last_host_ms=1000;querySession.logical_ms=50;
 memset(&queryFrame,0,sizeof(queryFrame));queryFrame.frame_open=1;queryFrame.frame_generation=1;queryFrame.host_now_ms=50;
 gscFrameCursor.stage=GSC_FRAME_NATIVE;gscFrameCursor.nativeStage=NATIVE_TRIGGERS;gscFrameCursor.sessionId=9;gscFrameCursor.generation=1;
 /* A different actor already has a current/prepared row at the same host time. */
 cod1GenericActors[1].tick=1000;cod1FaceFrames[1].tick=1000;cod1FaceFrames[1].open=1;
 efExternal=efFaceFences=0;efFault=efFired=efInjectCurrent=efInjectFaceFence=0;efInjectFS=0;
}
static void QueryCheck(unsigned native,int expected){uint64_t world=EFWorldState();GscSpatialNativeResult sentinel;
 memset(&sentinel,0x6d,sizeof(sentinel));CHECK(EFQuery(0,native)==expected);
 CHECK(EFWorldState()==world&&cod1GenericActors[0].tick==950&&!cod1ActorLookOperation.readStage);
 if(expected){CHECK(efMatrixValid&&efFacts.faceCalls==1&&!memcmp(efMatrix,expectedMatrix,64)&&!memcmp(efReply.vector,expectedEye,12));}
 else CHECK(!memcmp(&efReply,&sentinel,sizeof(sentinel))&&!cod1ActorEyes[0].valid);
 queryCases++;
}
int main(void){
 const int stages[]={NATIVE_COURSE,NATIVE_CURRENT,NATIVE_EXCLUSIVE};unsigned config,i,k;
 EFAssets();
 for(config=0;config<3;config++){
  unsigned animation=config!=0,native=config==2;
  for(i=0;i<3;i++){
   QueryWorld(animation,native);gscFrameCursor.nativeStage=stages[i];QueryCheck(native,QUERY_CONTEXT_CANDIDATE);lateReads+=QUERY_CONTEXT_CANDIDATE;
   /* Prepared/partial current rows use their existing getter and resources. */
   QueryWorld(animation,native);gscFrameCursor.nativeStage=stages[i];cod1GenericActors[0].tick=1000;cod1FaceFrames[0].tick=1000;cod1FaceFrames[0].open=1;
   {uint64_t world=EFWorldState();CHECK(EFQuery(0,native)&&efMatrixValid&&!memcmp(expectedMatrix,efMatrix,64)&&EFWorldState()==world);queryCases++;}
  }
  if(QUERY_CONTEXT_CANDIDATE){
   uint64_t world;float eye[3];
   QueryWorld(animation,native);gscFrameCursor.nativeStage=NATIVE_COURSE;QueryCheck(native,1);memcpy(eye,efReply.vector,12);
   /* Original world-space cache spans phases and tree/placement changes in
    * this tick. Its cold-pose counterpart remains separately authenticated. */
   gscFrameCursor.nativeStage=NATIVE_CURRENT;cod1GenericActors[0].tick=1000;cod1FaceFrames[0].tick=1000;cod1FaceFrames[0].open=1;
   g_entities[MAX_CLIENTS].r.currentOrigin[0]+=23;world=EFWorldState();
   CHECK(EFQuery(0,native)&&!efMatrixValid&&!efFacts.faceCalls&&!memcmp(eye,efReply.vector,12)&&EFWorldState()==world);cacheHits++;queryCases++;
   /* A deliberate cold refresh proves that the resource path sees the moved
    * placement, rather than a hardcoded/cached successful result. */
   memset(cod1ActorEyes,0,sizeof(cod1ActorEyes));CHECK(EFQuery(0,native)&&efMatrixValid&&memcmp(eye,efReply.vector,12));queryCases++;
  }
 }
 for(k=0;k<4;k++){
  QueryWorld(1,1);
  if(k==0)gscFrameCursor.stage=GSC_FRAME_POST;
  if(k==1)queryFrame.frame_open=0;
  if(k==2)cod1FaceFrames[0].open=1;
  if(k==3)cod1FaceFrames[0].count=1;
  QueryCheck(1,0);
 }
 if(QUERY_CONTEXT_CANDIDATE)for(k=6;k<=8;k++){
  QueryWorld(1,1);gscFrameCursor.nativeStage=NATIVE_COURSE;efFault=k;efInjectFS='R';
  {GscSpatialNativeResult sentinel;memset(&sentinel,0x6d,sizeof(sentinel));CHECK(!EFQuery(0,1)&&efFired&&!cod1ActorEyes[0].valid&&!memcmp(&sentinel,&efReply,sizeof(sentinel))&&!cod1ActorLookOperation.readStage);callbackRefusals++;queryCases++;}
 }
 ActorFaceTagReset();SACleanup();C1AGO14_Retire(&cod1GenericSourceOrder);C1AFU14_Free(&efBank);
 memset(&cod1GenericUnmountedBank,0,sizeof(cod1GenericUnmountedBank));for(i=0;i<5;i++)C1AR14_Free(saRoots[i]);free(saATR);CHECK(!efLive);
 printf("QUERY_PROVIDER_RESULT candidate=%d cases=%u late_previous_reads=%u cache_hits=%u callback_refusals=%u original_models=4 original_clips=47 bones=104 tracked_live=0\n",QUERY_CONTEXT_CANDIDATE,queryCases,lateReads,cacheHits,callbackRefusals);return 0;
}
