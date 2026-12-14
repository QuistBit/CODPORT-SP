/* Isolated GAME storage transfer. Integrate only at an authenticated
 * conversion boundary, before ActorGenericRetire, after body eviction.
 * No owner can use this routine as a frame, DObj or resource grant. */
#ifndef G_COD1_BODY_ANIMATION_H
#define G_COD1_BODY_ANIMATION_H
typedef struct {
    uint64_t generation,receipt,topology;
    GscEntityRef entity;
    C1GARecord dense;
    C1ActorXAnim sparse;
} C1BodyAnimation;
/* Private holders. No raw row, transaction or handle may escape the holder.
 * External references need its slot, generation and entity allocation. */
static C1BodyAnimation bodyAnimation[64];
static int bodyMoving,bodyCancelled;
typedef struct {
    cod1ActorLease_t lease;
    uint64_t runtime,catalog,receipt,topology,identity;
    uint64_t generation;
    unsigned slot;
    int tick;
} C1BodyMove;
static int BodyMoveCurrent(const C1BodyMove *q){
    unsigned i=q->lease.actorIndex;
    const cod1ActorRecord_t *a;
    const C1BodyAnimation *b;
    const C1GARecord *r;
    const C1ActorXAnim *o;
    if(q->slot>=64 || i>=COD1_ACTOR_CAPACITY || !q->runtime || !q->catalog ||
       !q->identity || !q->topology || !q->receipt || q->tick!=level.time ||
       q->lease.kind!=COD1_ACTOR_LEASE_ACTOR || !ActorLeaseValid(&q->lease) ||
       !cod1NativeAnimEnabled || q->lease.entity.epoch!=cod1GenericEpoch ||
       q->receipt!=cod1GenericReceipt || cod1GenericTopology.count!=C1GA_COUNT ||
       !C1AGO14_Matches(&cod1GenericSourceOrder,C1GA_COUNT,cod1GenericEpoch,q->receipt) ||
       cod1GenericOperation.busy || cod1GenericOperation.cancelled ||
       cod1ActorReserve.owner || cod1ActorReserve.record || cod1ActorReserve.revoked)return 0;
    b=bodyAnimation+q->slot;
    a=cod1Actors+i;r=cod1GenericActors+i;o=cod1ActorXAnim+i;
    return !b->entity.epoch && b->generation==q->generation && b->generation!=UINT64_MAX &&
        !b->dense.nodes && !b->sparse.tree.slots && !a->alive &&
        a->dobj.present && !a->dobj.busy && !a->modelBusy && !a->modelMethodBusy &&
        !a->spatial.busy && a->dobj.summary.topologySerial==q->topology &&
        r->used && r->nodes && r->names && r->notify && r->revision && r->tick==q->tick &&
        r->notify->ownerIdentity==q->identity && r->runtime==q->runtime && r->catalog==q->catalog &&
        !memcmp(&r->lease,&q->lease,sizeof r->lease) && !memcmp(&o->lease,&q->lease,sizeof o->lease) &&
        o->identity==q->identity && o->importChecked && o->importedRevision==r->revision &&
        o->closureBaseValid && o->commandBaseValid && o->tree.slots &&
        o->tree.revision!=UINT64_MAX && o->tree.defs==cod1GenericDefinitions &&
        o->tree.topology==&cod1GenericTopology && o->tree.count==C1GA_COUNT;
}
/* 'current' must check the caller's operation, physical frame, model and
 * destination reservation. It cannot certify these private records. */
static int BodyMoveAnimation(const C1BodyMove *input,int (*current)(void *),void *ctx){
    C1BodyMove q;
    C1BodyAnimation *b;
    C1GARecord *r,header;
    C1ActorXAnim *o,snapshot;
    unsigned i;
    int ok;
    if(bodyMoving){bodyCancelled=1;return 0;}
    if(!input||!current)return 0;
    memcpy(&q,input,sizeof q);
    if(!BodyMoveCurrent(&q))return 0;
    i=q.lease.actorIndex;r=cod1GenericActors+i;o=cod1ActorXAnim+i;b=bodyAnimation+q.slot;
    memcpy(&header,r,sizeof header);
    memcpy(&snapshot,o,sizeof snapshot);
    bodyMoving=1;bodyCancelled=0;
    ok=current(ctx)==1 && !bodyCancelled && !memcmp(input,&q,sizeof q) &&
        BodyMoveCurrent(&q) && ActorGenericReadOwnerCurrent(r,&header,q.identity) &&
        !memcmp(o,&snapshot,sizeof snapshot);
    if(ok){
        /* Single GAME thread. Transfer allocations without touching any row.
         * Leave the source counters as after Destroy so handles and pending
         * transactions cannot be revived by the next Actor in the same slot. */
        b->dense=header;b->sparse=snapshot;
        b->topology=q.topology;b->receipt=q.receipt;
        r->nodes=NULL;r->notify=NULL;r->names=NULL;
        memset(o,0,sizeof *o);
        o->tree.revision=snapshot.tree.revision+1;
        o->tree.serial=snapshot.tree.serial;
        o->tree.serverPoseRevision=snapshot.tree.serverPoseRevision;
        ActorGenericRetire(i,&q.lease.entity);
        b->generation++;b->entity=q.lease.entity;
    }
    bodyMoving=bodyCancelled=0;
    return ok;
}
/* Local disposal only after external readers are gone. No scheduling or
 * ENGINE transfer is implied here. Keep generation across holder reuse. */
static int BodyDropAnimation(unsigned index,uint64_t generation,GscEntityRef owner){
    C1BodyAnimation *b;
    if(bodyMoving){bodyCancelled=1;return 0;}
    if(index>=64 || !generation || !owner.epoch)return 0;
    b=bodyAnimation+index;
    if(generation!=b->generation || !ActorRefEqual(&b->entity,&owner))return 0;
    C1XAnimDestroy(&b->sparse.tree);
    ActorGenericFreeOwned(&b->dense);
    memset(b,0,sizeof *b);
    b->generation=generation;
    return 1;
}
#endif
