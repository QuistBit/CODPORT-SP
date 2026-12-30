/* E0569 diagnostic only. At an existing failure, inspect local storage with
 * a current matching allocation. No callback, request or tree mutation. */
static void LookReport567(char stage,const GscEntityRef*ref,const GscActorLookRequest*q,char*error,size_t cap){
 cod1ActorLease_t lease;
 const c1XAnimTree_t*tree;
 const cod1ActorRecord_t*a;
 const C1GARecord*r;
 unsigned index;
 if(!error||!cap||error[0]||!ref||!cod1GenericMapOwner.program||!ActorGoalLease(ref,&lease))return;
 index=lease.actorIndex;if(index>=COD1_ACTOR_CAPACITY)return;
 a=cod1Actors+index;r=cod1GenericActors+index;tree=ActorMapTreeForLease(&lease);
 snprintf(error,cap,"E0569 %c slot=%u.%u row=%u nodes=%u/%u/%u tree=%d/%u/%u peer=%d old=%d actor=%d%d%d dobj=%d mount=%d face=%d native=%d%d graph=%d/%llu tick=%d/%d",
  stage,(unsigned)ref->slot,(unsigned)ref->generation,index,
  q?q->animation[0].ordinal:0,q?q->animation[1].ordinal:0,q?q->animation[2].ordinal:0,
  !!tree,tree?(unsigned)tree->live:0,tree?(unsigned)tree->high:0,!!cod1GenericMapPeer,
  !!(cod1GenericEpoch||cod1GenericReceipt),!!a->alive,!!a->nativeDataInitialized,!!a->dataInitialized,
  !!a->dobj.present,!!a->turretMount.mounted,!!cod1FaceFrames[index].selected,!!cod1NativeAnimEnabled,
  !!cod1NativeDObjEnabled,!!r->used,(unsigned long long)r->revision,r->tick,level.time);
}
