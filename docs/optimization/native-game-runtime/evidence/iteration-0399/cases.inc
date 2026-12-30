/* Synthetic physical graph and construction world. Actual compiler, node
 * script reference cache, graph publisher, VM and prediction owner checks. */
static int fault,live,traced,queried,observed;
static FILE *values;
vmCvar_t g_gravity;

void G_Cod1PathNodeWorldEnd(uint64_t receipt){CHECK(!receipt || receipt==17);}
#include "graph_bodies.inc"
extern void PrepareNodes(GscSession *,GscMapExecutionCertificate);
extern void RetireNodes(GscSession *);
static void BindGraph(void){
    static char name[64]="walk";
    GscNodeScriptRef ref;
    C1NPPrepared *p=calloc(1,sizeof(*p));
    C1DPGraphCandidate *g=calloc(1,sizeof(*g));
    float a[3]={5,0,7},b[3]={0,0,12};
    CHECK(p && g && !cod1GraphBusy && !cod1GraphStaged);
    cod1NodeEpoch=23;cod1NodeOwnerEpoch=77;cod1NodeReady=1;cod1NodeCount=2;
    cod1NodeCancelled=cod1GraphCancelled=0;
    PrepareNodes(gscTestSession,(GscMapExecutionCertificate){23,Cod1NodeScriptMapCurrent});
    ref=gsc_session_node_script_lookup(gscTestSession,29,name);
    CHECK(ref.cache && ref.entry==1);
    p->registryEpoch=23;p->sessionId=29;p->count=g->count=2;
    p->scripts=calloc(2,sizeof(*p->scripts));CHECK(p->scripts);p->scripts[0]=ref;
    g->records=calloc(2,116);CHECK(g->records);
    if(fault==2){a[0]=500;b[0]=600;}
    memcpy(g->records+0x38,a,12);memcpy(g->records+116+0x38,b,12);
    g->tree=C1NTreeBuild(g->records,232,2);CHECK(g->tree);
    CHECK(gsc_session_node_graph_begin(gscTestSession,29,53,Cod1GraphSessionRetire));
    CHECK(gsc_session_node_graph_end(gscTestSession,29,53,1));
    cod1GraphStaged=g;cod1GraphPrepared=p;cod1GraphWorld=17;cod1GraphReceipt=53;
    cod1NodeResource.incarnation=79;cod1NodeResource.length=232;
    cod1GraphResource=cod1NodeResource;
    CHECK(G_Cod1NodeGraphPublish(gscTestSession,29,53) && cod1GraphTopologyRevision==1);
    if(fault==14 || fault==15)cod1Actors->alive=0;
    if(fault==14)cod1Actors->defaults.lifeWords[0x38/4]=0;
    if(fault==3)++p->scripts[0].cache;
    if(fault==4)++cod1GraphReceipt;
    if(fault==5)++p->registryEpoch;
    if(fault==6)cod1GraphPublished=0;
    traced=observed=queried=0;
}
int trap_Cod1NavigationResource(const cod1NavigationRequest_t *q,cod1NavigationResource_t *out,void *data,uint32_t cap) {
    CHECK(q->operation==COD1_NAV_CURRENT && q->incarnation==79 && !data && !cap);
    *out=cod1NodeResource;
    if(!gscPredictionCall)return 1;
    CHECK(cod1GraphBusy && live && !gsc_session_node_graph_check_begin(gscTestSession,29,53));
    ++queried;
    if(fault==7)++out->incarnation;
    if(fault==8)G_Cod1NodeGraphStageClear();
    if(fault==9)RetireNodes(gscTestSession);
    if(fault==10)++cod1GraphTopologyRevision;
    if(fault==11)++cod1EntityGeneration[144];
    if(fault==16){cod1Actors->alive=0;cod1Actors->defaults.lifeWords[0x38/4]=0;}
    return 1;
}
int G_Cod1NavigationWorldBegin(unsigned mask,uint64_t *receipt){
    CHECK(!live && mask==0x2820011);live=1;*receipt=31;return 1;
}
int G_Cod1NavigationWorldCurrent(uint64_t receipt){
    CHECK(live && receipt==31);
    if(queried && fault==12)G_Cod1NodeGraphStageClear();
    return 1;
}
void G_Cod1NavigationWorldEnd(uint64_t receipt){
    CHECK(live && receipt==31);live=0;
    if(fault==13)++cod1GraphTopologyRevision;
}
int trap_Cod1SpatialCapsuleTrace(const cod1SpatialTraceQuery_t *q,trace_t *t){
    CHECK(live && q->passEntity[0]==144 && q->contentsMask==0x2820011 && !queried);
    ++traced;
    if(!fault){
        t->fraction=1;t->entityNum=ENTITYNUM_NONE;memcpy(t->endpos,q->end,12);
    }else{
        t->allsolid=t->startsolid=qtrue;t->entityNum=ENTITYNUM_WORLD;t->contents=1;
        t->plane.normal[2]=1;memcpy(t->endpos,q->start,12);
    }
    return COD1_SPATIAL_OK;
}
static void SetPhysics(void) {
    unsigned char *p=(unsigned char*)cod1Actors->defaults.lifeWords;
    float box[]={-15,-15,0,15,15,72};
    cod1Actors->dataInitialized=1;cod1Actors->defaults.allocation.cell0120=1;
    cod1Actors->nativeMode264=4;cod1Actors->nativeData.entity.nativeEntityFlags=0x100f;
    g_entities[144].r.linked=qtrue;g_entities[144].r.currentOrigin[2]=7;
    C1APSetU(p,0x18,2047);C1APSetU(p,0x38,1);C1APSetU(p,0x3c,144);
    C1APSetU(p,0x48,50);C1APSetU(p,0x64,0x2820011);C1APSetU(p,0xf0,2047);
    memcpy(p+0x4c,box,24);g_gravity.value=800;
}

