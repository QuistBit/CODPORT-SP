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
    else if(invokes==2)assert(fault==5&&q->method==GSC_ACTOR_ANIMATION_PRONE_NODES);
    else{
        assert(invokes==3&&fault==5&&q->method==GSC_ACTOR_ANIMATION_UPDATE_PRONE);
        cod1Actors->nativeData.actor.zeroCells[4]=16950;
    }
}
static void end_call(const GscActorAnimationRequest*q,int(*cur)(void*),void*p,int ok){
    assert(ok&&!MapSessionInitialSet(q,cur,p,0)&&cod1GenericActors->used);
    assert(cod1ActorXAnim->tree.live==(invokes==3?10:6));
}
extern int ServerEvent(int,const void*,int);
extern void ReaderCase(void*,int,cod1SpatialActorKey_t,c1spObject_t,const c1spRow_t*);
static int frees,unlinks,errors;
static void capture_error(const char*msg){
    assert(fault==4&&!strcmp(msg,"Actor prediction left open or retired at GAME boundary"));
    ++errors;
}
#define G_Error capture_error
#include "boundary.inc"
#undef G_Error
int EndBoundary(void){
    int ok=G_ReserveBoundary();
    assert(ok==(fault!=4)&&errors==(fault==4));
    return ok;
}
static int dispatch(int op,void*p){
    assert(G_Cod1ActorLeaseCurrent(&lease)&&!cod1Actors->alive&&cod1GenericActors->used);
    assert(cod1Actors->spatial.linked&&g_entities[144].r.linked);
    if(op==G_COD1_DOBJ_FREE){
        assert(cod1Actors->dobj.present&&cod1Actors->dobj.busy==2&&!unlinks);
        ++frees;
        return ServerEvent(op,p,fault==2&&frees==1);
    }
    assert(op==G_COD1_SPATIAL_ACTOR_UNLINK&&frees&&!cod1Actors->dobj.present);
    assert(!cod1Actors->dobj.busy&&cod1Actors->spatial.busy==2);
    ++unlinks;
    return ServerEvent(op,p,fault==3&&unlinks==1);
}
static int current_move(void*ctx){
    assert(++visits==1&&ctx==&lease&&cod1MapReview);
    return gsc_session_running_at(gscTestSession,bank.id,0,level.time)&&MapCurrent(bank.epoch)&&
        !cod1Actors->spatial.linked&&!g_entities[144].r.linked&&!cod1Actors->dobj.present;
}
void ReleaseActor(void){
    assert(G_Cod1ActorDeath(&lease,NULL,0)&&!cod1Actors->alive&&ActorMapTreeForLease(&lease));
    if(fault==2||fault==3){
        assert(!G_Cod1ActorRelease(&lease,NULL,0)&&G_Cod1ActorLeaseCurrent(&lease));
        assert(cod1Actors->spatial.linked&&cod1Actors->dobj.present==(fault==2));
        assert(ActorMapTreeForLease(&lease)&&cod1GenericActors->used);
    }
    if(fault==4){
        assert(G_Cod1ActorReserveSettled());
        cod1ActorReserve.owner=cod1ActorXAnim;cod1ActorReserve.record=cod1GenericActors;
    }
    if(fault==5){
        C1MapBodyMove q={0};
        q.bank=bank;q.lease=lease;q.generation=cod1MapTrees.generation;
        q.identity=cod1GenericActors->notify->ownerIdentity;
        q.runtime=ready.instance;q.catalog=ready.space;
        q.tree=cod1ActorXAnim->tree.revision;q.record=cod1GenericActors->revision;
        q.slot=0;q.now=level.time;
        assert(!ActorMapBodyTransfer(&q,current_move,&lease)&&!visits);
        assert(ActorDObjFreeLease(&lease,NULL,0)&&ActorSpatialUnlinkLease(&lease,NULL,0));
        cod1ActorReserve.owner=cod1ActorXAnim;cod1ActorReserve.record=cod1GenericActors;
        assert(!ActorMapBodyTransfer(&q,current_move,&lease)&&!visits);
        ActorReserveClear();
        assert(ActorMapBodyTransfer(&q,current_move,&lease)&&visits==1);
    }
    assert(G_Cod1ActorRelease(&lease,NULL,0));
    assert(!G_Cod1ActorLeaseCurrent(&lease)&&G_Cod1EntitySameAllocation(&lease.entity));
    assert(!cod1ActorByEntity[144]&&!cod1SentientByEntity[144]);
    assert(!cod1GenericActors->used&&!cod1ActorXAnim->tree.live&&!g_entities[144].r.linked);
    assert(G_Cod1ActorReserveSettled()==(fault!=4));
    assert(frees==1+(fault==2)&&unlinks==1+(fault==3));
    assert(cod1MapTrees.retained==(fault==5));
    printf("release %d %d %d %d %d %d %d\n",wide,fault,invokes,frees,unlinks,cod1ActorReserve.revoked,cod1MapTrees.retained);
}
static void retire_test(void){
    c1spObject_t input={0};
    c1spRow_t rows[10];
    uint16_t index[C1GA_COUNT];
    cod1SpatialActorKey_t key=ActorSpatialKey(&lease);
    assert(expiry&&!expiry(expiryCtx)&&invokes==(fault==5?3:1));
    assert(!cod1NativeAnimEnabled&&!cod1NativeDObjEnabled&&!cod1GenericEpoch&&!cod1GenericReceipt);
    errors=frees=unlinks=0;
    input.abi=C1SP_ABI;input.count=cod1ActorXAnim->tree.live;
    input.key.slot=key.slot;input.key.epoch=key.epoch;input.key.generation=key.generation;
    input.key.tree=cod1ActorXAnim->identity;input.key.topology=101;input.treeRevision=cod1ActorXAnim->tree.revision;
    input.version=COD1_UNMOUNTED_ACTOR_WIRE_VERSION;input.flags=1;input.config=CS_COD1_TURRET_ACTORS;
    input.actorTick=level.time;
    assert(C1SP_ExportRows(&cod1ActorXAnim->tree,rows,10,index,ActorSharedClip));
    assert(rows[index[273]].ordinal==273);
    cod1Actors->dobj.present=1;cod1Actors->dobj.summary.topologySerial=101;
    cod1Actors->spatial.linked=1;
    uint64_t revision=cod1ActorXAnim->tree.revision;
    G_Cod1ActorPublishAnimClocks();
    G_Cod1PublishSharedDObjs(1);
    assert(!actorSharedTransfer&&revision==cod1ActorXAnim->tree.revision);
    ReaderCase(g_entities,sizeof(gentity_t),key,input,rows);
    if(fault==5)assert(cod1MapTrees.other[1].live==10&&cod1MapTrees.body->used);
    ActorPoolReset();ActorGenericReset();assert(!cod1MapTrees.ready&&!cod1MapTrees.retained);
}
