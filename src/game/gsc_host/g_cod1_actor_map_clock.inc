/* Execution belongs to the running map's open VM frame. The INIT grant,
 * an arbitrary current() callback and the course bank are not substitutes.
 * The sparse tree owns clock data. The dense projection exists for the
 * rest of GAME and is updated in the same callback-free commit. */
#include "g_cod1_map_clock.h"
typedef struct {
    const C1MCRequest *q;
    C1MCReply *out;
    const GscEntityRef *borrowed;
    C1MCPrepared owner;
    c1XAnimTree_t before;
    int operation;
    const cod1ActorFaceNote_t*bodyNote;
} C1MCOperation;
enum { C1MC_BEGIN_CALL=1,C1MC_STEP_CALL,C1MC_DRAIN_CALL };
static C1MCOperation *cod1MapActorCall;
/* Map clock calls never overlap. C1XAnimStep resets the output count
 * and DecodeFrame initializes every delivered note before use. */
static struct {
 c1agc14Step_t packet;
 C1FaceFrame notes;
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 C1FacePackets packets;
#endif
} cod1MapBodyStep;
static int ActorMapOutsideClock(void){return cod1MapActorCall==NULL;}
static int ActorMapClockPrivate(const void*p,size_t n){
    C1MCOperation*o=cod1MapActorCall;
    return ActorOverlap(p,n,&cod1MapActorCall,sizeof(cod1MapActorCall))||
        ActorOverlap(p,n,&cod1MapBodyStep,sizeof(cod1MapBodyStep))||
        (o&&(ActorOverlap(p,n,o,sizeof(*o))||ActorOverlap(p,n,o->q,sizeof(*o->q))||
             ActorOverlap(p,n,o->out,sizeof(*o->out))));
}
C1MCResources G_Cod1ActorMapClockResources(void){
    C1MCResources a={cod1MapTrees.generation,cod1GenericMapPeer,cod1GenericLookRevision,
                     cod1LocoResources.revision,cod1FaceResources.revision,cod1ScriptedResources.revision};
    return a;
}
/* Only the controller for the transferred MAIN can reuse its journal.
 * The driver's regular PREPARE/STEP and other Actors remain excluded. */
static int ActorMapReservedClock(const C1MCOperation*o){
    const C1ControllerAnimationOperation*c=&cod1ControllerAnimation;
    const C1MapControllerStep*m=&c->map;
    return !cod1MapActorCall&&c->busy&&!c->cancelled&&m->mapped&&!m->address&&
        c->lease.actorIndex<COD1_ACTOR_CAPACITY&&!o->owner.model&&!o->owner.body&&
        !o->operation&&!o->q->stage&&m->selection==cod1ActorReserve.phase.selection&&
        !memcmp(&m->frame,o->q,sizeof(m->frame))&&!memcmp(&m->owner,&o->owner,sizeof(m->owner))&&
        !memcmp(&c->lease,&o->owner.lease,sizeof(c->lease))&&o->owner.identity==cod1ActorReserve.identity&&
        !memcmp(&c->lease,&cod1ActorReserve.lease,sizeof(c->lease))&&
        ActorMapReservedMain(cod1Actors+c->lease.actorIndex,&c->q);
}
/* The Look host takes the busy flag between admission and revalidation.
 * Only the same operation can re-read its controller's animation clock. */
