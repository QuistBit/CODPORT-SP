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
extern void RunServer(void*,int);
extern void Supply(c1spObject_t,const c1spRow_t*);
extern int release_model(const cod1DObjFree_t*);
extern int Witness(uint64_t,uint64_t,uint64_t,uint64_t);
static int dispatch(int op,void*p){assert(op==G_COD1_DOBJ_FREE);return release_model(p);}
static int current_model(void*ctx){return gsc_session_running_at(gscTestSession,bank.id,0,level.time)&&MapCurrent(bank.epoch);}
static void attach(cod1ActorLease_t src,const char*path){
 C1BodyBind q={0}; C1GARecord*r=cod1MapTrees.body;c1XAnimTree_t*t=cod1MapTrees.other+1;
 q.bank=bank;q.source=src;q.slot=0;q.generation=cod1MapTrees.generation;q.identity=r->notify->ownerIdentity;q.record=r->revision;q.tree=t->revision;q.now=level.time;
 q.build.version=COD1_DOBJ_VERSION;q.build.bytes=sizeof(q.build);q.build.modelCount=1;strcpy(q.build.models[0].model,path);
 assert(BodyModelBind(&q,current_model,&q));
 c1spObject_t input={0}; c1spRow_t rows[10];uint16_t index[C1GA_COUNT];
 input.abi=C1SP_ABI;input.count=t->live; input.key.slot=src.entity.slot;input.key.epoch=src.entity.epoch;input.key.generation=src.entity.generation;
 input.key.tree=q.identity;input.treeRevision=t->revision;input.key.topology=cod1MapTrees.models[0].model.topologySerial;
 input.version=COD1_UNMOUNTED_ACTOR_WIRE_VERSION;input.flags=1;input.config=CS_COD1_TURRET_ACTORS;input.actorTick=level.time;
 assert(C1SP_ExportRows(t,rows,10,index,ActorSharedClip)); Supply(input,rows);
}
static C1BodyRelease key;
void Exchange(void){
 assert(G_Cod1ActorDeath(&lease,NULL,0));request(lease);assert(ActorMapBodyTransfer(&move,confirm,&move));assert(G_Cod1ActorRelease(&lease,NULL,0));attach(lease,"xmodel/character_airborne");
 assert(G_Cod1ActorDeath(&second,NULL,0));request(second);
 move.displaced=lease.entity;move.oldIdentity=cod1MapTrees.body->notify->ownerIdentity;move.oldRecord=cod1MapTrees.body->revision;move.oldTree=cod1MapTrees.other[1].revision;
 G_FreeEntity(g_entities+144);assert(unlinks==1&&!g_entities[144].inuse);
 assert(ActorMapBodyTransfer(&move,confirm,&move));assert(G_Cod1ActorRelease(&second,NULL,0)); attach(second,"xmodel/character_airborne_101");
 memset(&key,0,sizeof key);key.bank=bank;key.displaced=lease;key.survivor=second;key.generation=cod1MapTrees.generation;key.oldIdentity=move.oldIdentity;key.oldGraph=move.oldRecord;key.oldTree=cod1ActorXAnim[1].tree.revision;key.identity=move.identity;key.graph=move.record;key.tree=cod1MapTrees.other[1].revision;key.model=cod1MapTrees.models[0].key.lease;key.topology=cod1MapTrees.models[0].model.topologySerial;key.now=level.time;assert(BodyReleaseValid(&key));
}
static int switched(const C1BodyRelease*q,void*ctx){
 int witness=Witness(q->oldIdentity,q->identity,q->topology,q->tree);
 if(ctx==&key)assert(witness&&!BodyReleaseDeferred(q,switched,NULL));
 if(ctx==&move)assert(witness&&!BodyMapClose());
 return witness;
}
int TryDrain(int accept){
 c1XAnimTree_t*t=&cod1ActorXAnim[1].tree,*live=cod1MapTrees.other+1;
 c1XAnimHandle_t old=C1XAnimHandle(t,273),keep=C1XAnimHandle(live,273);
 void*slots=t->slots,*rows=live->rows;
 assert(BodyReleaseValid(&key)&&C1XAnimResolve(t,old)&&C1XAnimResolve(live,keep));
 if(!accept){
    assert(!BodyReleaseDeferred(&key,switched,NULL)&&BodyReleaseValid(&key));
    assert(t->live==10&&live->live==6);return 0;
 }
 C1BodyRelease bad=key;
 ++bad.oldIdentity;assert(!BodyReleaseDeferred(&bad,switched,NULL));
 bad=key;++bad.oldTree;assert(!BodyReleaseDeferred(&bad,switched,NULL));
 bad=key;++bad.model;assert(!BodyReleaseDeferred(&bad,switched,NULL));
 bad=key;++bad.topology;assert(!BodyReleaseDeferred(&bad,switched,NULL));
 assert(!BodyReleaseDeferred(&key,switched,&key)&&!BodyReleaseDeferred(&key,switched,&move));
 assert(t->live==10&&C1XAnimResolve(t,old)&&BodyReleaseDeferred(&key,switched,NULL));
 assert(!t->rows&&!t->live&&t->slots==slots&&!C1XAnimResolve(t,old)&&t->revision==key.oldTree+1);
 assert(!cod1MapTrees.deferred[1].used&&!cod1MapTrees.deferred[1].nodes&&!BodyReleaseDeferred(&key,switched,NULL));
 assert(live->live==6&&live->rows==rows&&C1XAnimResolve(live,keep));
 cod1ActorLease_t tmp;
 level.num_entities=192;
 for(int slot=160;slot<192;slot++){
    GscEntityRef ref={77,slot,4};
    gentity_t*e=g_entities+slot;
    memset(e,0,sizeof(*e));e->s.number=slot;e->inuse=qtrue;e->r.svFlags=SVF_NOCLIENT;
    cod1EntityGeneration[slot]=4;
    assert(G_Cod1ActorReserve(&ref,&tmp,NULL,0));
    assert((tmp.actorIndex==1)==(slot==191));
 }
 assert(ActorMapTreeForLease(&tmp)==t&&t->slots==slots&&!t->live&&!C1XAnimResolve(t,old));
 assert(live->live==6&&live->rows==rows&&C1XAnimResolve(live,keep));
 return 1;
}
void EndMap(void){
 G_Cod1EntityMapEnd();
 assert(!cod1MapTrees.ready&&!cod1MapTrees.retained&&!cod1MapTrees.deferred[1].nodes&&!cod1EntityActive);
}
static void retire_test(void){
 assert(invokes==4&&expiry&&!expiry(expiryCtx)&&G_Cod1ActorReserveSettled());
 assert(!cod1NativeAnimEnabled&&!cod1NativeDObjEnabled&&!cod1GenericEpoch&&!cod1GenericReceipt);
 assert(G_Cod1ActorLeaseCurrent(&lease)&&G_Cod1ActorLeaseCurrent(&second));
 RunServer(g_entities,sizeof(gentity_t));
}
