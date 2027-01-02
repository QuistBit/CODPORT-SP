/* Metadata admission only. A map resource owner cannot become a clock. */
static int ActorPlacedBankCurrent(uint64_t epoch,uint64_t revision,uint64_t receipt,const cod1ActorBankOwner_t*b){
 if(b&&!ActorGenericMapCurrent(b))return 0;
 return epoch&&epoch==cod1EntityEpoch&&level.spawning&&!level.restarted&&cod1EntityActive&&
  !cod1GenericOperation.busy&&!cod1GenericLookBusy&&cod1GenericLookRevision==revision&&
  (!cod1GenericLookEpoch||cod1GenericLookEpoch==epoch)&&(b||receipt)&&receipt==cod1TurretAnimationReceipt;
}
static int ActorPlacedBanks(const cod1ActorBankOwner_t*b){
 uint64_t epoch=cod1EntityEpoch,revision=cod1GenericLookRevision,receipt=cod1TurretAnimationReceipt;
 /* Warm map resources need one full map certificate. All remaining tests
  * in this branch are local and cannot dispatch to the host. */
 if(b&&cod1LocoResources.epoch){
  if(G_Cod1GscFeature47(C1CP47_F_RIGS)!=0||!ActorPlacedBankCurrent(epoch,revision,receipt,b))return 0;
  return ActorGenericMapMatches(b)&&cod1GenericTopology.count==C1GA_COUNT&&
   cod1LocoResources.epoch==epoch&&!cod1LocoResources.busy&&ActorScriptedReady(epoch)&&
   C1AUT14_Ready(&cod1GenericUnmountedBank);
 }
 if(!ActorPlacedBankCurrent(epoch,revision,receipt,b)||!ActorGenericBuildFrom(b)||
    (b&&(!C1XAnimPoseCatalog(cod1GenericDefinitions,C1GA_COUNT)||!TurretActorPublisherBegin()))||
    !ActorPlacedBankCurrent(epoch,revision,receipt,b)||(b&&!ActorGenericMapMatches(b))||!ActorGenericLookLoad()||
    !ActorPlacedBankCurrent(epoch,revision,receipt,b)||cod1GenericLookEpoch!=epoch)return 0;
 if(!G_Cod1ActorFaceResourcesLoad()||!ActorPlacedBankCurrent(epoch,revision,receipt,b)||
    !G_Cod1ActorScriptedResourcesLoad()||!ActorPlacedBankCurrent(epoch,revision,receipt,b)||
    (b&&!ActorGenericMapMatches(b))||!ActorLocomotionLoad(b))return 0;
 int rigs=G_Cod1GscFeature47(C1CP47_F_RIGS);
 if(b&&rigs!=0)return 0;
 if(rigs==1&&
    (b||!G_Cod1ActorJumperScriptedResourcesLoad()||!TrainingRigPlaybackLoad()))return 0;
 return ActorPlacedBankCurrent(epoch,revision,receipt,b)&&ActorScriptedReady(epoch)&&
  (b?ActorGenericMapMatches(b)&&cod1LocoResources.epoch==epoch&&!cod1LocoResources.busy:
     ActorLocomotionReady(epoch)&&cod1GenericReceipt==receipt&&TurretAnimationBanks());
}
int G_Cod1ActorPlacedCurrentResourcesLoad(void){return ActorPlacedBanks(NULL);}
int G_Cod1ActorPlacedMapResourcesLoad(const cod1ActorBankOwner_t*b){
 cod1ActorBankOwner_t owner;
 if(!b||cod1PlacedBankBusy)return 0;
 owner=*b;cod1PlacedBankBusy=1;
 int ok=ActorPlacedBanks(&owner);
 G_Printf("[Actor catalog] resources=%d peer=%llu verified=%llu mapProgram=%llu legacy=%llu clips=%u\n",
  ok,cod1TurretAnimationReceipt,cod1GenericMapPeer,cod1GenericMapOwner.program,cod1GenericReceipt,cod1LocoResources.count);
 cod1PlacedBankBusy=0;return ok;
}
static int ActorPlacedMapDataBound(const cod1ActorBankOwner_t*b,unsigned declared){
 return b&&declared==C1GA_COUNT-1&&ActorGenericMapMatches(b)&&!level.restarted&&
  !cod1PlacedBankBusy&&!cod1GenericEpoch&&!cod1GenericReceipt&&
  (!cod1GenericMapPeer||TurretAnimationBanks())&&cod1GenericTopology.count==C1GA_COUNT&&
  cod1LocoResources.epoch==b->epoch&&!cod1LocoResources.busy&&ActorScriptedReady(b->epoch);
}
int G_Cod1ActorPlacedMapDataCurrent(const cod1ActorBankOwner_t*b,unsigned declared){
 return !cod1GenericOperation.busy&&ActorPlacedMapDataBound(b,declared);
}
extern GscActorCatalogView G_Cod1MapReceiverView(const cod1ActorBankOwner_t*,const GscEntityRef*,
 uint64_t,int,int(*)(void*),void*,int,uint64_t);
/* Borrow metadata inside the two synchronous map views only. Keep integer
 * identities across current(), never dereference a pre-callback pointer. */
typedef struct {
 uintptr_t root,body,metadata;
 unsigned flags,frames,bones,fps,notes,frequencyBits,borrowed;
} C1MapClipRead;
static int ActorMapClipRead(unsigned n,uint64_t epoch,C1MapClipRead*out){
 const C1LocoResources*r=&cod1LocoResources;
 const C1LocoLeaf*l;
 const c1ar14Root_t*root;
 const c1ab14Clip_t*body;
 const c1anm14Metadata_t*m;
 unsigned i;
 if(!n||n>=C1GA_COUNT||cod1GenericDefinitions[n].children||!epoch||r->epoch!=epoch||
    cod1EntityEpoch!=epoch||cod1GenericMapOwner.epoch!=epoch||!cod1GenericMapOwner.program||
    r->busy||r->revision==UINT64_MAX||cod1LocoStage||!r->count||!ActorFaceReady(epoch)||!ActorScriptedReady(epoch))return 0;
 l=r->leaf+n;root=l->root;body=l->body;m=l->metadata;
 if(!root||!body||!m||m!=r->metadata[n])return 0;
 if(l->borrowed){
  C1LocoLeaf owner={0};
  const char*name=cod1GenericNames[n].name;
  int look=C1AL14_Index(name),shuffle=look<0?ActorGenericShuffleIndex(name):-1;
  int face=look<0&&shuffle<0?ActorFaceLeafIndex(n):-1;
  int script=look<0&&shuffle<0&&face<0?ActorScriptedIndex(n):-1;
  if(!ActorLocomotionBorrow(&owner,name,look,shuffle,face,script,epoch)||
     root!=owner.root||body!=owner.body)return 0;
 }
 /* Decoding and C1AGM14_Build belong to the immutable load stage. Do
  * not rebuild a clip, impose named-clock limits or emit notifications. */
 if(root->magic!=C1AR14_MAGIC||body->magic!=C1AB14_MAGIC||!root->frames||root->frames>4095||
    !root->bones||root->bones>C1AB14_BONES||!root->fps||root->fps>120||(root->flags&~3u)||
    root->serializedFrames!=root->frames+(root->flags&1u)||root->intervals+1!=root->serializedFrames||
    root->frames!=body->frames||root->intervals!=body->intervals||root->serializedFrames!=body->serializedFrames||
    root->bones!=body->bones||root->flags!=body->flags||root->fps!=body->fps||
    !ActorGenericClipMode(n,root)||!C1AGM14_Valid(m)||root->noteCount>C1AR14_NOTES||
    m->authoredCount!=root->noteCount||m->loop!=(root->flags&1u)||
    memcmp(&r->frequency[n],&m->frequency,sizeof(float))||!!m->frequency!=!!root->intervals)return 0;
 for(i=0;i<root->noteCount;i++){
  const c1ar14Note_t*note=root->notes+i;
  if(note->frame>root->intervals||(i&&note->frame<root->notes[i-1].frame)||
     !memchr(note->name,0,sizeof(note->name))||strcmp(note->name,m->payload[i]))return 0;
 }
 out->root=(uintptr_t)root;out->body=(uintptr_t)body;out->metadata=(uintptr_t)m;
 out->flags=root->flags;out->frames=root->frames;out->bones=root->bones;
 out->fps=root->fps;out->notes=root->noteCount;out->borrowed=l->borrowed;
 memcpy(&out->frequencyBits,&m->frequency,sizeof(float));return 1;
}
static int ActorMapReadList(const GscAnimationLengthRequest*args,unsigned count,
 const GscActorCatalogView*v,const c1XAnimTree_t*tree,uint64_t epoch,C1MapClipRead*before,int finish){
 unsigned i;
 if(count>6||(count&&(!args||!before)))return 0;
 for(i=0;i<6;i++){
  unsigned ordinal=i<count?args[i].ordinal:0;
  C1MapClipRead item;
  if(!ordinal){if(v->command[i].index||v->command[i].parentOrdinal)return 0;continue;}
  if(args[i].runtime_identity!=v->instance||
     ordinal>=tree->count||!v->command[i].index||v->command[i].index>=v->nodes||
     v->command[i].parentOrdinal!=tree->defs[ordinal].parent||
     cod1GenericNames[ordinal].ordinal!=ordinal||args[i].flags!=cod1GenericNames[ordinal].flags||
     strcmp(args[i].name,cod1GenericNames[ordinal].name))return 0;
  if(tree->defs[ordinal].children)continue;
  memset(&item,0,sizeof(item));
  if(!ActorMapClipRead(ordinal,epoch,&item))return 0;
  if(finish){if(memcmp(&item,before+i,sizeof(item)))return 0;}
  else memcpy(before+i,&item,sizeof(item));
 }
 return 1;
}

static int ActorMapReadOperands(const GscActorAnimationRequest*q,
 const GscActorLookRequest*lookNodes,const GscActorCatalogView*v,
 const c1XAnimTree_t*tree,uint64_t epoch,C1MapClipRead*before,int finish){
 const GscAnimationLengthRequest*args=q?q->animation:lookNodes?lookNodes->animation:NULL;
 if((q&&lookNodes)||(q&&(q->runtime_identity!=v->instance||q->catalog_identity!=v->space))||
    (lookNodes&&(lookNodes->runtime_identity!=v->instance||lookNodes->catalog_identity!=v->space)))return 0;
 return ActorMapReadList(args,q?6:lookNodes?3:0,v,tree,epoch,before,finish);
}/* Invocation-local. A completed receiver validation alone never supplies
 * this value. The Session and VM must still own the original request. */
struct C1ActorMapCommand {
 const GscActorAnimationRequest*q;
 const GscActorLookRequest*lookNodes;
 int(*current)(void*);void*ctx;
 cod1ActorBankOwner_t bank;cod1ActorLease_t lease;GscActorCatalogView view;
 C1MapClipRead clips[6];
 uint64_t generation,revision,pose,peer,look,loco,face,scripted;
 uint64_t rootTask,rootStep,rootGoal;
 int rootSource;
 uintptr_t slots;
 int now;
 const C1ActorPoseRead*triggerPose;
};
static int ActorMapSameView(const GscActorCatalogView*a,const GscActorCatalogView*b){
 return a->program==b->program&&a->source==b->source&&a->instance==b->instance&&a->space==b->space&&
  a->definition==b->definition&&a->declared==b->declared&&a->nodes==b->nodes&&
  a->rows_available==b->rows_available&&!memcmp(a->command,b->command,sizeof(a->command));
}
static int ActorMapCommandOwned(C1ActorMapCommand*m,const GscActorAnimationRequest*q,
 const GscActorLookRequest*lookNodes,const cod1ActorLease_t*l,int(*current)(void*),void*ctx){
 const c1XAnimTree_t*tree;
 GscActorCatalogView view;
 if(!m||!!q==!!lookNodes||m->q!=q||m->lookNodes!=lookNodes||
    m->current!=current||m->ctx!=ctx||!l||memcmp(&m->lease,l,sizeof(*l))||
    !cod1EntityReady||level.spawning||m->now!=level.time||cod1GenericOperation.cancelled||
    m->peer!=cod1GenericMapPeer||m->generation!=cod1MapTrees.generation||
    m->look!=cod1GenericLookRevision||m->loco!=cod1LocoResources.revision||
    m->face!=cod1FaceResources.revision||m->scripted!=cod1ScriptedResources.revision||
    !G_Cod1ActorPlacedMapDataCurrent(&m->bank,m->view.declared)||
    !C1AGO14_Matches(&cod1GenericSourceOrder,C1GA_COUNT,m->bank.epoch,m->bank.program))return 0;
 tree=ActorMapTreeForLease(l);
 if(!tree||(uintptr_t)tree->slots!=m->slots||tree->revision!=m->revision||
    tree->serverPoseRevision!=m->pose)return 0;
 view=G_Cod1MapReceiverView(&m->bank,q?&q->entity:&lookNodes->entity,m->view.instance,m->now,current,ctx,2,l->serial);
 return ActorMapSameView(&m->view,&view)&&ActorMapReadOperands(q,lookNodes,&view,tree,m->bank.epoch,m->clips,1);
}
static int ActorMapCommandCurrent(C1ActorMapCommand*m,const GscActorAnimationRequest*q,
 const cod1ActorLease_t*l,int(*current)(void*),void*ctx){
 return ActorMapCommandOwned(m,q,NULL,l,current,ctx);
}
/* Ordinary map SetAnim. Inspect a private journal without importing dense
 * clocks or authorizing publication. Only live rows and newly created
 * ordinals participate. No ordering of events or weights is inferred. */