static int ActorMapClockReadOwner(const C1MCOperation*o,uint64_t lookSerial){
    const C1MCRequest*q=o->q;
    const cod1ActorLease_t*l=&o->owner.lease;
    unsigned i=l->actorIndex;
    C1MCResources resources=G_Cod1ActorMapClockResources();
    const cod1ActorRecord_t*a;
    const cod1ActorScriptedController_t*m;
    const C1GARecord*r;
    const C1ActorXAnim*x;
    const C1FaceFrame*f;
    cod1ActorLease_t current;
    if(i>=COD1_ACTOR_CAPACITY||!o->owner.identity||!cod1EntityActive||!cod1EntityReady||
       level.restarted||level.spawning||q->now!=level.time||q->previous!=level.previousTime||
       q->gameFrame!=level.framenum||!q->generation||cod1NativeAnimEnabled||cod1NativeDObjEnabled||
       !ActorPlacedMapDataBound(&q->binding.bank,C1GA_COUNT-1)||
       q->binding.bank.program!=q->binding.key.program||
       !C1AGO14_Matches(&cod1GenericSourceOrder,C1GA_COUNT,cod1EntityEpoch,q->binding.key.program)||
       !resources.bankGeneration||memcmp(&resources,&q->binding.resources,sizeof(resources))||
       cod1MapTrees.closing||cod1MapTrees.poseBusy||cod1MapTrees.moving||cod1MapTrees.deferred[i].used||
       cod1MapReview||cod1DisplacedReview||
       (lookSerial?(!cod1ActorLookOperation.busy||cod1ActorLookOperation.cancelled||
          cod1ActorLookOperation.serial!=lookSerial):cod1ActorLookOperation.busy)||
       (!G_Cod1ActorReserveSettled()&&!ActorMapReservedClock(o))||
       cod1ControllerOperation.busy||cod1ActorCriticalBusy||cod1NormalOperation.busy||cod1NormalUpdate.busy||
       cod1TurretAnimationOperation.busy||freshOperation.busy||
       !ActorClockLease(&l->entity,&current)||memcmp(l,&current,sizeof(current)))return 0;
    /* The freshly built Actor lease already proves the allocation, both
     * reverse indices and the sentient serial. No callout or state write
     * separates these reads. Keep the critical-state gate and the distinct
     * script generation check, including a vehicle handoff. */
    if(!cod1EntityReady||level.spawning||level.restarted||cod1Actors[l->actorIndex].criticalBusy||
       !EntityValidate(NULL,&l->entity))return 0;
    a=cod1Actors+i;m=&a->scriptedController;
    r=cod1GenericActors+i;f=cod1FaceFrames+i;x=cod1ActorXAnim+i;
    if(!m->initialized||!m->entered||!m->initTask||m->invalid||m->actorSerial!=l->serial||
       m->runtime!=q->binding.key.runtime||m->catalog!=q->binding.key.catalog||
       !f->selected||!f->scripted||f->poisoned||f->runtime!=m->runtime||f->catalog!=m->catalog||
       f->identity!=o->owner.identity||memcmp(&f->lease,l,sizeof(*l))||
       (a->turretMount.mounted&&!ActorMapMountedPhysical(l))||
       !ActorMapLookModel(l,a)||!r->used||r->detachedMG||r->tick!=f->tick||
       r->runtime!=m->runtime||r->catalog!=m->catalog||memcmp(&r->lease,l,sizeof(*l))||
       !r->nodes||!r->names||!r->notify||r->notify->ownerIdentity!=o->owner.identity||
       x->identity!=o->owner.identity||x->importChecked||x->importedRevision||
       x->commandBaseValid||x->closureBaseValid||!ActorReserveProjection(r)||
       ActorMapTreeForLease(l)!=&x->tree||!x->tree.revision||x->tree.revision!=cod1MapTrees.projection[i].tree||
       !r->revision||r->revision!=cod1MapTrees.projection[i].record)return 0;
    return a->spawnCompletion.operation?
        a->spawnCompletion.program==q->binding.key.program&&ActorFactoryCompletedTarget(l,m->runtime,m->catalog):
        FreshBootstrapTarget(l);
}
static int ActorMapClockOwner(const C1MCOperation*o){
    return ActorMapClockReadOwner(o,0);
}
static int ActorMapClockCurrent(void*p){
    C1MCOperation*o=cod1MapActorCall;
    return o&&o==p&&G_Cod1GscMapClockCurrent(o->q,o->out,0)&&ActorMapClockOwner(o);
}
#include "g_cod1_actor_map_step.inc"
static int ActorMapClockCallBound(const C1FaceFrameCall*c){
    const C1MCOperation*o=cod1MapActorCall;
    if(!o)return ActorMapStepCallBound(c)||ActorMapUpdateBound(c);
    return c&&c->ctx==o&&c->current==ActorMapClockCurrent&&c->now==o->q->now&&
        c->borrowed==o->borrowed&&ActorRefEqual(&c->owner,&o->owner.lease.entity)&&!memcmp(&c->lease,&o->owner.lease,sizeof(c->lease))&&
        ((o->operation==C1MC_BEGIN_CALL&&o->q->stage==C1MC_PREPARE)||
         ((o->operation==C1MC_STEP_CALL||o->operation==C1MC_DRAIN_CALL)&&o->q->stage==C1MC_STEP));
}
/* Only this exact callback finishes by checking its own clock owner.
 * The synchronous operation lives until its issuing call returns.
 * An arbitrary provider may replace both fields before returning. */
