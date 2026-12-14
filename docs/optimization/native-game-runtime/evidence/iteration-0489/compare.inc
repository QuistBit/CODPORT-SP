extern int wide,fault;
static unsigned installed,expired,step,entered,changed;
static uint64_t identity;
static const uint16_t*slots;
static const void*storage;
static int(*expiry)(void*);
static void*expiryCtx;
static c1XAnimTree_t header;
static C1GARecord record;
static c1XAnimRow_t saved[16];
static c1apr14State_t prior;
static c1anm14Metadata_t replacement,*savedMeta;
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
static unsigned as_bits(float x){unsigned bits;memcpy(&bits,&x,4);return bits;}
static void sample_set(c1XAnimTree_t*t,unsigned step){
    for(unsigned n=0;n<C1GA_COUNT;n++){
        const c1XAnimRow_t*row=C1XAnimGet(t,n);
        if(!row)continue;
        const c1atl14Node_t*c=&row->server;
        printf("sample %d %d %u %u %u %u %u %u %u %u %u %u\n",wide,fault,step,n,as_bits(c->phase),as_bits(c->oldPhase),
            c->cycle,c->oldCycle,as_bits(c->remaining),as_bits(c->goalWeight),as_bits(c->currentWeight),as_bits(c->rate));
    }
}

static void sample_state(void){
    c1apr14State_t s;
    ActorProneRead(cod1Actors,&s);
    printf("state %d %d %u %u %d %d\n",wide,fault,step,as_bits(s.angle),s.start,s.duration);
    sample_set(&cod1ActorXAnim->tree,step);
}
static void begin_call(const GscActorAnimationRequest*q,int(*cur)(void*),void*p){
    assert(cur(p)==1&&!MapSessionInitialSet(q,cur,p,0));
    if(expiry){assert(expiryCtx!=p&&!expiry(expiryCtx));++expired;}
    expiry=cur;expiryCtx=p;entered=staged=grounds=0;
    ++invokes;check_projection();
    if(q->method==GSC_ACTOR_ANIMATION_SET)assert(invokes==1&&q->animation[0].ordinal==273);
    else if(q->method==GSC_ACTOR_ANIMATION_PRONE_NODES)
        assert(invokes==2&&q->animation[0].ordinal==283&&q->animation[1].ordinal==255&&q->animation[2].ordinal==281);
    else{
        assert(q->method==GSC_ACTOR_ANIMATION_UPDATE_PRONE&&q->animation[0].ordinal==282&&q->animation[1].ordinal==284);
        if(!step){
            static const int starts[]={0,0,16950,16949,16950,16949,16949,16950,16950,16949,16949,16949};
            static const int durations[]={0,0,100,100,-100,-100,100,0,0,100,100,100};
            static const float pitch[]={0,0,-22.5f,22.5f,0,0,0,60,15,15,15,15};
            uint32_t*z=cod1Actors->nativeData.actor.zeroCells;
            z[3]=fault==6;z[4]=starts[fault];z[5]=durations[fault];z[7]=0;z[8]=as_bits(pitch[fault]);
            sample_state();
        }
        ActorProneRead(cod1Actors,&prior);
        header=cod1ActorXAnim->tree;record=*cod1GenericActors;
        assert(header.high<=16);
        memcpy(saved,header.rows+1,header.high*sizeof(*saved));
    }
}
static void inject(void){
    assert(cod1MapReview->tx.count||step);
    assert(staged==5&&ActorGenericPrivate(cod1MapReview,sizeof(*cod1MapReview)));
    entered=1;
    if(fault==9){
        savedMeta=cod1LocoResources.leaf[284].metadata;replacement=*savedMeta;
        cod1LocoResources.leaf[284].metadata=&replacement;cod1LocoResources.metadata[284]=&replacement;
        changed=1;
    }else if(fault==10){++cod1Actors->nativeData.entity.health;changed=1;}
}
static void end_call(const GscActorAnimationRequest*q,int(*cur)(void*),void*p,int ok){
    int update=q->method==GSC_ACTOR_ANIMATION_UPDATE_PRONE;
    int active=update&&(fault==2||fault==3||fault==4||(fault>=7&&fault<11));
    printf("invoke %d %d %d %u %d %u %u %u\n",wide,fault,invokes,q->method,ok,staged,entered,grounds);
    fflush(stdout);
    assert(!grounds&&ok==(!update||fault<9)&&staged==5*active&&entered==active);
    if(ok)assert(!MapSessionInitialSet(q,cur,p,0)&&!MapSessionInitialSet(q,cur,p,1));
    if(!installed){identity=cod1ActorXAnim->identity;storage=cod1GenericActors->nodes;assert(identity&&storage);++installed;}
    if(update){
        if(fault==9){cod1LocoResources.leaf[284].metadata=savedMeta;cod1LocoResources.metadata[284]=savedMeta;}
        if(fault==10)--cod1Actors->nativeData.entity.health;
        if(!ok||!active){
            c1apr14State_t after;
            ActorProneRead(cod1Actors,&after);
            if(!ok)assert(!memcmp(&after,&prior,sizeof(after)));
            assert(!memcmp(&header,&cod1ActorXAnim->tree,sizeof(header))&&!memcmp(&record,cod1GenericActors,sizeof(record)));
            assert(!memcmp(saved,header.rows+1,header.high*sizeof(*saved)));
        }else ++installed;
        ++step;
        for(unsigned j=0;j<staged;j++){
            c1XAnimCommand_t*a=observed+j;
            assert(a->kind==C1XANIM_SET||a->kind==C1XANIM_SET_WEIGHT);
            printf("cmd %d %d %u %u %u %u %u %u\n",wide,fault,step,a->kind==C1XANIM_SET?109:110,a->target,
                   as_bits(a->weight),as_bits(a->blend),as_bits(a->rate));
        }
        sample_state();
    }
    check_projection();
}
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
    validations=accepted=invokes=injected=armed=step=changed=0;
    G_Cod1EntityMapReady();assert(cod1EntityReady);
    assert(v.rows_available==!wide);
    installed=expired=0;identity=0;storage=NULL;
    expiry=NULL;expiryCtx=NULL;slots=cod1ActorXAnim->tree.slots;
}
static void retire_test(void){
    assert(expiry&&!expiry(expiryCtx)&&++expired==invokes);
    assert(invokes==2+(fault!=0&&fault!=11)+(fault==8)&&step==1+(fault==8));
    assert(changed==(fault==9||fault==10));
    assert(G_Cod1ActorRelease(&lease,NULL,0));
    assert(!ActorMapTreeForLease(&lease)&&!cod1GenericActors->used);
    check_projection();
    printf("retired %d %d %u %u %u %u\n",wide,fault,ready.nodes,installed,expired,changed);
    ActorPoolReset();ActorGenericReset();assert(!cod1MapTrees.ready&&!cod1ActorXAnim->tree.slots);
}
