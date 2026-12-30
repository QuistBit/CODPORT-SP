static unsigned position,second,oldMode;
static c1anm14Metadata_t replacement,*saved;
static c1ab14Clip_t*bodyBefore;
static c1XAnimTree_t header;
static c1XAnimRow_t savedRows[128];
static uint16_t savedSlots[C1GA_COUNT];
static C1GARecord record;
static C1GANotifyState state;
static c1atl14Node_t dense[C1GA_COUNT];
static C1GANameEntry nameBefore;
static void priorRow(unsigned n,int named){
    c1XAnimTree_t*t=&cod1ActorXAnim->tree;
    c1XAnimCommand_t cmd={0};c1XAnimTxn_t tx;
    cmd.kind=C1XANIM_SET;cmd.target=n;cmd.weight=cmd.rate=1;cmd.blend=.2f;
    if(named)cmd.token=n+1;
    assert(ActorXAnimStageJournal(&tx,t,&cmd,cod1LocoResources.metadata));
    c1XAnimRow_t*r=C1XAnimEdit(&tx,n);assert(r);
    if(named){
        r->registrationGeneration=++cod1GenericActors->notify->serial;
        assert(ActorGenericNameSet(cod1GenericActors,n,"kept",4));
    }
    if(fault==12&&n==282){r->server.currentWeight=.5f;r->server.goalWeight=0;}
    if((fault==12||fault==13)&&n==284)r->server.currentWeight=r->server.goalWeight=0;
    if(fault==14&&n==273){r->server.currentWeight=1;r->server.remaining=0;r->server.phase=.25f;r->server.cycle=4;}
    assert(C1XAnimCommit(&tx));
}
static void setup_prior(void){
    C1GARecord*r=cod1GenericActors;
    c1XAnimTree_t*t=&cod1ActorXAnim->tree;
    if(!fault)return;
    assert(cod1Actors->nativeData.lookat.parameter==120&&cod1Actors->nativeData.lookat.yawLimits[0]==90&&
           cod1Actors->nativeData.lookat.yawLimits[1]==90);
    assert(ActorGenericFresh(r,&lease,ready.instance,ready.space,level.time));
    /* Controlled prior publication. Neither import nor playback is granted. */
    cod1ActorXAnim->identity=r->notify->ownerIdentity;
    priorRow(282,0);priorRow(284,fault!=10&&fault!=13);
    if(fault==9){
        unsigned extra=0;
        for(unsigned j=0;j<cod1LocoResources.count&&extra<4;j++){
            unsigned n=cod1LocoResources.ordinals[j];
            if(n!=273&&n!=282&&n!=284){priorRow(n,0);++extra;}
        }
        assert(extra==4);
    }
    if(fault==10||fault==14)priorRow(273,fault==10);
    assert(t->high<128&&!cod1ActorXAnim->importChecked);
    for(unsigned i=1;i<=t->high;i++){
        const c1XAnimRow_t*row=t->rows+i;unsigned n=row->ordinal;
        r->nodes[n]=row->server;r->notify->flags[n]=row->flag;
        r->notify->generation[n]=row->registrationGeneration;
    }
    if(fault==7)++r->notify->ownerIdentity;
    if(fault==8)r->notify->pending[284]=r->notify->generation[284];
}
static void beforeCall(void){
    header=cod1ActorXAnim->tree;record=*cod1GenericActors;
    memcpy(savedSlots,header.slots,sizeof(savedSlots));
    if(header.live){
        memcpy(savedRows,header.rows+1,header.high*sizeof(*savedRows));
        state=*record.notify;memcpy(dense,record.nodes,sizeof(dense));
        if(state.nameCount)nameBefore=record.names[0];
    }
}
static int unchanged(void){
    return !memcmp(&header,&cod1ActorXAnim->tree,sizeof(header))&&
        !memcmp(&record,cod1GenericActors,sizeof(record))&&!memcmp(savedSlots,header.slots,sizeof(savedSlots))&&
        (!header.live||(!memcmp(savedRows,header.rows+1,header.high*sizeof(*savedRows))&&
        !memcmp(&state,record.notify,sizeof(state))&&!memcmp(dense,record.nodes,sizeof(dense))&&
        (!state.nameCount||!memcmp(&nameBefore,record.names,sizeof(nameBefore)))));
}
static void inject(void){
    C1MapSetReview*a=cod1MapReview;
    C1LocoLeaf*l=cod1LocoResources.leaf+284;
    unsigned p=cod1GenericDefinitions[284].parent;
    ++observed;rows=a->rows;weights=a->weights;names=a->names;dependencies=a->count;spill=a->items!=a->local;
    assert(ActorGenericPrivate(a,sizeof(*a))&&ActorGenericPrivate(a->items,sizeof(*a->items)));
    assert(C1XAnimRead(&a->tx,273)&&!cod1GenericEpoch&&!cod1GenericReceipt);
    if(fault==14){
        const c1atl14Node_t*c=&C1XAnimRead(&a->tx,273)->server;
        assert(c->phase==.25f&&c->cycle==4);
    }
    if(fault){
        untouched=1;
        for(unsigned j=0;j<a->tx.count;j++)if(a->tx.changes[j].ordinal==284)untouched=0;
        assert(untouched);
    }
    switch(fault){
    case 2:saved=l->metadata;replacement=*saved;l->metadata=&replacement;cod1LocoResources.metadata[284]=&replacement;break;
    case 3:record.names[0].text[0]='x';break;
    case 4:++record.notify->generation[284];break;
    case 5:++cod1GenericActors->revision;break;
    case 6:oldMode=cod1GenericDefinitions[p].flags;cod1GenericDefinitions[p].flags=(l->root->flags&1)?6:5;break;
    case 11:++cod1Actors->serial;++cod1Sentients->serial;break;
    case 13:bodyBefore=l->body;l->body=NULL;break;
    default:return;
    }
    ++changed;
}
static void afterCall(void){
    C1LocoLeaf*l=cod1LocoResources.leaf+284;
    if(changed)switch(fault){
    case 2:l->metadata=saved;cod1LocoResources.metadata[284]=saved;break;
    case 3:record.names[0].text[0]='k';break;
    case 4:--record.notify->generation[284];break;
    case 5:--cod1GenericActors->revision;break;
    case 6:cod1GenericDefinitions[cod1GenericDefinitions[284].parent].flags=oldMode;break;
    case 11:--cod1Actors->serial;--cod1Sentients->serial;break;
    case 13:l->body=bodyBefore;break;
    }
    assert(unchanged());
}
GscActorCatalogView ProbeMapReceiverView(const cod1ActorBankOwner_t*b,const GscEntityRef*r,
 uint64_t runtime,int now,int(*current)(void*),void*ctx,int finish,uint64_t serial){
    GscActorCatalogView v=ObserveView(b,r,runtime,now,current,ctx,finish,serial);
    if(v.command[0].index){
        assert(v.definition==ready.definition&&v.nodes==ready.nodes&&finish==(seen<2?(int)seen:2));
        unsigned n=273;
        assert(v.command[0].parentOrdinal==cod1GenericDefinitions[n].parent);
        assert(v.command[0].index<v.nodes);
        assert(!v.command[1].index);
        if(finish)assert(position==v.command[0].index&&second==v.command[1].index);
        else{position=v.command[0].index;second=v.command[1].index;}
        if(finish==2)++rechecks;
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
    assert(G_Cod1ActorInitializeNativeData(&lease,0,0,NULL,0));
    assert(cod1Actors->alive&&cod1Actors->nativeDataInitialized&&!cod1Actors->dobj.present);
    assert(G_Cod1ActorLeaseCurrent(&lease)&&ActorTopologyStageValid(&lease,0));
    blocked=validations=accepted=invokes=injected=armed=seen=changed=0;
    G_Cod1EntityMapReady();assert(cod1EntityReady);
    assert(v.rows_available==!wide);
    passed=position=second=rechecks=valid=observed=rows=weights=names=dependencies=spill=untouched=0;
    expiry=NULL;expiryCtx=NULL;setup_prior();
}
static void retire_test(void){
    assert(expiry&&!expiry(expiryCtx)&&unchanged());
    printf("review wide=%d case=%d nodes=%u prior=%u views=%u entered=%u changed=%u valid=%u rows=%u weights=%u names=%u deps=%u spill=%u untouched=%u guard=%u\n",
        wide,fault,ready.nodes,header.live,seen,observed,changed,valid,rows,weights,names,dependencies,spill,untouched,blocked);
    fflush(stdout);
    assert(passed==1&&blocked==1&&valid==(fault==0||fault==1||fault==9||fault>=12));
    assert(observed==(fault!=7&&fault!=8&&fault!=10)&&spill==(fault==9));
    assert(!cod1GenericEpoch&&!cod1GenericReceipt&&!cod1ActorXAnim->importChecked);
    assert(G_Cod1ActorRelease(&lease,NULL,0)&&!ActorMapTreeForLease(&lease)&&!cod1ActorXAnim->tree.live);
    assert(!cod1GenericActors->used&&!cod1GenericActors->nodes&&!cod1ActorXAnim->identity&&cod1ActorXAnim->tree.slots);
    printf("retired native=1 dobj=0 record=%d rows=%u retained=1\n",record.used,header.live);
    ActorPoolReset();ActorGenericReset();assert(!cod1MapTrees.ready&&!cod1ActorXAnim->tree.slots);
}