static const void*ActorMapClockInput(const C1FaceFrameCall*c){
    return c->current==ActorMapClockCurrent&&c->ctx==cod1MapActorCall?cod1MapActorCall:NULL;
}
/* Only the clock's own current callback ends in ActorMapClockOwner.
 * The successful frame fence checks the entire actor, frame and graph.
 * Up to the change walk only local reads follow. Keep both frame checks,
 * including the borrowed allocation and the full tree. Do not retain a
 * result across a write, provider, watched bank, mount or death lease. */
static const void*ActorMapClockCommitOwner(const C1FaceFrameCall*c,const void*checked){
    return checked&&checked==ActorMapClockInput(c)&&c->actor&&c->actor->alive&&
        !c->actor->turretMount.mounted&&!cod1TurretWatches[0].base&&!cod1TurretWatches[1].base?checked:NULL;
}
static int ActorMapClockFrameAfter(const C1FaceFrameCall*c,const void*checked){
    if(!cod1MapActorCall)return ActorMapStepFrame(c)||ActorMapUpdateFrame(c);
    return c&&cod1FaceFrameOperation==c&&cod1GenericOperation.busy&&!cod1GenericOperation.cancelled&&
        ActorMapClockCallBound(c)&&c->tree==cod1GenericActors+c->lease.actorIndex&&
        c->treeIdentity==cod1MapActorCall->owner.identity&&!c->stage.nodes&&
        (checked==cod1MapActorCall||ActorMapClockOwner(cod1MapActorCall))&&
        !memcmp(&cod1MapActorCall->before,&cod1ActorXAnim[c->lease.actorIndex].tree,sizeof(cod1MapActorCall->before));
}
static int ActorMapClockFrame(const C1FaceFrameCall*c){
    return ActorMapClockFrameAfter(c,NULL);
}
/* Shared pre-edit review. A predictive step borrows the same model,
 * metadata, names and numeric rows without taking a frame clock call. */
