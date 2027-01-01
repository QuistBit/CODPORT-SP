/* This operation is authorized only by the actual normal_update callback.
 * SELECT and the phase-six animation callback have already returned. */
extern int G_Cod1MapControllerUpdate(const cod1ActorBankOwner_t*,const GscActorScriptedControllerHost*,
 const GscActorControllerRequest*,int(*)(void*),void*,int,const cod1ActorLease_t*,uint64_t,uint64_t);
static int ActorMapUpdateGrant(const C1ControllerOperation*o,int claim,uint64_t graph){
 const C1ControllerMap*m=&o->map;
 const GscActorControllerRequest*q=&o->q.step;
 const cod1ActorLease_t*l=&o->lease;
 unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a;
 const cod1ActorScriptedController_t*c;
 const C1FaceFrame*f;
 if(o->kind!=C1CTRL_UPDATE||o->inputBytes!=sizeof(*q)||q->locomotion_source||
    !q->frame_generation||q->now_ms!=level.time||q->actor_serial!=l->serial||
    o->now!=level.time||o->epoch!=m->bank.epoch||m->frame!=level.framenum||
    m->placed||m->session||m->service||!ActorRefEqual(&m->source,&l->entity)||
    i>=COD1_ACTOR_CAPACITY||!ActorControllerClosedFrame(o))return 0;
 a=cod1Actors+i;c=&a->scriptedController;f=cod1FaceFrames+i;
 if(!c->entered||!c->initTask||c->invalid||c->actorSerial!=l->serial||!c->selectionSerial||
    c->currentSource!=4||!c->lastSelectionFrame||c->lastSelectionFrame>f->frame||
    c->runtime!=q->runtime_identity||c->catalog!=q->catalog_identity||!a->dobj.present||
    (graph?(claim||!ActorMapRecordGoal(o,a,graph)):!ActorControllerRecordDomain(o,a))||
    a->nativeData.entity.nativeEntityFlags&0x10000u||
    !ActorCriticalReady(l)||f->gameFrame!=level.framenum||f->nextNote||f->identity!=o->treeOwnerIdentity)return 0;
 if(a->spawnCompletion.operation){
  if(a->spawnCompletion.program!=m->bank.program||
     !ActorFactoryCompletedTarget(l,q->runtime_identity,q->catalog_identity))return 0;
 }else if(!FreshBootstrapTarget(l))return 0;
 return G_Cod1MapControllerUpdate(&m->bank,&cod1ControllerHost,o->input,o->current,o->context,
          claim,l,o->treeOwnerIdentity,c->selectionSerial);
}
/* Scripted MAIN and the concurrent face thread have independent leaf
 * generations. The tree serial is a high-water mark, never a leaf ID.
 * Keep the selected row pinned even while a face note starts or retires.
 * The caller also checks the tree projection and the exact slot lifetime. */
static int ActorMapFacialGroup(unsigned,int);
static int ActorMapFacialLeaf(unsigned,const C1MapClipRead*);
/* Dialogue can start before or during a scripted MAIN. The map can own
 * facial clips outside the small unmounted bank. Validate the same
 * facial group and clip as the issuing command, on the live sparse
 * projection. A notification name by itself never authorizes a leaf. */
