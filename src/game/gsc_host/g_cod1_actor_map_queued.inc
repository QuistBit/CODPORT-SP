/* A clock may advance again after its prefix. Keep generation and
 * ownership stable, but read phase and poses from the actual closed frame. */
static int ActorMapDisarmedLeaf(const C1GARecord*r,const c1XAnimTree_t*tree,
 unsigned n,uint64_t slot,uint64_t registration){
 const c1XAnimRow_t*row;
 if(!slot||registration==UINT64_MAX||!ActorMapRecordTracks(r,n,registration,0)||
    r->notify->flags[n].cursor!=-1||r->notify->flags[n].descendant)return 0;
 row=C1XAnimGet(tree,n);
 return row&&row->generation==slot&&!row->registrationGeneration&&
     row->server.goalWeight==1&&row->server.rate==1&&
     !memcmp(&row->flag,r->notify->flags+n,sizeof(row->flag))&&
     !memcmp(&row->server,r->nodes+n,sizeof(row->server));
}
static int ActorMapQueuedTree(const C1MapQueued*q,const cod1ActorLease_t*l,
 const C1GARecord*r,uint64_t identity,uint64_t frame){
 const unsigned i=l->actorIndex;
 return q->selection&&q->selection!=UINT64_MAX&&q->record&&q->lease&&q->lease==l->serial&&
    q->frame&&q->frame==frame&&q->identity&&q->identity==identity&&
    q->aux&&q->aux<UINT64_MAX-1&&r->notify&&r->notify->ownerIdentity==identity&&
    !memcmp(q,&cod1MapTrees.projection[i].queued,sizeof(*q))&&
    ActorMapDisarmedLeaf(r,&cod1ActorXAnim[i].tree,q->ordinal,q->slot,q->registration);
}
/* A final update has already retired the named leaf when a script
 * starts the next animation before EXIT9. Keep the actual zero clip.
 * Its original ordinal is valid for exactly the next frame and only
 * with the same registration, slot, selection and tree. Callers also
 * check the live row and the owning record against the queued edit. */
static int ActorMapReplacementLeaf(const C1NormalRecord*p,unsigned n,uint64_t frame){
 if(!n||n>=C1GA_COUNT)return 0;
 if(p->value.clip)return p->value.clip==n&&!p->endOrdinal&&!p->endFrame&&!p->endSlot&&
    !p->endSelection&&!p->endTree&&!p->endRegistration;
 return p->value.firstUpdate&&p->revision>=3&&p->endOrdinal==n&&
    p->endFrame&&p->endFrame!=UINT64_MAX&&p->endFrame+1==frame&&
    p->endSlot&&p->endSlot==p->mapSlot&&p->endSelection&&p->endSelection==p->mapSelection&&
    p->endTree&&p->endTree==p->mapIdentity&&p->endRegistration&&p->endRegistration==p->mapRegistration;
}
static int ActorMapQueuedSelection(const C1ControllerOperation*o,const C1GARecord*r){
 const C1MapQueued*q=&o->map.queued;
 const cod1ActorLease_t*l=&o->lease;
 const unsigned i=l->actorIndex,n=q->ordinal;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const cod1ActorScriptedAux_t*aux=&a->scriptedAux;
 const C1NormalRecord*p=cod1NormalRecords[i];
 if(!o->map.bank.program||o->kind!=C1CTRL_SELECT||r!=cod1GenericActors+i||
    !ActorMapQueuedTree(q,l,r,o->treeOwnerIdentity,o->q.step.frame_generation)||
    !m->entered||m->invalid||m->resumed4||m->currentSource!=4||!m->lastSelectionFrame||
    m->lastSelectionFrame>=q->frame||m->selectionSerial!=q->selection||
    !a->dobj.present||aux->actorSerial!=l->serial||aux->prefix!=FRESH_PREFIX_QUEUE_COMMITTED||
    aux->admitted!=1||!EntityLinkScripted(a)||
    a->turretMount.currentTop!=1||a->turretMount.currentStack[1]!=9||
    (a->turretMount.currentStack[0]!=4&&
      (!ActorMapRestartPosition(l,a)||!ActorMapScriptedPush(a,q->identity,q->registration)))||
    (a->mapPath.push.selection&&((a->turretMount.currentStack[0]==4&&a->goal.assigned)||
       (a->positionAssignment&&!a->initialGoalAssignment&&a->goal.assignment>1))&&
       aux->link==FRESH_LINK_ATTACHED&&
       (!ActorMapScriptedPush(a,q->identity,q->registration)||
        (!o->map.exited9&&(!p||p->parent.epoch!=l->entity.epoch||
         !ActorRefEqual(&p->parent,&cod1EntityLinks[l->entity.slot].parent)))))||
    (a->mapPath.push.selection&&aux->link==FRESH_LINK_UNATTACHED&&
      !ActorMapScriptedPush(a,q->identity,q->registration))||

    a->critical.top!=1||a->critical.stack[0]!=a->turretMount.currentStack[0]||a->critical.stack[1]!=9)return 0;
 if(o->map.exited9)return !p&&!o->recordPointerBefore&&aux->record==FRESH_AUX_EMPTY&&
     aux->revision==q->aux+1&&!a->critical.command_count;
 return p&&p==o->recordPointerBefore&&p->present&&p->revision==q->record&&
    p->mapSelection==q->selection&&p->mapIdentity==q->identity&&
    p->mapRegistration==q->registration&&p->mapSlot==q->slot&&
    !p->clockSelection&&p->resources==o->resourceRevision&&p->runtime==r->runtime&&p->catalog==r->catalog&&
    !memcmp(&p->lease,l,sizeof(*l))&&p->created<=p->updated&&p->updated==level.previousTime&&
    p->updated<o->now&&p->value.firstUpdate&&C1ASR14_Record(&p->value)&&
    ActorMapReplacementLeaf(p,n,q->frame)&&p->clipNative==cod1GenericSourceOrder.order[n]&&!m->force250&&
    aux->record==FRESH_AUX_OWNED&&aux->revision==q->aux&&a->critical.command_count==1&&
    a->critical.commands[0].operation==1&&a->critical.commands[0].state==9;
}
static int ActorMapReplaceRow(const C1ControllerOperation*o,const cod1ActorRecord_t*a){
 return o->map.bank.program&&!o->map.exited9&&a==o->stage&&
     !memcmp(a,cod1Actors+o->lease.actorIndex,sizeof(*a))&&
     ActorMapQueuedSelection(o,cod1GenericActors+o->lease.actorIndex);
}