static int ActorMapReserveBound(const C1GARecord*r,const C1ActorXAnim*x){
    unsigned i=r->lease.actorIndex;
    return !cod1NativeDObjEnabled&&cod1GenericMapOwner.program&&
        !x->importChecked&&!x->importedRevision&&!x->closureBaseValid&&!x->commandBaseValid&&
        !cod1MapTrees.closing&&!cod1MapTrees.poseBusy&&!cod1MapTrees.moving&&
        !cod1MapTrees.deferred[i].used&&ActorMapFaceBound(i);
}
static int ActorMapRowsCurrent(C1ActorXAnim*x,const C1GARecord*r){
    C1MapSetReview check={0};
    int ok;
    check.items=check.local;check.capacity=sizeof(check.local)/sizeof(*check.local);
    ok=C1XAnimStart(&check.tx,&x->tree)&&ActorMapReviewRows(&check,r,0);
    C1XAnimDiscard(&check.tx);
    if(check.items!=check.local)free(check.items);
    return ok;
}
static int ActorMapClockRead(const C1FaceFrameCall*c,const C1GARecord*r){
    C1ActorXAnim*x;
    if(!ActorMapClockCallBound(c))return 0;
    if(cod1MapActorCall){if(!ActorMapClockOwner(cod1MapActorCall))return 0;}
    else if(cod1ControllerAnimation.busy){if(!ActorMapStepOwner(&cod1ControllerAnimation))return 0;}
    else if(!ActorMapUpdateBound(c)||!ActorControllerScope(&cod1ControllerOperation))return 0;
    x=cod1ActorXAnim+c->lease.actorIndex;
    if(r!=cod1GenericActors+c->lease.actorIndex||r->notify->nameCount>x->tree.live)return 0;
    if(cod1MapActorCall)cod1MapActorCall->before=x->tree;
    else if(cod1ControllerAnimation.busy)cod1ControllerAnimation.map.before=x->tree;
    else if(memcmp(&cod1ControllerOperation.map.tree,&x->tree,sizeof(x->tree)))return 0;
    return ActorMapRowsCurrent(x,r);
}
static int ActorMapClockChanges(const C1FaceFrameCall*c,const c1XAnimTxn_t*tx,const void*checked){
    unsigned i;
    if(!ActorMapClockFrameAfter(c,checked)||tx!=c->xanim||tx->tree!=&cod1ActorXAnim[c->lease.actorIndex].tree||
       tx->tree->revision!=tx->revision||tx->failed)return 0;
    for(i=0;i<tx->count;i++){
        const c1XAnimChange_t*e=tx->changes+i;
        const c1XAnimRow_t*prior=C1XAnimGet(tx->tree,e->ordinal);
        if(!prior||e->created||c->saved.notify->pending[e->ordinal]||
           memcmp(&prior->server,c->saved.nodes+e->ordinal,sizeof(prior->server))||
           memcmp(&prior->flag,c->saved.notify->flags+e->ordinal,sizeof(prior->flag)))return 0;
        if(e->present&&(prior->registrationGeneration!=e->row.registrationGeneration||
           prior->flag.token!=e->row.flag.token||memcmp(&prior->client,&e->row.client,sizeof(prior->client))))return 0;
    }
    return 1;
}
static int ActorMapClockDeliver(void*p,const cod1ActorFaceNote_t*note){
    C1MCOperation*o=cod1MapActorCall;
    int ok;
    if(!o||o!=p||o->operation!=C1MC_DRAIN_CALL||foleyDelivering||!ActorMapClockCurrent(o))return 0;
    foleyDelivering=note;
    ok=FoleyFrameNoteCurrent(note)&&G_Cod1GscMapClockDeliver(o->q,o->out,note)&&
       FoleyFrameNoteCurrent(note)&&ActorMapClockCurrent(o);
    foleyDelivering=NULL;
    return ok;
}
static int BodyClockBegin(C1MCOperation*,unsigned,C1MCReply*);
static int BodyClockStep(C1MCOperation*,C1MCReply*);
static int ActorMapClockPrepare(C1MCOperation*o,C1MCReply*result){
    const C1MCRequest*q=o->q;
    int slot;
    if(q->slot<4||q->slot>MAX_GENTITIES||level.num_entities<0||level.num_entities>MAX_GENTITIES)return 0;
    for(slot=q->slot;slot<level.num_entities;slot++){
        unsigned i;
        C1FaceFrame*f;
        GscEntityRef owner;
        if(cod1MapTrees.bodyByEntity[slot])
            return !cod1ActorByEntity[slot]&&BodyClockBegin(o,(unsigned)slot,result);
        if(!cod1ActorByEntity[slot])continue;
        i=cod1ActorByEntity[slot]-1;
        if(i>=COD1_ACTOR_CAPACITY||cod1Actors[i].owner.slot!=(unsigned)slot)return 0;
        f=cod1FaceFrames+i;
        if(!f->selected){
            if(cod1Actors[i].scriptedController.entered)return 0;
            continue;
        }
        owner=cod1Actors[i].owner;
        if(!ActorClockLease(&owner,&o->owner.lease)||o->owner.lease.actorIndex!=i)return 0;
        o->borrowed=&owner;o->owner.identity=f->identity;
        if(!ActorMapClockOwner(o)||f->count||f->nextNote||f->open)return 0;
        /* An INIT in this physical frame has no preceding adjacent frame.
         * Its selected clock starts with the next GAME invocation. */
        if(!f->frame&&f->gameFrame==q->gameFrame&&f->tick==q->now&&
           cod1Actors[i].scriptedController.entered_ms==q->now)continue;
        o->operation=C1MC_BEGIN_CALL;
        if(!G_Cod1ActorFaceFrameBegin(&owner,q->now,q->generation,ActorMapClockCurrent,o)||
           !ActorMapClockCurrent(o)||!f->open||f->done||f->frame!=q->generation||f->tick!=q->now)return 0;
        result->found=1;result->prepared=o->owner;
        return 1;
    }
    return 1;
}
/* A current VM bucket can retire a prepared actor. Skip the old visit
 * only after both the allocation and its clock have actually gone.
 * Callers validate the actor index and identity before this read. */