static int ActorMapFaceRegistration(const C1GARecord*r,const c1XAnimTree_t*tree,const c1XAnimRow_t*row,uint64_t registration){
 const unsigned n=row->ordinal;
 const char*name;
 C1MapClipRead item={0};
 if(!n||n>=C1GA_COUNT||C1XAnimGet(tree,n)!=row||cod1GenericDefinitions[n].children||
    row->registrationGeneration!=r->notify->generation[n]||row->registrationGeneration==registration||
    row->registrationGeneration>r->notify->serial||row->flag.token!=n+1||
    row->flag.clientType||row->flag.descendant||r->notify->pending[n]||r->notify->pendingTick[n]||
    memcmp(&row->flag,r->notify->flags+n,sizeof(row->flag))||
    memcmp(&row->server,r->nodes+n,sizeof(row->server))||
    !ActorMapFacialGroup(n,1)||!ActorMapClipRead(n,r->lease.entity.epoch,&item)||
    !ActorMapFacialLeaf(n,&item))return 0;
 name=ActorGenericName(r,n);
 if(!memchr(name,0,64)||strcmp(name,"animscript faceanim"))return 0;
 return 1;
}
static int ActorMapFaceTrack(const C1GARecord*r,unsigned main,uint64_t registration){
 const c1XAnimTree_t*tree=ActorMapTreeForLease(&r->lease);
 unsigned i,found=0;
 if(!tree||!tree->rows||tree->high>tree->capacity||tree->capacity>tree->count||
    !r->notify->serial||r->notify->serial==UINT64_MAX)return 0;
 for(i=1;i<=tree->high;i++){
  const c1XAnimRow_t*row=tree->rows+i;
  if(!row->generation||row->ordinal==main||!row->registrationGeneration)continue;
  if(found||!ActorMapFaceRegistration(r,tree,row,registration))return 0;
  found=1;
 }
 return found;
}
/* A dialogue can register a face before a body MAIN is selected.
 * Validate the same tree for the initial goal, ordinary entry and PUSH 9.
 * A body token or a pending face event still blocks the handoff. */
static int ActorMapBeforeBody(const C1GARecord*r){
 if(!r||!r->notify||!r->nodes||!r->names)return 0;
 if(!r->notify->nameCount)return !r->notify->serial;
 return r->notify->nameCount==1&&ActorMapFaceTrack(r,0,0);
}
static int ActorMapRecordTracks(const C1GARecord*r,unsigned main,uint64_t registration,int playing){
 unsigned count;
 if(!r||!r->notify||!r->nodes||!r->names||!registration||registration>r->notify->serial||
    !main||main>=C1GA_COUNT||cod1GenericDefinitions[main].children||
    r->notify->generation[main]!=(playing?registration:0)||
    r->notify->flags[main].token!=(playing?main+1:0)||
    r->notify->pending[main]||r->notify->pendingTick[main]||
    (!!ActorGenericName(r,main)[0])!=!!playing||
    (playing&&!memchr(ActorGenericName(r,main),0,64)))return 0;
 count=(unsigned)!!playing;
 if(r->notify->nameCount==count)return 1;
 return r->notify->nameCount==count+1&&ActorMapFaceTrack(r,main,registration);
}
#include "g_cod1_actor_map_finish.inc"
/* Nonempty registrations require the actual active record on a later
 * selection or an update. A named leaf is never an INIT authority. */
#include "g_cod1_actor_map_queued.inc"
static int ActorMapRegisteredLeaf(const C1GARecord*r,const c1XAnimTree_t*tree,unsigned n,uint64_t slot,uint64_t registration){
 const c1XAnimRow_t*row;
 if(!slot||!ActorMapRecordTracks(r,n,registration,1))return 0;
 row=C1XAnimGet(tree,n);
 return row&&row->generation==slot&&row->registrationGeneration==registration&&row->server.goalWeight>0&&
    !memcmp(&row->flag,r->notify->flags+n,sizeof(row->flag))&&
    !memcmp(&row->server,r->nodes+n,sizeof(row->server));
}
/* A link edit and the controller must identify the very same active
 * leaf. A zero clip is reserved for the completion/retirement path. */
static int ActorMapLiveRecord(const C1GARecord*r,const c1XAnimTree_t*tree,const C1NormalRecord*p){
 const unsigned n=p->value.clip;
 if(!n||p->endOrdinal||p->endFrame||p->endSlot||p->endSelection||p->endTree||p->endRegistration||
    n>=C1GA_COUNT||p->clipNative!=cod1GenericSourceOrder.order[n])return 0;
 return ActorMapRegisteredLeaf(r,tree,n,p->mapSlot,p->mapRegistration);
}
/* An Actor can start its first ordinary MAIN straight from INIT.
 * In this case no scripted leaf was ever registered or released. Bind the
 * actual INIT task and tree on the first successful selection. Subsequent
 * requests keep that pair even after MAIN has armed its own notifies. */