typedef struct {
 C1MapClipRead clip;
 unsigned ordinal,leaf;
 uint64_t registration;
 int cursor;
 char name[64];
} C1MapDependency;

typedef struct {
 c1XAnimTxn_t tx;
 C1MapDependency local[4],*items;
 C1GARecord empty;void*snapshot;size_t snapshotBytes;
 unsigned count,capacity,rows,weights,names;
 uintptr_t clocks,notify,strings;
 uint64_t identity,revision,serial;
 c1al14State_t look;
} C1MapSetReview;

static C1MapSetReview *cod1MapReview,*cod1DisplacedReview;
static int ActorMapOneReviewPrivate(const C1MapSetReview*a,const void*p,size_t n){
 return
  (a&&(ActorOverlap(p,n,a,sizeof(*a))||ActorOverlap(p,n,a->snapshot,a->snapshotBytes)||
       ActorOverlap(p,n,a->items,a->capacity*sizeof(*a->items))||
       ActorOverlap(p,n,a->tx.changes,a->tx.capacity*sizeof(*a->tx.changes))||
       ActorOverlap(p,n,a->tx.table,2*a->tx.capacity*sizeof(*a->tx.table))));
}
static int ActorMapReviewPrivate(const void*p,size_t n){
 return ActorOverlap(p,n,&cod1MapReview,sizeof(cod1MapReview))||
  ActorOverlap(p,n,&cod1DisplacedReview,sizeof(cod1DisplacedReview))||
  ActorMapOneReviewPrivate(cod1MapReview,p,n)||ActorMapOneReviewPrivate(cod1DisplacedReview,p,n);
}
/* While the trigger VM runs, a completed map tree can receive the
 * next blend targets. It must keep its old tick until the Actor step.
 * ActorPoseReadAllowed rechecks the full phase, owner and tree revision. */
extern int G_Cod1GscMapTriggerPhase(const cod1ActorReadPhase_t*);
static int ActorMapFacialPose(const GscActorAnimationRequest*);
static int ActorMapPendingCommand(const cod1ActorRecord_t*,const GscActorAnimationRequest*);
static int ActorMapDeathAimEnd(const cod1ActorLease_t*,const GscActorAnimationRequest*);
/* A lethal hit queues SET 6 before the outgoing MAIN receives
 * killanimscript. Aiming can resume in that same VM wave, after the
 * stance knobs. Require the exact outgoing controller and all six
 * existing aim/shoot declarations. This grants no new controller step. */
static int ActorMapPendingAim(const cod1ActorRecord_t*a,const GscActorAnimationRequest*q,
                              const GscActorLookRequest*look){
 unsigned j,nodes[6];
 if(a->alive||!!q==!!look||!a->mapPath.frame||!ActorMapPendingCommand(a,NULL))return 0;
 if(q){
  if(q->method!=GSC_ACTOR_ANIMATION_AIM_NODES||q->notify[0]||
     q->scalar_bits[0]||q->scalar_bits[1]||q->scalar_bits[2])return 0;
 }else if(look->method!=GSC_ACTOR_LOOK_AIM_AT_POS)return 0;
 for(j=0;j<6;j++)nodes[j]=q?q->animation[j].ordinal:a->aimNodes154[j];
 return ActorMapAimNodes(nodes);
}

/* A wait in an ordinary locomotion thread can expire before its actor
 * clock advances. Admit the same body edits as ActorLocomotionStage,
 * keeping timed facial restarts on their own path. The blend transaction
 * still checks the bindings, ancestor chain and owning VM task. */
static int ActorMapTriggerPathEdit(const C1ActorMapCommand*m,const C1GARecord*r){
 const GscActorAnimationRequest*q=m->q;
 unsigned target,root;
 int named=0,all=0;
 const char*end;
 if(!q||m->lookNodes||!r||!r->notify||!cod1Actors[m->lease.actorIndex].mapPath.frame)return 0;
 /* A corner MAIN can wake from a notify and switch to gravity
  * before the next Actor visit. Only borrow the closed tree that
  * still owns this path. ActorMapPathFields decodes the mode. */
 if(q->method==GSC_ACTOR_ANIMATION_ANIM_MODE){
  const unsigned i=m->lease.actorIndex;
  unsigned j;
  if(!cod1Actors[i].alive||cod1Actors[i].turretMount.mounted||
     cod1Actors[i].mapPath.frame!=cod1FaceFrames[i].frame||
     !q->notify[0]||!memchr(q->notify,0,sizeof(q->notify))||
     q->scalar_bits[0]||q->scalar_bits[1]||q->scalar_bits[2])return 0;
  for(j=0;j<6;j++)if(q->animation[j].ordinal)return 0;
  return 1;
 }
 /* A locomotion waiter can set the slope bindings and enter/leave prone
  * in this wave, then adjust the pose in a separate UpdateProne. The
  * command owner checks the bindings, scalar values and stored nodes. */
 if(q->method==GSC_ACTOR_ANIMATION_PRONE_NODES||q->method==GSC_ACTOR_ANIMATION_ENTER_PRONE||
    q->method==GSC_ACTOR_ANIMATION_EXIT_PRONE||q->method==GSC_ACTOR_ANIMATION_UPDATE_PRONE){
  static const GscActorAnimationRequest empty={0};
  const unsigned i=m->lease.actorIndex;
  unsigned j,count;
  if(!cod1Actors[i].alive||cod1Actors[i].turretMount.mounted||
     cod1Actors[i].mapPath.frame!=cod1FaceFrames[i].frame||
     memcmp(q->notify,empty.notify,sizeof(q->notify)))return 0;
  if(q->method==GSC_ACTOR_ANIMATION_ENTER_PRONE||q->method==GSC_ACTOR_ANIMATION_EXIT_PRONE)
   return !q->scalar_bits[1]&&!q->scalar_bits[2]&&!memcmp(q->animation,empty.animation,sizeof(q->animation));
  count=q->method==GSC_ACTOR_ANIMATION_PRONE_NODES?3:2;
  if(count==3&&q->scalar_bits[2])return 0;
  for(j=0;j<count;j++){
   const unsigned n=q->animation[j].ordinal;
   if(!n||n>=C1GA_COUNT||r->notify->pending[n]||r->notify->pendingTick[n])return 0;
  }
  return !memcmp(q->animation+count,empty.animation+count,sizeof(q->animation)-count*sizeof(q->animation[0]));
 }
 target=q->animation[0].ordinal;root=q->animation[1].ordinal;
 if(!target||target>=C1GA_COUNT||
    r->notify->pending[target]||r->notify->pendingTick[target])return 0;
 switch(q->method){
  case GSC_ACTOR_ANIMATION_KNOB:case GSC_ACTOR_ANIMATION_KNOB_RESTART:
  case GSC_ACTOR_ANIMATION_CLEAR:break;
  case GSC_ACTOR_ANIMATION_KNOB_ALL:case GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART:all=1;break;
  case GSC_ACTOR_ANIMATION_FLAGGED_RESTART:
   if(ActorMapFacialPose(q))return 0;
   named=1;break;
  case GSC_ACTOR_ANIMATION_FLAGGED_SET:case GSC_ACTOR_ANIMATION_FLAGGED_SET_RESTART:
  case GSC_ACTOR_ANIMATION_FLAGGED_KNOB:named=1;break;
  case GSC_ACTOR_ANIMATION_FLAGGED_ALL:case GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART:
   named=all=1;break;
  default:return 0;
 }
 /* Ordinal zero can be the explicit, exclusive stop at the tree root.
  * A missing operand has the same ordinal but no catalog binding. */
 if(all?(root>=C1GA_COUNT||target==root||
         (!root&&!ActorGenericBinding(q->animation+1,m->view.instance))):root!=0)return 0;
 if(!named)return !q->notify[0];
 end=memchr(q->notify,0,sizeof(q->notify));
 return end&&end!=q->notify&&(size_t)(end-q->notify)<sizeof(((C1ActorXAnimCommand*)0)->name);
}
/* A reaction can also select a clip from the map's full tree. It uses
 * the ordinary blend transaction, including both ActorMapFacialCurrent
 * reads. Only borrow the closed pose when one of the two banks owns
 * the requested expression and no note is awaiting delivery. */
static int ActorMapTriggerFaceEdit(const C1ActorMapCommand*m,const C1GARecord*r){
 const GscActorAnimationRequest*q=m->q;
 C1MapClipRead clip={0};
 unsigned n;
 if(!q||m->lookNodes||q->method!=GSC_ACTOR_ANIMATION_FLAGGED_RESTART||
    !ActorMapFacialPose(q)||!r||!r->notify)return 0;
 n=q->animation[0].ordinal;
 return !r->notify->pending[n]&&!r->notify->pendingTick[n]&&
    (ActorFaceCommandCanStage(r,q)||ActorMapClipRead(n,m->lease.entity.epoch,&clip));
}
/* interruptPoint takes no animation, scalar or notification. A
 * resumed volley can reach it before the outgoing Actor clock steps.
 * The interrupt still owns its own Session command and cover search. */
static int ActorMapTriggerInterrupt(const C1ActorMapCommand*m){
 const GscActorAnimationRequest*q=m->q;
 const unsigned i=m->lease.actorIndex;
 size_t n;
 if(!q||m->lookNodes||q->method!=GSC_ACTOR_INTERRUPT_POINT||q->notify[0]||
    !cod1Actors[i].mapPath.frame||cod1Actors[i].mapPath.frame!=cod1FaceFrames[i].frame)return 0;
 for(n=0;n<sizeof(q->animation)/sizeof(q->animation[0]);++n)
  if(q->animation[n].ordinal)return 0;
 return !q->scalar_bits[0]&&!q->scalar_bits[1]&&!q->scalar_bits[2];
}
/* The aim thread can wake in the same trigger bucket as its preceding
 * SetAnimKnob. The six binding stores and the subsequent Look command
 * have independent instruction receipts. Neither steps the Actor clock. */
static int ActorMapTriggerAim(const C1ActorMapCommand*m){
 const GscActorAnimationRequest*q=m->q;
 const cod1ActorRecord_t*a=cod1Actors+m->lease.actorIndex;
 if(!a->mapPath.frame||!!q==!!m->lookNodes)return 0;
 if(!a->alive)return ActorMapPendingAim(a,q,m->lookNodes);
 if(!q)return m->lookNodes->method==GSC_ACTOR_LOOK_AIM_AT_POS;
 return q->method==GSC_ACTOR_ANIMATION_AIM_NODES&&!q->notify[0]&&
        !q->scalar_bits[0]&&!q->scalar_bits[1]&&!q->scalar_bits[2];
}
/* A sound waiter may run in the same pre-Actor VM wave as a brush
 * activation. Keep the notification on the real facial tree and let
 * the upcoming Actor clock, not the command, advance it. */
static int ActorMapTriggerPoseCurrent(const C1ActorMapCommand*m,const C1GARecord*r){
 const C1ActorPoseRead*p=m->triggerPose;
 const C1FaceFrame*f=cod1FaceFrames+m->lease.actorIndex;
 const GscActorAnimationRequest*q=m->q;
 /* The nonphysical read alone never authorizes a blend. Recheck
  * the outgoing shoot group and command on both sides of current(). */
 if(p&&p->pendingMuzzle==C1_POSE_DEATH_SIGHT&&
    (m->lookNodes||!ActorMapDeathAimEnd(&m->lease,q)))return 0;
 return p&&(ActorMapTriggerAim(m)||(q&&!m->lookNodes&&
    ((q->method==GSC_ACTOR_ANIMATION_SET&&!q->notify[0])||
     ActorMapTriggerPathEdit(m,r)||ActorMapTriggerFaceEdit(m,r)||ActorMapTriggerInterrupt(m))))&&
    p->scripted&&p->frame&&f->done==1&&!f->open&&!f->count&&!f->nextNote&&
    p->phase.previousTime==r->tick&&p->phase.gameFrame==level.framenum&&
    !memcmp(&p->header.lease,&m->lease,sizeof(m->lease))&&
    G_Cod1GscMapTriggerPhase(&p->phase)&&ActorPoseReadAllowed(r,m->now,p);
}
/* Keep the record and notification checks independent of the clock.
 * The initial Look trigger supplies its own tick and controller receipt. */