static int ActorMapPreparedState(const C1MCPrepared*row){
 const cod1ActorLease_t*l=&row->lease;
 if(G_Cod1EntitySameAllocation(&l->entity))return 1;
 return !ActorLeaseRecordsValid(l)&&cod1FaceFrames[l->actorIndex].identity!=row->identity?0:-1;
}
static int ActorMapClockStep(C1MCOperation*o,C1MCReply*result){
    const C1MCRequest*q=o->q;
    GscEntityRef owner=q->expected.lease.entity;
    const unsigned i=q->expected.lease.actorIndex;
    C1FaceFrame*f;
    int resume=-1,live;
    if(q->expected.body)return BodyClockStep(o,result);
    if(q->expected.model||i>=COD1_ACTOR_CAPACITY||!q->expected.identity||q->slot<4||q->slot>=MAX_GENTITIES||
       owner.slot!=(unsigned)q->slot||owner.epoch!=cod1EntityEpoch)return 0;
    /* The VM may have freed this entity and installed another allocation.
     * A same-allocation lease or topology mismatch must still fail. */
    live=ActorMapPreparedState(&q->expected);
    if(live<=0)return live==0;
    o->owner=q->expected;o->borrowed=&owner;
    f=cod1FaceFrames+i;
    if(!ActorMapClockOwner(o)||f->frame!=q->generation||!f->open||f->done||
       f->tick!=q->now||f->gameFrame!=q->gameFrame||f->count||f->nextNote)return 0;
    /* 1F3E7 skips the automatic step. Preserve that fact even if the
     * resumed script restores normal animation before the controller. */
    if(cod1Actors[i].nativeData.entity.nativeEntityFlags&0x10000u){
        if(cod1GenericActors[i].revision==UINT64_MAX)return 0;
        f->open=0;
        f->suppressed=ActorMapDeathPlayback(cod1Actors+i)&&ActorMapDeathSource(cod1Actors+i);
        cod1MapTrees.projection[i].record=++cod1GenericActors[i].revision;
        return 1;
    }
    o->operation=C1MC_STEP_CALL;
    if(!G_Cod1ActorFaceFrameStep(&owner,q->now,q->generation,&resume,ActorMapClockCurrent,o)||
       !ActorMapClockCurrent(o)||(resume!=0&&resume!=1))return 0;
    if(f->count){
        o->operation=C1MC_DRAIN_CALL;
        if(!G_Cod1ActorFaceFrameDrain(&owner,q->now,q->generation,ActorMapClockCurrent,
                                      ActorMapClockDeliver,o)||!ActorMapClockCurrent(o))return 0;
    }
    if(f->frame!=q->generation||!!f->open!=resume||!!f->done==resume||
       f->count||f->nextNote||f->tick!=q->now)return 0;
    result->resume=resume;
    return 1;
}
int G_Cod1ActorMapClock(const C1MCRequest*q,C1MCReply*out){
    C1MCOperation operation={0};
    C1MCReply result={0};
    int ok;
    if(!q||!out||cod1MapActorCall||cod1FaceFrameOperation||cod1GenericOperation.busy||
       !G_Cod1GscMapClockCurrent(q,out,1)||
       !G_Cod1ActorPlacedMapDataCurrent(&q->binding.bank,C1GA_COUNT-1))return 0;
    operation.q=q;operation.out=out;
    cod1MapActorCall=&operation;
    ok=q->stage==C1MC_PREPARE?ActorMapClockPrepare(&operation,&result):
        q->stage==C1MC_STEP?ActorMapClockStep(&operation,&result):0;
    cod1MapActorCall=NULL;
    if(!ok||!G_Cod1GscMapClockCurrent(q,out,0))return 0;
    *out=result;
    return 1;
}