static int ActorMapOrdinaryRegistration(const C1ControllerOperation*o,
 const cod1ActorRecord_t*a,const C1GARecord*r){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const cod1ActorRecord_t*prior=o->before;
 if(!o->treeOwnerIdentity||r->notify->ownerIdentity!=o->treeOwnerIdentity||
    !ActorMapRouteDomain(o,a)||m->resumed4)return 0;
 if(!m->selectionSerial)
  return ActorMapBeforeBody(r)&&
    !prior->mapPath.directInit&&!prior->mapPath.directTree;
 if(!GscMapControllerSource(m->currentSource)||m->lastSelectionFrame>=o->q.step.frame_generation||
    m->currentSource!=prior->scriptedController.currentSource||
    m->selectionSerial!=prior->scriptedController.selectionSerial)return 0;
 if(a->mapPath.directInit||a->mapPath.directTree)
  return a->mapPath.directInit&&a->mapPath.directInit==m->initTask&&
    m->initTask==prior->scriptedController.initTask&&a->mapPath.directTree==o->treeOwnerIdentity&&
    a->mapPath.directTree==prior->mapPath.directTree&&a->mapPath.directInit==prior->mapPath.directInit&&
    !a->mapPath.releasedFrame&&!a->mapPath.releasedSelection&&!a->mapPath.releasedLeaf&&
    !a->mapPath.releasedSerial&&!a->mapPath.releasedSlot&&!a->mapPath.releasedTree&&
    ActorMapDirectInitOwner(a,&o->lease,o->map.bank.program);
 return o->treeOwnerIdentity==a->mapPath.releasedTree&&a->mapPath.releasedSerial&&
    r->notify->serial>=a->mapPath.releasedSerial;
}
static int ActorMapRecordRegistration(const C1ControllerOperation*o,const C1GARecord*r){
 const unsigned i=o->lease.actorIndex;
 const C1NormalRecord*p=cod1NormalRecords[i];
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const c1XAnimRow_t*row;
 unsigned n;
 const int freed=!p;
 if(memcmp(&o->map.queued,&cod1MapTrees.projection[i].queued,sizeof(o->map.queued)))return 0;
 if(o->map.queued.selection)return ActorMapQueuedSelection(o,r);
 if(freed){
  if(o->kind==C1CTRL_SELECT&&o->q.step.locomotion_source){
   if(m->currentSource==GSC_MAP_CUSTOM&&m->resumed4){
     /* A dismounted gunner and an arrival on the initial route can
      * enter CUSTOM before any scripted leaf has registered. */
    return ActorMapRouteDomain(o,a)&&ActorCustomResumeSelection(o,a)&&
      m->selectionSerial==o->before->scriptedController.selectionSerial&&
       r->notify->ownerIdentity==o->treeOwnerIdentity&&
       ((a->customReturn.gunTree||a->customReturn.arrivalTree)?
        (a->mapPath.directInit==o->before->mapPath.directInit&&
         a->mapPath.directTree==o->before->mapPath.directTree&&
         ActorMapDirectInitOwner(a,&o->lease,o->map.bank.program)):
        r->notify->serial>=a->mapPath.releasedSerial);
   }
   if(o->q.step.locomotion_source==GSC_MAP_CUSTOM&&m->currentSource==4){
    if(!o->map.exited9||!ActorMapRouteDomain(o,a)||!o->treeOwnerIdentity||
       r->notify->ownerIdentity!=o->treeOwnerIdentity)return 0;
    return ActorMapRegisteredLeaf(r,&cod1ActorXAnim[i].tree,a->mapPath.releasedLeaf,
           a->mapPath.releasedSlot,a->mapPath.releasedSerial);
   }
    /* SET 6 interrupts a weighted leaf. Only a verified linked replacement
     * in this very frame could already have consumed its registration. */
   if(!m->resumed4&&m->currentSource==4&&o->q.step.locomotion_source==GSC_MAP_DEATH){
    n=a->mapPath.releasedLeaf;
    if(!ActorMapRouteDomain(o,a)||!ActorMapBaseDeath(a)||
       a->mapPath.releasedFrame!=m->lastSelectionFrame||
       !m->lastSelectionFrame||m->lastSelectionFrame>=o->q.step.frame_generation||
       a->mapPath.releasedSelection!=m->selectionSerial||!a->mapPath.releasedSlot||
       a->mapPath.releasedTree!=o->treeOwnerIdentity||r->notify->ownerIdentity!=o->treeOwnerIdentity)return 0;
    if(a->mapPath.releasedQueueFrame)
     return a->mapPath.releasedQueueFrame==o->q.step.frame_generation&&
        ActorMapDisarmedLeaf(r,&cod1ActorXAnim[i].tree,n,a->mapPath.releasedSlot,a->mapPath.releasedSerial);
    return ActorMapRegisteredLeaf(r,&cod1ActorXAnim[i].tree,n,
       a->mapPath.releasedSlot,a->mapPath.releasedSerial);
   }
   if(!m->selectionSerial||(!m->resumed4&&GscMapControllerSource(m->currentSource)))
    return ActorMapOrdinaryRegistration(o,a,r);
   /* Registration serials are monotonic. The just-consumed notification
    * must still have its exact cleared leaf on the same actor tree. */
   n=a->mapPath.releasedLeaf;
   if(!ActorMapRouteDomain(o,a)||!m->resumed4||m->currentSource!=4||
      a->mapPath.releasedFrame!=o->q.step.frame_generation||
      a->mapPath.releasedTree!=o->treeOwnerIdentity||
      a->mapPath.releasedSelection!=m->selectionSerial||!a->mapPath.releasedSerial||
      !ActorMapRecordTracks(r,n,a->mapPath.releasedSerial,0)||
      !n||n>=C1GA_COUNT||r->notify->generation[n]||r->notify->flags[n].token||
      r->notify->flags[n].cursor!=-1||r->notify->pending[n]||r->notify->pendingTick[n]||
      ActorGenericName(r,n)[0])return 0;
   row=C1XAnimGet(&cod1ActorXAnim[i].tree,n);
   return row&&row->generation==a->mapPath.releasedSlot&&!row->registrationGeneration&&
     row->server.goalWeight==1&&row->server.rate==1&&
     !memcmp(&row->flag,r->notify->flags+n,sizeof(row->flag))&&
     !memcmp(&row->server,r->nodes+n,sizeof(row->server));
  }
  if(o->kind==C1CTRL_SELECT&&ActorMapScriptedPredecessor(m->currentSource))
   return ActorMapRouteScript(o,a);
  if(o->kind!=C1CTRL_UPDATE)return o->kind==C1CTRL_SELECT?
     ActorMapBeforeBody(r):!r->notify->nameCount&&!r->notify->serial;
  p=&o->recordBefore;
 }
 if((o->kind!=C1CTRL_UPDATE&&o->kind!=C1CTRL_SELECT)||!m->entered||m->invalid||!a->dobj.present||
    !m->selectionSerial||m->currentSource!=4||!m->lastSelectionFrame||
    m->lastSelectionFrame>o->q.step.frame_generation||!p->present||!p->revision||
    p->clockSelection||p->created>o->now||p->updated>o->now||!C1ASR14_Record(&p->value)||
    p->resources!=o->resourceRevision||p->runtime!=r->runtime||p->catalog!=r->catalog||
    memcmp(&p->lease,&o->lease,sizeof(o->lease))||a->scriptedAux.actorSerial!=o->lease.serial||
    a->scriptedAux.prefix!=FRESH_PREFIX_UNUSED||a->scriptedAux.record!=(freed?FRESH_AUX_EMPTY:FRESH_AUX_OWNED)||
    !EntityLinkScripted(a))return 0;
 if(!p->mapSelection||p->mapSelection!=m->selectionSerial||p->mapIdentity!=o->treeOwnerIdentity||
    !p->mapRegistration||!p->mapSlot)return 0;
 n=p->value.clip;
 if(!n)return ActorMapFinishedRegistration(o,r,p,freed);
 return !freed&&ActorMapLiveRecord(r,&cod1ActorXAnim[i].tree,p);
}
static int ActorMapUpdateBound(const C1FaceFrameCall*c){
 const C1ControllerOperation*o=&cod1ControllerOperation;
 const C1ControllerProviderGate*g=&cod1ControllerProviderGate;
 const C1NormalUpdate*u=&cod1NormalUpdate;
 return c&&o->busy&&!o->cancelled&&o->map.bank.program&&o->kind==C1CTRL_UPDATE&&
    u->busy&&!u->cancelled&&u->live&&u->live==o->recordPointerBefore&&u->context==o&&u->current==ActorControllerCurrent&&
    c->current==ActorNormalUpdateCurrent&&c->ctx==u&&c->now==o->now&&c->epoch==o->epoch&&
    !memcmp(&c->lease,&o->lease,sizeof(o->lease))&&ActorRefEqual(&c->owner,&o->lease.entity)&&
    !g->pending&&g->entered==1&&g->frames==1&&g->parent==C1CP_RECORD_UPDATE&&
    g->now==o->now&&ActorRefEqual(&g->owner,&o->lease.entity)&&ActorNormalUpdateScope(u)&&
    ActorMapUpdateGrant(o,0,0);
}
static int ActorMapUpdateFrame(const C1FaceFrameCall*c){
 const C1ControllerOperation*o=&cod1ControllerOperation;
 return c&&cod1FaceFrameOperation==c&&cod1GenericOperation.busy&&!cod1GenericOperation.cancelled&&
    ActorMapUpdateBound(c)&&c->tree==cod1GenericActors+c->lease.actorIndex&&
    c->frame.selected&&c->frame.scripted&&c->frame.done&&!c->frame.open&&!c->frame.count&&!c->frame.nextNote&&
    c->treeIdentity==o->treeOwnerIdentity&&!c->stage.nodes&&!c->xanim&&
    !memcmp(&o->map.tree,&cod1ActorXAnim[c->lease.actorIndex].tree,sizeof(o->map.tree));
}
#include "g_cod1_actor_map_finish_commit.inc"
static int ActorRecordUpdateSample(unsigned n,unsigned native,const c1atl14Node_t*clock,c1arc14Result_t*out){
 const C1ControllerOperation*o=&cod1ControllerOperation;
 const c1ar14Root_t*bank[1];
 C1MapClipRead read={0};
 c1arc14Node_t node={0};
 if(!cod1GenericMapOwner.program)return ActorNormalLeafSample(n,native,clock,out);
 if(!clock||!out||!o->busy||o->cancelled||!o->map.bank.program||o->kind!=C1CTRL_UPDATE||
    !o->recordPointerBefore||o->recordBefore.value.clip!=n||native!=o->recordBefore.clipNative||
    !ActorControllerScope(o)||!ActorMapClipRead(n,o->epoch,&read)||
    native!=cod1GenericSourceOrder.order[n]||memcmp(clock,o->genericHeaderBefore.nodes+n,sizeof(*clock)))return 0;
 bank[0]=cod1LocoResources.leaf[n].root;
 if(!bank[0]||(uintptr_t)bank[0]!=read.root)return 0;
 node.ordinal=native;node.parent=-1;node.leaf=0;node.runtime_present=1;
 node.goalWeight=clock->goalWeight;node.currentWeight=clock->currentWeight;node.phase=clock->phase;
 return C1ARC14_Current(bank,1,&node,1,0,out);
}
