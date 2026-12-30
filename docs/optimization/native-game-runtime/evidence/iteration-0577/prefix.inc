/* Before queueing state 9 the original command does not construct a record
 * or start the clip. Verify the selected leaf and current actor in place.
 * Replacement still requires the separate previous-record edit. */
extern GscActorCatalogView G_Cod1MapPrefixView(const cod1ActorBankOwner_t*,
 const GscActorScriptedPrefixHost*,const GscActorScriptedPrefixRequest*,int(*)(void*),void*,int,uint64_t);
typedef struct {
 cod1ActorBankOwner_t bank;GscActorCatalogView view;
 C1MapClipRead clips[2];c1XAnimTree_t tree;
 uint64_t generation,peer,loco;int frame;
} C1MapPrefix;
static int ActorMapPrefixCurrent(FreshPrefixCall*c,const GscActorScriptedPrefixRequest*input,
 int(*current)(void*),void*ctx,C1MapPrefix*m,int finish){
 const cod1ActorLease_t*l=&c->lease;
 const unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1ActorScriptedAux_t*aux=&a->scriptedAux;
 const C1GARecord*r=cod1GenericActors+i;
 const c1XAnimTree_t*t;
 const GscActorScriptedPrefixRequest*q=&c->request;
 GscAnimationLengthRequest args[2];
 GscActorCatalogView view;
 cod1ActorLease_t after;
 if(freshOperation.cancelled||!freshOperation.busy||freshOperation.stage!=c||
    !cod1EntityActive||!cod1EntityReady||level.spawning||level.restarted||
    memcmp(q,input,sizeof(*q))||q->now_ms!=level.time||m->frame!=level.framenum||
    !ActorGoalLease(&q->entity,&after)||memcmp(l,&after,sizeof(after))||
    !ActorInheritedCertificate(&after.entity,after.serial)||!ActorCriticalReady(&after)||
    cod1ActorCriticalBusy||cod1GenericOperation.busy||cod1GenericOperation.cancelled||
    cod1TurretAnimationOperation.busy||cod1ActorLookOperation.busy||cod1FaceFrameOperation||
    cod1NormalOperation.busy||cod1NormalUpdate.busy||cod1NormalRecords[i]||
    cod1NativeAnimEnabled||cod1NativeDObjEnabled||
    cod1MapTrees.poseBusy||cod1MapTrees.closing||cod1MapTrees.moving||cod1MapTrees.deferred[i].used||
    cod1MapReview||cod1DisplacedReview||!G_Cod1ActorReserveSettled()||
    c->epoch!=cod1EntityEpoch||!G_Cod1ActorPlacedMapDataCurrent(&m->bank,C1GA_COUNT-1)||
    !C1AGO14_Matches(&cod1GenericSourceOrder,C1GA_COUNT,m->bank.epoch,m->bank.program)||
    !m->generation||m->generation!=cod1MapTrees.generation||m->peer!=cod1GenericMapPeer||
    m->loco!=cod1LocoResources.revision||c->lookRevision!=cod1GenericLookRevision||
    c->faceRevision!=cod1FaceResources.revision||c->scriptedRevision!=cod1ScriptedResources.revision||
    memcmp(a,&c->actor,sizeof(*a))||memcmp(g_entities+l->entity.slot,&c->entity,sizeof(c->entity))||
    c->entity.health<=0||a->turretMount.mounted||a->modelBusy||a->modelMethodBusy||a->dobj.busy||
    a->spatial.busy||!ActorMapLookModel(l,a)||aux->actorSerial!=l->serial||
    !aux->revision||aux->revision==UINT64_MAX||aux->record!=FRESH_AUX_EMPTY||
    aux->link!=FRESH_LINK_UNATTACHED||aux->prefix!=FRESH_PREFIX_UNUSED||
    !r->used||r->detachedMG||r->runtime!=q->runtime_identity||r->catalog!=q->catalog_identity||
    memcmp(&r->lease,l,sizeof(*l))||!ActorGenericReadOwnerCurrent(r,&c->ownerHeader,c->treeIdentity)||
    c->treeIdentity!=cod1ActorXAnim[i].identity||!ActorReserveProjection(r)||
    !r->revision||r->revision!=cod1MapTrees.projection[i].record||
    !(t=ActorMapTreeForLease(l))||!t->revision||t->revision!=cod1MapTrees.projection[i].tree||
    memcmp(t,&m->tree,sizeof(*t)))return 0;
 if(a->spawnCompletion.operation){
  if(a->spawnCompletion.program!=m->bank.program||!c->dynamic||
     !ActorFactoryCompletedTarget(&after,r->runtime,r->catalog)||a->scriptedController.invalid||
     a->scriptedController.actorSerial!=l->serial||a->scriptedController.runtime!=r->runtime||
     a->scriptedController.catalog!=r->catalog)return 0;
 }else if(c->dynamic||!FreshBootstrapTarget(&after))return 0;
 view=G_Cod1MapPrefixView(&m->bank,&freshPrefixHost,input,current,ctx,!finish,l->serial);
 if(!view.source||view.declared!=C1GA_COUNT-1||!view.definition||!view.nodes||
    view.instance!=r->runtime||view.space!=r->catalog||
    (finish&&!ActorMapSameView(&m->view,&view)))return 0;
 if(!finish)m->view=view;
 args[0]=q->animation;args[1]=q->root;
 return ActorMapReadList(args,q->root_present?2:1,&view,t,m->bank.epoch,m->clips,finish);
}
static int ActorMapPrefixCheck(FreshPrefixCall*c,const GscActorScriptedPrefixRequest*input,
 int(*current)(void*),void*ctx){
 const GscActorScriptedPrefixRequest*q=&c->request;
 C1MapPrefix m={0};
 int ok;unsigned n;
 if(!q->runtime_identity||!q->catalog_identity||q->now_ms<0||q->argc<4||q->argc>6||
    q->root_present!=(q->argc==6)||!memchr(q->notify,0,sizeof(q->notify))||
    !q->animation.ordinal||(q->animation.flags&GSC_ANIMATION_NODE_BRANCH)||
    !G_Cod1ActorPlacedMapDataCurrent(&cod1GenericMapOwner,C1GA_COUNT-1)||
    !ActorGenericBinding(&q->animation,q->runtime_identity)||
    (q->root_present&&!ActorGenericBinding(&q->root,q->runtime_identity)))return 0;
 for(n=0;n<3;n++)if(!isfinite(ActorFloatFromBits(q->origin_bits[n]))||
    !isfinite(ActorFloatFromBits(q->angles_bits[n])))return 0;
 m.bank=cod1GenericMapOwner;m.frame=level.framenum;m.peer=cod1GenericMapPeer;
 m.generation=cod1MapTrees.generation;m.loco=cod1LocoResources.revision;
 m.tree=cod1ActorXAnim[c->lease.actorIndex].tree;
 if(!ActorMapPrefixCurrent(c,input,current,ctx,&m,0))return 0;
 cod1GenericOperation.busy=1;
 ok=current(ctx)==1&&!cod1GenericOperation.cancelled;
 cod1GenericOperation.busy=0;
 return ok&&ActorMapPrefixCurrent(c,input,current,ctx,&m,1);
}
