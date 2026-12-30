extern int wide,fault;
static int(*expiry)(void*);
static void*expiryCtx;
static int visits;
static c1XAnimHandle_t oldBody[64];
static uint64_t previousMap;
static c1anm14Metadata_t replacement,*savedMeta;
GscActorCatalogView ProbeMapReceiverView(const cod1ActorBankOwner_t*b,const GscEntityRef*r,
 uint64_t runtime,int now,int(*current)(void*),void*ctx,int finish,uint64_t serial){
    return ObserveView(b,r,runtime,now,current,ctx,finish,serial);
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
    validations=accepted=invokes=injected=armed=visits=0;
    G_Cod1EntityMapReady();assert(cod1EntityReady);
    assert(v.rows_available==!wide);

    expiry=NULL;expiryCtx=NULL;
}
static void begin_call(const GscActorAnimationRequest*q,int(*cur)(void*),void*p){
    assert(cur(p)==1&&(!expiry||!expiry(expiryCtx)));
    expiry=cur;expiryCtx=p;++invokes;
    if(invokes==1)assert(q->method==GSC_ACTOR_ANIMATION_SET&&q->animation[0].ordinal==273);
    else if(invokes==2)assert(fault==12&&q->method==GSC_ACTOR_ANIMATION_PRONE_NODES);
    else{
        assert(invokes==3&&fault==12&&q->method==GSC_ACTOR_ANIMATION_UPDATE_PRONE);
        cod1Actors->nativeData.actor.zeroCells[4]=16950;
    }
}
static void end_call(const GscActorAnimationRequest*q,int(*cur)(void*),void*p,int ok){
    assert(ok&&!MapSessionInitialSet(q,cur,p,0)&&cod1GenericActors->used);
    assert(cod1ActorXAnim->tree.live==(invokes==3?10:6));
}
static int current_move(void*ctx){
    C1MapBodyMove*q=ctx;
    assert(++visits==1&&cod1MapTrees.moving&&cod1MapReview);
    assert(ActorGenericPrivate(cod1MapReview->snapshot,cod1MapReview->snapshotBytes));
    assert(gsc_session_running_at(gscTestSession,q->bank.id,0,q->now)&&MapCurrent(q->bank.epoch));
    assert(ActorMapTreeForLease(&lease)&&!cod1MapTrees.retained);
    switch(fault){
    case 2:return 0;
    case 3:++q->slot;break;
    case 4:assert(G_Cod1ActorRelease(&lease,NULL,0));break;
    case 5:assert(!ActorMapBodyTransfer(q,current_move,q));break;
    case 6:cod1ActorReserve.record=cod1GenericActors;cod1ActorReserve.owner=cod1ActorXAnim;break;
    case 7:++cod1MapTrees.generation;break;
    case 8:
        savedMeta=cod1LocoResources.leaf[273].metadata;replacement=*savedMeta;
        cod1LocoResources.leaf[273].metadata=&replacement;cod1LocoResources.metadata[273]=&replacement;break;
    case 9:ActorGenericReset();break;
    case 10:++cod1MapTrees.projection[0].record;break;
    case 13:++g_entities[144].health;break;
    }
    return 1;
}
static void retire_test(void){
    c1XAnimTree_t*src=&cod1ActorXAnim->tree;
    unsigned slot=fault==1?63:0;
    c1XAnimTree_t*dst=cod1MapTrees.other+slot+1;
    C1GARecord*r=cod1GenericActors,*body=cod1MapTrees.body+slot;
    C1MapBodyMove q={0};
    c1XAnimHandle_t h=C1XAnimHandle(src,273);
    c1XAnimTxn_t tx={0},pending={0};
    assert(expiry&&!expiry(expiryCtx)&&invokes==(fault==12?3:1));
    assert(!cod1GenericEpoch&&!cod1GenericReceipt&&!cod1NativeAnimEnabled&&!cod1NativeDObjEnabled);
    assert(cod1MapTrees.generation>previousMap&&!cod1MapTrees.retained);
    previousMap=cod1MapTrees.generation;
    assert(C1XAnimResolve(src,h)&&C1XAnimStart(&tx,src)&&C1XAnimStart(&pending,dst));
    q.bank=bank;q.lease=lease;q.generation=previousMap;q.identity=r->notify->ownerIdentity;
    q.runtime=ready.instance;q.catalog=ready.space;q.tree=src->revision;q.record=r->revision;
    q.slot=slot;q.now=level.time;
    assert(!ActorMapBodyTransfer(&q,current_move,&q)&&!visits);
    assert(G_Cod1ActorDeath(&lease,NULL,0)&&!cod1Actors->alive&&ActorMapTreeForLease(&lease)==src);
    ++q.generation;assert(!ActorMapBodyTransfer(&q,current_move,&q)&&!visits);--q.generation;
    ++q.lease.serial;assert(!ActorMapBodyTransfer(&q,current_move,&q)&&!visits);--q.lease.serial;
    c1XAnimTree_t before=*src,empty=*dst;
    c1XAnimRow_t rows[10];
    assert(src->high==src->live&&src->high<=10);
    memcpy(rows,src->rows+1,src->high*sizeof(*rows));
    C1GARecord record=*r;
    if(fault==11)dst->serial=UINT64_MAX-src->high;
    int ok=ActorMapBodyTransfer(&q,current_move,&q);
    assert(!cod1MapTrees.moving&&!cod1MapTrees.cancelled&&!cod1MapReview);
    printf("move %d %d %u %u %u %d %d %u %u %u\n",wide,fault,slot,ready.nodes,before.live,visits,ok,src->live,dst->live,cod1MapTrees.retained);
    assert(ok==(fault==0||fault==1||fault==12)&&visits==(fault!=11));
    switch(fault){
    case 6:cod1ActorReserve.record=NULL;cod1ActorReserve.owner=NULL;break;
    case 7:--cod1MapTrees.generation;break;
    case 8:cod1LocoResources.leaf[273].metadata=savedMeta;cod1LocoResources.metadata[273]=savedMeta;break;
    case 10:--cod1MapTrees.projection[0].record;break;
    case 11:dst->serial=empty.serial;break;
    case 13:--g_entities[144].health;break;
    }
    if(ok){
        assert(cod1MapTrees.retained==1&&!ActorMapTreeForLease(&lease)&&G_Cod1ActorLeaseCurrent(&lease));
        assert(src->slots==empty.slots&&src->serial==before.serial&&!src->rows&&!src->high);
        assert(dst->slots==before.slots&&dst->rows==before.rows&&dst->live==before.live);
        assert(!r->nodes&&!r->used&&!cod1MapTrees.projection[0].record&&!cod1MapTrees.projection[0].tree);
        assert(!memcmp(body,&record,sizeof(record))&&ActorRefEqual(&body->lease.entity,&lease.entity));
        assert(ActorMapTreeStorage(body->nodes,sizeof(ActorCloneBlock45))&&ActorGenericPrivate(body->names,1));
        assert(ActorMapTreeStorage(body->notify,1)&&ActorMapTreeStorage(dst->rows,1));
        assert(!C1XAnimApply(&pending)&&!C1XAnimApply(&tx)&&!C1XAnimResolve(src,h)&&!C1XAnimResolve(dst,h));
        assert(!C1XAnimResolve(dst,oldBody[slot])&&C1XAnimResolve(dst,C1XAnimHandle(dst,273)));
        oldBody[slot]=C1XAnimHandle(dst,273);
        for(unsigned j=0;j<before.high;j++){
            c1XAnimRow_t a=dst->rows[j+1];
            assert(a.generation>empty.serial);
            a.generation=rows[j].generation;
            assert(!memcmp(&a,rows+j,sizeof(a)));
            assert(!memcmp(&a.server,body->nodes+a.ordinal,sizeof(a.server)));
        }
        assert(!ActorMapBodyTransfer(&q,current_move,&q));
    }else{
        assert(!body->used&&!body->nodes&&!cod1MapTrees.retained);
        if(fault!=9)assert(!memcmp(dst,&empty,sizeof(empty)));
        if(fault!=4&&fault!=9){
            assert(!memcmp(src,&before,sizeof(before))&&!memcmp(r,&record,sizeof(record)));
            assert(!memcmp(src->rows+1,rows,src->high*sizeof(*rows))&&C1XAnimResolve(src,h));
        }
    }
    C1XAnimDiscard(&tx);C1XAnimDiscard(&pending);
    if(fault!=4)assert(G_Cod1ActorRelease(&lease,NULL,0));
    assert(!G_Cod1ActorLeaseCurrent(&lease)&&G_Cod1EntitySameAllocation(&lease.entity));
    assert(!C1XAnimResolve(src,h)&&!ActorMapTreeForLease(&lease));
    if(ok)assert(C1XAnimResolve(dst,oldBody[slot])&&body->notify->ownerIdentity==q.identity);
    ActorPoolReset();ActorGenericReset();
    assert(!cod1MapTrees.retained&&!body->used&&!body->nodes&&!dst->slots&&!src->slots);
    assert(!C1XAnimResolve(dst,oldBody[slot]));
    printf("retired %d %d %d %d\n",wide,fault,invokes,ok&&empty.serial!=0);
}
