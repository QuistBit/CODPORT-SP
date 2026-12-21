/* A spawned Actor owns its factory receipt independently of its spawner.
 * A running scripted animation also owns a heap record and a parent edge.
 * Retire them in that order, after the VM has delivered the real death. */
static int FactoryRetireEdge(const GscEntityRef *child,const GscEntityRef *parent){
 uint32_t cursor,steps=0;
 int found=0;
 if(!parent->epoch||parent->slot>=MAX_GENTITIES||child->slot>=MAX_GENTITIES||
    child->slot==parent->slot||cod1EntityLinkHeads[child->slot]||
    !EntityLinkSame(parent,cod1EntityLinkParents+parent->slot))return 0;
 cursor=cod1EntityLinkHeads[parent->slot];
 while(cursor){
  const C1EntityLink *edge;
  if(cursor>MAX_GENTITIES||++steps>MAX_GENTITIES)return 0;
  edge=cod1EntityLinks+cursor-1;
  if(edge->owner.slot!=cursor-1||!EntityLinkSame(&edge->parent,parent))return 0;
  if(cursor==child->slot+1){
   if(found||!EntityLinkSame(child,&edge->owner))return 0;
   found=1;
  }
  cursor=edge->next;
 }
 return found;
}
static int FactoryRetireCandidate(const GscEntityRef *ref,cod1ActorLease_t *lease){
 return ActorGoalLease(ref,lease)&&cod1Actors[lease->actorIndex].spawnCompletion.operation!=0;
}
static int FactoryRetireEntry(const GscEntityRef *ref,const cod1ActorLease_t *l){
 const cod1ActorRecord_t *a;
 const cod1ActorScriptedAux_t *aux;
 const C1NormalRecord *record;
 const C1GARecord *graph;
 unsigned i;
 if(!DeleteTransactionTopology(ref,l)||!RuntimeActorDeleteIdle()||
    cod1EntityLinkBusy||cod1NormalOperation.busy||cod1NormalUpdate.busy||actorStop.busy||
    cod1ControllerOperation.busy||cod1ControllerAnimation.busy||cod1FaceFrameOperation||
    cod1MapTrees.poseBusy||cod1MapTrees.moving||cod1MapTrees.closing)return 0;
 i=l->actorIndex;a=cod1Actors+i;aux=&a->scriptedAux;
 graph=cod1GenericActors+i;record=cod1NormalRecords[i];
 if(!cod1GenericMapOwner.program||a->spawnCompletion.program!=cod1GenericMapOwner.program||
    !ActorFactoryCompletedTarget(l,graph->runtime,graph->catalog)||
    !a->alive||!a->spatial.linked||!g_entities[ref->slot].r.linked||!a->dobj.present||
    a->motion.active||a->motion.busy||a->pathPlanning||a->turretMount.mounted||
    a->turretMount.requestedGun.epoch||a->turretMount.occupiedGun.epoch||
    a->scriptedController.invalid||a->scriptedController.actorSerial!=l->serial||
    a->scriptedController.currentSource!=4||!a->scriptedController.selectionSerial||
    a->scriptedController.runtime!=graph->runtime||a->scriptedController.catalog!=graph->catalog||
    !graph->nodes||!graph->notify||cod1MapTrees.deferred[i].used||
    !ActorMapTreeForLease(l)||!cod1ActorXAnim[i].identity)return 0;
 return aux->actorSerial==l->serial&&aux->revision&&aux->revision<UINT64_MAX-1&&
    aux->prefix==FRESH_PREFIX_UNUSED&&aux->record==FRESH_AUX_OWNED&&
    aux->link==FRESH_LINK_ATTACHED&&EntityLinkScripted(a)&&
    record&&record->present&&record->revision&&!memcmp(&record->lease,l,sizeof(*l))&&
    record->runtime==graph->runtime&&record->catalog==graph->catalog&&
    record->resources==cod1ScriptedResources.revision&&
    record->mapSelection==a->scriptedController.selectionSerial&&
    record->mapIdentity==cod1ActorXAnim[i].identity&&
    EntityLinkSame(&record->parent,&cod1EntityLinks[ref->slot].parent)&&
    FactoryRetireEdge(ref,&record->parent);
}
static int FactoryRetireAdmit(const GscEntityRef *ref,const cod1ActorLease_t *l,cod1ActorDeleteReceipt_t *out){
 const C1NormalRecord *record;
 if(!cod1EntityDeleteBusy||!FactoryRetireEntry(ref,l))return 0;
 record=cod1NormalRecords[l->actorIndex];
 memset(out,0,sizeof(*out));
 out->entity=*ref;out->lease=*l;out->epoch=ref->epoch;
 out->receipt=cod1Actors[l->actorIndex].spawnCompletion.operation;
 out->transaction=record->revision;out->row=record->parent.slot;
 return 1;
}
static int FactoryRetireCurrent(const cod1ActorDeleteReceipt_t *r){
 cod1ActorDeleteReceipt_t live;
 return FactoryRetireAdmit(&r->entity,&r->lease,&live)&&!memcmp(&live,r,sizeof(live));
}
static int FactoryRetireQuiesce(const GscEntityRef *ref,const cod1ActorLease_t *l,
                                int(*current)(void*),void *context){
 cod1ActorScriptedAux_t *aux;
 if(!current||current(context)!=1||!FactoryRetireEntry(ref,l))return 0;
 aux=&cod1Actors[l->actorIndex].scriptedAux;
 /* No callback between the last check and the two owner releases.
  * The generic free fence takes its before-image after the unlink. */
 ActorNormalReleaseOwned(l->actorIndex,aux);
 return EntityLinkDetach(ref,1)&&!EntityLinkOwner(ref)&&!cod1NormalRecords[l->actorIndex]&&
        aux->link==FRESH_LINK_UNATTACHED&&aux->record==FRESH_AUX_EMPTY;
}
static int FactoryRetireCommit(const cod1ActorDeleteReceipt_t *r){
 unsigned i=r->lease.actorIndex;
 return cod1EntityDeleteBusy&&r->epoch==cod1EntityEpoch&&r->transaction&&r->receipt&&
    G_Cod1EntityDeleteRetiredIdentity(&r->entity,&r->lease)&&
    !EntityLinkOwner(&r->entity)&&!cod1NormalRecords[i]&&!cod1GenericActors[i].used&&
    !cod1ActorXAnim[i].identity;
}
static void FactoryRetireFail(const cod1ActorDeleteReceipt_t *r){(void)r;}
static const cod1ActorDeleteOwnerHooks_t factoryRetireHooks={
 FactoryRetireCandidate,FactoryRetireAdmit,FactoryRetireCurrent,FactoryRetireCurrent,
 FactoryRetireCommit,FactoryRetireFail
};
