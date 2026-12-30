extern int wide,fault;
static unsigned targets[]={273,273,282,284,273};
static unsigned expectedLive[]={6,6,8,10,10};
static unsigned failAt[]={0,0,1,3,3,5,4,1,3};
static unsigned seen,position,second,rechecks,calls,installed,touched,changed,expired;
static uint64_t identity;
static const uint16_t*slots;
static const void*storage;
static int(*expiry)(void*);
static void*expiryCtx;
static c1XAnimTree_t header;
static C1GARecord record;
static c1XAnimRow_t saved[16];
static unsigned delta;
static c1anm14Metadata_t replacement,*savedMeta;
static c1ab14Clip_t*savedBody;
static cod1ActorLease_t recycled,peers[32];
static uint64_t originalSerial;
static void check_projection(void){
    C1GARecord*r=cod1GenericActors;
    C1ActorXAnim*o=cod1ActorXAnim;
    c1XAnimTree_t*t=&o->tree;
    unsigned count=0;
    assert(t->slots==slots&&!o->importChecked&&!o->importedRevision&&!o->closureBaseValid&&!o->commandBaseValid);
    assert(!cod1NativeAnimEnabled&&!cod1NativeDObjEnabled&&!cod1GenericReceipt&&!cod1GenericEpoch);
    assert(!cod1Actors->dobj.present&&!cod1MapReview&&!cod1GenericOperation.busy);
    if(!r->used){
        assert(!o->identity&&!t->live&&!r->nodes&&!r->notify&&!r->names);
        assert(!cod1MapTrees.projection[0].record&&!cod1MapTrees.projection[0].tree);
    }else{
        assert(r->revision==installed+1&&r->runtime==ready.instance&&r->catalog==ready.space&&r->tick==level.time);
        assert(cod1MapTrees.projection[0].record==r->revision&&cod1MapTrees.projection[0].tree==t->revision);
        assert(!memcmp(&r->lease,&lease,sizeof(lease))&&o->identity==identity&&r->notify->ownerIdentity==identity);
        assert(storage==r->nodes&&!r->notify->nameCount&&!r->notify->serial);
    }
    for(unsigned n=0;n<C1GA_COUNT;n++){
        const c1XAnimRow_t*row=C1XAnimGet(t,n);
        if(row){
            assert(r->used&&row->ordinal==n&&row->generation&&row->slot==t->slots[n]);
            assert(!memcmp(&row->server,r->nodes+n,sizeof(row->server)));
            assert(!memcmp(&row->flag,r->notify->flags+n,sizeof(row->flag)));
            assert(!row->client.currentWeight&&!row->client.goalWeight&&!row->registrationGeneration);
            ++count;
        }else if(r->used){
            c1atl14Node_t fresh={0};fresh.rate=1;
            assert(!memcmp(&fresh,r->nodes+n,sizeof(fresh))&&r->notify->flags[n].cursor==-1);
        }
        if(r->used)assert(!r->notify->flags[n].token&&!r->notify->generation[n]&&
                          !r->notify->pending[n]&&!r->notify->pendingTick[n]);
    }
    assert(count==t->live);
}
static void begin_call(const GscActorAnimationRequest*q,int(*cur)(void*),void*p){
    assert(invokes<5&&q->animation[0].ordinal==targets[invokes]&&cur(p)==1);
    assert(!MapSessionInitialSet(q,cur,p,0));
    if(expiry){assert(expiryCtx!=p&&!expiry(expiryCtx));++expired;}
    expiry=cur;expiryCtx=p;seen=0;delta=0;
    ++invokes;check_projection();header=cod1ActorXAnim->tree;record=*cod1GenericActors;
    assert(header.high<=16);
    if(header.high)memcpy(saved,header.rows+1,header.high*sizeof(*saved));
}
static void inject(void){
    C1MapSetReview*a=cod1MapReview;
    assert(cod1GenericOperation.busy&&calls+1==invokes);
    assert(ActorGenericPrivate(a,sizeof(*a))&&ActorGenericPrivate(a->snapshot,a->snapshotBytes));
    ++calls;delta=a->tx.count;
    if(invokes!=failAt[fault]||fault==7)return;
    ++changed;
    switch(fault){
    case 2:++cod1Actors->nativeData.entity.health;break;
    case 3:++g_entities[144].health;break;
    case 4:
        assert(G_Cod1ActorRelease(&lease,NULL,0));
        assert(!ActorMapTreeForLease(&lease)&&!cod1GenericActors->used&&!cod1ActorXAnim->tree.live);
        assert(G_Cod1ActorReserve(&lease.entity,&recycled,NULL,0)&&recycled.serial!=lease.serial&&!recycled.actorIndex);
        break;
    case 5:
        savedMeta=cod1LocoResources.leaf[284].metadata;replacement=*savedMeta;
        cod1LocoResources.leaf[284].metadata=&replacement;cod1LocoResources.metadata[284]=&replacement;break;
    case 6:++cod1GenericActors->revision;break;
    case 8:savedBody=cod1LocoResources.leaf[273].body;cod1LocoResources.leaf[273].body=NULL;break;
    default:abort();
    }
}
static unsigned as_bits(float x){unsigned bits;memcpy(&bits,&x,4);return bits;}
static void sample_set(c1XAnimTree_t*t,unsigned step){
    for(unsigned n=0;n<C1GA_COUNT;n++){
        const c1XAnimRow_t*row=C1XAnimGet(t,n);
        if(!row)continue;
        const c1atl14Node_t*c=&row->server;
        printf("sample %u %u %u %u %u %u %u %u %u %u\n",step,n,as_bits(c->phase),as_bits(c->oldPhase),
            c->cycle,c->oldCycle,as_bits(c->remaining),as_bits(c->goalWeight),as_bits(c->currentWeight),as_bits(c->rate));
    }
}
static void end_call(const GscActorAnimationRequest*q,int(*cur)(void*),void*p,int ok){
    C1ActorXAnim*o=cod1ActorXAnim;
    printf("set wide=%d case=%d call=%d node=%u views=%u entered=%u ok=%d edits=%u live=%u\n",
        wide,fault,invokes,q->animation[0].ordinal,seen,calls,ok,delta,o->tree.live);
    assert(ok==(invokes!=failAt[fault])&&calls==invokes);
    if(ok){
        assert(!MapSessionInitialSet(q,cur,p,0)&&!MapSessionInitialSet(q,cur,p,1));
        assert(seen==4&&o->tree.live==expectedLive[installed]);
        if(!installed){identity=o->identity;storage=cod1GenericActors->nodes;assert(identity&&storage);}
        if(!wide&&!fault)sample_set(&o->tree,installed);
        ++installed;touched+=delta;
    }else{
        switch(fault){
        case 2:--cod1Actors->nativeData.entity.health;break;
        case 3:--g_entities[144].health;break;
        case 5:cod1LocoResources.leaf[284].metadata=savedMeta;cod1LocoResources.metadata[284]=savedMeta;break;
        case 6:--cod1GenericActors->revision;break;
        case 8:cod1LocoResources.leaf[273].body=savedBody;break;
        }
        if(fault!=4){
            assert(!memcmp(&header,&o->tree,sizeof(header))&&!memcmp(&record,cod1GenericActors,sizeof(record)));
            if(header.high)assert(!memcmp(saved,header.rows+1,header.high*sizeof(*saved)));
        }else assert(!ActorMapTreeForLease(&lease)&&ActorMapTreeForLease(&recycled)==&o->tree);
    }
    check_projection();
}
GscActorCatalogView ProbeMapReceiverView(const cod1ActorBankOwner_t*b,const GscEntityRef*r,
 uint64_t runtime,int now,int(*current)(void*),void*ctx,int finish,uint64_t serial){
    GscActorCatalogView v=ObserveView(b,r,runtime,now,current,ctx,finish,serial);
    if(v.command[0].index){
        assert(v.definition==ready.definition&&v.nodes==ready.nodes&&finish==(seen<2?(int)seen:2));
        unsigned n=targets[invokes-1];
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
    validations=accepted=invokes=injected=armed=seen=changed=0;
    G_Cod1EntityMapReady();assert(cod1EntityReady);
    assert(v.rows_available==!wide);
    position=second=rechecks=calls=installed=touched=expired=0;identity=0;storage=NULL;
    expiry=NULL;expiryCtx=NULL;slots=cod1ActorXAnim->tree.slots;
    if(fault==4){
        level.num_entities=176;
        for(unsigned i=1;i<32;i++){
            GscEntityRef e={77,144+i,3};
            cod1EntityGeneration[e.slot]=3;
            g_entities[e.slot].inuse=qtrue;g_entities[e.slot].s.number=e.slot;
            g_entities[e.slot].r.svFlags=SVF_NOCLIENT;
            assert(G_Cod1ActorReserve(&e,peers+i,NULL,0)&&peers[i].actorIndex==i);
        }
    }
    originalSerial=cod1ActorXAnim->tree.serial;
    if(fault==7)cod1ActorXAnim->tree.serial=UINT64_MAX-2;
}
static void retire_test(void){
    if(!fault&&!wide)printf("storage graph=%u snapshot=%u clock=%u flags=%u generation=%u review=%u\n",
        (unsigned)sizeof(ActorCloneBlock45),(unsigned)sizeof(C1MapInitialSnapshot),(unsigned)sizeof(c1atl14Node_t),
        (unsigned)sizeof(c1afl14State_t),(unsigned)sizeof(uint64_t),(unsigned)sizeof(C1MapSetReview));
    assert(expiry&&!expiry(expiryCtx)&&++expired==invokes);
    assert(invokes==(failAt[fault]?failAt[fault]:5)&&installed==(failAt[fault]?failAt[fault]-1:5));
    assert(changed==(fault>1&&fault!=7));
    if(fault==7)cod1ActorXAnim->tree.serial=originalSerial;
    if(fault==4)for(unsigned i=1;i<32;i++)assert(G_Cod1ActorRelease(peers+i,NULL,0));
    assert(G_Cod1ActorRelease(fault==4?&recycled:&lease,NULL,0));
    assert(!ActorMapTreeForLease(&lease)&&!cod1GenericActors->used);
    check_projection();
    printf("retired wide=%d case=%d nodes=%u success=%u projected=%u expired=%u changed=%u sameSlot=1\n",
        wide,fault,ready.nodes,installed,touched,expired,changed);
    ActorPoolReset();ActorGenericReset();assert(!cod1MapTrees.ready&&!cod1ActorXAnim->tree.slots);
}
