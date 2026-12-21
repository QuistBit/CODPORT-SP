#include "../../qcommon/cod1_actor_source_channels14.h"
/* Same reachable current graph and ordinary sampling kernel as wire26.
 * Resources remain borrowed from the map bank, fenced by revision. */
#include "../../qcommon/cod1_actor_prone_pose_apply14.h"
static uint64_t ActorSourceTagRevision(uint64_t epoch){return ActorLocomotionReady(epoch)?cod1LocoResources.revision:0;}
static int ActorSourceTagChannels(C1FActorTagCall*c,C1FActorTagResource*r,const c1DObjBonePlan_t *plan,
 const float controller[6],c1ab14Accumulator_t*out,unsigned*bones){
 c1asp14Packet_t packet;c1asp14Decoded_t decoded;c1ast14Bank_t bank;unsigned i;int partial=0;
 if(!c||!r||!out||!bones||!c->sourcePose||!ActorFaceTagFence(c)||
    !ActorSourcePoseCollect(&c->genericBefore,&packet,&decoded))return 0;
 memset(&bank,0,sizeof(bank));bank.bones=r->full->assembly->topology.boneCount;bank.count=decoded.leaves;
 if(r->sourceRevision!=c->sourceRevision){memset(r->sourceMapped,0,sizeof(r->sourceMapped));r->sourceRevision=c->sourceRevision;}
 for(i=0;i<decoded.leaves;i++){
  unsigned id=decoded.resource[i],source=c1asp14Source[id];const c1ab14Clip_t*clip=c->sourcePose==2?ActorSightClip(c,source):ActorLocomotionBody(source);
  if(!clip||strcmp(cod1GenericNames[source].name,c1asp14Name[id]))return 0;
  if(!r->sourceMapped[id]){
   unsigned char map[128]={0};int binding=C1ASC14_Map(r->full,clip,map);
   if(!binding||!ActorFaceTagFence(c))return 0;
   memcpy(r->sourceMap[id],map,128);r->sourceMapped[id]=(unsigned char)binding;
  }
  partial|=r->sourceMapped[id]==C1ASC14_PARTIAL;
  bank.clip[i]=clip;memcpy(bank.map[i],r->sourceMap[id],128);
 }
 if(!ActorFaceTagFence(c))return 0;
 if(plan){
  if(!decoded.leaves)memset(out,0,plan->count*sizeof(*out));
  else if(!C1AST14_SampleBonesMode(&bank,decoded.node,decoded.count,plan->lane,plan->count,out,128,partial))return 0;
  if(!C1APP14_Root(r->full,controller,plan->lane[0]?out+plan->lane[0]-1:NULL))return 0;
 }else{
  if(!decoded.leaves)memset(out,0,bank.bones*sizeof(*out));
  else if(!C1ASC14_Sample(&bank,decoded.node,decoded.count,out,128,partial))return 0;
  if(!ActorPronePosePacket(&c->actorBefore,c->now,packet.controller)||!C1APP14_Apply(r->full,packet.controller,out,bank.bones))return 0;
 }
 if(!ActorFaceTagFence(c))return 0;*bones=bank.bones;return 1;
}
static int ActorMapSightUpdate(void);
static int ActorMapSightPose(C1FActorTagCall*,C1FActorTagResource*,c1ab14Accumulator_t*,unsigned*);
static int ActorSourceTagSample(C1FActorTagCall*c,C1FActorTagResource*r,c1ab14Accumulator_t*out,unsigned*bones){
 if(c&&(c->sourcePose==3||(c->sourcePose==2&&ActorMapSightUpdate())))return ActorMapSightPose(c,r,out,bones);
 return ActorSourceTagChannels(c,r,NULL,NULL,out,bones);
}