static int ActorMapReviewRecord(C1ActorMapCommand*m,C1MapSetReview*a,int finish){
 const C1GARecord*r=cod1GenericActors+m->lease.actorIndex;
 const C1ActorXAnim*owner=cod1ActorXAnim+m->lease.actorIndex;
 if(!r->used)return !a->identity&&!owner->identity&&!owner->tree.live&&!r->nodes&&!r->notify&&!r->names;
 if(!r->nodes||!r->notify||!r->names||!r->revision||r->revision==UINT64_MAX||
    memcmp(&r->lease,&m->lease,sizeof(r->lease))||r->runtime!=m->view.instance||r->catalog!=m->view.space||
    !r->notify->ownerIdentity||r->notify->ownerIdentity!=owner->identity||
    r->notify->nameCount>owner->tree.live||r->detachedMG)return 0;
 if(finish)return a->identity==owner->identity&&a->revision==r->revision&&a->serial==r->notify->serial&&
  a->clocks==(uintptr_t)r->nodes&&a->notify==(uintptr_t)r->notify&&a->strings==(uintptr_t)r->names;
 a->identity=owner->identity;a->revision=r->revision;a->serial=r->notify->serial;
 a->clocks=(uintptr_t)r->nodes;a->notify=(uintptr_t)r->notify;a->strings=(uintptr_t)r->names;
 return 1;
}
static int ActorMapReviewCore(C1ActorMapCommand*m,C1MapSetReview*a,int finish){
 const C1GARecord*r;
 if(!m||!ActorMapCommandOwned(m,m->q,m->lookNodes,&m->lease,m->current,m->ctx))return 0;
 r=cod1GenericActors+m->lease.actorIndex;
 if(r->used&&(m->triggerPose?!ActorMapTriggerPoseCurrent(m,r):r->tick!=m->now))return 0;
 return ActorMapReviewRecord(m,a,finish);
}
static int ActorMapReviewOwner(C1ActorMapCommand*m,C1MapSetReview*a,int finish){
 return G_Cod1ActorReserveSettled()&&ActorMapReviewCore(m,a,finish);
}
static int ActorMapReviewRow(C1MapSetReview*a,const C1GARecord*r,unsigned n,int finish){
 const c1XAnimRow_t*row=C1XAnimRead(&a->tx,n);
 const c1XAnimRow_t*prior=C1XAnimGet(a->tx.tree,n);
 C1MapDependency item;
 unsigned leaf=n;
 int weighted;
 if(!row||row->ordinal!=n||!C1XAnimValidClock(&row->server))return 0;
 ++a->rows;
 if(r->used){
  if(r->notify->pending[n]||r->notify->pendingTick[n])return 0;
  if(prior){
   if(memcmp(&prior->server,r->nodes+n,sizeof(prior->server))||
      memcmp(&prior->flag,r->notify->flags+n,sizeof(prior->flag))||
      prior->registrationGeneration!=r->notify->generation[n])return 0;
  }else if(r->nodes[n].currentWeight||r->nodes[n].goalWeight||
           r->notify->flags[n].token||r->notify->generation[n])return 0;
 }
 weighted=!cod1GenericDefinitions[n].children&&(row->server.currentWeight||row->server.goalWeight);
 if(weighted)++a->weights;
 /* A SetAnim replacing a live registration needs a separate name edit.
  * Until it exists, never silently drop that registration. */
 if(!row->flag.token){
  if(row->registrationGeneration||(prior&&prior->flag.token))return 0;
  if(!weighted)return 1;
 }
 memset(&item,0,sizeof(item));
 if(row->flag.token){
  const char*name;
  if(!r->used||!prior||row->flag.token!=n+1||!row->registrationGeneration||
     row->registrationGeneration!=prior->registrationGeneration||
     row->registrationGeneration>r->notify->serial)return 0;
  name=ActorGenericName(r,n);
  if(!*name||!memchr(name,0,sizeof(item.name)))return 0;
  memcpy(item.name,name,sizeof(item.name));
  item.registration=row->registrationGeneration;item.cursor=row->flag.cursor;
  if(cod1GenericDefinitions[n].children){
   leaf=row->flag.descendant;
   if(!leaf||leaf>=C1GA_COUNT||!C1AGT14_Descendant(cod1GenericDefinitions,leaf,n))return 0;
  }
  ++a->names;
 }
 item.ordinal=n;item.leaf=leaf;
 if(!ActorMapClipRead(leaf,cod1EntityEpoch,&item.clip))return 0;
 if(item.registration&&(item.cursor< -1||item.cursor>=(int)cod1LocoResources.metadata[leaf]->count))return 0;
 if(finish){
  if(a->count>=a->capacity||memcmp(&item,a->items+a->count,sizeof(item)))return 0;
 }else{
  if(a->count==a->capacity){
   unsigned cap=a->capacity*2;
   C1MapDependency*more;
   if(cap>C1GA_COUNT)cap=C1GA_COUNT;
   if(cap<=a->capacity||!(more=malloc(cap*sizeof(*more))))return 0;
   memcpy(more,a->items,a->count*sizeof(*more));
   if(a->items!=a->local)free(a->items);
   a->items=more;a->capacity=cap;
  }
  memcpy(a->items+a->count,&item,sizeof(item));
 }
 ++a->count;return 1;
}
static int ActorMapReviewRows(C1MapSetReview*a,const C1GARecord*r,int finish){
 const c1XAnimTree_t*t=a->tx.tree;
 unsigned i,expected=a->count,rows=a->rows,weights=a->weights,names=a->names;
 if(!t||a->tx.failed||a->tx.revision!=t->revision||t->high>t->capacity||t->capacity>t->count||
    (t->high&&!t->rows))return 0;
 if(finish)a->capacity=expected;
 a->count=a->weights=a->names=a->rows=0;
 for(i=1;i<=t->high;i++){
  const c1XAnimRow_t*old=t->rows+i;
  if(!old->generation)continue;
  if(old->ordinal>=t->count||t->slots[old->ordinal]!=i||
     !ActorMapReviewRow(a,r,old->ordinal,finish))return 0;
 }
 if(a->rows!=t->live)return 0;
 for(i=0;i<a->tx.count;i++){
  const c1XAnimChange_t*edit=a->tx.changes+i;
  if(!edit->present||edit->ordinal>=t->count)return 0;
  if(!t->slots[edit->ordinal]&&!ActorMapReviewRow(a,r,edit->ordinal,finish))return 0;
 }
 return (!r->used||a->names==r->notify->nameCount)&&
  (!finish||(expected==a->count&&rows==a->rows&&weights==a->weights&&names==a->names));
}
/* Map startup only. The command owns its edit, never a clock or DObj.
 * The dense record is a compatibility projection. Only this writer can
 * create a matching pair of map revisions, beginning with an empty slot. */
static struct {int busy,cancelled;uint64_t serial;void*stage;size_t bytes;const void*readStage;size_t readBytes;} cod1ActorLookOperation;
typedef struct {uint64_t epoch,lease;int tick;} C1ActorLookClock;
static C1ActorLookClock cod1ActorLookClocks[COD1_ACTOR_CAPACITY];
extern int MapSessionInitialSet(const GscActorAnimationRequest*,int(*)(void*),void*,int);
extern int MapSessionInitialLook(const GscActorLookRequest*,int(*)(void*),void*,int);
static int ActorMapInitialClaim(const C1ActorMapCommand*m,int take){
 if(m->lookNodes)return !m->q&&cod1ActorLookOperation.busy&&!cod1ActorLookOperation.cancelled&&
  MapSessionInitialLook(m->lookNodes,m->current,m->ctx,take);
 return MapSessionInitialSet(m->q,m->current,m->ctx,take);
}
/* Registration is read-only here. No CS read, model rebuild, bone sample
 * or renderer call is part of registering three script animation nodes. */
static int ActorMapRegistrationName(const char a[MAX_QPATH],const char b[MAX_QPATH]){
 unsigned i=0;
#if C1EXACT242_VECTOR_PATH
 /* Compare both bounded names up to and including the first terminator.
  * Bytes after that position are not part of either name. */
 for(;i+16<=MAX_QPATH;i+=16){
  __m128i x=_mm_loadu_si128((const __m128i*)(a+i));
  __m128i y=_mm_loadu_si128((const __m128i*)(b+i));
  unsigned stop=(unsigned)_mm_movemask_epi8(_mm_cmpeq_epi8(x,_mm_setzero_si128()));
  unsigned diff=(unsigned)_mm_movemask_epi8(_mm_cmpeq_epi8(x,y))^0xffffu;
  if(stop)return !(diff&(stop^(stop-1)));
  if(diff)return 0;
 }
#endif
 for(;i<MAX_QPATH;i++){
  if(a[i]!=b[i])return 0;
  if(!a[i])return 1;
 }
 return 0;
}
static int ActorMapLookRegistration(const cod1ActorLease_t*l,const cod1ActorModelRegistration_t*model){
 const cod1ActorRegisteredModel_t*saved;
 if(!model->modelIndex||model->modelIndex>=MAX_MODELS||model->reserved||
    memcmp(l,&model->lease,sizeof(*l))||!model->nativeName[0])return 0;
 saved=cod1ActorRegisteredModels+model->modelIndex;
 return saved->epoch==l->entity.epoch&&ActorMapRegistrationName(model->nativeName,saved->name)&&
  R242ExactATRBytesEqual(&saved->resource,&model->resource,sizeof(model->resource));
}
static int ActorMapLookModel(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 unsigned i,count=a->modelComposition.descriptorCount;
 const cod1ActorModelRegistration_t*base=&a->assignedModel.registration;
 if(!a->dobj.present)return !a->dobj.summary.topologySerial&&!base->modelIndex&&
    !a->assignedModel.topology.topologySerial&&!a->registeredAttachments.count;
 if(!a->spatial.linked||!g_entities[l->entity.slot].r.linked||
    cod1ActorModelRegistryBusyEpoch==l->entity.epoch||cod1ActorEngineSceneBusyEpoch==l->entity.epoch||
    cod1ActorDObjSceneBusyEpoch==l->entity.epoch||!count||count>COD1_DOBJ_MODELS_MAX||
    a->registeredAttachments.count!=count-1||!a->modelComposition.descriptors[0].model[0]||
    !ActorDObjSummaryValid(&a->dobj.summary,count)||
    memcmp(&a->dobj.summary,&a->assignedModel.topology,sizeof(a->dobj.summary))||
    !ActorMapLookRegistration(l,base))return 0;
 for(i=0;i<count-1;i++)
  if(!ActorMapLookRegistration(l,a->registeredAttachments.models+i))return 0;
 return 1;
}
/* A placed actor's INIT returns through the placed row service, a
 * factory INIT through its issued source. Bind an operation to exactly one
 * such return. Only compare local state here. The selected current callback
 * validates the service and its VM task on both sides of the provider. */
#include "g_cod1_actor_map_select.inc"
#include "g_cod1_actor_map_update.inc"
static int ActorControllerMapSource(const C1ControllerOperation*o,uint64_t graph){
 const C1ControllerMap*m=&o->map;
 if(graph&&o->kind!=C1CTRL_UPDATE)return 0;
 if(o->kind==C1CTRL_SELECT)return ActorMapSelectGrant(o,0);
 if(o->kind==C1CTRL_UPDATE)return ActorMapUpdateGrant(o,0,graph);
 if(o->kind!=C1CTRL_INIT||!m->bank.id||m->bank.epoch!=o->epoch||
    m->frame!=level.framenum||o->inputBytes!=sizeof(o->q.init))return 0;
 if(m->placed){
  const C1PlacedControllerScope*f=&cod1PlacedControllerScope;
  const GscActorInitReturnRequest*q=&o->q.init;
  const GscPlacedInitReturnRequest*p=&f->seal;
  return !m->session&&o->current==ActorPlacedControllerCurrent&&o->context==f&&
   f->active&&f->popActive&&!f->completed&&!f->cancelled&&cod1PlacedInitBusy&&!cod1PlacedInitCancelled&&
   f->vmCurrent&&f->api.placed_init_return_current&&f->api.context==m->service&&m->service&&
   f->borrowed==m->placed&&!memcmp(f->borrowed,p,sizeof(*p))&&
   p->program_identity==m->bank.program&&p->session_id==m->bank.id&&
   p->host_now_ms==o->now&&f->now==o->now&&p->init.now_ms==0&&q->now_ms==o->now&&
   f->controllerBorrowed==o->input&&!memcmp(&f->controllerSeal,q,sizeof(*q))&&
   q->task_serial&&q->task_serial==p->init.task_serial&&q->runtime_identity==p->init.runtime_identity&&
   q->catalog_identity==p->init.catalog_identity&&ActorRefEqual(&q->entity,&p->init.entity)&&
   ActorRefEqual(&q->entity,&o->lease.entity)&&ActorRefEqual(&m->source,&o->lease.entity)&&
   !memcmp(&f->lease,&o->lease,sizeof(o->lease));
 }
 const C1SpawnControllerScope*f=&cod1SpawnControllerScope;
 return !m->service&&o->current==ActorSpawnControllerCurrent&&o->context==f&&
  f->active&&!f->cancelled&&m->session&&f->session==m->session&&
  m->bank.id==f->id&&m->bank.program==f->program&&
  ActorRefEqual(&m->source,&f->source)&&!memcmp(&f->lease,&o->lease,sizeof(o->lease))&&
  f->borrowed==o->input&&!memcmp(&f->seal,&o->q.init,sizeof(f->seal))&&
  f->run.status==GSC_ENTITY_ENTRY_RETURNED&&ActorRefEqual(&f->run.entity,&o->lease.entity)&&
  f->run.task_serial&&f->run.task_serial==f->seal.task_serial&&o->now==f->now;
}
/* During a generic operation only the exact clock transaction may enter
 * this private map frame. The public catalog remains unavailable. */
