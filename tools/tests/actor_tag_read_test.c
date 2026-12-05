/* Typed Look Core over the retained real original-resource Face composition.
 * Session receipt is authored here; no VM/ENGINE clock owner is fabricated. */
#include "eye_head_face_fixture.inc"
#include "tag_phase_setup.inc"
#include <float.h>
#include "tag_read_core.inc"
static GscActorLookRequest tagRequest;
static GscActorLookReply tagReply;
static unsigned tagCases,tagAction,tagFired,tagProtected;
static int TagCurrent(void*ctx){
 if(cod1ActorLookOperation.readStage){
  CHECK(ActorLookPrivate(cod1ActorLookOperation.readStage,cod1ActorLookOperation.readBytes));++tagProtected;
 }
 if(tagAction&&!tagFired&&efMatrixValid){
  tagFired=1;
  if(tagAction==1)tagRequest.tag[0]^=1;
  else if(tagAction==2)g_entities[tagRequest.entity.slot].health++;
  else if(tagAction==3){GscActorLookReply reply,before;memset(&reply,0x6a,sizeof(reply));before=reply;
   CHECK(!ActorLookInvokeCore(NULL,&tagRequest,&reply,saError,sizeof(saError),TagCurrent,NULL,0)&&!memcmp(&reply,&before,sizeof(reply)));
  }else if(tagAction==4)c1TestReadPhase.generation++;
  else CHECK(0);
 }
 return EFCurrent(ctx);
}
static int TagQuery(unsigned method,const char*name,int native){int ok;
 memset(&tagRequest,0,sizeof(tagRequest));tagRequest.entity=cod1Actors[0].owner;
 tagRequest.runtime_identity=71;tagRequest.catalog_identity=73;tagRequest.precision_bits=53;
 tagRequest.now_ms=level.time;tagRequest.method=method;strcpy(tagRequest.tag,name);
 efRequest.receiver=tagRequest.entity;cod1NativeDObjEnabled=native;efMatrixValid=0;
 memset(&tagReply,0x6d,sizeof(tagReply));
 ok=ActorLookInvokeCore(NULL,&tagRequest,&tagReply,saError,sizeof(saError),TagCurrent,NULL,0);
 CHECK(!efFile&&!cod1FaceTagOperation&&!cod1FaceTagBusy&&!cod1ActorLookOperation.busy&&!cod1ActorLookOperation.readStage&&!cod1ActorLookOperation.readBytes);
 if(!ok){GscActorLookReply before;memset(&before,0x6d,sizeof(before));CHECK(!memcmp(&before,&tagReply,sizeof(before)));}
 return ok;
}
static void TagWorld(unsigned animation){tagAction=tagFired=tagProtected=0;preWorld(animation);}
int main(void){
 unsigned animation,native,method,index,name,fault;const char*names[]={"TAG_EYE","BIP01 HEAD"};
 const unsigned methods[]={GSC_ACTOR_LOOK_TAG_ORIGIN,GSC_ACTOR_LOOK_TAG_ANGLES};
 float matrix[16],angles[3];GscActorLookReply expected;uint64_t before;unsigned int cw,after;
 EFAssets();
 for(animation=0;animation<2;animation++)for(native=0;native<2;native++){
  if(!animation&&native)continue;
  for(index=0;index<2;index++)for(name=0;name<2;name++){
   method=methods[index];
   TagWorld(animation);CHECK(TagQuery(method,names[name],native)&&efMatrixValid);expected=tagReply;memcpy(matrix,efMatrix,64);
   if(method==GSC_ACTOR_LOOK_TAG_ANGLES){CHECK(C1AT14_MatrixAngles(matrix,angles)&&!memcmp(angles,tagReply.vector_bits,12));}
   else CHECK(!memcmp(matrix+12,tagReply.vector_bits,12));
   preEnter();before=EFWorldState();_controlfp_s(&cw,0,0);
   CHECK(TagQuery(method,names[name],native)&&tagProtected&&efMatrixValid&&!memcmp(&expected,&tagReply,sizeof(expected))&&!memcmp(matrix,efMatrix,64));
   _controlfp_s(&after,0,0);CHECK(cw==after&&EFWorldState()==before&&level.time==1000&&cod1GenericActors[0].tick==950&&cod1FaceFrames[0].tick==950);tagCases++;
  }
  /* Even at the same live read phase the public World has no receipt. */
  {float origin[3],a[3],sentinel[3];TagWorld(animation);preEnter();memset(origin,0x6a,12);memcpy(a,origin,12);memcpy(sentinel,origin,12);
   CHECK(!G_Cod1ActorFaceTagWorld(&cod1Actors[0].owner,"TAG_EYE",1000,origin,a,EFCurrent,NULL)&&!memcmp(origin,sentinel,12)&&!memcmp(a,sentinel,12));tagCases++;}
 }
 for(index=0;index<2;index++){
  method=methods[index];
  for(fault=1;fault<=8;fault++){
   C1GANotifyState*notify;TagWorld(1);preEnter();notify=cod1GenericActors[0].notify;efFault=fault;efInjectFS='R';
   CHECK(!TagQuery(method,"TAG_EYE",1)&&efFired&&tagProtected);if(fault==5)cod1GenericActors[0].notify=notify;tagCases++;
  }
  for(fault=1;fault<=4;fault++){TagWorld(1);preEnter();tagAction=fault;CHECK(!TagQuery(method,"TAG_EYE",1)&&tagFired&&tagProtected);tagCases++;}
  TagWorld(1);preEnter();c1TestReadLive=0;CHECK(!TagQuery(method,"TAG_EYE",1)&&!efMatrixValid);tagCases++;
  TagWorld(1);preEnter();CHECK(!TagQuery(method,"NO_SUCH_ORIGINAL_TAG",1)&&tagProtected);tagCases++;
  TagWorld(1);preEnter();cod1FaceFrames[0].open=1;CHECK(!TagQuery(method,"TAG_EYE",1));tagCases++;
 }
 ActorFaceTagReset();SACleanup();C1AGO14_Retire(&cod1GenericSourceOrder);C1AFU14_Free(&efBank);
 memset(&cod1GenericUnmountedBank,0,sizeof(cod1GenericUnmountedBank));for(native=0;native<5;native++)C1AR14_Free(saRoots[native]);free(saATR);CHECK(!efLive);
 printf("TAG_READ_RESULT cases=%u typed_core=1 host_now=1000 tree_tick=950 output_atomic=1 tracked_live=0\n",tagCases);return 0;
}
