/* Actual head getter -> Face/Unmounted -> original resources -> sampling and
 * DObj matrices. Clock selection, map/FS/current/initialization are fixtures. */
#include "eye_head_face_fixture.inc"
static unsigned headCases;
static void headWorld(void){ActorLookReset();EFWorld(1);}
/* Additional owner-zero pose. Do not mix the named tag with the actor getter. */
static void checkEyeSources(void){
 static const uint32_t tagBits[3]={UINT32_C(1119615803),UINT32_C(3252733800),UINT32_C(1116773586)};
 float tag[16],head[16],firstTag[16],firstHead[16];unsigned backend;uint64_t state;
 for(backend=0;backend<2;++backend){
  GscEntityRef ref,saved;C1ALCall call;float world[3],angles[3];
  headWorld();cod1NativeDObjEnabled=backend;
  CHECK(cod1NativeAnimEnabled&&!strcmp(cod1GenericNames[2041].name,"stand_aim_look_left_90"));
  CHECK(SAInvoke(0,2041,1)&&SAOriginalAcquire(cod1GenericActors));
  ref=cod1Actors[0].owner;state=EFWorldState();
  CHECK(!cod1ActorEyes[0].valid&&EFQuery(0,(int)backend)&&efMatrixValid&&efFacts.faceCalls==1);
  CHECK(EFProductionFaceMatrix(&ref,"BIP01 HEAD",level.time,head,EFCurrent,NULL));
  CHECK(!memcmp(efMatrix,head,sizeof(head))&&!memcmp(efReply.vector,head+12,12));
  CHECK(EFProductionFaceMatrix(&ref,"TAG_EYE",level.time,tag,EFCurrent,NULL));
  CHECK(cod1FaceTagResources&&C1AT14_Find(cod1FaceTagResources->full->assembly,"TAG_EYE")==77);
  CHECK(!memcmp(tag+12,tagBits,sizeof(tagBits))&&memcmp(tag+12,head+12,12));
  saved=ref;
  CHECK(ActorLookBegin(&call,&ref,level.time,&ref,sizeof(ref),&saved,EFCurrent,NULL));
  CHECK(ActorLookPreparePose(&call)&&ActorLookTagWorld(&call,"TAG_EYE",world,angles)&&ActorLookFence(&call));
  CHECK(!memcmp(world,tag+12,12));
  cod1ActorLookOperation.busy=0;
  CHECK(EFQuery(0,(int)backend)&&!efMatrixValid&&!efFacts.faceCalls&&!memcmp(efReply.vector,head+12,12));
  CHECK(EFWorldState()==state);
  if(!backend){memcpy(firstTag,tag,sizeof(tag));memcpy(firstHead,head,sizeof(head));}
  else CHECK(!memcmp(firstTag,tag,sizeof(tag))&&!memcmp(firstHead,head,sizeof(head)));
 }
 puts("EYE_SOURCE_PAIR backends=2 ordinal=2041 direct_tag=77 head_cold=2 head_warm=2 tag_world=2");
}
int main(void){
 float matrix[16],eye[3],newEye[3];GscSpatialNativeResult reply;uint64_t world;unsigned native,animation;
 EFAssets();
 for(animation=0;animation<2;animation++)for(native=0;native<2;native++){
  if(!animation&&native)continue; /* Production enables native DObj only with native AnimTree. */
  headWorld();cod1NativeAnimEnabled=animation;world=EFWorldState();CHECK(EFQuery(0,(int)native)&&efMatrixValid&&efFacts.faceCalls==1);
  CHECK(!memcmp(efReply.vector,efMatrix+12,12)&&EFWorldState()==world);headCases++;
  memcpy(matrix,efMatrix,64);reply=efReply;memcpy(eye,reply.vector,12);
  memset(cod1ActorEyes,0,sizeof(cod1ActorEyes));
  /* Compare compatibility AnimTree against native AnimTree using the dense
   * DObj builder; native DObj itself has an explicit native-AnimTree dependency. */
  if(!animation)cod1NativeAnimEnabled=1;
  CHECK(EFQuery(0,animation?!native:0)&&efMatrixValid&&!memcmp(matrix,efMatrix,64)&&!memcmp(&reply,&efReply,sizeof(reply)));
  cod1NativeAnimEnabled=animation;headCases++;
  /* The original eye cache is world-space and deliberately persists within
   * this GAME tick, even if placement or the current numeric tree changes. */
  g_entities[MAX_CLIENTS].r.currentOrigin[0]+=23;
  CHECK(SAInvoke(0,saTargets[2],.75f));world=EFWorldState();
  CHECK(EFQuery(0,(int)native)&&!efMatrixValid&&!efFacts.faceCalls&&!memcmp(eye,efReply.vector,12)&&EFWorldState()==world);headCases++;
  /* This fixture explicitly prepares the next tick; it does not run GAME's
   * real animation owner or claim pre-animation admission. */
  level.time+=50;cod1GenericActors[0].tick=level.time;cod1FaceFrames[0].tick=level.time;
  CHECK(EFQuery(0,(int)native)&&efMatrixValid&&efFacts.faceCalls==1&&memcmp(eye,efReply.vector,12));headCases++;
  memcpy(newEye,efReply.vector,12);ActorLookReset();
  CHECK(EFQuery(0,(int)native)&&efFacts.faceCalls==1&&!memcmp(newEye,efReply.vector,12));headCases++;
 }
 /* A cold head read has real resource callbacks and final owner fences. */
 headWorld();efFault=2;efInjectFS='R';CHECK(!EFQuery(0,1)&&efFired&&!cod1ActorEyes[0].valid);headCases++;
 headWorld();efFault=6;efInjectCurrent=2;CHECK(!EFQuery(0,1)&&efFired&&!cod1ActorEyes[0].valid);headCases++;
 checkEyeSources();
 ActorFaceTagReset();SACleanup();C1AGO14_Retire(&cod1GenericSourceOrder);C1AFU14_Free(&efBank);
 memset(&cod1GenericUnmountedBank,0,sizeof(cod1GenericUnmountedBank));
 for(native=0;native<5;native++)C1AR14_Free(saRoots[native]);free(saATR);CHECK(!efLive);
 printf("EYE_HEAD_RESOURCE_RESULT cases=%u original_models=4 original_clips=47 bones=104 tracked_live=0\n",headCases);return 0;
}
