#include "matrix.inc"
extern int fault;
void expire_plan(void);
static unsigned called,compared,certificates,copied,repeated;
static cod1ActorLease_t recycled,peers[COD1_ACTOR_CAPACITY];
static const StanceCase*sample;
void map_observe(void){
    if(!armed||injected)return;
    ++certificates;
    if(!r243StanceGameActive)return;
    switch(sample->fault){
    case 2:level.framenum++;break;
    case 3:expire_plan();break;
    case 4:
        injected=1;
        assert(G_Cod1ActorRelease(&lease,NULL,0));
        assert(G_Cod1ActorReserve(&lease.entity,&recycled,NULL,0)&&recycled.serial!=lease.serial&&!recycled.actorIndex);
        assert(!G_Cod1ActorLeaseCurrent(&lease)&&G_Cod1ActorLeaseCurrent(&recycled));return;
    case 7:cod1EntityEpoch++;break;
    case 8:cod1Actors->nativeData.actor.cell0234=2;break;
    case 10:level.previousTime++;break;
    case 12:level.spawning=qtrue;break;
    case 13:cod1Actors->modelBusy=1;break;
    default:return;
    }
    injected=1;
}
static int stance(void*u,const R243StanceRequest*q,R243StanceReply*out,char*why,size_t cap,int(*cur)(void*),void*p){
    const R243StanceHost*h=R243GameStanceHost();
    assert(h&&h->query&&called<(unsigned)sample->count&&q&&cur(p)==1);
    const Original*r=golden+scheduled[sample->first+called];
    assert(q->entity.slot==144&&q->entity.epoch==77&&q->entity.generation==3&&q->now==0);
    assert(q->bit==r->codes[0]&&q->writeCount==(r->setter?r->argc:0));
    if(r->setter)for(int j=0;j<r->argc;j++){
        assert(q->codes[j]==r->codes[j]);if(!q->codes[j])break;
    }
    assert(!r243StanceGameActive&&out->allowed==2);
    cod1ActorRecord_t*a=cod1Actors;uint32_t*m=&a->nativeData.actor.cell0234;
    if(!called||!r->setter)assert(*m==r->mask);
    ++called;
    if(lastCurrent){assert(lastNonce!=p&&!lastCurrent(lastNonce));}
    lastCurrent=cur;lastNonce=p;
    R243StanceRequest copy=*q;R243StanceReply other={0x5abcea};char err[384]={0};
    assert(!h->query(h->user,&copy,out,why,cap,cur,p)&&out->allowed==2);
    assert(!h->query(h->user,q,&other,why,cap,cur,p)&&other.allowed==0x5abcea);
    assert(!h->query(h->user,q,out,err,cap,cur,p)&&out->allowed==2);
    assert(!h->query(h->user,q,out,why,cap-1,cur,p)&&out->allowed==2);
    assert(!h->query(h->user,q,out,why,cap,cur,NULL)&&out->allowed==2);
    copied+=5;
    int now=level.time,frame=level.framenum,previous=level.previousTime;uint64_t epoch=cod1EntityEpoch;
    unsigned char*pathData=(unsigned char*)a->defaults.pathWords;
    unsigned short pathCount=C1PFShort(pathData,0x380);
    uint32_t *node=&cod1Sentients[lease.sentientIndex].rawGoal.node0040;
    assert(!pathCount&&!*node&&!a->pathGraphReceipt&&!a->pathPlanning);
    if(sample->fault==1){level.time+=50;injected=1;}
    if(sample->fault==5||sample->fault==9){
        C1PFSetShort(pathData,0x380,1);if(sample->fault==9)a->pathGraphReceipt=734;injected=1;
    }
    if(sample->fault==6){*node=13;injected=1;}
    if(sample->fault==11){a->pathPlanning=1;injected=1;}
    armed=1;window=1;int ok=h->query(h->user,q,out,why,cap,cur,p);window=0;armed=0;
    level.time=now;level.framenum=frame;level.previousTime=previous;level.spawning=qfalse;cod1EntityEpoch=epoch;
    assert(!r243StanceGameActive&&!allocations);
    if(recycled.serial)assert(*m==0&&a->serial==recycled.serial);
    else{
        C1PFSetShort(pathData,0x380,0);*node=0;a->pathGraphReceipt=0;a->pathPlanning=a->modelBusy=0;
        assert(*m==(sample->fault?(sample->fault==8?2:r->mask):r->after));
    }
    if(sample->fault){assert(injected&&!ok&&out->allowed==2);}
    else{
        if(ok!=r->ok||out->allowed!=(ok?r->result:2)){
            fprintf(stderr,"mismatch %s call=%u got=%d want=%d output=%d expected=%d message=%s\n",sample->name,called,ok,r->ok,out->allowed,r->result,why);abort();
        }
        ++compared;
        if(ok){
            int saved=out->allowed;uint32_t mask=*m;
            assert(!h->query(h->user,q,out,why,cap,cur,p)&&out->allowed==saved&&mask==*m);
            ++repeated;
        }
    }
    return ok;
}
int select_stance(GscSession*s,char*why,size_t cap){
    R243StanceHost actual=*R243GameStanceHost();actual.query=stance;
    return gsc_session_select_r243_stance(s,&actual,why,cap);
}
static void start_stance(void){
    sample=samples+fault;
    assert(fault>=0&&(unsigned)fault<SAMPLE_COUNT);
    called=compared=certificates=copied=repeated=allocations=0;
    validations=accepted=invokes=injected=armed=window=0;
    lastCurrent=NULL;lastNonce=NULL;memset(&recycled,0,sizeof(recycled));
    const Original*r=golden+scheduled[sample->first];
    cod1Actors->nativeData.actor.cell0234=r->mask;
    if(sample->fault==4){
        level.num_entities=200+COD1_ACTOR_CAPACITY;
        for(unsigned j=1;j<COD1_ACTOR_CAPACITY;j++){
            GscEntityRef ref={77,200+j,3};
            cod1EntityGeneration[ref.slot]=3;
            g_entities[ref.slot].inuse=qtrue;g_entities[ref.slot].s.number=ref.slot;
            assert(G_Cod1ActorReserve(&ref,peers+j,NULL,0)&&peers[j].actorIndex==j);
        }
    }
}
void finish(void){
    int badRead=!sample->ok&&!sample->fault&&!golden[scheduled[sample->first]].setter;
    assert(called+badRead==(unsigned)sample->count&&(!sample->fault||injected));
    if(called)assert(lastCurrent&&!lastCurrent(lastNonce));
    assert(!r243StanceGameActive&&!cod1MapReview&&!cod1GenericOperation.busy&&!allocations);
    assert(!validations&&!invokes&&!cod1ActorXAnim->tree.live&&!cod1GenericActors->used&&!cod1Actors->dobj.present);
    printf("observed name=%s calls=%u same=%u copies=%u repeated=%u checks=%u malloc=%u fault=%d injected=%d\n",
        sample->name,called,compared,copied,repeated,certificates,allocations,sample->fault,injected);
    assert(G_Cod1ActorRelease(recycled.serial?&recycled:&lease,NULL,0));
    if(sample->fault==4)for(unsigned j=1;j<COD1_ACTOR_CAPACITY;j++)assert(G_Cod1ActorRelease(peers+j,NULL,0));
    ActorPoolReset();ActorGenericReset();assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count);
    gscTestSession=NULL;
}
