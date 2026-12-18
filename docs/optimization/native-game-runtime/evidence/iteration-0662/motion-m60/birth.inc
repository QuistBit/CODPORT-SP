/* Map-scoped diagnostic receipts only. The projected +11D0 is NOT a GAME field. */
static struct {
    uint64_t epoch,last;
    unsigned count;
    int failed;
    cod1ActorLease_t bySentient[36];
} m60Birth;
static void M60Born(const cod1ActorLease_t*k,int cleared){
    unsigned i;
    if(m60Birth.failed)return;
    if(!m60Birth.epoch||m60Birth.epoch!=cod1EntityEpoch||!cleared||
       k->entity.epoch!=m60Birth.epoch||!k->entity.generation||
       k->sentientIndex>=36||k->serial<=m60Birth.last||
       m60Birth.bySentient[k->sentientIndex].serial||
       (k->kind==COD1_ACTOR_LEASE_PLAYER?
          (k->entity.slot||k->actorIndex!=COD1_ACTOR_NO_INDEX):
          (k->kind!=COD1_ACTOR_LEASE_ACTOR||!k->entity.slot||k->actorIndex>=32))){
        m60Birth.failed=1;return;
    }
    for(i=0;i<36;i++){
        const cod1ActorLease_t*p=m60Birth.bySentient+i;
        if(p->serial&&(p->actorIndex==k->actorIndex||p->entity.slot==k->entity.slot)){
            m60Birth.failed=1;return;
        }
    }
    memcpy(m60Birth.bySentient+k->sentientIndex,k,sizeof(*k));
    m60Birth.last=k->serial;
    ++m60Birth.count;
}
