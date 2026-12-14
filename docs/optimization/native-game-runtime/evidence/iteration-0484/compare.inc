extern int wide,fault;
GscRuntime*selectedRuntime(GscSession*);
unsigned readDefinition(GscRuntime*,int,int);
void retireDefinition(GscRuntime*);
static unsigned seen,position,changed;
GscActorCatalogView ProbeMapReceiverView(const cod1ActorBankOwner_t*b,const GscEntityRef*r,
 uint64_t runtime,int now,int(*current)(void*),void*ctx,int finish,uint64_t serial){
    GscActorCatalogView v=ObserveView(b,r,runtime,now,current,ctx,finish,serial);
    if(v.command[0].index){
        assert(v.definition==ready.definition&&v.nodes==ready.nodes&&finish==(int)seen);
        assert(v.command[0].index==position&&v.command[0].parentOrdinal==cod1GenericDefinitions[273].parent);
        for(int i=1;i<6;i++)assert(!v.command[i].index&&!v.command[i].parentOrdinal);
        ++seen;
        if(fault==2&&finish){++v.command[0].index;changed++;}
    }
    return v;
}
static void load_test(cod1ActorBankOwner_t*b){
    ActorPoolReset();cod1EntityReady=0;
    level.time=17050;level.num_entities=145;g_gametype.integer=GT_SINGLE_PLAYER;
    cod1ActorSerial=44;cod1EntityGeneration[144]=3;
    g_entities[144].inuse=qtrue;g_entities[144].s.number=144;
    g_entities[144].r.svFlags=SVF_NOCLIENT;
    assert(G_Cod1ActorPlacedMapResourcesLoad(b));
    GscEntityRef e={77,144,3};
    assert(G_Cod1ActorReserve(&e,&lease,NULL,0)&&lease.serial==45&&!lease.actorIndex);
    assert(ActorMapTreeForLease(&lease)==&cod1ActorXAnim[0].tree);
}
void prepared(GscSession*session,uint64_t id,GscActorCatalogView v){
    assert(session==gscTestSession&&id==gscTestId);
    gscTestEarlyProgram.consumed=1;ready=v;
    assert(!cod1GenericActors->used&&!cod1ActorXAnim->tree.live&&GscMapActorBankReport(1));
    cod1Actors->alive=cod1Actors->nativeDataInitialized=1;
    assert(G_Cod1ActorLeaseCurrent(&lease)&&ActorTopologyStageValid(&lease,0));
    blocked=validations=accepted=invokes=injected=armed=seen=changed=0;
    G_Cod1EntityMapReady();assert(cod1EntityReady);
    assert(v.rows_available==!wide);
    position=readDefinition(selectedRuntime(session),wide,mode);
}
static void retire_test(void){
    assert(seen==(mode?(fault==1?1:2):0)&&changed==!!fault);
    assert(blocked==(mode&&!fault)&&!cod1GenericActors->used&&!cod1ActorXAnim->tree.live);
    printf("link wide=%d mode=%d fault=%d nodes=%u entityRows=%d index=%u checks=%u changed=%u guard=%u\n",
        wide,mode,fault,ready.nodes,ready.rows_available,position,seen,changed,blocked);
    assert(G_Cod1ActorRelease(&lease,NULL,0)&&!ActorMapTreeForLease(&lease));
    ActorPoolReset();ActorGenericReset();assert(!cod1MapTrees.ready&&!cod1ActorXAnim->tree.slots);
}
