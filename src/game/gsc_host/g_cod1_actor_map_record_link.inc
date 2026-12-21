/* The record updates GAME coordinates first. Spatial queries require the
 * very same transform in the linked ENGINE slot. Only the server may
 * publish the new bounds and link count. It must keep the original model,
 * shared entity, actor allocation and immutable request. */
static int ActorMapRecordLink(C1ControllerOperation*o,int changed){
 cod1ActorRecord_t*a;
 const gentity_t*e;
 unsigned i,k;
 if(!o||o!=&cod1ControllerOperation||o->kind!=C1CTRL_UPDATE||!o->map.bank.program||
    !ActorControllerCurrent(o)||!o->recordPointerBefore||o->recordBefore.updated!=o->now||
    o->expected||cod1FaceFrameOperation||cod1GenericOperation.busy||cod1NormalUpdate.busy||
    cod1ControllerProviderGate.parent||cod1ControllerProviderGate.pending)return 0;
 i=o->lease.actorIndex;a=cod1Actors+i;e=g_entities+o->lease.entity.slot;
 if(!a->spatial.linked||a->spatial.busy||!a->dobj.present||a->motion.model||
    !a->dobj.summary.topologySerial||a->nativeData.entity.nativeContents!=COD1_SPATIAL_ACTOR_CONTENTS||
    e->r.linkcount<=0||!e->r.linked||e->r.bmodel||e->client||e->r.contents||e->s.solid||
    !(e->r.svFlags&SVF_NOCLIENT)||(e->r.svFlags&(SVF_BOT|SVF_CASTAI))||
    !VectorCompare(e->r.currentOrigin,a->nativeData.entity.origin)||
    !VectorCompare(e->r.currentAngles,a->nativeData.entity.angles)||
    !VectorCompare(e->r.mins,a->nativeData.entity.mins)||
    !VectorCompare(e->r.maxs,a->nativeData.entity.maxs))return 0;
 if(a->teleportLinkCount&&e->r.linkcount==a->teleportLinkCount)changed=1;
 if(changed){
  if(e->r.linkcount==INT_MAX||!MotionLink(&o->lease)||
     !ActorControllerIdentity(o)||!ActorControllerSnapshotStable(o)||
     !R242ExactATRBytesEqual(a,o->before,sizeof(*a))||
     !e->r.linked||e->r.linkcount!=o->entity->r.linkcount+1)return 0;
  ++o->entity->r.linkcount;
 }
 for(k=0;k<3;k++){
  float low=o->entity->r.currentOrigin[k]+o->entity->r.mins[k];
  float high=o->entity->r.currentOrigin[k]+o->entity->r.maxs[k];
  low-=1;high+=1;
  if(e->r.absmin[k]!=low||e->r.absmax[k]!=high||!(low<=high))return 0;
  if(changed){o->entity->r.absmin[k]=low;o->entity->r.absmax[k]=high;}
 }
 return !memcmp(o->entity,e,sizeof(*e))&&ActorControllerCurrent(o);
}