static int ActorControllerMapFrame(const C1FaceFrameCall*c){
 if(cod1ControllerOperation.kind==C1CTRL_UPDATE)return ActorMapUpdateFrame(c);
 const C1ControllerOperation*o=&cod1ControllerOperation;
 const C1ControllerProviderGate*g=&cod1ControllerProviderGate;
 return c&&c==cod1FaceFrameOperation&&cod1GenericOperation.busy&&!cod1GenericOperation.cancelled&&
  o->busy&&!o->cancelled&&o->kind==C1CTRL_INIT&&o->map.bank.program&&
  ActorControllerMapSource(o,0)&&
  c->current==ActorControllerCurrent&&c->ctx==o&&c->epoch==o->epoch&&c->now==o->now&&
  !memcmp(&c->lease,&o->lease,sizeof(o->lease))&&c->tree==cod1GenericActors+o->lease.actorIndex&&
  !c->frame.selected&&!c->frame.count&&!c->stage.nodes&&!c->xanim&&
  !g->pending&&g->entered==1&&g->frames==1&&g->parent==C1CP_CLOCK_SELECT&&
  g->now==o->now&&ActorRefEqual(&g->owner,&o->lease.entity);
}
static int ActorControllerMapSame(const C1ControllerOperation*o,uint64_t graph){
 const C1ControllerMap*m=&o->map;
 const unsigned i=o->lease.actorIndex;
 const C1GARecord*r=cod1GenericActors+i;
 const C1ActorXAnim*x=cod1ActorXAnim+i;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const c1XAnimTree_t*t;
 if(!ActorControllerMapSource(o,graph)||
    !cod1EntityActive||!ActorPlacedMapDataBound(&m->bank,C1GA_COUNT-1)||
    !C1AGO14_Matches(&cod1GenericSourceOrder,C1GA_COUNT,m->bank.epoch,m->bank.program)||
    m->peer!=cod1GenericMapPeer||!m->generation||m->generation!=cod1MapTrees.generation||
    m->look!=cod1GenericLookRevision||m->loco!=cod1LocoResources.revision||
    cod1GenericOperation.cancelled||cod1NativeAnimEnabled||cod1NativeDObjEnabled||
    (cod1GenericOperation.busy?!ActorControllerMapFrame(cod1FaceFrameOperation):cod1FaceFrameOperation!=NULL)||
    cod1MapTrees.poseBusy||cod1MapTrees.closing||cod1MapTrees.moving||cod1MapTrees.deferred[i].used||
    cod1MapReview||cod1DisplacedReview||cod1ActorLookOperation.busy||!G_Cod1ActorReserveSettled()||
    a->modelBusy||a->modelMethodBusy||a->dobj.busy||a->spatial.busy||!ActorMapLookModel(&o->lease,a)||
    !(t=ActorMapTreeForLease(&o->lease))||memcmp(t,&m->tree,sizeof(*t)))return 0;
 return !x->importChecked&&!x->importedRevision&&!x->commandBaseValid&&!x->closureBaseValid&&
  r->used&&!r->detachedMG&&r->nodes&&r->names&&r->notify&&r->tick==o->now&&
  ActorMapRecordRegistration(o,r)&&o->treeOwnerIdentity&&
  o->treeOwnerIdentity==r->notify->ownerIdentity&&o->treeOwnerIdentity==x->identity&&
  r->revision&&r->revision==cod1MapTrees.projection[i].record&&
  t->revision&&t->revision==cod1MapTrees.projection[i].tree&&ActorReserveProjection(r);
}
static int ActorControllerMapCapture(C1ControllerOperation*o){
 const C1SpawnControllerScope*f=&cod1SpawnControllerScope;
 C1ControllerMap*m=&o->map;
 C1MapSetReview check={0};
 int ok;
if(!cod1GenericMapOwner.program)return !cod1MapTrees.ready;
 if((o->kind!=C1CTRL_INIT&&o->kind!=C1CTRL_SELECT&&o->kind!=C1CTRL_UPDATE)||
    !G_Cod1ActorPlacedMapDataCurrent(&cod1GenericMapOwner,C1GA_COUNT-1))return 0;
 if(o->kind==C1CTRL_SELECT||o->kind==C1CTRL_UPDATE){
  m->source=o->lease.entity;
 }else if(o->current==ActorPlacedControllerCurrent&&o->context==&cod1PlacedControllerScope){
  const C1PlacedControllerScope*p=&cod1PlacedControllerScope;
  if(!p->active||!p->popActive||!p->borrowed||p->controllerBorrowed!=o->input)return 0;
  m->placed=p->borrowed;m->service=p->api.context;m->source=p->lease.entity;
 }else{
  if(o->context!=f||o->current!=ActorSpawnControllerCurrent||!f->active||f->borrowed!=o->input)return 0;
  m->session=f->session;m->source=f->source;
 }
 m->bank=cod1GenericMapOwner;m->frame=level.framenum;
 m->peer=cod1GenericMapPeer;m->generation=cod1MapTrees.generation;
 m->look=cod1GenericLookRevision;m->loco=cod1LocoResources.revision;
 m->tree=cod1ActorXAnim[o->lease.actorIndex].tree;
 m->queued=cod1MapTrees.projection[o->lease.actorIndex].queued;
 if(o->kind==C1CTRL_SELECT&&!C1ObserveInit("map select grant",ActorMapSelectGrant(o,1)))return 0;
 if(o->kind==C1CTRL_UPDATE&&(!ActorMapUpdateGrant(o,1,0)||!o->recordPointerBefore||
    o->recordBefore.updated>=o->now))return 0;
 if(!C1ObserveInit("map selection remains current",ActorControllerMapSame(o,0)))return 0;
 /* Check the sparse owner against the dense projection, including the
  * current resources of weighted leaves. Never import or edit a row. */
 check.items=check.local;check.capacity=sizeof(check.local)/sizeof(*check.local);
 ok=C1XAnimStart(&check.tx,&cod1ActorXAnim[o->lease.actorIndex].tree)&&
    ActorMapReviewRows(&check,&o->genericHeaderBefore,0);
 C1XAnimDiscard(&check.tx);if(check.items!=check.local)free(check.items);
 return ok;
}
typedef struct {
 cod1ActorRecord_t actor;
 gentity_t entity;
 C1GARecord graph;
 C1ActorLookClock clock;
} C1MapInitialSnapshot;

static int ActorMapInitialOwner(C1ActorMapCommand*m,C1MapSetReview*a,int finish){
 unsigned i;
 const cod1ActorRecord_t*actor;
 const C1ActorXAnim*o;
 const C1GARecord*r;
 if(!ActorMapReviewOwner(m,a,finish)||!ActorMapInitialClaim(m,0))return 0;
 i=m->lease.actorIndex;actor=cod1Actors+i;o=cod1ActorXAnim+i;r=cod1GenericActors+i;
 if(!actor->alive||!actor->nativeDataInitialized||!actor->dataInitialized||
    actor->modelBusy||actor->modelMethodBusy||actor->spatial.busy||actor->dobj.busy||
    (m->lookNodes?!ActorMapLookModel(&m->lease,actor):actor->dobj.present)||
    actor->turretMount.mounted||cod1FaceFrames[i].selected||
    cod1NativeAnimEnabled||cod1NativeDObjEnabled||o->importChecked||o->importedRevision||
    o->commandBaseValid||o->closureBaseValid||!ActorReserveProjection(r->used?r:&a->empty))return 0;
 if(!r->used)return !r->revision&&!cod1MapTrees.projection[i].record&&!cod1MapTrees.projection[i].tree&&
    !o->tree.high&&!o->tree.rows;
 return r->revision==cod1MapTrees.projection[i].record&&o->tree.revision==cod1MapTrees.projection[i].tree&&
    !r->notify->nameCount&&!r->notify->serial;
}
/* Do not enter a separate mounted clock through a SetAnim path. */
static int ActorMapInitialNodes(const C1MapSetReview*a){
 unsigned map[2][25],i,j,k;
 if(!ActorGenericMGMap(map))return 0;
 for(i=0;i<a->tx.count;i++){
  const c1XAnimChange_t*edit=a->tx.changes+i;
  if(!edit->present||edit->row.flag.token||edit->row.registrationGeneration)return 0;
  for(j=0;j<2;j++)for(k=0;k<25;k++)if(map[j][k]==edit->ordinal)return 0;
 }
 return 1;
}
static int ActorMapInitialApply(C1ActorMapCommand*m,C1MapSetReview*a){
 unsigned index=m->lease.actorIndex,j;
 C1ActorXAnim*o=cod1ActorXAnim+index;
 C1GARecord*r=cod1GenericActors+index,fresh={0};
 int first=!r->used;
 if(!ActorMapInitialClaim(m,1))return 0;
 if(first&&!ActorGenericFresh(&fresh,&m->lease,m->view.instance,m->view.space,m->now))return 0;
 /* No calls outside the owner between the final fence and installation.
  * C1XAnimApply validates and reserves before writing any live row. */
 if(!C1XAnimApply(&a->tx)){
  if(first)ActorGenericFreeOwned(&fresh);
  return 0;
 }
 if(first){
  *r=fresh;o->identity=r->notify->ownerIdentity;
 }
 for(j=0;j<a->tx.count;j++){
  unsigned n=a->tx.changes[j].ordinal;
  const c1XAnimRow_t*row=C1XAnimGet(&o->tree,n);
  r->nodes[n]=row->server;r->notify->flags[n]=row->flag;
  r->notify->generation[n]=row->registrationGeneration;
 }
 if(m->lookNodes){
  memcpy(r->lookCells,&a->look,sizeof(a->look));
  cod1ActorLookClocks[index].epoch=m->lease.entity.epoch;
  cod1ActorLookClocks[index].lease=m->lease.serial;
  cod1ActorLookClocks[index].tick=m->now;
 }
 ++r->revision;
 cod1MapTrees.projection[index].record=r->revision;
 cod1MapTrees.projection[index].tree=o->tree.revision;
 return 1;
}
/* Replay the ordered two clears and one set into one sparse journal.
 * Nothing observes the intermediate resets. Keep the two clock halves
 * separate and do not advance the server or publish to the client. */
static int ActorMapStageLook(C1ActorMapCommand*m,C1MapSetReview*a,const C1GARecord*r){
 const GscActorLookRequest*q=m->lookNodes;
 unsigned i,index=m->lease.actorIndex;
 const C1ActorLookClock*clock=cod1ActorLookClocks+index;
 c1al14State_t state;
 c1al14Result_t change;
 uint32_t nodes[3];
 if(!q||q->method!=GSC_ACTOR_LOOK_NODES||q->precision_bits!=53||q->rounding||q->now_ms!=m->now)return 0;
 for(i=0;i<3;i++){
  if(!q->animation[i].ordinal||!ActorGenericBinding(q->animation+i,m->view.instance))return 0;
  nodes[i]=q->animation[i].ordinal;
 }
 if(r->used)memcpy(&state,r->lookCells,sizeof(state));
 else if(!ActorGenericLookDefaults(&m->lease,&state))return 0;
 if(state.ready&&(clock->epoch!=m->lease.entity.epoch||clock->lease!=m->lease.serial||
    clock->tick!=m->now||state.stamp!=m->now))return 0;
 if(!C1AL14_Nodes(&state,nodes,m->now,&change)||change.count!=3||
    !C1XAnimStart(&a->tx,&cod1ActorXAnim[index].tree))return 0;
 for(i=0;i<change.count;i++){
  const c1al14Command_t*c=change.command+i;
  c1XAnimCommand_t cmd={0};
  if(c->kind!=(i==2?109:97)||c->node!=nodes[(i+1)%3])return 0;
  cmd.kind=i==2?C1XANIM_SET:C1XANIM_CLEAR;
  cmd.target=c->node;cmd.weight=c->weight;cmd.rate=c->rate;cmd.blend=c->blend;
  if(!C1XAnimCommandStage(&a->tx,&cmd,cod1LocoResources.metadata))return 0;
 }
 a->look=change.state;
 return 1;
}
static int ActorMapInitialWrite(C1ActorMapCommand*m){
 C1MapSetReview a={0};
 C1MapInitialSnapshot*before=NULL;
 c1XAnimCommand_t cmd={0};
 const GscActorAnimationRequest*q;
 const C1GARecord*r;
 const cod1ActorRecord_t*actor;
 const gentity_t*entity;
 float f[3];
 int ok=0,live;
 if(cod1MapReview||cod1GenericOperation.busy||!m||!!m->q==!!m->lookNodes)return 0;
 q=m->q;
 if(q&&(
    (q->method!=GSC_ACTOR_ANIMATION_SET&&q->method!=GSC_ACTOR_ANIMATION_KNOB&&
     q->method!=GSC_ACTOR_ANIMATION_KNOB_RESTART)||
    q->notify[0]||q->precision_bits!=53||q->rounding||!q->animation[0].ordinal||
    !ActorGenericBinding(q->animation,q->runtime_identity)))return 0;
 a.empty.lease=m->lease;a.empty.runtime=m->view.instance;a.empty.catalog=m->view.space;
 if(!ActorMapInitialOwner(m,&a,0))return 0;
 r=cod1GenericActors+m->lease.actorIndex;actor=cod1Actors+m->lease.actorIndex;entity=g_entities+m->lease.entity.slot;
 a.items=a.local;a.capacity=4;
 if(m->lookNodes){
  if(!ActorMapStageLook(m,&a,r))goto done;
 }else{
  memcpy(f,q->scalar_bits,sizeof(f));
  cmd.kind=q->method==GSC_ACTOR_ANIMATION_SET?C1XANIM_SET:C1XANIM_KNOB;
  cmd.restart=q->method==GSC_ACTOR_ANIMATION_KNOB_RESTART;
  cmd.target=q->animation[0].ordinal;cmd.weight=f[0];cmd.blend=f[1];cmd.rate=f[2];
  if(!ActorXAnimStageJournal(&a.tx,&cod1ActorXAnim[m->lease.actorIndex].tree,&cmd,cod1LocoResources.metadata))goto done;
 }
 if(!ActorMapReviewRows(&a,r,0)||!ActorMapInitialNodes(&a))goto done;
 before=malloc(sizeof(*before));if(!before)goto done;
 memcpy(&before->actor,actor,sizeof(*actor));memcpy(&before->entity,entity,sizeof(*entity));
 memcpy(&before->graph,r,sizeof(*r));
 if(m->lookNodes)before->clock=cod1ActorLookClocks[m->lease.actorIndex];
 a.snapshot=before;a.snapshotBytes=sizeof(*before);
 cod1MapReview=&a;cod1GenericOperation.busy=1;
 live=m->current(m->ctx)==1;
 cod1GenericOperation.busy=0;cod1MapReview=NULL;
 if(!live||!ActorMapInitialOwner(m,&a,1)||
    (m->lookNodes&&memcmp(&before->clock,cod1ActorLookClocks+m->lease.actorIndex,sizeof(before->clock)))||
    memcmp(&before->actor,actor,sizeof(*actor))||memcmp(&before->entity,entity,sizeof(*entity))||
    memcmp(&before->graph,r,sizeof(*r))||!ActorMapReviewRows(&a,r,1))goto done;
 ok=ActorMapInitialApply(m,&a);
done:
 free(before);C1XAnimDiscard(&a.tx);
 if(a.items!=a.local)free(a.items);
 return ok;
}
static int ActorMapInitialSet(C1ActorMapCommand*m){
 return m&&m->q&&ActorMapInitialWrite(m);
}

