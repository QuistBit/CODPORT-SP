/* This operation is authorized only by the actual normal_update callback.
 * SELECT and the phase-six animation callback have already returned. */
extern int G_Cod1MapControllerUpdate(const cod1ActorBankOwner_t*,const GscActorScriptedControllerHost*,
 const GscActorControllerRequest*,int(*)(void*),void*,int,const cod1ActorLease_t*,uint64_t,uint64_t);
static int ActorMapUpdateGrant(const C1ControllerOperation*o,int claim){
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
    !ActorControllerRecordDomain(o,a)||a->nativeData.entity.nativeEntityFlags&0x10000u||
    !ActorCriticalReady(l)||f->gameFrame!=level.framenum||f->nextNote||f->identity!=o->treeOwnerIdentity)return 0;
 if(a->spawnCompletion.operation){
  if(a->spawnCompletion.program!=m->bank.program||
     !ActorFactoryCompletedTarget(l,q->runtime_identity,q->catalog_identity))return 0;
 }else if(!FreshBootstrapTarget(l))return 0;
 return G_Cod1MapControllerUpdate(&m->bank,&cod1ControllerHost,o->input,o->current,o->context,
          claim,l,o->treeOwnerIdentity,c->selectionSerial);
}
#include "g_cod1_actor_map_finish.inc"
/* Nonempty registrations require the actual active record on a later
 * selection or an update. A named leaf is never an INIT authority. */
#include "g_cod1_actor_map_queued.inc"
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
   /* The active MAIN may own several live branches. ActorControllerMapSame
    * compares its tree and projection, then capture validates every row.
    * Only the first transition from 9 uses the just-released leaf. */
   if(!m->resumed4&&m->currentSource>=1&&m->currentSource<=3)
    return ActorMapRouteDomain(o,a)&&m->lastSelectionFrame<o->q.step.frame_generation&&
      m->currentSource==o->before->scriptedController.currentSource&&
      m->selectionSerial==o->before->scriptedController.selectionSerial&&
      r->notify->ownerIdentity==o->treeOwnerIdentity&&o->treeOwnerIdentity==a->mapPath.releasedTree&&
      r->notify->serial>=a->mapPath.releasedSerial&&a->mapPath.releasedSerial;
   /* Registration serials are monotonic. The just-consumed notification
    * must still have its exact cleared leaf on the same actor tree. */
   n=a->mapPath.releasedLeaf;
   if(!ActorMapRouteDomain(o,a)||!m->resumed4||m->currentSource!=4||
      a->mapPath.releasedFrame!=o->q.step.frame_generation||
      a->mapPath.releasedTree!=o->treeOwnerIdentity||
      a->mapPath.releasedSelection!=m->selectionSerial||!a->mapPath.releasedSerial||
      a->mapPath.releasedSerial!=r->notify->serial||r->notify->nameCount||
      !n||n>=C1GA_COUNT||r->notify->generation[n]||r->notify->flags[n].token||
      r->notify->flags[n].cursor!=-1||r->notify->pending[n]||r->notify->pendingTick[n]||
      ActorGenericName(r,n)[0])return 0;
   row=C1XAnimGet(&cod1ActorXAnim[i].tree,n);
   return row&&row->generation==a->mapPath.releasedSlot&&!row->registrationGeneration&&
     row->server.goalWeight==1&&row->server.rate==1&&
     !memcmp(&row->flag,r->notify->flags+n,sizeof(row->flag))&&
     !memcmp(&row->server,r->nodes+n,sizeof(row->server));
  }
  if(o->kind!=C1CTRL_UPDATE)return !r->notify->nameCount&&!r->notify->serial;
  p=&o->recordBefore;
 }
 if((o->kind!=C1CTRL_UPDATE&&o->kind!=C1CTRL_SELECT)||!m->entered||m->invalid||!a->dobj.present||
    !m->selectionSerial||m->currentSource!=4||!m->lastSelectionFrame||
    m->lastSelectionFrame>o->q.step.frame_generation||!p->present||!p->revision||
    p->clockSelection||p->created>o->now||p->updated>o->now||!C1ASR14_Record(&p->value)||
    p->resources!=o->resourceRevision||p->runtime!=r->runtime||p->catalog!=r->catalog||
    memcmp(&p->lease,&o->lease,sizeof(o->lease))||a->scriptedAux.actorSerial!=o->lease.serial||
    a->scriptedAux.prefix!=FRESH_PREFIX_UNUSED||a->scriptedAux.record!=(freed?FRESH_AUX_EMPTY:FRESH_AUX_OWNED)||
    a->scriptedAux.link!=FRESH_LINK_UNATTACHED)return 0;
 if(!p->mapSelection||p->mapSelection!=m->selectionSerial||p->mapIdentity!=o->treeOwnerIdentity||
    !p->mapRegistration||p->mapRegistration!=r->notify->serial||!p->mapSlot)return 0;
 n=p->value.clip;
 if(!n)return ActorMapFinishedRegistration(o,r,p,freed);
 if(freed||p->endOrdinal||p->endFrame||p->endSlot||p->endSelection||p->endTree||p->endRegistration||
    n>=C1GA_COUNT||p->clipNative!=cod1GenericSourceOrder.order[n]||
    r->notify->nameCount!=1||r->notify->generation[n]!=p->mapRegistration||
    r->notify->flags[n].token!=n+1||r->notify->pending[n]||r->notify->pendingTick[n]||
    !ActorGenericName(r,n)[0]||!memchr(ActorGenericName(r,n),0,64))return 0;
 row=C1XAnimGet(&cod1ActorXAnim[i].tree,n);
 return row&&row->generation==p->mapSlot&&row->registrationGeneration==r->notify->generation[n]&&row->server.goalWeight>0&&
    !memcmp(&row->flag,r->notify->flags+n,sizeof(row->flag))&&
    !memcmp(&row->server,r->nodes+n,sizeof(row->server));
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
    ActorMapUpdateGrant(o,0);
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
