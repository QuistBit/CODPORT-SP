/* Synthetic physical graph and construction world. Actual compiler, node
 * script reference cache, graph publisher, VM and prediction owner checks. */
static int fault,live,traced,queried,observed,groundWake,callback;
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
    if(fault==14)cod1Actors->alive=0;
    if(fault==14)cod1Actors->defaults.lifeWords[0x38/4]=0;

    traced=observed=queried=groundWake=callback=0;
}
int trap_Cod1NavigationResource(const cod1NavigationRequest_t *q,cod1NavigationResource_t *out,void *data,uint32_t cap) {
    CHECK(q->operation==COD1_NAV_CURRENT && q->incarnation==79 && !data && !cap);
    *out=cod1NodeResource;
    if(!gscPredictionCall)return 1;
    CHECK(cod1GraphBusy && live && !gsc_session_node_graph_check_begin(gscTestSession,29,53));
    ++queried;
    if(fault==8)G_Cod1NodeGraphStageClear();
    return 1;
}
int G_Cod1NavigationWorldBegin(unsigned mask,uint64_t *receipt){
    CHECK(!live && mask==0x2820011);live=1;*receipt=31;return 1;
}
int G_Cod1NavigationWorldCurrent(uint64_t receipt){
    CHECK(live && receipt==31);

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
    g_entities[144].s.groundEntityNum=ENTITYNUM_WORLD;g_entities[144].r.linked=qtrue;g_entities[144].r.currentOrigin[2]=7;
    C1APSetU(p,0x18,2047);C1APSetU(p,0x38,1);C1APSetU(p,0x3c,144);
    C1APSetU(p,0x48,50);C1APSetU(p,0x64,0x2820011);C1APSetU(p,0xf0,2047);
    memcpy(p+0x4c,box,24);g_gravity.value=800;
}


static void ObserveMovement(void){
    if(cod1Actors->defaults.allocation.cell025c!=4)return;
    ++callback;
    CHECK(!live && !groundWake && !ends && steps==2);
    CHECK(g_entities[144].s.groundEntityNum==ENTITYNUM_WORLD);
    CHECK(cod1Actors->defaults.lifeWords[6]==2046 && cod1Actors->defaults.lifeWords[16]==0);
    CHECK(nodes[273].oldPhase==.53f && nodes[273].currentWeight==.5f);
    if(fault==17)++cod1Actors->dobj.summary.topologySerial;
    if(fault==19)++cod1EntityGeneration[144];
}
static void CheckPublished(void){
    const c1XAnimRow_t *row=C1XAnimGet(&o->tree,273);
    cod1ActorRecord_t *a=cod1Actors;
    gentity_t *ent=g_entities+144;
    float z=!fault?6.f:fault==2?7.f:12.f;
    CHECK(!observed && !live && !ends && steps==2 && !groundWake && callback==!!fault);
    CHECK(row && row->server.oldPhase==row->server.phase && fabsf(row->server.phase-.59f)<1e-6f);
    CHECK(row->server.currentWeight==.75f && row->server.remaining==.05f && row->flag.cursor==1);
    CHECK(!memcmp(nodes+273,&row->server,sizeof(row->server)));
    CHECK(a->defaults.allocation.cell025c==4 && a->scriptedController.nativeClass268==1);
    CHECK(a->scriptedController.requestedCategory260==41 && a->scriptedController.requestedClass269==25);
    CHECK(a->nativeData.entity.nativeEntityFlags==0x1003 && a->defaults.lifeWords[16]==0);
    CHECK(a->defaults.lifeWords[6]==(fault?2046:2047));
    CHECK(ent->s.groundEntityNum==(fault?ENTITYNUM_WORLD:ENTITYNUM_NONE));
    CHECK(ent->r.currentOrigin[2]==z && !memcmp(ent->r.currentOrigin,a->nativeData.entity.origin,12));
    CHECK(!memcmp(a->defaults.lifeWords,ent->r.currentOrigin,12));
    CHECK(!memcmp(a->nativeData.entity.angles,ent->r.currentAngles,12));
    CHECK(a->desiredAngleUnavailable==0 && ActorFloatFromBits(a->desiredAngle148)==112.4395751953125f);
    CHECK(a->nativeData.orientation.lookYaw!=13 && ent->r.currentAngles[1]==38.4356689453125f);
    CHECK(fwrite(a->defaults.lifeWords,1,264,values)==264);
    if(fault==18){a->alive=0;a->defaults.lifeWords[14]=0;}
    ++observed;
}
static void CheckRestored(void){
    cod1ActorRecord_t *a=cod1Actors;
    gentity_t *ent=g_entities+144;
    CHECK(observed==1 && ends==1 && G_Cod1ActorReserveSettled());
    CHECK(a->defaults.allocation.cell025c==0 && !a->scriptedController.nativeClass268);
    CHECK(a->defaults.lifeWords[6]==2047 && a->defaults.lifeWords[14]==(fault!=14) && a->alive==(fault!=14));
    CHECK(a->nativeData.entity.nativeEntityFlags==0x1003);
    CHECK(ent->s.groundEntityNum==(fault?ENTITYNUM_WORLD:ENTITYNUM_NONE));
    CHECK(ent->r.currentOrigin[2]==7 && ent->r.currentAngles[1]==18);
    CHECK(a->desiredAngle148==0 && a->nativeData.orientation.lookYaw!=13);
    CHECK(nodes[273].oldPhase==.53f && nodes[273].currentWeight==.5f && nodes[273].remaining==.1f);
}
static void Facing(void){
    cod1ActorRecord_t *a=cod1Actors;
    a->scriptedController.requestedCategory260=41;
    a->scriptedController.requestedClass269=25;
    a->nativeData.orientation.pitch=8;
    a->nativeData.orientation.yaw=65;
    a->nativeData.orientation.yawCopy=112;
    a->nativeData.orientation.lookPitch=5;
    a->nativeData.orientation.lookYaw=13;
    g_entities[144].r.currentAngles[1]=18;
    nodes[273].currentWeight=.5f;nodes[273].remaining=.1f;
}