/* Before queueing state 9 the original command does not construct a record
 * or start the clip. Verify the selected leaf and current actor in place.
 * Replacement still requires the separate previous-record edit. */
extern GscActorCatalogView G_Cod1MapPrefixView(const cod1ActorBankOwner_t*,
 const GscActorScriptedPrefixHost*,const GscActorScriptedPrefixRequest*,int(*)(void*),void*,int,uint64_t,uint64_t,uint64_t);
typedef struct {
 cod1ActorBankOwner_t bank;GscActorCatalogView view;
 C1MapClipRead clips[2];c1XAnimTree_t tree;
 uint64_t generation,peer,loco;int frame;
} C1MapPrefix;
#include "g_cod1_actor_map_previous.inc"
static int ActorMapPrefixCurrent(FreshPrefixCall*c,const GscActorScriptedPrefixRequest*input,
 int(*current)(void*),void*ctx,C1MapPrefix*m,C1MapPrevious*old,int finish){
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
    cod1NormalOperation.busy||cod1NormalUpdate.busy||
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
    !aux->revision||aux->revision==UINT64_MAX||
    !EntityLinkScripted(a)||(!FreshPrefixReady(a)&&(!old||!cod1MapTrees.projection[i].queued.selection))||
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
 if(!ActorMapPreviousOwner(c,old,finish))return 0;
 view=G_Cod1MapPrefixView(&m->bank,&freshPrefixHost,input,current,ctx,!finish,l->serial,
      old?a->scriptedController.selectionSerial:0,old?old->dispatch:0);
 if(!view.source||view.declared!=C1GA_COUNT-1||!view.definition||!view.nodes||
    view.instance!=r->runtime||view.space!=r->catalog||
    (finish&&!ActorMapSameView(&m->view,&view)))return 0;
 if(!finish)m->view=view;
 args[0]=q->animation;args[1]=q->root;
 return ActorMapReadList(args,q->root_present?2:1,&view,t,m->bank.epoch,m->clips,finish);
}
static int ActorMapPrefixReview(FreshPrefixCall*c,const GscActorScriptedPrefixRequest*input,
 int(*current)(void*),void*ctx,C1MapPrefix*m,int*admitted){
 unsigned i=c->lease.actorIndex;
 C1GARecord*r=cod1GenericActors+i;
 C1MapPrevious*old=NULL;
 C1MapSetReview*check=NULL;
 int ok=0,live;
 if(cod1NormalRecords[i]){
  old=calloc(1,sizeof(*old));
  if(!old)return 0;
  check=&old->review;
  check->snapshot=old;check->snapshotBytes=sizeof(*old);
  check->items=check->local;check->capacity=sizeof(check->local)/sizeof(*check->local);
 }
 if(!ActorMapPrefixCurrent(c,input,current,ctx,m,old,0))goto done;
 if(check){
  if(!C1XAnimStart(&check->tx,&cod1ActorXAnim[i].tree)||
     !ActorMapReviewRows(check,r,0)||check->names!=r->notify->nameCount)goto done;
  cod1MapReview=check;
 }
 cod1GenericOperation.busy=1;
 live=current(ctx)==1&&!cod1GenericOperation.cancelled;
 cod1GenericOperation.busy=0;
 if(check)cod1MapReview=NULL;
 if(!live||!ActorMapPrefixCurrent(c,input,current,ctx,m,old,1))goto done;
 if(check&&(!ActorMapReviewRows(check,r,1)||!ActorMapPreviousCommit(c,old,admitted)))goto done;
 ok=1;
done:
 if(check){
  C1XAnimDiscard(&check->tx);
  if(check->items!=check->local)free(check->items);
 }
 free(old);
 return ok;
}
static int ActorMapPrefixCheck(FreshPrefixCall*c,const GscActorScriptedPrefixRequest*input,
 int(*current)(void*),void*ctx,int*admitted){
 const GscActorScriptedPrefixRequest*q=&c->request;
 C1MapPrefix m={0};
 unsigned n;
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
 return ActorMapPrefixReview(c,input,current,ctx,&m,admitted);
}
/* A gait MAIN can be between ClearAnim, the body blend selection,
 * a named child and the directional weights when damage queues SET 6.
 * Test the structure of each command, not the weight left by its
 * predecessor. The path command still has to own the current selection
 * and pass the same XAnim transaction and note checks as a live gait. */
static int ActorMapPendingGait(unsigned index,const GscActorAnimationRequest*q){
 const unsigned n=q->animation[0].ordinal,root=q->animation[1].ordinal;
 const unsigned parent=cod1GenericDefinitions[n].parent;
 const int all=q->method==GSC_ACTOR_ANIMATION_KNOB_ALL||
    q->method==GSC_ACTOR_ANIMATION_FLAGGED_ALL||q->method==GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART;
 const int named=q->method==GSC_ACTOR_ANIMATION_FLAGGED_KNOB||
    q->method==GSC_ACTOR_ANIMATION_FLAGGED_RESTART||
    q->method==GSC_ACTOR_ANIMATION_FLAGGED_ALL||q->method==GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART;
 const c1XAnimRow_t*row;
 if(!all&&!named&&q->method!=GSC_ACTOR_ANIMATION_SET&&q->method!=GSC_ACTOR_ANIMATION_KNOB)return 0;
 if(!parent||parent>=C1GA_COUNT||parent==n||!cod1GenericDefinitions[parent].children||
    (named?(!q->notify[0]||!memchr(q->notify,0,sizeof(q->notify))):!!q->notify[0]))return 0;
 if(all?(!root||root>=C1GA_COUNT||root==n||!cod1GenericDefinitions[root].children||
    !C1AGT14_Descendant(cod1GenericDefinitions,n,root)):root!=0)return 0;
 if(q->scalar_bits[0]>0x3f800000u||(!q->scalar_bits[0]&&q->method!=GSC_ACTOR_ANIMATION_SET)||
    q->scalar_bits[1]>=0x7f800000u||q->scalar_bits[2]>=0x7f800000u||
    (!q->scalar_bits[2]&&q->method!=GSC_ACTOR_ANIMATION_KNOB))return 0;
 row=C1XAnimGet(&cod1ActorXAnim[index].tree,n);
 /* The normal direct path assigns token ordinal+1. Re-registering the
  * same target allocates a fresh generation even within one clock. */
 return !row||((!row->flag.token||(named&&row->flag.token==n+1))&&
    row->server.goalWeight>=0&&row->server.goalWeight<=1&&
    row->server.currentWeight>=0&&row->server.currentWeight<=1);
}
/* The old notification remains owned until the normal tree transaction
 * replaces it. A queued note must reach the original waiter first. */
static int ActorMapPendingRegistration(const C1GARecord*r,const c1XAnimRow_t*row,unsigned n){
 return row->flag.token==n+1&&r->notify&&r->notify->flags[n].token==row->flag.token&&
        row->registrationGeneration&&r->notify->generation[n]==row->registrationGeneration&&
        row->registrationGeneration<=r->notify->serial&&r->notify->serial!=UINT64_MAX&&
        !r->notify->pending[n]&&!r->notify->pendingTick[n];
}
static int ActorMapPendingSearchStop(const cod1ActorRecord_t*a);
/* A wait may resume after the damage event and before killanimscript.
 * The outgoing MAIN can prepare a paused pose or restart an already
 * weighted node. A nonloopsync group owns the single shot phase shared
 * by the directional clips. The normal transaction validates all child
 * rows and the tree revision before publishing a change. */
