static unsigned position,second;
static c1anm14Metadata_t replacement,*savedMeta;
static void beforeCall(void){armedCommand=0;}
static void inject(void){
    if(fault==1||fault==8){++cod1ActorXAnim->tree.revision;++changed;}
    if(fault==7){++cod1Actors->serial;++cod1Sentients->serial;++changed;}
    if(fault==9){
        C1LocoLeaf*l=cod1LocoResources.leaf+284;
        savedMeta=l->metadata;replacement=*savedMeta;
        l->metadata=&replacement;cod1LocoResources.metadata[284]=&replacement;++changed;
    }
    if(fault==11){++cod1LocoResources.revision;++changed;}
}
static void afterCall(void){
    armedCommand=0;
    assert(!cod1ActorLookOperation.busy);
    switch(fault){
    case 1:case 8:--cod1ActorXAnim->tree.revision;break;
    case 7:--cod1Actors->serial;--cod1Sentients->serial;break;
    case 9:cod1LocoResources.leaf[284].metadata=savedMeta;cod1LocoResources.metadata[284]=savedMeta;break;
    case 11:--cod1LocoResources.revision;break;
    }
}
GscActorCatalogView ProbeMapReceiverView(const cod1ActorBankOwner_t*b,const GscEntityRef*r,
 uint64_t runtime,int now,int(*current)(void*),void*ctx,int finish,uint64_t serial){
    GscActorCatalogView v=ObserveView(b,r,runtime,now,current,ctx,finish,serial);
    if(v.command[0].index){
        assert(v.definition==ready.definition&&v.nodes==ready.nodes&&finish==(seen<2?(int)seen:2));
        unsigned n=fault<6?273:282;
        assert(v.command[0].parentOrdinal==cod1GenericDefinitions[n].parent);
        assert(v.command[0].index<v.nodes);
        if(fault>=6)assert(v.command[1].index&&v.command[1].index!=v.command[0].index&&
            v.command[1].parentOrdinal==cod1GenericDefinitions[284].parent);
        else assert(!v.command[1].index);
        if(finish)assert(position==v.command[0].index&&second==v.command[1].index);
        else{position=v.command[0].index;second=v.command[1].index;}
        if(finish==2)++rechecks;
        if(fault==10&&finish==2&&rechecks==2){++v.command[0].index;++changed;}
        ++seen;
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
    passed=position=second=rechecks=valid=staged=graphChecks=worldCopies=armedCommand=0;
    expiry=NULL;expiryCtx=NULL;
}
static void retire_test(void){
    assert(expiry&&!expiry(expiryCtx));
    printf("scope wide=%d fault=%d nodes=%u index=%u/%u views=%u changed=%u passed=%u guard=%u rechecks=%u staged=%u valid=%u graph=%u copies=%u expired=1\n",
        wide,fault,ready.nodes,position,second,seen,changed,passed,blocked,rechecks,staged,valid,graphChecks,worldCopies);
    assert(passed==1&&changed==(fault!=0&&fault!=6));
    assert(graphChecks==(fault==6)&&!worldCopies);
    assert(blocked==(fault<6)&&staged==(fault<6)&&valid==!fault);
    assert(!cod1GenericActors->used&&!cod1ActorXAnim->tree.live&&!cod1GenericEpoch&&!cod1GenericReceipt);
    assert(G_Cod1ActorRelease(&lease,NULL,0)&&!ActorMapTreeForLease(&lease));
    ActorPoolReset();ActorGenericReset();assert(!cod1MapTrees.ready&&!cod1ActorXAnim->tree.slots);
}
