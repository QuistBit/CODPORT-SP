/* Real committed-tree read authority and actual resource-backed head query.
 * Session receipt is a fixture here; the separate getter test runs its actual
 * production validator, and real GAME replay covers their live composition. */
#include "eye_head_face_fixture.inc"
static unsigned preCases;
static void preWorld(unsigned animation){
 ActorLookReset();EFWorld(1);cod1NativeAnimEnabled=animation;
 level.time=950;cod1GenericActors[0].tick=950;cod1FaceFrames[0].tick=950;
 level.previousTime=900;level.framenum=10;c1TestReadLive=0;
 memset(&c1TestReadPhase,0,sizeof(c1TestReadPhase));
 c1TestReadPhase.instance=&c1TestReadLive;c1TestReadPhase.epoch=77;c1TestReadPhase.session=9;c1TestReadPhase.generation=1;
 c1TestReadPhase.origin=950;c1TestReadPhase.now=1000;c1TestReadPhase.previousTime=950;c1TestReadPhase.gameFrame=11;c1TestReadPhase.logical=50;
}
static void preEnter(void){memset(cod1ActorEyes,0,sizeof(cod1ActorEyes));level.time=1000;level.previousTime=950;level.framenum=11;c1TestReadLive=1;}
int main(void){
 unsigned animation,native,fault;float expected[16];uint64_t before;C1ActorPoseRead read;
 EFAssets();
 for(animation=0;animation<2;animation++)for(native=0;native<2;native++){
  if(!animation&&native)continue;
  preWorld(animation);CHECK(EFQuery(0,native)&&efMatrixValid);memcpy(expected,efMatrix,64);
  preEnter();before=EFWorldState();CHECK(EFQuery(0,native)&&efMatrixValid&&!memcmp(expected,efMatrix,64));
  CHECK(cod1GenericActors[0].tick==950&&cod1FaceFrames[0].tick==950&&EFWorldState()==before&&cod1ActorEyes[0].tick==1000);preCases++;
  memset(cod1ActorEyes,0,sizeof(cod1ActorEyes));CHECK(ActorPoseReadBegin(&cod1Actors[0].owner,1000,&read));
  CHECK(!ActorPoseReadAllowed(cod1GenericActors,1000,NULL)&&ActorPoseReadAllowed(cod1GenericActors,1000,&read));preCases++;
  /* The public current-tick matrix does not inherit the private receipt. */
  {float out[16];memset(out,0x6a,sizeof(out));CHECK(!G_Cod1ActorFaceTagMatrix(&cod1Actors[0].owner,"BIP01 HEAD",1000,out,EFCurrent,NULL));for(fault=0;fault<sizeof(out);fault++)CHECK(((unsigned char*)out)[fault]==0x6a);}preCases++;
 }
 for(fault=1;fault<=8;fault++){
  preWorld(1);preEnter();
  switch(fault){case 1:c1TestReadLive=0;break;case 2:cod1FaceFrames[0].open=1;break;case 3:cod1FaceFrames[0].count=1;break;case 4:cod1FaceFrames[0].poisoned=1;break;case 5:cod1GenericActors[0].tick=900;break;case 6:cod1FaceFrames[0].tick=900;break;case 7:cod1FaceFrames[0].identity++;break;case 8:cod1FaceFrames[0].frame=9;break;}
  CHECK(!EFQuery(0,1)&&!cod1ActorEyes[0].valid&&!cod1ActorLookOperation.readStage);preCases++;
 }
 for(fault=1;fault<=8;fault++){
  C1GANotifyState*notify;
  preWorld(1);preEnter();efFault=fault;
  notify=cod1GenericActors[0].notify;
  if(fault==1)efInjectCurrent=2;else efInjectFS='R';
  CHECK(!EFQuery(0,1)&&efFired&&!cod1ActorEyes[0].valid&&!cod1ActorLookOperation.readStage);preCases++;
  if(fault==5)cod1GenericActors[0].notify=notify;
 }
 /* Scripted cadence/owner certification is real; its different numeric bank
  * is not fabricated by this non-scripted original-resource fixture. */
 preWorld(1);preEnter();cod1FaceFrames[0].scripted=1;cod1FaceFrames[0].gameFrame=10;
 CHECK(ActorPoseReadBegin(&cod1Actors[0].owner,1000,&read));cod1FaceFrames[0].gameFrame=9;
 CHECK(!ActorPoseReadAllowed(cod1GenericActors,1000,&read));preCases++;
 ActorFaceTagReset();SACleanup();C1AGO14_Retire(&cod1GenericSourceOrder);C1AFU14_Free(&efBank);
 memset(&cod1GenericUnmountedBank,0,sizeof(cod1GenericUnmountedBank));for(native=0;native<5;native++)C1AR14_Free(saRoots[native]);free(saATR);CHECK(!efLive);
 printf("EYE_PREPHASE_RESULT cases=%u host_now=1000 tree_tick=950 unchanged_numeric_tree=1 tracked_live=0\n",preCases);return 0;
}