static int ActorMapPendingNode(const cod1ActorRecord_t*a,const GscActorAnimationRequest*q){
 const c1XAnimRow_t*row;
 const unsigned n=q->animation[0].ordinal;
 const unsigned index=(unsigned)(a-cod1Actors);
 if(index>=COD1_ACTOR_CAPACITY||!n||n>=C1GA_COUNT)return 0;
 if(a->mapPath.source>=1&&a->mapPath.source<=3)return ActorMapPendingGait(index,q);
 if(a->mapPath.source==GSC_MAP_REACQUIRE){
  /* The outgoing aim waiter can select the shoot group and its
   * stance before SET 6 consumes this search. Only an unnamed,
   * unit-rate blend on the aim tree is valid here. Do not steal a
   * reload, shot or pending event. The normal VM and tree transaction
   * still checks the instruction and all affected descendants. */
  if(q->method==GSC_ACTOR_ANIMATION_KNOB){
   const C1GARecord*r=cod1GenericActors+index;
   const cod1ActorScriptedController_t*m=&a->scriptedController;
   if(a->alive||a->turretMount.currentStack[0]!=2||a->turretMount.mounted||
      a->pathPlanning||a->stationaryGoal||m->force250||m->resumed4||
      q->scalar_bits[0]!=0x3f800000u||q->scalar_bits[2]!=0x3f800000u||
      !ActorAimTarget(n)||!cod1GenericDefinitions[n].children||(cod1GenericDefinitions[n].flags&3u)||
      (n!=13&&cod1GenericDefinitions[n].parent!=13)||
      !r->notify||r->notify->flags[n].token||r->notify->generation[n]||
      r->notify->pending[n]||r->notify->pendingTick[n]||!ActorMapPendingGait(index,q))return 0;
   row=C1XAnimGet(&cod1ActorXAnim[index].tree,n);
   return !row||!row->registrationGeneration;
  }
  /* A named stop leaf may be new, but must never take another
   * notification. The normal gait checks enforce a real ancestor. */
  if(q->method!=GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART||
     q->scalar_bits[0]!=0x3f800000u||q->scalar_bits[2]!=0x3f800000u||
     cod1GenericDefinitions[n].children||!ActorMapPendingSearchStop(a)||
     !ActorMapPendingGait(index,q))return 0;
  row=C1XAnimGet(&cod1ActorXAnim[index].tree,n);
  return !row||!row->flag.token;
 }
 /* A cover MAIN can still update the weights of directional groups in
  * the damage bucket. Its children can change pose or pause the next
  * shot before killanimscript. Require an existing regular blend group
  * in this tree. Do not select a new branch or replace a named node. */
 if(a->turretMount.currentStack[0]==1&&a->mapPath.source>=GSC_MAP_COVER_FIRST&&
    a->mapPath.source<=GSC_MAP_COVER_LAST&&!q->animation[1].ordinal){
  const int branch=cod1GenericDefinitions[n].children!=0;
  const unsigned parent=cod1GenericDefinitions[n].parent;
  const int blend=branch&&q->method==GSC_ACTOR_ANIMATION_SET;
  const int named=q->method==GSC_ACTOR_ANIMATION_FLAGGED_KNOB;
  const int restart=q->method==GSC_ACTOR_ANIMATION_KNOB_RESTART;
  if(blend||(!branch&&(named||restart||(q->method==GSC_ACTOR_ANIMATION_KNOB&&q->scalar_bits[2])))){
   const unsigned p=blend?n:parent;
   const c1XAnimRow_t*group;
   if(!parent||parent>=C1GA_COUNT||parent==n||!cod1GenericDefinitions[parent].children||
      (cod1GenericDefinitions[p].flags&3u)||q->scalar_bits[1]>=0x7f800000u||
      (named?(!q->notify[0]||!memchr(q->notify,0,sizeof(q->notify))):!!q->notify[0]))return 0;
   group=C1XAnimGet(&cod1ActorXAnim[index].tree,p);
   if(!group||group->flag.token||!(group->server.goalWeight>0&&group->server.goalWeight<=1)||
      !(group->server.currentWeight>=0&&group->server.currentWeight<=1))return 0;
   if(blend)return q->scalar_bits[0]&&q->scalar_bits[0]<=0x3f800000u&&q->scalar_bits[2]==0x3f800000u;
   row=C1XAnimGet(&cod1ActorXAnim[index].tree,n);
   return (!row||!row->flag.token)&&q->scalar_bits[0]==0x3f800000u&&
          (restart?!q->scalar_bits[2]:(q->scalar_bits[2]&&q->scalar_bits[2]<0x7f800000u));
  }
 }
 if(q->method!=GSC_ACTOR_ANIMATION_FLAGGED_RESTART&&q->method!=GSC_ACTOR_ANIMATION_KNOB&&
     q->method!=GSC_ACTOR_ANIMATION_SET&&q->method!=GSC_ACTOR_ANIMATION_FLAGGED_ALL&&
      q->method!=GSC_ACTOR_ANIMATION_KNOB_ALL&&q->method!=GSC_ACTOR_ANIMATION_FLAGGED_KNOB)return 0;
 row=C1XAnimGet(&cod1ActorXAnim[index].tree,n);
 /* A resumed combat thread can select a blend group, then name one
  * of its leaves before SET 6 is consumed. The parent can still have
  * zero current weight in the same VM wave. Require a live goal, and
  * leave the task, notify registration and tree commit to the normal
  * transaction. FLAGGED_ALL selects a leaf directly under an ancestor. */
 if(q->method==GSC_ACTOR_ANIMATION_FLAGGED_ALL||q->method==GSC_ACTOR_ANIMATION_KNOB_ALL||
    q->method==GSC_ACTOR_ANIMATION_FLAGGED_KNOB){
  const unsigned root=q->animation[1].ordinal;
  const int base=a->turretMount.currentStack[0],source=a->mapPath.source;
  /* Cover and combat can both resume a child of their outgoing MAIN.
   * For a named leaf, keep the same positive playback domain as gait
   * and the upper limit of C1XAC_Execute. MapSessionPathCommand still
   * checks the exact task family before staging and before commit. */
  const int cover=base==1&&source>=GSC_MAP_COVER_FIRST&&source<=GSC_MAP_COVER_LAST;
  const int leaf=q->method==GSC_ACTOR_ANIMATION_FLAGGED_ALL&&
     (cover||(base==2&&source==GSC_MAP_COMBAT));
  /* A crouched cover task can select its aim group under the body
   * after the hit but before the outgoing MAIN is cancelled. Only the
   * ordinary unnamed group and a real ancestor qualify below. */
  const int group=cover&&q->method==GSC_ACTOR_ANIMATION_KNOB_ALL;
  /* Automatic fire can stage its named leaf at rest, then wait
   * before raising the rate. Keep the parent and flag checks below. */
  const int paused=base==2&&source==GSC_MAP_COMBAT&&
     q->method==GSC_ACTOR_ANIMATION_FLAGGED_KNOB&&!q->scalar_bits[2];
  if((source!=GSC_MAP_COMBAT&&!leaf&&!group)||q->scalar_bits[0]!=0x3f800000u||
     q->scalar_bits[1]>=0x7f800000u||
     (leaf?(q->scalar_bits[2]<0x00800000u||q->scalar_bits[2]>0x42c80000u):(!paused&&q->scalar_bits[2]!=0x3f800000u)))return 0;
  if(row&&row->flag.token){
   /* Exposed combat can repeat a side step on the same loopsync
    * branch. The active leaf must still own the requested event. */
   const C1GARecord*r=cod1GenericActors+index;
   const unsigned p=cod1GenericDefinitions[n].parent;
   if(!leaf||base!=2||!p||p>=C1GA_COUNT||p==n||!cod1GenericDefinitions[p].children||
      (cod1GenericDefinitions[p].flags&3u)!=1u||row->server.goalWeight!=1||
      row->server.currentWeight!=1||row->server.rate!=1||q->scalar_bits[2]!=0x3f800000u||
      !ActorMapPendingRegistration(r,row,n)||
      strncmp(ActorGenericName(r,n),q->notify,sizeof(q->notify)))return 0;
  }
  if(q->method==GSC_ACTOR_ANIMATION_KNOB_ALL){
   if(q->notify[0]||!cod1GenericDefinitions[n].children||(cod1GenericDefinitions[n].flags&3u))return 0;
  }else if(!q->notify[0]||!memchr(q->notify,0,sizeof(q->notify)))return 0;
  else if(cod1GenericDefinitions[n].children){
   /* Automatic fire can pause an idle loopsync branch before the
    * first volley, then restart it with its own registration. Do not
    * take a running group or an event owned by an earlier selection. */
   if(!paused||(cod1GenericDefinitions[n].flags&3u)!=1u||!row||
      row->flag.token||row->registrationGeneration||row->server.goalWeight!=0||
      row->server.currentWeight!=0||row->server.rate!=1)return 0;
  }
  if(q->method==GSC_ACTOR_ANIMATION_FLAGGED_KNOB){
   const unsigned p=cod1GenericDefinitions[n].parent;
   const c1XAnimRow_t*group;
   if(root||!p||p>=C1GA_COUNT||p==n||!cod1GenericDefinitions[p].children||
      (cod1GenericDefinitions[p].flags&3u))return 0;
   group=C1XAnimGet(&cod1ActorXAnim[index].tree,p);
   return group&&!group->flag.token&&group->server.goalWeight>0&&group->server.goalWeight<=1&&
          group->server.currentWeight>=0&&group->server.currentWeight<=1;
  }
  return root&&root<C1GA_COUNT&&root!=n&&cod1GenericDefinitions[root].children&&
    C1AGT14_Descendant(cod1GenericDefinitions,n,root);
 }
 /* Directional locomotion updates the individual blend weights until
  * the outgoing thread receives killanimscript. A zero-weight leaf
  * may already have retired. Never replace a named animation here. */
 if(q->method==GSC_ACTOR_ANIMATION_SET)
  return !q->notify[0]&&!q->animation[1].ordinal&&!cod1GenericDefinitions[n].children&&
      q->scalar_bits[0]&&q->scalar_bits[0]<=0x3f800000u&&
      q->scalar_bits[1]<0x7f800000u&&q->scalar_bits[2]==0x3f800000u&&
      (!row||!row->flag.token);
 /* A volley can resume after damage, before the state transition.
  * Both restart forms must still own the exact registration. The
  * normal path checks the task and commits the new generation. */
 if(q->method==GSC_ACTOR_ANIMATION_FLAGGED_RESTART&&row&&row->flag.token){
  const C1GARecord*r=cod1GenericActors+index;
  const int base=a->turretMount.currentStack[0],source=a->mapPath.source;
  const unsigned sync=cod1GenericDefinitions[n].flags&3u;
  const char*previous;
  if(!((base==1&&source>=GSC_MAP_COVER_FIRST&&source<=GSC_MAP_COVER_LAST)||
       (base==2&&source==GSC_MAP_COMBAT))||
     q->animation[1].ordinal||q->scalar_bits[0]!=0x3f800000u||
     !q->notify[0]||!memchr(q->notify,0,sizeof(q->notify))||
     !cod1GenericDefinitions[n].children||!ActorMapPendingRegistration(r,row,n))return 0;
  previous=ActorGenericName(r,n);
  if(sync==2u)
   return !q->scalar_bits[1]&&q->scalar_bits[2]==0x3f800000u&&
          row->server.goalWeight>0&&row->server.goalWeight<=1&&
          row->server.currentWeight>0&&row->server.currentWeight<=1&&
          !strncmp(previous,q->notify,sizeof(q->notify));
  /* Automatic fire first fades a named loopsync group in at zero
   * rate. Only that settled pause can change to the firing note and
   * weapon rate. A running loop cannot surrender its next event. */
  return sync==1u&&row->server.rate==0&&row->server.goalWeight==1&&
         row->server.currentWeight==1&&previous[0]&&memchr(previous,0,sizeof(q->notify))&&
         strncmp(previous,q->notify,sizeof(q->notify))&&
         q->scalar_bits[1]>=0x00800000u&&q->scalar_bits[1]<=0x3f800000u&&
         q->scalar_bits[2]>=0x00800000u&&q->scalar_bits[2]<=0x42c80000u;
 }
 /* The regular blend parent is selected at unit rate before the
  * paused shot pose. It owns neither a sync phase nor a restart. */
 if(cod1GenericDefinitions[n].children&&(cod1GenericDefinitions[n].flags&3u)!=2u){
  if((cod1GenericDefinitions[n].flags&3u)||q->method!=GSC_ACTOR_ANIMATION_KNOB||
     q->scalar_bits[2]!=0x3f800000u)return 0;
 }else if(q->method==GSC_ACTOR_ANIMATION_KNOB&&q->scalar_bits[2])return 0;
 if(q->method==GSC_ACTOR_ANIMATION_KNOB)
  return !q->notify[0]&&q->scalar_bits[0]==0x3f800000u&&
     q->scalar_bits[1]<0x7f800000u&&(!row||!row->flag.token);
 if(!q->notify[0]||!memchr(q->notify,0,sizeof(q->notify))||q->scalar_bits[1])return 0;
 if(!row||!(row->server.goalWeight>0&&row->server.currentWeight>0))return 0;
 return !row->flag.token;
}
/* Damage can queue SET 6 between the last controller frame and MAIN.
 * Waiters still own their blend-out and interrupt until killanimscript.
 * A waiting restart can only target the existing weighted node. */
static int ActorMapPendingCommand(const cod1ActorRecord_t*a,const GscActorAnimationRequest*q){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const int base=a->turretMount.currentStack[0];
 return (base==4?ActorMapGoalDeath(a):((base==1||base==2)&&ActorDeathLifetime(a)&&
  a->combat.active&&a->goalGraphReceipt&&a->combat.receipt==a->goalGraphReceipt))&&
  a->mapPath.frame&&a->mapPath.frame==m->lastSelectionFrame&&m->selectionSerial&&
  a->mapPath.goal&&(base==4||a->mapPath.goal==a->goal.assignment)&&m->entered&&!m->invalid&&
  GscMapOrdinarySource(m->currentSource)&&m->currentSource!=GSC_MAP_DEATH&&
  m->currentSource==a->mapPath.source&&m->nativeClass268==a->mapPath.kind&&
  (!q||ActorMapPendingNode(a,q)||(q->method==GSC_ACTOR_ANIMATION_ORIENT_MODE&&
    !memcmp(q->notify,"face default",sizeof("face default"))&&
    !q->scalar_bits[0]&&!q->scalar_bits[1]&&!q->scalar_bits[2])||
    (!q->notify[0]&&(q->method==GSC_ACTOR_INTERRUPT_POINT||q->method==GSC_ACTOR_ANIMATION_CLEAR||
   (q->method==GSC_ACTOR_ANIMATION_SET&&!(q->scalar_bits[0]&0x7fffffffu)))));
}
/* The independent face thread can wake in the same interval as a final
 * stance read. The live facial clock still validates the full command,
 * including its animation, registration, pending note and generation. */
static int ActorMapPendingAnimation(const cod1ActorRecord_t*a,const GscActorAnimationRequest*q){
 return ActorMapPendingCommand(a,q)||(q&&ActorMapPendingCommand(a,NULL)&&ActorMapFacialPose(q));
}
static int ActorMapCustomDeathPose(const cod1ActorLease_t*,const cod1ActorRecord_t*);
/* A turretstatechange can wake the gunner between a lethal hit and
 * EXIT 3. His last script still selects the animation and restarts it
 * on the existing mount. Use the same physical pair as the death exit.
 * Identity validation precedes the VM's operand reads. */
static int ActorMapPendingGunner(const cod1ActorLease_t*l,const GscActorAnimationRequest*q){
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(a->alive||a->turretMount.currentStack[0]!=3||!a->turretMount.mounted||
    !ActorMapGunnerDeath(a)||m->currentSource!=a->mapTurret.source||
    !m->entered||m->invalid||m->resumed4||m->actorSerial!=l->serial||
    !m->runtime||!m->catalog||m->nativeClass268||a->motion.busy||
    a->scriptedAux.record!=FRESH_AUX_EMPTY||a->scriptedAux.link!=FRESH_LINK_UNATTACHED||
    !a->mapPath.goal||a->mapPath.goal!=a->goal.assignment||!ActorMapMountedPhysical(l))return 0;
 if(!q)return 1;
 if(q->runtime_identity!=m->runtime||q->catalog_identity!=m->catalog||
    q->notify[0]||!q->animation[0].ordinal||q->animation[1].ordinal)return 0;
 return q->method==GSC_ACTOR_ANIMATION_SET_TURRET||
   (q->method==GSC_ACTOR_ANIMATION_KNOB_RESTART&&
    a->turretAnimRuntime==m->runtime&&a->turretAnimCatalog==m->catalog&&
    a->turretAnim11B4==q->animation[0].ordinal);
}
/* A tracking thread can wake between a lethal hit and killanimscript,
 * or survive the switch to the death MAIN. Only the stored override
 * changes. Death motion uses its own heading throughout. */
