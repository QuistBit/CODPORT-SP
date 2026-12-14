#include "profile.inc"
static int rejected,checked;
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
    memset(g_entities+144,0,sizeof(g_entities[144]));
    g_entities[144].inuse=qtrue;g_entities[144].s.number=144;
    g_entities[144].r.svFlags=SVF_NOCLIENT;
    level.clients=&observer;level.maxclients=1;g_entities[0].client=&observer;
    g_entities[0].inuse=qtrue;g_entities[0].s.number=0;cod1EntityGeneration[0]=9;
    assert(G_Cod1ActorPlacedMapResourcesLoad(b));
    if(!wide&&!fault)PoolProfiles();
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
    validations=accepted=invokes=injected=armed=visits=unlinks=rejected=checked=0;
    G_Cod1EntityMapReady();assert(cod1EntityReady);
    assert(v.rows_available==!wide);

    expiry=NULL;expiryCtx=NULL;
}
static void begin_call(const GscActorAnimationRequest*q,int(*cur)(void*),void*p){
    assert(cur(p)==1&&(!expiry||!expiry(expiryCtx)));
    expiry=cur;expiryCtx=p;++invokes;
    if(invokes==1)assert(q->method==GSC_ACTOR_ANIMATION_SET&&q->animation[0].ordinal==273);
    else if(invokes==2)assert(q->method==GSC_ACTOR_ANIMATION_PRONE_NODES);
    else{
        assert(invokes==3&&q->method==GSC_ACTOR_ANIMATION_UPDATE_PRONE);
        cod1Actors->nativeData.actor.zeroCells[4]=16950;
    }
}
static void end_call(const GscActorAnimationRequest*q,int(*cur)(void*),void*p,int ok){
    assert(ok&&!MapSessionInitialSet(q,cur,p,0)&&cod1GenericActors->used);
    assert(cod1ActorXAnim->tree.live==(invokes==3?10:6));
}
extern int ServerEvent(int,const void*,int);
extern void ReaderCase(void*,int,cod1SpatialActorKey_t,c1spObject_t,const c1spRow_t*);
#define bodyModels cod1MapTrees.models
static C1BodyBind binding;
static int checks;
extern void OldDuringLoad(void);
int EndBoundary(void){return G_Cod1ActorReserveSettled();}
static int dispatch(int op,void*p){
    if(G_Cod1ActorLeaseCurrent(&lease)){
        assert(!cod1Actors->alive&&cod1GenericActors->used);
        assert(cod1Actors->spatial.linked&&g_entities[144].r.linked);
    }else assert(op==G_COD1_DOBJ_FREE&&bodyModels->busy);
    if(!G_Cod1ActorLeaseCurrent(&lease)&&fault==6&&!rejected){
        ++rejected;
        assert(!BodyAllocationRetire(&lease.entity));
        return ServerEvent(op,p,1);
    }
    return ServerEvent(op,p,0);
}
void SetInitial(const cod1DObjSummary_t*m){
    cod1Actors->dobj.present=1;cod1Actors->dobj.summary=*m;
    cod1Actors->spatial.linked=1;
}
static int current_bind(void*ctx){
    assert(ctx==&binding&&++checks<=2);
    if(fault==4&&checks==2)assert(G_Cod1EntityFree(&lease.entity)&&bodyModels->cancelled);
    return gsc_session_running_at(gscTestSession,bank.id,0,level.time)&&MapCurrent(bank.epoch);
}
static void NoReserve(void){
    cod1ActorLease_t tmp={0};
    uint64_t before=cod1ActorSerial;
    assert(ActorOwnerAllowed(&lease.entity,0)&&BodyAllocationHeld(&lease.entity));
    assert(!G_Cod1ActorReserve(&lease.entity,&tmp,NULL,0)&&cod1ActorSerial==before);
    ++checked;
}
void ProbeReleaseBodyModel(void){
    GscEntityRef ref=lease.entity;
    unsigned expected=3;
    ++ref.generation;
    assert(!G_Cod1EntityFree(&ref)&&bodyModels->key.lease==46);
    NoReserve();
    C1MapBodyChoice choice;
    CheckRow(1);
    assert(!G_Cod1BodyBeforeClear(&ref)&&!G_Cod1BodyBeforeClear(&lease.entity));
    assert(BodyMapSelect(1,&playerRef,&choice)&&ActorRefEqual(&choice.previous,&lease.entity));
    gentity_t*old=g_entities+choice.previous.slot;
    if(fault==8){
        G_Cod1EntityMapBegin();
        assert(cod1EntityActive&&cod1EntityEpoch==78&&!cod1MapTrees.ready&&!cod1MapTrees.retained);
        expected=0;
    }else{
        if(fault==6){
            G_FreeEntity(old);
            assert(G_Cod1EntitySameAllocation(&lease.entity)&&rejected==1&&unlinks==1);
            assert(bodyModels->key.lease==46&&!bodyModels->busy&&cod1MapTrees.closed[0]);
            NoReserve();CheckRow(2);
        }
        G_FreeEntity(old);
        CheckRow(0);
        assert(!g_entities[144].inuse&&cod1MapTrees.closed[0]&&unlinks==1+(fault==6));
        assert(!BodyModelBind(&binding,current_bind,&binding));
        G_InitGentity(old);CheckRow(0);
        assert(G_Cod1EntitySameAllocation(&ref)&&!BodyAllocationHeld(&ref));
        expected=4;
    }
    assert(cod1EntityGeneration[144]==expected&&!bodyModels->key.lease&&!bodyModels->busy);
}
void OnRead(void){
    assert(bodyModels->busy&&bodyModels->key.lease==46&&G_Cod1EntitySameAllocation(&lease.entity));
    NoReserve();
    if(fault==1){
        G_Cod1EntityBorn(g_entities+144);
        assert(!G_Cod1EntitySameAllocation(&lease.entity)&&cod1EntityGeneration[144]==4);
    }
    if(fault==2)assert(G_Cod1EntityFree(&lease.entity)&&G_Cod1EntitySameAllocation(&lease.entity));
    if(fault==1||fault==2)assert(bodyModels->cancelled&&cod1MapTrees.closed[0]&&!bodyModels->key.lease);

}
static int current_move(void*ctx){
    assert(++visits==1&&ctx==&lease&&cod1MapReview);
    return gsc_session_running_at(gscTestSession,bank.id,0,level.time)&&MapCurrent(bank.epoch)&&
        !cod1Actors->spatial.linked&&!g_entities[144].r.linked&&!cod1Actors->dobj.present;
}
void ReleaseActor(void){
    assert(G_Cod1ActorDeath(&lease,NULL,0)&&!cod1Actors->alive&&ActorMapTreeForLease(&lease));
    C1MapBodyMove q={0};
    q.bank=bank;q.lease=lease;q.generation=cod1MapTrees.generation;
    q.identity=cod1GenericActors->notify->ownerIdentity;
    q.runtime=ready.instance;q.catalog=ready.space;
    q.tree=cod1ActorXAnim->tree.revision;q.record=cod1GenericActors->revision;
    q.capacity=64;q.player=playerRef;q.slot=1;q.now=level.time;
    assert(ActorDObjFreeLease(&lease,NULL,0)&&ActorSpatialUnlinkLease(&lease,NULL,0));
    assert(!ActorMapBodyTransfer(&q,current_move,&lease)&&!visits);
    q.slot=0;++q.player.generation;
    assert(!ActorMapBodyTransfer(&q,current_move,&lease)&&!visits);
    q.player=playerRef;
    assert(ActorMapBodyTransfer(&q,current_move,&lease)&&visits==1);
    CheckRow(1);
    memset(&binding,0,sizeof(binding));checks=0;
    binding.bank=bank;binding.generation=q.generation;binding.identity=q.identity;binding.source=lease;
    binding.now=q.now;binding.tree=cod1MapTrees.other[1].revision;binding.record=q.record;
    binding.build.version=COD1_DOBJ_VERSION;binding.build.bytes=sizeof(binding.build);binding.build.modelCount=1;
    strcpy(binding.build.models[0].model,fault==7?"xmodel/character_airborne":"xmodel/character_airborne_101");
    assert(!BodyModelBind(&binding,current_bind,&binding)&&!checks);
    assert(G_Cod1ActorRelease(&lease,NULL,0));
    assert(!G_Cod1ActorLeaseCurrent(&lease)&&G_Cod1EntitySameAllocation(&lease.entity));
    assert(!cod1ActorByEntity[144]&&!cod1SentientByEntity[144]&&cod1MapTrees.retained==1);
    ++binding.source.serial;assert(!BodyModelBind(&binding,current_bind,&binding)&&!checks);--binding.source.serial;
    NoReserve();
    int success=BodyModelBind(&binding,current_bind,&binding);
    assert(success==(fault==0||fault==3||fault>=6));
    assert(cod1ActorSerial==46);
    if(fault==1||fault==2||fault==4){
        assert(cod1MapTrees.closed[0]&&!BodyModelBind(&binding,current_bind,&binding));
    }
    assert(!bodyModels->busy&&!bodyModels->cancelled);
    if(success){
        assert(bodyModels->key.lease==46&&bodyModels->key.generation==3&&bodyModels->model.topologySerial);
        assert(!BodyModelBind(&binding,current_bind,&binding));
    }else assert(!bodyModels->key.lease);
    printf("binding %d %d %d %u %u %u\n",wide,fault,checks,(unsigned)cod1ActorSerial,
           cod1EntityGeneration[144],(unsigned)bodyModels->key.lease);
}
static void retire_test(void){
    c1spObject_t input={0};
    c1spRow_t rows[10];
    uint16_t index[C1GA_COUNT];
    cod1SpatialActorKey_t key=ActorSpatialKey(&lease);
    assert(expiry&&!expiry(expiryCtx)&&invokes==3);
    assert(!cod1NativeAnimEnabled&&!cod1NativeDObjEnabled&&!cod1GenericEpoch&&!cod1GenericReceipt);
    input.abi=C1SP_ABI;input.count=cod1ActorXAnim->tree.live;
    input.key.slot=key.slot;input.key.epoch=key.epoch;input.key.generation=key.generation;
    input.key.tree=cod1ActorXAnim->identity;input.treeRevision=cod1ActorXAnim->tree.revision;
    input.version=COD1_UNMOUNTED_ACTOR_WIRE_VERSION;input.flags=1;input.config=CS_COD1_TURRET_ACTORS;
    input.actorTick=level.time;
    assert(C1SP_ExportRows(&cod1ActorXAnim->tree,rows,10,index,ActorSharedClip));
    assert(rows[index[273]].ordinal==273);

    uint64_t revision=cod1ActorXAnim->tree.revision;
    G_Cod1ActorPublishAnimClocks();
    G_Cod1PublishSharedDObjs(1);
    assert(!actorSharedTransfer&&revision==cod1ActorXAnim->tree.revision);
    ReaderCase(g_entities,sizeof(gentity_t),key,input,rows);
    if(fault<7)CheckRow(fault==2||fault==4?2:0);
    else assert(!cod1MapTrees.bodyByEntity[144]&&!cod1MapTrees.detached[0]);
    printf("membership %d %d %u %u %u %u\n",wide,fault,cod1MapTrees.bodyByEntity[144],
      cod1MapTrees.closed[0],cod1MapTrees.detached[0],cod1MapTrees.other[1].live);
    printf("retired %d %d %d %d %u %u %u %u %d\n",wide,fault,checked,rejected,
      (unsigned)cod1EntityEpoch,(unsigned)cod1EntityGeneration[144],(unsigned)cod1ActorSerial,cod1MapTrees.retained,unlinks);
    ActorPoolReset();ActorGenericReset();assert(!cod1MapTrees.ready&&!cod1MapTrees.retained);
}
