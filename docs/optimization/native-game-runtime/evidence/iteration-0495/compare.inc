static cod1ActorLease_t second;
static gclient_t observer;
static const GscEntityRef playerRef={77,0,9};
extern int wide,fault;
static int(*expiry)(void*);
static void*expiryCtx;
static int visits;
GscActorCatalogView ProbeMapReceiverView(const cod1ActorBankOwner_t*b,const GscEntityRef*r,
 uint64_t runtime,int now,int(*current)(void*),void*ctx,int finish,uint64_t serial){
    return ObserveView(b,r,runtime,now,current,ctx,finish,serial);
}
static void load_test(cod1ActorBankOwner_t*b){
    ActorPoolReset();cod1EntityReady=0;
    level.time=17050;level.num_entities=146;g_gametype.integer=GT_SINGLE_PLAYER;
    cod1ActorSerial=44;cod1EntityGeneration[144]=3;
    memset(g_entities+144,0,sizeof(g_entities[144]));
    g_entities[144].inuse=qtrue;g_entities[144].s.number=144;
    g_entities[144].r.svFlags=SVF_NOCLIENT;
    level.clients=&observer;level.maxclients=1;g_entities[0].client=&observer;
    g_entities[0].inuse=qtrue;g_entities[0].s.number=0;cod1EntityGeneration[0]=9;
    assert(G_Cod1ActorPlacedMapResourcesLoad(b));

    GscEntityRef e={77,144,3};
    assert(G_Cod1ActorReserve(&e,&lease,NULL,0)&&lease.serial==45&&!lease.actorIndex);
    cod1EntityGeneration[145]=3;
    memset(g_entities+145,0,sizeof(g_entities[145]));
    g_entities[145].s.number=145;g_entities[145].inuse=qtrue;g_entities[145].r.svFlags=SVF_NOCLIENT;
    ++e.slot;
    assert(G_Cod1ActorReserve(&e,&second,NULL,0)&&second.serial==46&&second.actorIndex==1);
    assert(ActorMapTreeForLease(&second)==&cod1ActorXAnim[1].tree);
    assert(ActorMapTreeForLease(&lease)==&cod1ActorXAnim[0].tree);
}
void prepared(GscSession*session,uint64_t id,GscActorCatalogView v){
    assert(session==gscTestSession&&id==gscTestId);
    gscTestEarlyProgram.consumed=1;ready=v;
    assert(!cod1GenericActors->used&&!cod1ActorXAnim->tree.live&&GscMapActorBankReport(1));
    assert(G_Cod1ActorInitializeNativeData(&lease,0,0,NULL,0));
    assert(G_Cod1ActorInitializeNativeData(&second,0,0,NULL,0)&&G_Cod1ActorLeaseCurrent(&second));
    assert(cod1Actors->alive&&cod1Actors->nativeDataInitialized&&!cod1Actors->dobj.present);
    assert(G_Cod1ActorLeaseCurrent(&lease)&&ActorTopologyStageValid(&lease,0));
    validations=accepted=invokes=injected=armed=visits=unlinks=0;
    G_Cod1EntityMapReady();assert(cod1EntityReady);
    assert(v.rows_available==!wide);

    expiry=NULL;expiryCtx=NULL;
}
static void begin_call(const GscActorAnimationRequest*q,int(*cur)(void*),void*p){
    assert(cur(p)==1&&(!expiry||!expiry(expiryCtx)));
    expiry=cur;expiryCtx=p;++invokes;
    assert(q->entity.slot==(invokes==4?145:144));
    if(invokes==1||invokes==4)assert(q->method==GSC_ACTOR_ANIMATION_SET&&q->animation[0].ordinal==273);
    else if(invokes==2)assert(q->method==GSC_ACTOR_ANIMATION_PRONE_NODES);
    else{
        assert(invokes==3&&q->method==GSC_ACTOR_ANIMATION_UPDATE_PRONE);
        cod1Actors->nativeData.actor.zeroCells[4]=16950;
    }
}
static void end_call(const GscActorAnimationRequest*q,int(*cur)(void*),void*p,int ok){
    assert(ok&&!MapSessionInitialSet(q,cur,p,0)&&cod1GenericActors->used);
    assert(cod1ActorXAnim[1].tree.live==(invokes==4?6:0));
    assert(cod1ActorXAnim->tree.live==(invokes>=3?10:6));
}
static C1MapBodyMove move;
static int confirm(void*ctx){
 assert(ctx==&move&&cod1MapReview&&cod1MapTrees.moving);
 ++visits;
 assert(gsc_session_running_at(gscTestSession,bank.id,0,level.time)&&MapCurrent(bank.epoch));
 if(!move.oldIdentity)return 1;
 assert(cod1DisplacedReview&&ActorGenericPrivate(cod1DisplacedReview,sizeof(*cod1DisplacedReview)));
 if(fault==1)assert(!ActorMapBodyTransfer(&move,confirm,&move));
 if(fault==2)++move.player.generation;
 if(fault==3)G_InitGentity(g_entities+144);
 if(fault==4)assert(G_Cod1ActorRelease(&second,NULL,0));
 if(fault==5)assert(!BodyMapClose()&&cod1MapTrees.ready&&!cod1MapTrees.closing);
 return 1;
}
static void request(cod1ActorLease_t l){
 unsigned i=l.actorIndex;
 memset(&move,0,sizeof(move));
 move.bank=bank;move.lease=l;move.generation=cod1MapTrees.generation;
 move.identity=cod1GenericActors[i].notify->ownerIdentity;
 move.runtime=ready.instance;move.catalog=ready.space;
 move.tree=cod1ActorXAnim[i].tree.revision;move.record=cod1GenericActors[i].revision;
 move.capacity=1;move.player=playerRef;move.now=level.time;
}
static void retire_test(void){
 c1XAnimTree_t*row=cod1MapTrees.other+1,*actor=&cod1ActorXAnim[1].tree;
 C1GARecord*held=cod1MapTrees.body,*deferred=cod1MapTrees.deferred+1;
 C1MapBodyChoice choice;
 assert(invokes==4&&expiry&&!expiry(expiryCtx)&&G_Cod1ActorReserveSettled());
 assert(!cod1NativeAnimEnabled&&!cod1NativeDObjEnabled&&!cod1GenericEpoch&&!cod1GenericReceipt);
 assert(G_Cod1ActorLeaseCurrent(&lease)&&G_Cod1ActorLeaseCurrent(&second));
 assert(cod1ActorXAnim[0].tree.live==10&&actor->live==6);
 assert(G_Cod1ActorDeath(&lease,NULL,0));request(lease);
 assert(ActorMapBodyTransfer(&move,confirm,&move)&&visits==1);
 assert(G_Cod1ActorRelease(&lease,NULL,0)&&row->live==10&&BodyMemberAt(0,&lease.entity));
 assert(G_Cod1ActorDeath(&second,NULL,0));request(second);
 assert(BodyMapSelect(1,&playerRef,&choice)&&ActorRefEqual(&choice.previous,&lease.entity));
 move.displaced=choice.previous;move.oldIdentity=held->notify->ownerIdentity;
 move.oldRecord=held->revision;move.oldTree=row->revision;
 assert(!ActorMapBodyTransfer(&move,confirm,&move)&&visits==1);
 G_FreeEntity(g_entities+choice.previous.slot);
 assert(!g_entities[144].inuse&&unlinks==1&&cod1MapTrees.detached[0]&&cod1MapTrees.closed[0]);
 assert(BodyMapSelect(1,&playerRef,&choice)&&choice.retained&&!choice.previous.epoch);
 assert(move.identity&&move.oldIdentity&&move.identity!=move.oldIdentity);
 c1XAnimHandle_t old=C1XAnimHandle(row,273),incoming=C1XAnimHandle(actor,273);
 assert(C1XAnimResolve(row,old)&&C1XAnimResolve(actor,incoming));
 c1XAnimRow_t*rowsA=row->rows,*rowsB=actor->rows;
 void*nodesA=held->nodes,*nodesB=cod1GenericActors[1].nodes;
 assert(nodesA&&nodesB&&nodesA!=nodesB&&rowsA&&rowsB&&rowsA!=rowsB);
 uint64_t serialA=row->serial,serialB=actor->serial;
 ++move.oldRecord;assert(!ActorMapBodyTransfer(&move,confirm,&move));--move.oldRecord;
 ++move.oldTree;assert(!ActorMapBodyTransfer(&move,confirm,&move));--move.oldTree;
 ++move.oldIdentity;assert(!ActorMapBodyTransfer(&move,confirm,&move));--move.oldIdentity;
 ++move.displaced.generation;assert(!ActorMapBodyTransfer(&move,confirm,&move));--move.displaced.generation;
 assert(visits==1);
 int ok=ActorMapBodyTransfer(&move,confirm,&move);
 assert(ok==!fault&&visits==2&&!cod1MapReview&&!cod1DisplacedReview&&!cod1MapTrees.moving);
 assert(cod1MapTrees.retained==1);
 if(ok){
    assert(row->live==6&&actor->live==10&&row->rows==rowsB&&actor->rows==rowsA);
    assert(!C1XAnimResolve(row,old)&&!C1XAnimResolve(actor,incoming));
    for(unsigned j=1;j<=row->high;j++)assert(row->rows[j].generation>serialA);
    for(unsigned j=1;j<=actor->high;j++)assert(actor->rows[j].generation>serialB);
    assert(held->nodes==nodesB&&held->notify->ownerIdentity==move.identity);
    assert(deferred->used&&deferred->nodes==nodesA&&deferred->notify->ownerIdentity==move.oldIdentity);
    assert(BodyMemberAt(0,&second.entity)&&!cod1MapTrees.closed[0]&&!cod1MapTrees.detached[0]);
    assert(!ActorMapTreeForLease(&second)&&!ActorMapBodyTransfer(&move,confirm,&move));
    assert(G_Cod1ActorRelease(&second,NULL,0)&&!G_Cod1ActorLeaseCurrent(&second));
    assert(!cod1ActorXAnim[1].lease.serial&&!cod1GenericActors[1].used);
    assert(row->rows==rowsB&&actor->rows==rowsA&&actor->live==10&&row->live==6);
    assert(ActorGenericPrivate(nodesA,1)&&ActorGenericPrivate(nodesB,1));
    assert(ActorGenericPrivate(rowsA,1)&&ActorGenericPrivate(rowsB,1));
    assert(C1XAnimGet(row,273)&&C1XAnimGet(actor,273));
    assert(!G_Cod1ActorRelease(&lease,NULL,0)&&!G_Cod1ActorRelease(&second,NULL,0));
    assert(!cod1ActorByEntity[145]&&!cod1SentientByEntity[145]&&G_Cod1EntitySameAllocation(&second.entity));
 }else{
    assert(!deferred->used&&held->nodes==nodesA&&row->rows==rowsA&&C1XAnimResolve(row,old));
    assert(cod1MapTrees.closed[0]&&cod1MapTrees.detached[0]&&!BodyAllocationHeld(&second.entity));
    if(fault!=4){
       assert(actor->rows==rowsB&&C1XAnimResolve(actor,incoming)&&cod1GenericActors[1].nodes==nodesB);
       assert(G_Cod1ActorRelease(&second,NULL,0));
    }
    assert(!actor->live&&!actor->rows&&!cod1GenericActors[1].used);
 }
 printf("exchange %d %d %d %u %u %u %u %u %u\n",wide,fault,ok,row->live,actor->live,
    (unsigned)deferred->used,(unsigned)cod1EntityGeneration[144],cod1MapTrees.bodyByEntity[145],visits);
 G_Cod1EntityMapEnd();
 assert(!cod1MapTrees.ready&&!cod1MapTrees.retained&&!deferred->nodes&&!deferred->used);
 assert(!row->slots&&!row->rows&&!actor->rows&&!actor->slots&&!cod1EntityActive);
}