static int ActorMapDeathFacing(const cod1ActorLease_t*l,const GscActorAnimationRequest*q){
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 static const GscAnimationLengthRequest empty[6]={{0}};
 if(!G_Cod1ActorReserveSettled())return 0;
 if(m->currentSource==GSC_MAP_CUSTOM){
  const C1FaceFrame*f=cod1FaceFrames+l->actorIndex;
  if(f->frame!=m->lastSelectionFrame||f->tick!=level.previousTime||
     f->done!=1||f->open||f->count||f->nextNote||!ActorMapCustomDeathPose(l,a))return 0;
  if(!q)return 1; /* identity validation before command dispatch */
 }else if(m->currentSource==1){
  /* The outgoing crouch thread can follow its last GetNode() with
   * face angle before SET 6. Revalidate the open frame and the claim
   * at dispatch, even if the script already read this node. */
  cod1ActorLease_t current;C1AC14Node held;
  if(!q||!ActorMapPendingCoverRead(&l->entity,"node",&current)||
     memcmp(l,&current,sizeof(*l))||!ActorClaimRead(l,level.time,&held))return 0;
 }else if(m->currentSource!=GSC_MAP_DEATH||!ActorMapDeathSource(a))return 0;
 return q&&q->method==GSC_ACTOR_ANIMATION_ORIENT_MODE&&
    !memcmp(q->notify,"face angle",sizeof("face angle"))&&!q->scalar_bits[1]&&!q->scalar_bits[2]&&
    !memcmp(q->animation,empty,sizeof(empty))&&m->entered&&!m->invalid&&m->selectionSerial&&
    m->actorSerial==a->serial&&m->lastSelectionFrame==a->mapPath.frame&&
    m->runtime==q->runtime_identity&&m->catalog==q->catalog_identity;
}
static int ActorMapAnimationLease(const GscEntityRef*ref,cod1ActorLease_t*l,
 const GscActorAnimationRequest*q,const GscActorLookRequest*lookNodes){
 const cod1ActorRecord_t*a;
 if(!ActorClockLease(ref,l))return 0;
 a=cod1Actors+l->actorIndex;
 if(a->alive)return 1;
 if(ActorMapPendingAim(a,q,lookNodes))return 1;
 if(lookNodes)return 0;
 if(a->turretMount.currentStack[0]==3)return ActorMapPendingGunner(l,q);
 if(a->turretMount.currentStack[0]!=6){
  if(q&&q->method==GSC_ACTOR_ANIMATION_SET&&a->scriptedController.currentSource==GSC_MAP_CUSTOM)
   return ActorMapDeathAimEnd(l,q);
  const int valid=a->scriptedController.currentSource==GSC_MAP_CUSTOM?
      ActorMapDeathFacing(l,q):ActorMapPendingAnimation(a,q)||
      (a->scriptedController.currentSource==1&&q&&q->method==GSC_ACTOR_ANIMATION_ORIENT_MODE&&
       ActorMapDeathFacing(l,q));
  if(!valid&&q&&q->method==GSC_ACTOR_ANIMATION_FLAGGED_RESTART){
   const unsigned n=q->animation[0].ordinal;
   const c1XAnimRow_t*row=n&&n<C1GA_COUNT?C1XAnimGet(&cod1ActorXAnim[l->actorIndex].tree,n):NULL;
   G_Printf("[map pending restart] owner=%u tick=%d base=%d source=%d node=%u row=%d token=%u active=%d goal=%d\n",
    ref->slot,level.time,a->turretMount.currentStack[0],a->mapPath.source,n,row!=NULL,
    row?(unsigned)row->flag.token:0,row&&row->server.currentWeight>0,row&&row->server.goalWeight>0);
  }
  return valid;
 }
 if(!ActorMapDeathSource(a)||a->scriptedController.currentSource!=GSC_MAP_DEATH)return 0;
 if(!q)return 1; /* identity validation only */
 switch(q->method){
  case GSC_ACTOR_ANIMATION_ORIENT_MODE:
   if(!cod1ActorReserve.record)return ActorMapDeathFacing(l,q);
   return cod1ActorReserve.record==cod1GenericActors+l->actorIndex&&
      cod1ActorReserve.phase.actorSerial==l->serial&&ActorReserveOwnerCurrent(cod1ActorReserve.record,cod1ActorReserve.frame);
  case GSC_ACTOR_ANIMATION_ANIM_MODE:
  case GSC_ACTOR_ANIMATION_SET:case GSC_ACTOR_ANIMATION_KNOB:
  case GSC_ACTOR_ANIMATION_KNOB_RESTART:case GSC_ACTOR_ANIMATION_CLEAR:
  case GSC_ACTOR_ANIMATION_KNOB_ALL:case GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART:
  case GSC_ACTOR_ANIMATION_FLAGGED_RESTART:case GSC_ACTOR_ANIMATION_FLAGGED_KNOB:
  case GSC_ACTOR_ANIMATION_FLAGGED_ALL:case GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART:
  case GSC_ACTOR_ANIMATION_PRONE_NODES:case GSC_ACTOR_ANIMATION_ENTER_PRONE:
  case GSC_ACTOR_ANIMATION_EXIT_PRONE:case GSC_ACTOR_ANIMATION_UPDATE_PRONE:return 1;
  default:return 0;
 }
}
/* An aim waiter can end after EXIT 10 and before SET 6. The outgoing
 * tree still owns the shoot blend group (profile 14, ordinal 13).
 * Drop its weight only when the retained fire bindings actually belong
 * to that group. Do not select or restart a pose, or replace a note. */
static int ActorMapDeathAimEnd(const cod1ActorLease_t*l,const GscActorAnimationRequest*q){
 const unsigned i=l->actorIndex,n=13;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const C1GARecord*r=cod1GenericActors+i;
 static const GscAnimationLengthRequest empty[5]={{0}};
 const c1XAnimRow_t*row;
 unsigned j;
 if(!q||q->method!=GSC_ACTOR_ANIMATION_SET||q->notify[0]||
    q->animation[0].ordinal!=n||memcmp(q->animation+1,empty,sizeof(empty))||
    q->scalar_bits[0]||q->scalar_bits[1]>=0x7f800000u||q->scalar_bits[2]!=0x3f800000u||
    m->currentSource!=GSC_MAP_CUSTOM||m->runtime!=q->runtime_identity||m->catalog!=q->catalog_identity||
    !ActorMapDeathFacing(l,NULL)||!ActorMapAimNodes(a->aimNodes154)||
    !cod1GenericDefinitions[n].children||(cod1GenericDefinitions[n].flags&3u)||
    !r->notify||r->notify->pending[n]||r->notify->pendingTick[n]||r->notify->flags[n].token)return 0;
 for(j=3;j<6;j++){
  const unsigned leaf=a->aimNodes154[j];
  if(leaf>=C1GA_COUNT||cod1GenericDefinitions[leaf].children||
     !C1AGT14_Descendant(cod1GenericDefinitions,leaf,n))return 0;
 }
 row=C1XAnimGet(&cod1ActorXAnim[i].tree,n);
 return row&&!row->flag.token&&row->server.goalWeight>0&&row->server.goalWeight<=1&&
        row->server.currentWeight>=0&&row->server.currentWeight<=1;
}
/* Report only a failed command. No tree, VM or borrow may be
 * re-entered while handling an invalidated receiver. */
static int ActorMapReceiverLost(const GscEntityRef*owner,const char*reason,const C1ActorMapCommand*out){
 if(out){
  unsigned n=owner->slot<MAX_GENTITIES?cod1ActorByEntity[owner->slot]:0;
  const cod1ActorRecord_t*a=n&&n<=COD1_ACTOR_CAPACITY?cod1Actors+n-1:NULL;
  G_Printf("[map receiver] actor=%u time=%d reason=%s live=%d hp=%d source=%d base=%d next=%d "
           "commands=%d frame=%llu/%llu\n",owner->slot,level.time,reason,a?a->alive:-1,
           a?a->nativeData.entity.health:0,a?a->mapPath.source:-1,a?a->turretMount.currentStack[0]:-1,
           a?a->critical.stack[0]:-1,a?a->critical.command_count:-1,
           a?(unsigned long long)a->mapPath.frame:0ULL,a?(unsigned long long)a->scriptedController.lastSelectionFrame:0ULL);
 }
 return 0;
}
static int ActorMapReceiverSelected(const GscEntityRef*input,uint64_t runtime,int now,
 int(*current)(void*),void*ctx,const GscActorAnimationRequest*q,const GscActorLookRequest*lookNodes,C1ActorMapCommand*out){
 const cod1ActorBankOwner_t bank=cod1GenericMapOwner;
 GscEntityRef owner=*input;cod1ActorLease_t lease,after;
 GscActorCatalogView a,b;
 C1MapClipRead*before=out?out->clips:NULL;
 const c1XAnimTree_t*tree;
 uint64_t generation=cod1MapTrees.generation,revision,pose;
 const uint16_t*slots;
 uint64_t peer=cod1GenericMapPeer,look=cod1GenericLookRevision,loco=cod1LocoResources.revision;
 uint64_t face=cod1FaceResources.revision,scripted=cod1ScriptedResources.revision;
 int ok;
 if((q&&lookNodes)||(!!(q||lookNodes)!=!!out)||(q&&input!=&q->entity)||
    (lookNodes&&input!=&lookNodes->entity))return 0;
 if(out)memset(out,0,sizeof(*out));
 if(!cod1EntityReady||level.spawning||owner.epoch!=bank.epoch||cod1GenericOperation.cancelled||
    !ActorMapAnimationLease(&owner,&lease,q,lookNodes)||!G_Cod1ActorPlacedMapDataCurrent(&bank,C1GA_COUNT-1)||
    !C1AGO14_Matches(&cod1GenericSourceOrder,C1GA_COUNT,bank.epoch,bank.program))return ActorMapReceiverLost(&owner,"lease",out);
 tree=ActorMapTreeForLease(&lease);if(!tree)return ActorMapReceiverLost(&owner,"tree",out);
 revision=tree->revision;pose=tree->serverPoseRevision;slots=tree->slots;
 a=G_Cod1MapReceiverView(&bank,input,runtime,now,current,ctx,0,lease.serial);
 if(!a.source||a.declared!=C1GA_COUNT-1||a.instance!=runtime||!a.space||!a.definition)return ActorMapReceiverLost(&owner,"view",out);
 /* The map tree is still keyed by declarations. Never use a compact
  * position as an ordinal or grant Entity playback above its limit. */
 if(!ActorMapReadOperands(q,lookNodes,&a,tree,bank.epoch,before,0))return ActorMapReceiverLost(&owner,"operands",out);
 cod1GenericOperation.busy=1;
 ok=current(ctx)==1&&!cod1GenericOperation.cancelled;
 cod1GenericOperation.busy=0;
 if(!ok||now!=level.time||!cod1EntityReady||level.spawning||memcmp(input,&owner,sizeof(owner))||
    peer!=cod1GenericMapPeer||look!=cod1GenericLookRevision||loco!=cod1LocoResources.revision||
    face!=cod1FaceResources.revision||scripted!=cod1ScriptedResources.revision||
    !G_Cod1ActorPlacedMapDataCurrent(&bank,a.declared)||
    !C1AGO14_Matches(&cod1GenericSourceOrder,C1GA_COUNT,bank.epoch,bank.program)||
    !ActorMapAnimationLease(&owner,&after,q,lookNodes)||memcmp(&lease,&after,sizeof(lease))||
    generation!=cod1MapTrees.generation||ActorMapTreeForLease(&after)!=tree||
    tree->revision!=revision||tree->serverPoseRevision!=pose||tree->slots!=slots)return ActorMapReceiverLost(&owner,"renewal",out);
 b=G_Cod1MapReceiverView(&bank,input,runtime,now,current,ctx,1,after.serial);
 if(!ActorMapSameView(&a,&b)||!ActorMapReadOperands(q,lookNodes,&b,tree,bank.epoch,before,1))return ActorMapReceiverLost(&owner,"confirm",out);
 if(out){
  out->q=q;out->lookNodes=lookNodes;out->current=current;out->ctx=ctx;out->bank=bank;out->lease=lease;out->view=b;
  out->generation=generation;out->revision=revision;out->pose=pose;out->slots=(uintptr_t)slots;
  out->peer=peer;out->look=look;out->loco=loco;out->face=face;out->scripted=scripted;out->now=now;
 }
 return 1;
}
static int ActorMapReceiverValidate(const GscEntityRef*input,uint64_t runtime,int now,
 int(*current)(void*),void*ctx,const GscActorAnimationRequest*q,C1ActorMapCommand*out){
 return ActorMapReceiverSelected(input,runtime,now,current,ctx,q,NULL,out);
}
int G_Cod1ActorPlacedInitReturn(void*unused,const GscPlacedInitReturnRequest*input,char*error,size_t cap,int(*current)(void*),void*context){
 C1PlacedControllerScope*f=&cod1PlacedControllerScope;GscActorInitReturnRequest q;int ok=0;(void)unused;
 if(f->popActive){f->cancelled=1;return 0;}
 if(f->completed)return 0;
 if(!input||!current||!ActorGoalBuffers(input,sizeof(*input),NULL,0,error,cap)||!ActorPlacedControllerPure(f)||
    !f->api.placed_init_return_current||!f->api.storage_separate(f->api.context,error,cap)||
    input->host_now_ms!=f->now||input->init.now_ms!=0||!input->session_id||!input->program_identity||
    !ActorRefEqual(&input->init.entity,&f->lease.entity))return 0;
 q=input->init;q.now_ms=input->host_now_ms;f->borrowed=input;f->seal=*input;f->controllerBorrowed=&q;f->controllerSeal=q;f->vmCurrent=current;f->vmContext=context;f->popActive=1;
 if(ActorPlacedControllerCurrent(f)&&ActorControllerInitReturnSelected(NULL,&q,error,cap,ActorPlacedControllerCurrent,f,2)&&ActorPlacedControllerCurrent(f)){
  /* Native4D89E/4D8A4 stores after actual row4/clock/timers. No ready/init/notify. */
  cod1Actors[f->lease.actorIndex].nativeData.entity.cell01a4=(uint32_t)f->now;
  cod1Actors[f->lease.actorIndex].nativeData.entity.cell01a8=2;f->completed=1;ok=1;
 }
 f->popActive=0;f->borrowed=NULL;f->controllerBorrowed=NULL;f->vmCurrent=NULL;f->vmContext=NULL;
 memset(&f->seal,0,sizeof(f->seal));memset(&f->controllerSeal,0,sizeof(f->controllerSeal));return ok&&!f->cancelled;
}
/* GAME owns admission to the exact current placed row. This is separate from
 * factory and completed-prefix authorities, neither of which is relaxed. */
