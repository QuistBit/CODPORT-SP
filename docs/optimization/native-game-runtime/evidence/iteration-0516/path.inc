extern int fault;
void bind_stage(GscSession*,char*,size_t);
uint64_t prepare_path(GscSession*,uint64_t,GscActorCatalogView);
static uint64_t stamp;
static unsigned called;
void bind_owner(void){
    level.time=17050;level.num_entities=145;g_gametype.integer=GT_SINGLE_PLAYER;
    level.spawning=qfalse;cod1EntityActive=1;cod1EntityEpoch=77;
    cod1EntityGeneration[144]=3;g_entities[144].inuse=qtrue;g_entities[144].s.number=144;
    G_Cod1EntityMapReady();assert(cod1EntityReady);
}
void map_observe(void){}
void path_changed(void){
    assert(r243StanceGameActive&&r243StanceGameActive->reading);
    C1PFSetWord((unsigned char*)cod1Actors->defaults.pathWords,24,178);
    injected=1;
}
static int read_mask(void*u,const R243StanceRequest*q,R243StanceReply*out,char*why,size_t cap,int(*cur)(void*),void*p){
    const R243StanceHost*h=R243GameStanceHost();
    assert(h&&called<12&&q&&cur(p)&&q->entity.slot==144&&!q->writeCount&&q->bit==(1u<<(called%3)));
    int kind=called/3;
    const unsigned masks[]={6,1,7,6};
    int now=level.time;
    cod1ActorRecord_t*a=cod1Actors;unsigned char*path=(unsigned char*)a->defaults.pathWords;
    assert(a->nativeData.actor.cell0234==7&&a->pathGraphReceipt==stamp);
    memset(path,0,C1PF_BYTES);
    C1PFSetShort(path,0x380,2);C1PFSetShort(path,0x382,2);
    C1PFSetFloat(path,28,1);
    C1PFSetFloat(path,0x3c8,kind==1?1.0f:0.0f);
    C1PFSetWord(path,24,kind==2?UINT32_MAX:23);
    C1PFSetWord(path,28+24,kind==2?UINT32_MAX:kind==3?23:178);
    if(kind==3)C1PFSetShort(path,0x386,1);
    if(fault==6)++a->pathGraphReceipt;
    if(fault==7)C1PFSetWord(path,24,1057);
    if(fault==8)C1PFSetShort(path,0x386,2);
    assert(!G_Cod1StanceNodeCurrent(q,stamp,23));
    assert(G_Cod1NodeGraphStance(q,stamp,23)==-1);
    lastCurrent=cur;lastNonce=p;called++;window=1;
    int ok=h->query(h->user,q,out,why,cap,cur,p);window=0;
    level.time=now;
    if(ok!=!fault||out->allowed!=(ok?!!(q->bit&masks[kind]):2)){
        fprintf(stderr,"graph case=%d call=%u got=%d output=%d want=%d reason=%s\n",fault,called,ok,out->allowed,!!(q->bit&masks[kind]),why);abort();
    }
    assert(!r243StanceGameActive&&!allocations&&a->nativeData.actor.cell0234==7);
    assert(G_Cod1NodeGraphStance(q,stamp,23)==-1);
    return ok;
}
int select_stance(GscSession*s,char*why,size_t cap){
    R243StanceHost h=*R243GameStanceHost();h.query=read_mask;
    if(!gsc_session_select_r243_stance(s,&h,why,cap))return 0;
    bind_stage(s,why,cap);return 1;
}
static void start_path(GscSession*s,uint64_t id,GscActorCatalogView v){
    stamp=prepare_path(s,id,v);assert(stamp);
    cod1Actors->nativeData.actor.cell0234=7;cod1Actors->pathGraphReceipt=stamp;
    cod1Sentients[lease.sentientIndex].rawGoal.node0040=41;
    called=allocations=window=0;injected=0;
}
void finish(void){
    assert(called==(fault?1:12)&&injected==(fault==4));
    assert(lastCurrent&&!lastCurrent(lastNonce)&&!allocations);
    assert(!r243StanceGameActive&&!cod1MapReview&&!cod1GenericOperation.busy);
    assert(!validations&&!invokes&&!cod1ActorXAnim->tree.live&&!cod1GenericActors->used&&!cod1Actors->dobj.present);
    printf("observed calls=%u changed=%d malloc=%u\n",called,injected,allocations);
    cod1Sentients[lease.sentientIndex].rawGoal.node0040=0;
    assert(G_Cod1ActorRelease(&lease,NULL,0));
    ActorPoolReset();ActorGenericReset();assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count);
    gscTestSession=NULL;
}
