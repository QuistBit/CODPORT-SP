void start_cost(void);
void stop_cost(void);
void report_cost(unsigned,unsigned);
void map_observe(void){}
static int timed(void*u,const R243ActorFloatRequest*q,R243ActorFloatReply*out,char*e,size_t size,int(*curr)(void*),void*ctx){
    if(called==WARM)start_cost();
    int ok=service->query(service->user,q,out,e,size,curr,ctx);
    ++called;
    if(called==WARM+N_CALLS)stop_cost();
    assert(ok==1&&out->kind==COD1_FLOAT_VALUE&&out->bits==sample->value);
    return ok;
}
int select_distance(GscSession*s,char*e,size_t cap){
    service=R243GameActorFloatHost();
    R243ActorFloatHost h=*service;
    h.query=timed;
    if(!gsc_session_select_r202_ai_arrays(s,G_Cod1AiArrayHost(),e,cap))return 0;
    return gsc_session_select_r243_actor_float(s,&h,e,cap);
}
static void start_commands(void){
    sample=samples+fault;
    assert(fault>=0&&(unsigned)fault<SAMPLE_COUNT);
    called=bodyWrites=retired=validations=accepted=invokes=injected=armed=0;
    end_census();make_roster();
    assert(activeCount==1+sample->count&&bodyWrites==sample->count&&!retired);
}
void finish(void){
    assert(called==WARM+N_CALLS&&!r243ActorFloatGameActive);
    report_cost(activeCount,called-WARM);
    for(unsigned i=1;i<=used;i++)if(peers[i].serial)assert(G_Cod1ActorRelease(peers+i,NULL,0));
    assert(G_Cod1ActorRelease(&lease,NULL,0));
    ActorPoolReset();ActorGenericReset();assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count);
    gscTestSession=NULL;
}