static int ActorPlacedInitInitialSelected(const GscActorBootstrapServices*input,const cod1ActorLease_t*inputLease,
 GscPlacedInitRun*out,char*error,size_t cap){
 GscActorBootstrapServices api;cod1ActorLease_t lease;cod1ActorRecord_t*a;
 GscEntityExecutionCertificate certificate;GscPlacedInitRun run;int ok;uint64_t program;
 if(!input||!inputLease||!out||ActorGoalPrivate(input,sizeof(*input))||
    !ActorGoalBuffers(inputLease,sizeof(*inputLease),out,sizeof(*out),error,cap)||
    ActorOverlap(input,sizeof(*input),out,sizeof(*out))||ActorOverlap(inputLease,sizeof(*inputLease),out,sizeof(*out))||
    ActorOverlap(input,sizeof(*input),error,cap))return 0;
 api=*input;lease=*inputLease;
 if(!api.current||!api.program_identity||!api.placed_init_initial||!api.storage_separate||
    !api.storage_separate(api.context,input,sizeof(*input))||!api.storage_separate(api.context,inputLease,sizeof(*inputLease))||
    !api.storage_separate(api.context,out,sizeof(*out))||!api.storage_separate(api.context,error,cap)||
    api.current(api.context)!=1||!ActorLeaseValid(&lease)||!G_Cod1ActorBootstrapPostinitCurrent(&lease)||
    !ActorInheritedCertificate(&lease.entity,lease.serial)||cod1PlacedInitCancelled||
    memcmp(input,&api,sizeof(api))||memcmp(inputLease,&lease,sizeof(lease)))return 0;
 a=cod1Actors+lease.actorIndex;
 if(lease.kind!=COD1_ACTOR_LEASE_ACTOR||!a->positionPostinit||!a->placedTargetApplied||a->placedInitAttempted||
    !a->alive||a->initialized||!a->nativeDataInitialized||a->spatial.busy||!a->spatial.linked||
    a->dobj.busy||a->modelBusy||a->modelMethodBusy||a->motion.active||a->goal.assigned||a->criticalBusy||a->scriptStateBusy)
  {EntityError(error,cap,"placed INIT requires unused completed position/target on its current Actor");return 0;}
 a->placedInitAttempted=1;memset(&certificate,0,sizeof(certificate));certificate.owner=lease.entity;
 certificate.serial=lease.serial;certificate.current=ActorInheritedCertificate;memset(&run,0,sizeof(run));
 if(api.placed_init_return_current){C1PlacedControllerScope*f=&cod1PlacedControllerScope;
  if(f->active)return 0;memset(f,0,sizeof(*f));f->active=1;f->now=level.time;f->input=input;f->api=api;f->inputLease=inputLease;f->lease=lease;
 }
 ok=api.placed_init_initial(api.context,&lease.entity,&certificate,&run,error,cap);*out=run;
 if(api.placed_init_return_current){C1PlacedControllerScope*f=&cod1PlacedControllerScope;
  ok=ok&&f->completed&&!f->cancelled&&run.currentstate_completed;memset(f,0,sizeof(*f));
 }
 if(!ok)return 0;
 program=api.program_identity(api.context);
 if(api.current(api.context)!=1||cod1PlacedInitCancelled||!ActorLeaseValid(&lease)||!G_Cod1ActorBootstrapPostinitCurrent(&lease)||
    !ActorInheritedCertificate(&lease.entity,lease.serial)||memcmp(input,&api,sizeof(api))||memcmp(inputLease,&lease,sizeof(lease))||
    !cod1Actors[lease.actorIndex].placedInitAttempted||!ActorRefEqual(&run.entry.entity,&lease.entity)||!run.entry.task_serial||
    !run.runtime_identity||!run.catalog_identity||program!=run.program_identity)
  {EntityError(error,cap,"placed INIT owner retired after actual initial invocation");return 0;}
 return 1;
}

int G_Cod1ActorPlacedInitInitial(const GscActorBootstrapServices*api,const cod1ActorLease_t*lease,GscPlacedInitRun*out,char*error,size_t cap){
 int ok;
 if(cod1PlacedInitBusy){cod1PlacedInitCancelled=1;return 0;}
 if(ActorOverlap(api,api?sizeof(*api):0,&cod1PlacedInitBusy,sizeof(cod1PlacedInitBusy))||
    ActorOverlap(lease,lease?sizeof(*lease):0,&cod1PlacedInitBusy,sizeof(cod1PlacedInitBusy))||
    ActorOverlap(out,out?sizeof(*out):0,&cod1PlacedInitBusy,sizeof(cod1PlacedInitBusy))||
    ActorOverlap(error,cap,&cod1PlacedInitBusy,sizeof(cod1PlacedInitBusy))||
    ActorOverlap(api,api?sizeof(*api):0,&cod1PlacedInitCancelled,sizeof(cod1PlacedInitCancelled))||
    ActorOverlap(lease,lease?sizeof(*lease):0,&cod1PlacedInitCancelled,sizeof(cod1PlacedInitCancelled))||
    ActorOverlap(out,out?sizeof(*out):0,&cod1PlacedInitCancelled,sizeof(cod1PlacedInitCancelled))||
    ActorOverlap(error,cap,&cod1PlacedInitCancelled,sizeof(cod1PlacedInitCancelled)))return 0;
 cod1PlacedInitBusy=1;cod1PlacedInitCancelled=0;
 ok=ActorPlacedInitInitialSelected(api,lease,out,error,cap)&&!cod1PlacedInitCancelled;
 cod1PlacedInitBusy=0;return ok;
}
/* Durable post-cohort read. The old per-row borrowed return scope is gone. */
int G_Cod1ActorPlacedInitCohortCurrent(const cod1ActorLease_t*lease,const GscPlacedInitRun*run){
 const cod1ActorRecord_t*a;const cod1ActorScriptedController_t*m;
 if(!lease||!run||!ActorArguments(lease,sizeof(*lease),NULL,0,NULL,0)||!ActorArguments(run,sizeof(*run),NULL,0,NULL,0)||
  lease->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorLeaseValid(lease)||!ActorInheritedCertificate(&lease->entity,lease->serial)||
  !run->root_pop_observed||!run->entry_scope_released||!run->currentstate_completed||run->entry.status!=GSC_ENTITY_ENTRY_RETURNED||
  !run->entry.task_serial||!ActorRefEqual(&run->entry.entity,&lease->entity)||level.time<0||level.time>INT_MAX-2000)return 0;
 a=cod1Actors+lease->actorIndex;m=&a->scriptedController;
 return a->placedInitAttempted&&!a->initialized&&m->entered&&m->initTask==run->entry.task_serial&&
  m->entered_ms==level.time&&m->timer28==500&&m->timer2c==level.time+50&&m->timer34==level.time+2000&&
  a->nativeData.entity.cell01a4==(uint32_t)level.time&&a->nativeData.entity.cell01a8==2;
}

static int ActorMapFaceBound(unsigned i){
 C1GARecord*r=cod1GenericActors+i;
 C1ActorXAnim*o=cod1ActorXAnim+i;
 C1FaceFrame*f=cod1FaceFrames+i;
 const cod1ActorRecord_t*a=cod1Actors+i;
 return f->selected&&f->scripted&&!f->poisoned&&r->used&&r->nodes&&r->names&&r->notify&&
  r->lease.actorIndex==i&&!memcmp(&r->lease,&f->lease,sizeof(r->lease))&&ActorLeaseValid(&r->lease)&&
  (a->alive||ActorDeathLifetime(a))&&!a->modelBusy&&!a->modelMethodBusy&&!a->spatial.busy&&!a->dobj.busy&&
  (!a->turretMount.mounted||ActorMapMountedPhysical(&r->lease))&&!r->detachedMG&&r->tick==f->tick&&r->runtime==f->runtime&&r->catalog==f->catalog&&
  f->identity&&f->identity==o->identity&&o->identity==r->notify->ownerIdentity&&
  ActorMapTreeForLease(&r->lease)==&o->tree&&r->revision&&r->revision!=UINT64_MAX&&
  r->revision==cod1MapTrees.projection[i].record&&o->tree.revision==cod1MapTrees.projection[i].tree&&
  ActorXAnimCommandNamesCurrent(r)&&ActorReserveProjection(r);
}
static void ActorMapFaceProject(unsigned i){
 cod1MapTrees.projection[i].record=cod1GenericActors[i].revision;
 cod1MapTrees.projection[i].tree=cod1ActorXAnim[i].tree.revision;
}
/* A timed facial restart can wake in the trigger wave after lethal
 * damage queued SET 6. Bind the outgoing owner's closed tree just as
 * for a map-bank restart. The selected death blend cannot start a leaf.
 * The command review rechecks the same mode on both sides of current(). */
static int ActorMapFacePrior(const C1ActorMapCommand*m,C1ActorPoseRead*out){
 const cod1ActorLease_t*l=&m->lease;
 if(!m->q||m->q->method!=GSC_ACTOR_ANIMATION_FLAGGED_RESTART||
    l->actorIndex>=COD1_ACTOR_CAPACITY||!ActorRefEqual(&m->q->entity,&l->entity))return 0;
 return ActorPoseReadBeginMode(&l->entity,m->now,out,!cod1Actors[l->actorIndex].alive)&&
    !memcmp(&out->header.lease,l,sizeof(*l));
}
static int ActorMapFaceCommand(C1ActorMapCommand*m){
 unsigned i=m->lease.actorIndex;
 C1MapSetReview a={0};
 C1ActorXAnimCommand edit={0};
 C1GARecord*r=cod1GenericActors+i;
 int live,ok=0;
 C1ActorPoseRead prior;
 if(cod1MapReview||cod1GenericOperation.busy||m->triggerPose)return 0;
 if(r->tick!=m->now){
  if(!ActorMapFacePrior(m,&prior))return 0;
  m->triggerPose=&prior;
 }
 if(!ActorMapReviewOwner(m,&a,0)||!ActorMapFaceBound(i))goto done;
 edit.owner=cod1ActorXAnim+i;edit.source=edit.stage=r;edit.faceProvider=edit.direct=1;
 a.items=a.local;a.capacity=4;
 if(!C1XAnimStart(&a.tx,&edit.owner->tree)||!ActorMapReviewRows(&a,r,0)||!ActorFaceStageOwned(&edit,m->q))goto done;
 cod1MapReview=&a;cod1GenericOperation.commandGuard=&edit;cod1GenericOperation.busy=1;
 live=m->current(m->ctx)==1;
 cod1GenericOperation.busy=0;cod1GenericOperation.commandGuard=NULL;cod1MapReview=NULL;
 if(!live||!ActorMapReviewOwner(m,&a,1)||!ActorMapFaceBound(i)||!ActorFaceCommandCurrent(&edit)||
    !ActorMapReviewRows(&a,r,1)||!C1XAnimApply(&edit.tx))goto done;
 ActorXAnimPublishRows(&edit);ActorMapFaceProject(i);ok=1;
 G_Printf("[map face] tick=%d slot=%u ordinal=%u name=%s\n",level.time,r->lease.entity.slot,edit.target,edit.name);
 if(m->triggerPose&&g_debugMove.integer>1)
  G_Printf("[face wave] owner=%u tick=%d pose=%d node=%u\n",m->lease.entity.slot,m->now,r->tick,edit.target);
done:
 m->triggerPose=NULL;
 C1XAnimDiscard(&edit.tx);C1XAnimDiscard(&a.tx);if(a.items!=a.local)free(a.items);
 return ok;
}
