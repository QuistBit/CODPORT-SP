/* Diagnostic comparison of an idle prepared Session and immutable GAME
 * catalog metadata. Never callable as a busy VM admission or a playback grant. */
typedef struct {
    cod1ActorBankOwner_t bank;
    GscActorCatalogView compiled,prepared;
    uint64_t peer;
} CatalogSample;
static int SamePrepared(GscActorCatalogView a,GscActorCatalogView b){
    return a.program==b.program&&a.source==b.source&&a.instance==b.instance&&a.space==b.space&&
        a.definition==b.definition&&a.declared==b.declared&&a.nodes==b.nodes&&a.rows_available==b.rows_available;
}
static int CatalogMatches(const CatalogSample *x){
    const cod1ActorBankOwner_t *b=&x->bank;
    GscMapExecutionCertificate m={b->epoch,MapCurrent};
    GscActorCatalogView c=x->compiled,v=x->prepared;
    if(!gscTestSession||gscTestId!=b->id||!b->early||!b->id||!b->epoch||level.restarted||
       gscTestStopRequested||cod1GenericOperation.busy||cod1GenericOperation.cancelled||
       !ActorGenericMapMatches(b)||b->epoch!=G_Cod1EntityMapEpoch()||x->peer!=cod1GenericMapPeer||
       cod1GenericTopology.count!=C1GA_COUNT||
       !C1AGO14_Matches(&cod1GenericSourceOrder,C1GA_COUNT,b->epoch,b->program)||
       c.program!=b->program||!c.source||c.instance||c.declared!=C1GA_COUNT-1||
       v.program!=c.program||v.source!=c.source||v.declared!=c.declared||
       !v.instance||!v.space||!v.definition||!v.nodes)return 0;
    return SamePrepared(v,gsc_session_map_actor_catalog_view(gscTestSession,b->id,b->early,m,1));
}
static int CatalogObserved(CatalogSample sample){
    return CatalogMatches(&sample)&&MapCurrent(sample.bank.epoch)&&CatalogMatches(&sample);
}
/* Compare a staged lease with the data owner. No external call here. */
static int CatalogRecordMatches(CatalogSample sample,const cod1ActorLease_t *lease,
                                uint64_t identity,uint64_t revision,int tick){
    const C1GARecord *r;
    if(!lease||lease->kind!=COD1_ACTOR_LEASE_ACTOR||lease->actorIndex>=COD1_ACTOR_CAPACITY||
       !identity||!revision||level.time!=tick||!ActorLeaseValid(lease)||
       lease->entity.epoch!=sample.bank.epoch||!CatalogMatches(&sample))return 0;
    r=cod1GenericActors+lease->actorIndex;
    return r->used&&r->nodes&&r->notify&&r->names&&r->notify->ownerIdentity==identity&&
        r->revision==revision&&r->tick==tick&&!memcmp(&r->lease,lease,sizeof(*lease))&&
        r->runtime==sample.prepared.instance&&r->catalog==sample.prepared.space;
}
