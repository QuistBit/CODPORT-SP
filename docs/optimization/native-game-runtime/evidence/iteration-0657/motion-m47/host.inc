/* Include after the map clock definitions. No script, timer or queue operations.
 * Internal caller supplies a private stack output. */
int M47Identify(int cursor,int slot,M47Identity *result){
    const C1EntityLink *edge;
    const gentity_t *e;
    const cod1ActorRecord_t *a;
    const cod1ActorScriptedController_t *m;
    const C1GARecord *r;
    const C1FaceFrame *f;
    const c1XAnimTree_t *tree;
    const EntityVisit *v;
    cod1ActorLease_t lease;
    M47Identity x;
    unsigned i,k;
    if(!result || (unsigned)cursor>=MAX_GENTITIES || slot< -1 ||
       !cod1EntityReady || level.restarted || level.spawning || level.time<=0 ||
       cod1EntityLinkBusy || !cod1GenericMapOwner.program || !cod1MapTrees.generation ||
       cod1NativeAnimEnabled || cod1NativeDObjEnabled || cod1GenericEpoch || cod1GenericReceipt ||
       !G_Cod1ActorReserveSettled())return 0;
    memset(&x,0,sizeof(x));
    if(!G_Cod1EntityCapture(g_entities+cursor,&x.outer))return 0;
    edge=cod1EntityLinks+cursor;
    if(edge->parent.epoch){
        if(!ActorRefEqual(&x.outer,&edge->owner) || edge->parent.slot==(unsigned)cursor ||
           !G_Cod1EntitySameAllocation(&edge->parent))return 0;
        x.subject=edge->parent;
    }else x.subject=x.outer;
    k=x.subject.slot;
    if(k<MAX_CLIENTS || k>=MAX_GENTITIES || (slot>=0 && k!=(unsigned)slot) ||
       !cod1ActorByEntity[k] || cod1EntityLinks[k].parent.epoch ||
       !ActorGoalLease(&x.subject,&lease))return 0;
    v=entityVisits+k;
    if((v->frame==level.framenum && v->generation==x.subject.generation && !v->vacant)
          !=(slot>=0))return 0;
    i=lease.actorIndex;
    a=cod1Actors+i;m=&a->scriptedController;e=g_entities+k;
    f=cod1FaceFrames+i;r=cod1GenericActors+i;
    if(!e->r.linked || e->r.bmodel || e->tagParent || e->client || e->physicsObject ||
       e->s.eType!=ET_GENERAL || e->eventTime || e->freeAfterEvent || e->unlinkAfterEvent ||
       e->health<=0 || e->aiInactive || e->think || e->nextthink || e->scriptEvents ||
       level.scriptEntity || recordVisiting || scriptModelThreads[k].playback.recordLive ||
       scriptMotion[k][0].owner.epoch || scriptMotion[k][1].owner.epoch)return 0;
    if(!a->dataInitialized || !a->placedInitAttempted || !a->placedTargetApplied ||
       !a->positionPostinit || a->activation<0 || cod1Sentients[lease.sentientIndex].activation<0 ||
       a->nativeData.entity.nativeKind!=11 || (a->nativeData.entity.nativeEntityFlags&0x10000u) ||
       a->nativeData.entity.cell01a8!=2 || a->nativeData.entity.cell01a4!=(uint32_t)level.time ||
       a->critical.command_count || a->critical.top || a->critical.stack[0]!=4 ||
       a->turretMount.currentTop || a->turretMount.currentStack[0]!=4 || a->turretMount.mounted ||
       !m->initialized || m->invalid || !m->entered || !m->initTask || !m->revision ||
       m->entered_ms!=level.time || m->actorSerial!=lease.serial || !m->runtime || !m->catalog ||
       m->resumed4 || m->currentSource || m->selectionSerial || m->lastSelectionFrame)return 0;
    if(!ActorScriptedClockSelected(i) || f->frame || f->done || f->open || f->count ||
       f->nextNote || f->poisoned || f->tick!=level.time || f->gameFrame!=level.framenum ||
       f->runtime!=m->runtime || f->catalog!=m->catalog || memcmp(&f->lease,&lease,sizeof(lease)) ||
       !f->identity || f->identity!=cod1ActorXAnim[i].identity ||
       !r->used || !r->nodes || !r->notify || r->detachedMG || r->tick!=f->tick ||
       r->runtime!=m->runtime || r->catalog!=m->catalog || memcmp(&r->lease,&lease,sizeof(lease)) ||
       r->notify->ownerIdentity!=f->identity || !ActorReserveProjection(r) ||
       cod1MapTrees.closing || cod1MapTrees.moving || cod1MapTrees.poseBusy ||
       cod1MapTrees.deferred[i].used || cod1GenericOperation.busy || cod1ControllerOperation.busy ||
       !(tree=ActorMapTreeForLease(&lease)) || !r->revision || !tree->revision ||
       cod1MapTrees.projection[i].record!=r->revision ||
       cod1MapTrees.projection[i].tree!=tree->revision)return 0;
    x.serial=lease.serial;x.actor=i;x.sentient=lease.sentientIndex;
    x.identity=f->identity;x.task=m->initTask;x.runtime=m->runtime;x.catalog=m->catalog;
    x.revision=m->revision;x.row=r->revision;x.tree=tree->revision;
    x.program=cod1GenericMapOwner.program;x.bank=cod1MapTrees.generation;
    x.now=level.time;x.previous=level.previousTime;x.frame=level.framenum;
    memcpy(result,&x,sizeof(x));return 1;
}
