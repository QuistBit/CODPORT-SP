/* One existing plan, controlled actor liveness and real fixed reader
 * identities. The graph, active refs, GAME map checks and entity generation
 * data are those of the E0588 component, not static success replacements. */
static int testStable;
int controlledLive(const cod1BspLiveRow_t*rows,unsigned count,uint64_t receipt){
    return rows==cod1CohortPlan.live&&count==1&&receipt==73&&testStable&&permit;
}
void changeVM(int);
void releaseSession(void);
void alterSession(int);
void foreign(int,int);
unsigned externalCount(void);
void zeroVisits(void);
unsigned long long readVisits(void),readTasks(void),readStorage(void);
void startBench(void);
void finishBench(void);
GscSession*setupSession(GscMapExecutionCertificate,GscMapExecutionCertificate,
    int(*)(void*,uint64_t,uint64_t),uint64_t,int);

static void bind(int fields){
    GscMapExecutionCertificate actors={0},nodes={0};
    cod1ActorBootstrapRow_t*row;
    const uint64_t epoch=G_Cod1EntityMapEpoch();
    testStable=1;
    memset(&cod1CohortPlan,0,sizeof(cod1CohortPlan));
    memset(&cod1AiDomain,0,sizeof(cod1AiDomain));
    memset(&cod1ActorPrefix,0,sizeof(cod1ActorPrefix));
    memset(cod1ActorDeletes,0,sizeof(cod1ActorDeletes));
    cod1ActorPrefix.epoch=epoch;cod1ActorPrefix.receipt=73;
    cod1ActorPrefix.enabled=cod1ActorPrefix.declarationsReady=cod1ActorPrefix.sealed=1;
    cod1ActorPrefix.prepassReady=cod1ActorPrepassRecords.complete=1;
    cod1ActorPrefix.placedRows=cod1ActorPrefix.accountedRows=1;
    cod1ActorPrefix.prepassRows=cod1AiDomain.constructorRows=1;
    cod1AiDomain.sealed=1;
    row=cod1ActorPrefix.rows;
    row->accounted=row->startupConsumed=1;
    row->entryStatus=GSC_ENTITY_ENTRY_RETURNED;row->stage=COD1_ACTOR_ENTRY_ENTERED;
    cod1ActorPrepassRecords.actors=cod1CohortPlan.prepassCount=1;
    cod1CohortPlan.receipt=73;cod1CohortPlan.epoch=epoch;
    cod1CohortPlan.rows[0]=*row;
    cod1CohortPlan.owners[0]=cod1ActorRecordOwners[0];
    cod1CohortPlan.count=cod1CohortPlan.span=1;
    cod1PrepassFieldSealed[0]=1;
    actors.current=Cod1ActorBspCohortCurrent;actors.receipt=73;
    nodes.current=Cod1NodeScriptMapCurrent;nodes.receipt=cod1NodeEpoch;
    assert(actors.current(73)&&nodes.current(nodes.receipt));
    owner=setupSession(actors,nodes,Cod1ActorProgramCurrent,epoch,fields);
    assert(gsc_session_postcohort_graph_current(owner,41,917));
}

static void unbind(void){
    releaseSession();owner=(GscSession*)&sessionTag;
    cod1PrepassFieldSealed[0]=0;
    testStable=0;
}

static void boundary(int k){
    if(k<=16){changeVM(k);return;}
    if(k<=26){alterSession(k-16);return;}
    switch(k){
    case 27:cod1GraphPrepared->scripts[3].entry=2;break;
    case 28:cod1GraphPrepared->scripts[3].cache=18;break;
    case 29:cod1GraphPrepared->registryEpoch++;break;
    case 30:cod1ActorPrefix.closed=1;break;
    case 31:testStable=0;break;
    case 32:cod1ActorPrefix.rows[0].retired=1;break;
    case 33:cod1ActorPrefix.receipt=74;break;
    case 34:cod1ActorDeletes[0].state=COD1_ACTOR_DELETE_FAILED;break;
    case 35:cod1PrepassFieldSealed[0]=0;break;
    case 36:cod1NodeReady=0;break;
    default:assert(0);
    }
}
