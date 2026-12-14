extern int wide,fault;
static unsigned seen,position,second,changed;
static c1ab14Clip_t*savedBody;
static c1anm14Metadata_t replacement,*savedMeta;
static unsigned savedFlags;
static char savedEnd;
static void beforeCall(void){
    if(fault==1||fault==7){
        C1LocoLeaf*l=cod1LocoResources.leaf+(fault==1?273:284);
        savedBody=l->body;assert(savedBody);l->body=NULL;++changed;
    }
    if(fault==2){
        unsigned p=cod1GenericDefinitions[273].parent;
        savedFlags=cod1GenericDefinitions[p].flags;
        cod1GenericDefinitions[p].flags=(cod1LocoResources.leaf[273].root->flags&1)?6:5;
        ++changed;
    }
}
static void inject(void){
    C1LocoLeaf*l=cod1LocoResources.leaf+273;
    if(fault==3){
        savedMeta=l->metadata;replacement=*savedMeta;
        l->metadata=&replacement;cod1LocoResources.metadata[273]=&replacement;++changed;
    }else if(fault==4){
        ++cod1Actors->serial;++cod1Sentients->serial;++changed;
    }else if(fault==5){
        char*end=l->metadata->payload[l->metadata->authoredCount];
        savedEnd=*end;*end='?';++changed;
    }
}
static void afterCall(void){
    C1LocoLeaf*l=cod1LocoResources.leaf+273;
    switch(fault){
    case 1:l->body=savedBody;break;
    case 2:cod1GenericDefinitions[cod1GenericDefinitions[273].parent].flags=savedFlags;break;
    case 3:l->metadata=savedMeta;cod1LocoResources.metadata[273]=savedMeta;break;
    case 4:--cod1Actors->serial;--cod1Sentients->serial;break;
    case 5:l->metadata->payload[l->metadata->authoredCount][0]=savedEnd;break;
    case 7:cod1LocoResources.leaf[284].body=savedBody;break;
    }
}
GscActorCatalogView ProbeMapReceiverView(const cod1ActorBankOwner_t*b,const GscEntityRef*r,
 uint64_t runtime,int now,int(*current)(void*),void*ctx,int finish,uint64_t serial){
    GscActorCatalogView v=ObserveView(b,r,runtime,now,current,ctx,finish,serial);
    if(v.command[0].index){
        assert(v.definition==ready.definition&&v.nodes==ready.nodes&&finish==(int)seen);
        unsigned n=fault<6?273:282;
        assert(v.command[0].parentOrdinal==cod1GenericDefinitions[n].parent);
        assert(v.command[0].index<v.nodes);
        if(fault>=6)assert(v.command[1].index&&v.command[1].index!=v.command[0].index&&
            v.command[1].parentOrdinal==cod1GenericDefinitions[284].parent);
        else assert(!v.command[1].index);
        if(finish)assert(position==v.command[0].index&&second==v.command[1].index);
        else{position=v.command[0].index;second=v.command[1].index;}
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
    passed=readsByPhase[0]=readsByPhase[1]=position=second=0;
    if(!fault){
        C1GARecord stage={0},other={0};
        unsigned map[2][25],borrowed=0,marked=0,loops=0,zero=0,total=0;
        C1MapClipRead obs;
        for(unsigned j=0;j<cod1LocoResources.count;j++){
            unsigned n=cod1LocoResources.ordinals[j];
            if(!ActorMapClipRead(n,bank.epoch,&obs)){printf("rejected ordinal=%u\n",n);continue;}
            borrowed+=!!obs.borrowed;marked+=!!obs.notes;loops+=!!(obs.flags&1);zero+=!obs.frequencyBits;++total;
        }
        assert(total&&borrowed&&marked&&loops&&zero);
        assert(!ActorMapClipRead(273,bank.epoch+1,&obs)&&!ActorMapClipRead(0,bank.epoch,&obs));
        cod1Actors->nativeData.lookat.parameter=120;
        cod1Actors->nativeData.lookat.yawLimits[0]=cod1Actors->nativeData.lookat.yawLimits[1]=90;
        assert(ActorGenericFresh(&stage,&lease,ready.instance,ready.space,level.time));
        assert(C1AGT14_SetAnim(cod1GenericDefinitions,stage.nodes,C1GA_COUNT,273,1,.2f,1,0));
        assert(ActorGenericClone(&other,&stage)&&other.nodes!=stage.nodes);
        assert(ActorGenericMGMap(map));
        assert(!ActorLocomotionReady(bank.epoch)&&!ActorLocomotionRoot(273));
        assert(!ActorGenericActiveAssets(&stage,0,0,map,NULL,bank.epoch,NULL));
        assert(!ActorGenericActiveAssets(&other,0,0,map,NULL,bank.epoch,NULL));
        assert(stage.nodes[273].goalWeight&&other.nodes[273].goalWeight&&ActorMapClipRead(273,bank.epoch,&obs));
        printf("scan total=%u borrowed=%u marked=%u loops=%u still=%u leaf273=%u/%u/%u detached=1 legacy=0\n",
            total,borrowed,marked,loops,zero,obs.frames,obs.fps,obs.notes);
        ActorGenericFreeOwned(&other);ActorGenericFreeOwned(&stage);
    }
}
static void retire_test(void){
    printf("clip wide=%d fault=%d nodes=%u index=%u/%u views=%u changed=%u reads=%u/%u passed=%u guard=%u\n",
        wide,fault,ready.nodes,position,second,seen,changed,readsByPhase[0],readsByPhase[1],passed,blocked);
    assert(passed==(fault==0||fault==6)&&changed==!passed);
    assert(!cod1GenericActors->used&&!cod1ActorXAnim->tree.live&&!cod1GenericEpoch&&!cod1GenericReceipt);
    assert(G_Cod1ActorRelease(&lease,NULL,0)&&!ActorMapTreeForLease(&lease));
    ActorPoolReset();ActorGenericReset();assert(!cod1MapTrees.ready&&!cod1ActorXAnim->tree.slots);
}
