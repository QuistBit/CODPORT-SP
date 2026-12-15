#include "samples.inc"
extern int fault;
void expire_plan(void);
static unsigned called,compared,certificates,observed,copied,repeated;
static cod1ActorLease_t recycled,peers[COD1_ACTOR_CAPACITY];
static const CriticalCase*sample;
static void check_bank(const uint32_t*row,const char*phase){
    cod1ActorCriticalState_t state=ActorStateQueueKernel(cod1Actors);
    _Static_assert(offsetof(cod1ActorCriticalState_t,native_cell02a4)==136,"34 words before life");
    if(memcmp(&state,row,136)){
        uint32_t words[34];memcpy(words,&state,136);
        for(unsigned j=0;j<34;j++)if(words[j]!=row[j])fprintf(stderr,"%s phase=%s call=%u index=%u got=%u expected=%u\n",sample->name,phase,called,j,words[j],row[j]);
        abort();
    }
}
static void recycle(void){
    assert(G_Cod1ActorRelease(&lease,NULL,0));
    assert(G_Cod1ActorReserve(&lease.entity,&recycled,NULL,0)&&recycled.serial!=lease.serial&&recycled.actorIndex==(sample->fault==4?0:1));
    assert(!G_Cod1ActorLeaseCurrent(&lease)&&G_Cod1ActorLeaseCurrent(&recycled));
}
void map_observe(void){
    if(!armed||injected)return;
    ++certificates;
    int which=sample->fault;
    if(which==6&&!cod1Actors->criticalBusy){injected=1;recycle();return;}
    if(!cod1Actors->criticalBusy)return;
    if(cod1Actors->critical.top==1){
        ++observed;
        if(which==2){injected=1;level.time+=50;}
        if(which==3){injected=1;expire_plan();}
        if(which==4){injected=1;recycle();}
    }
}
static int critical(void*u,const GscEntityRef*e,uint32_t method,const GscActorCriticalCall*q,int32_t*out,char*why,size_t cap){
    const GscActorCriticalHost*h=G_Cod1ActorCriticalSessionHost();
    assert(h&&h->invoke&&called<(unsigned)sample->count&&e&&q&&q->current(q->context)==1);
    const Expected*r=golden+sample->first+called;
    assert(method==r->kind&&e->epoch==77&&e->generation==3);
    int negative=!strncmp(sample->name,"invalid-",8);
    assert(e->slot==(negative?145:144));
    assert(!cod1Actors->criticalBusy&&!cod1ActorCriticalBusy);
    check_bank(r->before,"input");
    ++called;
    if(lastCurrent){assert(lastNonce!=q->context&&!lastCurrent(lastNonce));}
    lastCurrent=q->current;lastNonce=q->context;
    GscActorCriticalCall copiedQ=*q;GscEntityRef copiedE=*e;
    char err[160]={0};int32_t other=0x5abcea;
    assert(!h->invoke(h->user,e,method,&copiedQ,&other,err,sizeof(err))&&other==0x5abcea);
    assert(!h->invoke(h->user,&copiedE,method,q,&other,err,sizeof(err))&&other==0x5abcea);
    copied+=2;
    check_bank(r->before,"copies");
    int now=level.time;
    uint64_t epoch=cod1EntityEpoch;
    if(sample->fault==1){level.time+=50;injected=1;}
    if(sample->fault==7){cod1EntityEpoch++;injected=1;}
    armed=1;
    int ok=h->invoke(h->user,e,method,q,out,why,cap);
    armed=0;level.time=now;cod1EntityEpoch=epoch;
    assert(!cod1ActorCriticalBusy);
    if(sample->fault){
        assert(!ok);
        if(sample->fault==2||sample->fault==3||sample->fault==5)check_bank(r->after,"committed");
        else if(!recycled.serial)check_bank(r->before,"held");
        else {
            cod1ActorRecord_t*a=cod1Actors+recycled.actorIndex;
            assert(a->serial==recycled.serial&&!a->critical.command_count&&!a->critical.top&&!a->criticalHasLabel&&!a->criticalBusy);
        }
        assert(!cod1Actors->criticalHasLabel&&!cod1Actors->criticalBusy);
    }else{
        if(ok!=r->ok||(ok&&*out!=r->value)){
            fprintf(stderr,"mismatch %s call=%u got=%d want=%d output=%d expected=%d message=%s\n",sample->name,called,ok,r->ok,*out,r->value,why);abort();
        }
        check_bank(r->after,"result");
        assert(cod1Actors->criticalHasLabel==!!r->label[0]);
        if(r->label[0])assert(!strcmp(cod1Actors->criticalLabel,r->label));
        ++compared;
        if(ok){
            assert(!h->invoke(h->user,e,method,q,&other,err,sizeof(err))&&other==0x5abcea);
            ++repeated;check_bank(r->after,"repeat");
        }
    }
    return ok;
}
int select_critical(GscSession*s,char*why,size_t cap){
    GscActorCriticalHost actual={NULL,critical};
    return gsc_session_select_r243_critical(s,&actual,why,cap);
}
static void start_critical(void){
    sample=samples+fault;
    assert(fault>=0&&(unsigned)fault<SAMPLE_COUNT);
    observed=called=compared=certificates=copied=repeated=0;
    validations=accepted=invokes=injected=armed=0;
    memset(&recycled,0,sizeof(recycled));
    const Expected*r=golden+sample->first;
    cod1ActorCriticalState_t state=ActorStateQueueKernel(cod1Actors);
    assert(state.top==0&&state.stack[0]==4&&!state.command_count&&!cod1Actors->criticalHasLabel);
    if(sample->fault==4){
        level.num_entities=200+COD1_ACTOR_CAPACITY;
        for(unsigned j=1;j<COD1_ACTOR_CAPACITY;j++){
            GscEntityRef ref={77,200+j,3};
            cod1EntityGeneration[ref.slot]=3;
            g_entities[ref.slot].inuse=qtrue;g_entities[ref.slot].s.number=ref.slot;
            assert(G_Cod1ActorReserve(&ref,peers+j,NULL,0)&&peers[j].actorIndex==j);
        }
    }
    if(r->before[33]){
        memcpy(&state,r->before,136);ActorStateQueueCommit(cod1Actors,&state);
    }
    if(!strcmp(sample->name,"replace")||!strcmp(sample->name,"nested-duplicate")){
        strcpy(cod1Actors->criticalLabel,"old");cod1Actors->criticalHasLabel=1;
    }
    if(!strcmp(sample->name,"script-label"))assert(G_Cod1ActorCriticalSetScriptLabel(&lease,"main",NULL,0));
    assert(G_Cod1ActorCriticalSetDisabled(sample->disabled,NULL,0));
    check_bank(r->before,"init");
}
void finish(void){
    assert(called==(unsigned)sample->count&&(!sample->fault||injected||sample->fault==5));
    assert(lastCurrent&&!lastCurrent(lastNonce));
    assert(!cod1ActorCriticalBusy&&!cod1Actors->criticalBusy&&!cod1MapReview&&!cod1GenericOperation.busy);
    assert(!validations&&!invokes&&!cod1ActorXAnim->tree.live&&!cod1GenericActors->used&&!cod1Actors->dobj.present);
    printf("observed name=%s calls=%u same=%u copies=%u repeated=%u checks=%u planned=%u fault=%d injected=%d\n",
        sample->name,called,compared,copied,repeated,certificates,observed,sample->fault,injected);
    assert(G_Cod1ActorRelease(recycled.serial?&recycled:&lease,NULL,0));
    if(sample->fault==4)for(unsigned j=1;j<COD1_ACTOR_CAPACITY;j++)assert(G_Cod1ActorRelease(peers+j,NULL,0));
    ActorPoolReset();ActorGenericReset();assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count);
    gscTestSession=NULL;
}
