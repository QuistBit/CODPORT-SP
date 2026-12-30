static uint16_t *storage[97];
static uint64_t generation;
static GscEntityRef allocation(unsigned i){
    GscEntityRef e={77,144+i,3};
    cod1EntityGeneration[e.slot]=3;
    g_entities[e.slot].inuse=qtrue;g_entities[e.slot].s.number=e.slot;
    g_entities[e.slot].r.svFlags=SVF_NOCLIENT;
    return e;
}
static c1XAnimTree_t*header(unsigned i){
    return i<32?&cod1ActorXAnim[i].tree:cod1MapTrees.other+i-32;
}
static void empty_bank(void){
    assert(!cod1MapTrees.ready&&!cod1GenericMapOwner.program&&!cod1GenericTopology.count);
    for(unsigned i=0;i<97;i++){
        assert(!header(i)->slots&&!header(i)->rows&&!header(i)->live);
        if(i<32)assert(!cod1ActorXAnim[i].lease.serial);
    }
}
static void load_test(cod1ActorBankOwner_t*b){
    ActorPoolReset();cod1EntityReady=0;
    level.time=17050;level.num_entities=177;g_gametype.integer=GT_SINGLE_PLAYER;
    cod1ActorSerial=44;
    GscEntityRef e=allocation(0);
    empty_bank();
    assert(cod1MapTrees.generation==generation);
    if(!mode){
        assert(G_Cod1ActorReserve(&e,&lease,NULL,0)&&!ActorMapTreeForLease(&lease));
        uint64_t before=header(96)->revision;
        header(96)->revision=UINT64_MAX;
        assert(!G_Cod1ActorPlacedMapResourcesLoad(b)&&!opened);
        empty_bank();header(96)->revision=before;
        ++cod1EntityGeneration[144];
        assert(!G_Cod1ActorPlacedMapResourcesLoad(b)&&!opened);
        empty_bank();--cod1EntityGeneration[144];
        assert(ActorLeaseValid(&lease)&&generation==cod1MapTrees.generation);
    }
    assert(G_Cod1ActorPlacedMapResourcesLoad(b));
    assert(cod1MapTrees.ready&&cod1MapTrees.generation==++generation);
    for(unsigned i=0;i<97;i++){
        c1XAnimTree_t*t=header(i);
        assert(ActorMapSlotMatches(t)&&!t->rows&&!t->high&&!t->live);
        storage[i]=t->slots;
        for(unsigned j=0;j<i;j++)assert(storage[j]!=storage[i]);
        for(unsigned j=0;j<t->count;j++)assert(!storage[i][j]);
        assert(ActorGenericPrivate(storage[i]+2077,2));
    }
    int reads=opened;
    assert(G_Cod1ActorPlacedMapResourcesLoad(b)&&reads==opened&&generation==cod1MapTrees.generation);
    for(unsigned i=0;i<97;i++)assert(storage[i]==header(i)->slots);
    if(mode){
        assert(!G_Cod1ActorReserve(&e,(cod1ActorLease_t*)storage[96],NULL,0));
        assert(!G_Cod1ActorReserve(&e,&lease,(char*)storage[0],8));
        assert(G_Cod1ActorReserve(&e,&lease,NULL,0));
    }
    assert(lease.serial==45&&!lease.actorIndex&&ActorMapTreeForLease(&lease)==header(0));
}
void prepared(GscSession *session,uint64_t id,GscActorCatalogView v){
    assert(session==gscTestSession&&id==gscTestId);
    gscTestEarlyProgram.consumed=1;ready=v;
    assert(!cod1GenericActors->used&&!header(0)->live&&GscMapActorBankReport(1));
    cod1Actors->alive=cod1Actors->nativeDataInitialized=1;
    assert(G_Cod1ActorLeaseCurrent(&lease)&&ActorTopologyStageValid(&lease,0));
    validations=accepted=invokes=injected=armed=0;
    G_Cod1EntityMapReady();assert(cod1EntityReady);
}
static c1XAnimHandle_t row(c1XAnimTree_t*t){
    c1XAnimTxn_t tx;
    assert(C1XAnimStart(&tx,t)&&C1XAnimEnsure(&tx,273,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS));
    assert(C1XAnimCommit(&tx));
    return C1XAnimHandle(t,273);
}
static void retire_test(void){
    cod1ActorLease_t owners[32],fresh;
    c1XAnimTree_t*t=header(0);
    assert(!cod1GenericActors->used&&ActorMapTreeForLease(&lease)==t&&t->slots==storage[0]);
    if(!mode){
        for(unsigned i=1;i<32;i++){
            GscEntityRef e=allocation(i);
            assert(G_Cod1ActorReserve(&e,owners+i,NULL,0)&&owners[i].actorIndex==i);
            assert(ActorMapTreeForLease(owners+i)==header(i));
        }
        GscEntityRef e=allocation(32);
        assert(!G_Cod1ActorReserve(&e,&fresh,NULL,0));
        c1XAnimHandle_t old=row(t),peer=row(header(31));
        c1XAnimTxn_t pending;
        assert(C1XAnimStart(&pending,t)&&C1XAnimResolve(t,old));
        assert(ActorGenericPrivate(t->rows,sizeof(*t->rows)));
        assert(G_Cod1ActorRelease(&lease,NULL,0)&&!ActorMapTreeForLease(&lease));
        assert(!t->rows&&!t->live&&t->slots==storage[0]&&!C1XAnimResolve(t,old));
        for(unsigned i=0;i<t->count;i++)assert(!t->slots[i]);
        assert(G_Cod1ActorReserve(&e,&fresh,NULL,0)&&!fresh.actorIndex&&fresh.serial!=lease.serial);
        assert(ActorMapTreeForLease(&fresh)==t&&!G_Cod1ActorRelease(&lease,NULL,0));
        assert(!C1XAnimCommit(&pending));C1XAnimDiscard(&pending);
        c1XAnimHandle_t next=row(t);
        assert(old.slot==next.slot&&old.generation!=next.generation&&!C1XAnimResolve(t,old));
        assert(C1XAnimResolve(t,next)&&C1XAnimResolve(header(31),peer));
        assert(G_Cod1ActorRelease(&fresh,NULL,0));
        for(unsigned i=1;i<32;i++)assert(G_Cod1ActorRelease(owners+i,NULL,0));
        printf("reuse headers=97 slots=%u exhausted=1 rollback=2 stale=1 peer=1\n",(unsigned)(97*2078*sizeof(uint16_t)));
    }else assert(G_Cod1ActorRelease(&lease,NULL,0));
    for(unsigned i=0;i<97;i++)assert(!header(i)->live&&storage[i]==header(i)->slots);
    ActorPoolReset();ActorGenericReset();empty_bank();
}