static const char *ObservePlan(const GscActorMethodRequest *q,uint64_t frame,void *context,int *resume) {
    C1PredictionStep step,keep;
    C1ActorReserveFields before={0},after={0};
    GscActorMethodRequest copy=*q;
    float point[3]={0};
    int ok;
    if(q->method!=GSC_ACTOR_PREDICT_ORIGIN_ANGLES)
        return G_Cod1ActorPredictionInvoke(q,frame,context,resume);
    CHECK(steps==2 && !ends && visits==2 && !observed && !queried && !traced);
    ++observed;
    CHECK(!gsc_session_node_graph_check_begin(gscTestSession,29,53));
    CHECK(!G_Cod1GamePredictionNodes(q,frame,context,point).stamp.receipt);
    CHECK(!G_Cod1GamePredictionNodes(&copy,frame,context,point).stamp.receipt);
    CHECK(!G_Cod1NodePredictionQuery(gscTestSession,29,q,point).stamp.receipt);
    CHECK(!gsc_session_prediction_graph_bound(gscTestSession,29,53,&copy,Cod1GraphSessionRetire));
    memset(&step,0x5a,sizeof(step));memcpy(&keep,&step,sizeof(step));
    ActorReserveTransfer(&before,r,0);
    CHECK(!ActorPredictionPhysics(r,frame,6,&copy,context,&step));
    CHECK(!ActorPredictionPhysics(r,frame+1,6,q,context,&step));
    CHECK(!memcmp(&keep,&step,sizeof(step)));
    ok=ActorPredictionPhysics(r,frame,6,q,context,&step);
    CHECK(!live && !cod1GraphBusy && !cod1NodeBusy);
    CHECK(traced==(fault==15?0:fault?3:2) && queried==((!fault || fault==15 || (fault>=4 && fault<=6))?0:1));
    CHECK(ok==(fault<3 || fault==14));
    if(!ok)CHECK(!memcmp(&keep,&step,sizeof(step)));
    else{
        CHECK(step.move.result==(!fault) && step.ground==(fault?2046:2047));
        CHECK(C1APF(step.move.physics,8)==(!fault?6.f:fault==2?7.f:12.f));
        CHECK(fwrite(step.move.physics,1,264,values)==264);
    }
    if(fault==16){
        CHECK(!cod1Actors->alive && !cod1Actors->defaults.lifeWords[0x38/4]);
        C1APSetU(before.image,0x10+0x38,0);
    }
    ActorReserveTransfer(&after,r,0);
    CHECK(!memcmp(&before,&after,sizeof(before)));
    if(fault==8 || fault==9 || fault==12)CHECK(!cod1GraphStaged && !cod1GraphPrepared);
    printf("case=%d plan=%d traces=%d resource=%d private=1\n",fault,ok,traced,queried);
    return "probe ended before publication";
}
