/* Entity+10C, represented by the one reverse index for Actor and player.
 * A lookup is read only and never manufactures the missing reservation. */
static int SentientLeaseForEntity(const GscEntityRef*ref,cod1ActorLease_t*lease){
    const cod1SentientRecord_t*s;
    unsigned index;
    if(!G_Cod1EntitySameAllocation(ref)||!cod1SentientByEntity[ref->slot])return 0;
    index=cod1SentientByEntity[ref->slot]-1;
    if(index>=COD1_SENTIENT_CAPACITY)return 0;
    s=cod1Sentients+index;
    memset(lease,0,sizeof(*lease));
    lease->entity=*ref;lease->serial=s->serial;lease->actorIndex=s->actorIndex;
    lease->sentientIndex=index;lease->kind=s->kind;
    return ActorLeaseValid(lease);
}
uint64_t G_Cod1PlayerSentientConnect(const GscEntityRef*input){
    GscEntityRef ref;
    cod1ActorLease_t lease;
    cod1SentientRecord_t*s;
    if(!cod1EntityReady || !G_Cod1PlayerLifetimeConnecting(input))return 0;
    ref=*input;
    /* No dispatch between the live connection check and construction. */
    if(!ActorReserve(&ref,&lease,C1_OWNER_CONNECT,NULL,0))return 0;
    s=cod1Sentients+lease.sentientIndex;
    s->defaults.team=2;
    s->defaults.threatbias=0x3f800000u;
    return lease.serial;
}
int G_Cod1PlayerSentientCurrent(const GscEntityRef*input,uint64_t serial){
    cod1ActorLease_t lease;
    return serial && input && !input->slot && cod1EntityReady &&
        SentientLeaseForEntity(input,&lease) && lease.serial==serial &&
        lease.kind==COD1_ACTOR_LEASE_PLAYER;
}
