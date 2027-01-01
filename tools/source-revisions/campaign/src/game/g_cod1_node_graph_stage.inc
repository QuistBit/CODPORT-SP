/* Owns only an unpublished stage, never a finalized native graph permit.
 * Current prepared refs come from the actual Session producer. No pointer
 * into a Session or registry arena survives acquisition. */
#include "g_cod1_dynamic_path_graph.h"
#include "g_cod1_badplace_links.h"
static C1BPPool cod1Badplaces;
static const C1BPPlan *cod1BadplacePlan;
#include "g_cod1_path_entity_host.h"
#include "g_cod1_navigation_route.h"
static C1NPPrepared*cod1GraphPrepared;
static C1DPGraphCandidate*cod1GraphStaged;
/* The graph stores native owner slots. Reject a reused slot even when the
 * new allocation belongs to the same map and has the same path flags. */
static GscEntityRef cod1PathOwnerRefs[MAX_GENTITIES];
static uint64_t cod1GraphSerial,cod1GraphReceipt,cod1GraphWorld,cod1GraphPending;
static int cod1GraphBusy,cod1GraphCancelled,cod1GraphPublished;
static uint64_t cod1GraphTopologyRevision;
typedef struct {
 C1PNGraph view;
 uint64_t revision;
 unsigned char *records;
 C1PSNode *nodes;
 C1PSLink *links;
} Cod1RouteGraph;
static Cod1RouteGraph cod1RouteGraph;
typedef struct {
 GscSession*session;
 uint64_t id,receipt,revision;
 int now,previousTime,frame;
 int interrupt;
 GscEntityRef actor;
} Cod1RouteGraphPin;
static const Cod1RouteGraphPin*cod1RouteGraphPin;
static void Cod1RouteGraphClear(void){
 free(cod1RouteGraph.records);free(cod1RouteGraph.nodes);free(cod1RouteGraph.links);
 memset(&cod1RouteGraph,0,sizeof(cod1RouteGraph));
}
/* Only a successful publisher calls this while holding cod1GraphBusy and
 * after checking that its increment will fit. The graph receipt and node
 * index domain survive link changes. A borrowed view cannot outlive the pin. */
static void Cod1GraphTopologyChanged(void){
 ++cod1GraphTopologyRevision;
 Cod1RouteGraphClear();
}
static int Cod1RouteGraphPrivate(const void*p,size_t n){
 const C1PNGraph*v=&cod1RouteGraph.view;
 return Cod1NodeOverlap(p,n,&cod1RouteGraph,sizeof(cod1RouteGraph))||
  Cod1NodeOverlap(p,n,&cod1RouteGraphPin,sizeof(cod1RouteGraphPin))||
  Cod1NodeOverlap(p,n,cod1RouteGraphPin,sizeof(*cod1RouteGraphPin))||
  Cod1NodeOverlap(p,n,v->records,(size_t)v->count*116)||
  Cod1NodeOverlap(p,n,v->nodes,(size_t)v->count*sizeof(*v->nodes))||
  Cod1NodeOverlap(p,n,v->links,(size_t)v->linkCount*sizeof(*v->links));
}
static const C1PNGraph*Cod1RouteGraphView(void){
 Cod1RouteGraph next={0};
 C1DPGraphCandidate*g=cod1GraphStaged;
 unsigned end=0;
 if(!cod1GraphBusy||!cod1GraphPublished||cod1GraphCancelled||!cod1GraphTopologyRevision||!g)return NULL;
 if(cod1RouteGraph.revision==cod1GraphTopologyRevision)return &cod1RouteGraph.view;
 if(!g->count||g->count>2048||!g->records||!g->nodes||!g->tree||g->tree->count!=g->count||
    !g->tree->used||g->tree->used>4095||!g->tree->order||!g->tree->nodes||
    g->linkCount>g->count*32767u||(g->linkCount&&!g->links))return NULL;
 next.records=malloc((size_t)g->count*116);
 next.nodes=malloc((size_t)g->count*sizeof(*next.nodes));
 if(g->linkCount)next.links=malloc((size_t)g->linkCount*sizeof(*next.links));
 if(!next.records||!next.nodes||(g->linkCount&&!next.links))goto refused;
 memcpy(next.records,g->records,(size_t)g->count*116);
 for(unsigned i=0;i<g->count;i++){
  const C1DPNode*n=g->nodes+i;
  if(n->active>n->count||n->count>32767||n->first!=end||n->count>g->linkCount-end||
     memcmp(n->origin,next.records+i*116+0x38,12))goto refused;
  memcpy(next.records+i*116+0x20,&n->active,2);
  next.nodes[i].first=n->first;
  next.nodes[i].active=n->active;
  memcpy(next.nodes[i].origin,n->origin,12);
  for(unsigned j=0;j<n->count;j++){
   const C1DPLink*link=g->links+end+j;
   C1PSLink*copy=next.links+end+j;
   if(link->target>=g->count||(j<n->active?link->blockers!=0:link->blockers==0))goto refused;
   copy->target=link->target;
   memcpy(copy->blocked,&link->payload[0],4);
   memcpy(&copy->distance,&link->payload[1],4);
  }
  end+=n->count;
 }
 if(end!=g->linkCount)goto refused;
 next.revision=cod1GraphTopologyRevision;
 next.view=(C1PNGraph){next.records,g->count,g->tree,next.nodes,next.links,g->linkCount};
 cod1RouteGraph=next;
 return &cod1RouteGraph.view;
refused:
 free(next.records);free(next.nodes);free(next.links);
 return NULL;
}
static cod1NavigationResource_t cod1GraphResource;
static struct {int active,built,checking;GscSession*session;const void*grant;uint64_t id,receipt,world;C1NPPrepared*prepared;C1DPGraphCandidate*graph;cod1NavigationResource_t resource;} cod1GraphLatePin;
int G_Cod1NodeGraphPostCohortPrivate(const void*p,size_t n){return Cod1NodeOverlap(p,n,&cod1GraphLatePin,sizeof(cod1GraphLatePin));}
static struct {int active;GscSession*session;uint64_t id,receipt;GscEntityRef row;
 C1NPPrepared*prepared;C1DPGraphCandidate*graph;cod1NavigationResource_t resource;
} cod1GraphActorPin;
static uint64_t cod1ChainRetiring;
int G_Cod1NodeRetiringChain(uint64_t receipt){return receipt && receipt==cod1ChainRetiring;}
static void Cod1GraphRelease(void){
 if(cod1GraphReceipt){
    cod1ChainRetiring=cod1GraphReceipt;
    G_Cod1SentientGraphReleased(cod1ChainRetiring);
    cod1ChainRetiring=0;
 }
 Cod1RouteGraphClear();cod1GraphTopologyRevision=0;
 memset(&cod1Badplaces,0,sizeof(cod1Badplaces));cod1BadplacePlan=NULL;
 memset(cod1PathOwnerRefs,0,sizeof(cod1PathOwnerRefs));
 G_Cod1PathNodeWorldEnd(cod1GraphWorld);cod1GraphWorld=0;cod1GraphReceipt=0;cod1GraphPublished=0;
 memset(&cod1GraphResource,0,sizeof(cod1GraphResource));
 C1DP_GraphDestroy(cod1GraphStaged);cod1GraphStaged=NULL;
 G_Cod1NodePreparedFree(cod1GraphPrepared);cod1GraphPrepared=NULL;
}
void G_Cod1NodeGraphStageClear(void){
 if(cod1GraphBusy){cod1GraphCancelled=1;return;}
 Cod1GraphRelease();
}
void G_Cod1NodeGraphStageDiscard(uint64_t receipt){
 if(receipt&&receipt==cod1GraphReceipt)G_Cod1NodeGraphStageClear();
}
static void Cod1GraphSessionRetire(uint64_t receipt){
 if(receipt&&receipt==cod1GraphPending){cod1GraphCancelled=1;return;}
 if(receipt&&receipt==cod1GraphReceipt)G_Cod1NodeGraphStageClear();
}
typedef struct {GscSession*session;uint64_t id,world,receipt;C1NPPrepared*prepared;cod1NavigationResource_t resource;} C1GraphAcquire;
static int Cod1GraphResourceCurrent(const cod1NavigationResource_t*r){
 cod1NavigationRequest_t q;cod1NavigationResource_t value;
 if(!r->incarnation)return 1; /* Explicit DATA stage has no resource claim. */
 if(!Cod1NodeAvailable()||memcmp(r,&cod1NodeResource,sizeof(*r)))return 0;
 memset(&q,0,sizeof(q));q.version=COD1_NAV_RESOURCE_VERSION;q.bytes=sizeof(q);
 q.incarnation=r->incarnation;q.length=r->length;q.operation=COD1_NAV_CURRENT;
 return trap_Cod1NavigationResource(&q,&value,NULL,0)&&!memcmp(&value,r,sizeof(value));
}
#include "cod1_gsc/stance-profile.h"
#include "../qcommon/cod1_actor_path_stance14.h"
/* The path stores PHYSICAL indices. Never translate them via the authored
 * registry or borrow an idle planning pin from a running script. */
#include "cod1_gsc/actor-float-profile.h"
static int Cod1PublishedRouteOwner(uint64_t id,uint64_t receipt,
 uint64_t revision,GscMapExecutionCertificate map){
 return cod1GraphBusy&&!cod1GraphCancelled&&cod1GraphPublished&&!cod1GraphWorld&&
  receipt&&receipt==cod1GraphReceipt&&revision&&revision==cod1GraphTopologyRevision&&
  cod1GraphStaged&&cod1GraphStaged->records&&cod1GraphPrepared&&cod1GraphPrepared->sessionId==id&&
  cod1GraphPrepared->registryEpoch==cod1NodeEpoch&&cod1GraphPrepared->scripts&&
  cod1GraphPrepared->count==(unsigned)cod1NodeCount&&cod1GraphPrepared->count<=2048&&
  cod1GraphStaged->count==cod1GraphPrepared->count&&
  cod1GraphResource.incarnation>cod1NodeRetiredResource&&
  !memcmp(&cod1GraphResource,&cod1NodeResource,sizeof(cod1GraphResource))&&
  Cod1NodePreparedOwner(map.receipt);
}
/* The angle and distance operands are in Actor+374. They need a live
 * route, not a fresh node search, authoring index or stance selection. */
static int Cod1RouteReadOwner(const R243ActorFloatRequest*q,uint64_t id,uint64_t receipt,
 uint64_t revision,GscMapExecutionCertificate map){
 return Cod1PublishedRouteOwner(id,receipt,revision,map)&&
        Cod1ActorFloatGraphBound(q,id,receipt,Cod1GraphSessionRetire,map,0)&&
        G_Cod1ActorFloatPathCurrent(q,receipt,0);
}
int G_Cod1NodeGraphPathRead(const R243ActorFloatRequest*q,uint64_t receipt){
 uint64_t id,revision=cod1GraphTopologyRevision;
 GscMapExecutionCertificate map={cod1NodeEpoch,Cod1NodeScriptMapCurrent};
 cod1NavigationResource_t resource=cod1GraphResource;
 int ok;
 if(cod1GraphBusy||cod1NodeBusy||!cod1GraphPrepared||!q||!G_Cod1ActorFloatPathCurrent(q,receipt,0))return 0;
 id=cod1GraphPrepared->sessionId;cod1GraphBusy=1;
 ok=Cod1RouteReadOwner(q,id,receipt,revision,map)&&
    Cod1ActorFloatGraphBound(q,id,receipt,Cod1GraphSessionRetire,map,1)&&
    Cod1RouteReadOwner(q,id,receipt,revision,map)&&
    Cod1GraphResourceCurrent(&resource)&&Cod1RouteReadOwner(q,id,receipt,revision,map)&&
    G_Cod1ActorFloatPathCurrent(q,receipt,1)&&Cod1RouteReadOwner(q,id,receipt,revision,map);
 if(cod1GraphCancelled){ok=0;Cod1GraphRelease();}
 cod1GraphBusy=0;return ok;
}
static int StanceGraphOwner(const R243StanceRequest*q,uint64_t id,uint64_t receipt,int physical,
 uint64_t revision,GscMapExecutionCertificate map){
 return Cod1PublishedRouteOwner(id,receipt,revision,map)&&
  (physical==-1||(unsigned)physical<cod1GraphStaged->count)&&R243StanceGraphBound(q,id,receipt,Cod1GraphSessionRetire,map,0)&&
  G_Cod1StanceNodeCurrent(q,receipt,physical);
}
int G_Cod1NodeGraphStance(const R243StanceRequest*q,uint64_t receipt,int physical){
 uint64_t id,revision=cod1GraphTopologyRevision;
 GscMapExecutionCertificate map={cod1NodeEpoch,Cod1NodeScriptMapCurrent};
 cod1NavigationResource_t resource=cod1GraphResource;
 int mask=-1;
 if(cod1GraphBusy||cod1NodeBusy||!cod1GraphPrepared||!q||!G_Cod1StanceNodeCurrent(q,receipt,physical))return -1;
 id=cod1GraphPrepared->sessionId;cod1GraphBusy=1;
 if(StanceGraphOwner(q,id,receipt,physical,revision,map)&&
    R243StanceGraphBound(q,id,receipt,Cod1GraphSessionRetire,map,1)&&
    StanceGraphOwner(q,id,receipt,physical,revision,map)&&
    R243StanceSessionCurrent(q,level.time)&&StanceGraphOwner(q,id,receipt,physical,revision,map)&&
    Cod1GraphResourceCurrent(&resource)&&StanceGraphOwner(q,id,receipt,physical,revision,map))
  mask=physical==-1?7:(int)C1APS14_NodeMask(C1NAV14_SortU16(cod1GraphStaged->records+116*physical+0x2a));
 if(cod1GraphCancelled){mask=-1;Cod1GraphRelease();}
 cod1GraphBusy=0;return mask;
}
/* Consume an authored class-2 reference under its own active method.
 * Other VM entries cannot borrow this scope. Link revisions are pinned
 * for this read. The physical node index itself lives for the publication. */
static int Cod1SentientGraphScope(GscSession*s,uint64_t id,const GscActorMethodRequest*q,
                          void*context,uint64_t receipt,uint64_t revision){
    return cod1GraphBusy && !cod1GraphCancelled && cod1GraphPublished && !cod1GraphWorld &&
        receipt && receipt==cod1GraphReceipt && revision && revision==cod1GraphTopologyRevision &&
        cod1GraphStaged && cod1GraphPrepared && cod1GraphPrepared->sessionId==id &&
        cod1GraphPrepared->registryEpoch==cod1NodeEpoch && cod1GraphPrepared->scripts &&
        cod1GraphPrepared->count==(unsigned)cod1NodeCount && cod1GraphPrepared->count<=2048 &&
        cod1GraphStaged->count==cod1GraphPrepared->count &&
        cod1GraphResource.incarnation>cod1NodeRetiredResource &&
        !memcmp(&cod1GraphResource,&cod1NodeResource,sizeof(cod1GraphResource)) &&
        G_Cod1GameSentientCurrent(s,id,q,context,0) && Cod1NodePreparedOwner(cod1NodeEpoch);
}
static int Cod1ChainScope(GscSession*s,uint64_t id,const GscActorMethodRequest*q,
                          void*context,uint64_t receipt,uint64_t revision){
    return Cod1SentientGraphScope(s,id,q,context,receipt,revision) &&
        gsc_session_chain_graph_bound(s,id,receipt,q,Cod1GraphSessionRetire) && Cod1NodeRefCurrent(&q->operand.node);
}
static C1SentientNode Cod1ChainNodeAt(const C1DPGraphCandidate*g,uint64_t receipt,unsigned authored){
    C1SentientNode out={0};
    const unsigned char*r;
    unsigned physical,group;
    float radius;
    if(!receipt || !g || !g->records || !g->authoredToPhysical ||
       !g->count || g->count>2048 || authored>=g->count)return out;
    physical=C1NAV14_SortU16(g->authoredToPhysical+2*authored);
    if(physical>=g->count)return out;
    r=g->records+116*physical;
    group=C1NAV14_SortU16(r+0x50);
    if(!group || group>32767 || C1NAV14_SortU16(r+0x28)!=authored)return out;
    memcpy(&radius,r+0x48,sizeof(radius));
    if(!isfinite(radius))return out;
    out.receipt=receipt;out.slot=physical+1;out.radius=radius;
    return out;
}
C1SentientNode G_Cod1NodeResolveChain(GscSession*s,uint64_t id,
    const GscActorMethodRequest*q,void*context){
    C1SentientNode out={0};
    uint64_t receipt=cod1GraphReceipt,revision=cod1GraphTopologyRevision;
    GscMapExecutionCertificate map={cod1NodeEpoch,Cod1NodeScriptMapCurrent};
    cod1NavigationResource_t resource=cod1GraphResource;
    GscNodeScriptRef ref;
    int ok;
    if(cod1GraphBusy || cod1NodeBusy || !q || !G_Cod1GameSentientCurrent(s,id,q,context,0))return out;
    cod1GraphBusy=1;
    if(!Cod1ChainScope(s,id,q,context,receipt,revision))goto done;
    ref=cod1GraphPrepared->scripts[q->operand.node.index];
    cod1NodeBusy=1;
    ok=gsc_session_chain_graph_ref(s,id,receipt,q,Cod1GraphSessionRetire,map,ref);
    cod1NodeBusy=0;
    if(!ok || !Cod1ChainScope(s,id,q,context,receipt,revision) ||
       !G_Cod1GameSentientCurrent(s,id,q,context,1) || !Cod1ChainScope(s,id,q,context,receipt,revision) ||
       !Cod1GraphResourceCurrent(&resource) || !Cod1ChainScope(s,id,q,context,receipt,revision))goto done;
    /* No further callbacks between this translation and the Sentient store. */
    out=Cod1ChainNodeAt(cod1GraphStaged,receipt,q->operand.node.index);
done:
    if(cod1GraphCancelled)Cod1GraphRelease();
    cod1GraphBusy=0;
    return out;
}
/* Native69B30 uses the same nearest cache as route planning but no
 * suppression planes. The second lookup still runs if the first is empty. */
typedef struct {
    const C1EnemyNodeQuery*query;
    uint64_t receipt,revision;
} Cod1EnemyGraphPin;
static int Cod1EnemyScope(const Cod1EnemyGraphPin*p){
    const C1EnemyNodeQuery*q=p->query;
    return Cod1SentientGraphScope(q->session,q->id,q->request,q->context,p->receipt,p->revision) &&
        gsc_session_enemy_graph_bound(q->session,q->id,p->receipt,q->request,Cod1GraphSessionRetire) &&
        G_Cod1ActorEnemyNodeCurrent(q);
}
static int Cod1EnemySight(void*opaque,const float*a,const float*mins,const float*maxs,const float*b,
    unsigned pass,unsigned pass2,unsigned mask,int*blocked){
    const Cod1EnemyGraphPin*p=opaque;
    return Cod1EnemyScope(p) &&
        G_Cod1ActorEnemyNodeSight(p->query,a,mins,maxs,b,pass,pass2,mask,blocked) && Cod1EnemyScope(p);
}
static int Cod1EnemySearch(Cod1EnemyGraphPin*p,const C1PNGraph*g,C1EnemyNodeResult*out){
    const C1EnemyNodeQuery*q=p->query;
    const C1NVisibility*v;
    unsigned i;
    for(i=0;i<2;i++){
        const C1SentientPosition*before=q->point+i;
        int n=(int)before->slot-1,valid=before->valid,fallback=before->fallback;
        unsigned queries=0;
        C1NRResult search={.node=-1,.firstGeometric=-1};
        if(i && q->same){
            n=(int)out->slot[0]-1;
            valid=1;fallback=out->fallback[0];
        }
        if(!C1MMP14_Vec(before->origin) ||
           (before->graph?before->graph!=p->receipt:before->slot||valid||fallback) ||
           !C1PNSentientNearest(g,before->origin,NULL,NULL,0,Cod1EnemySight,p,1,
                &n,&valid,&fallback,&queries,&search))return 0;
        out->slot[i]=(unsigned)(n+1);
        out->refresh[i]=(unsigned char)queries;
        out->replace[i]=search.node>=0||search.firstGeometric>=0;
        out->fallback[i]=(unsigned char)fallback;
    }
    if(!out->slot[0] || !out->slot[1])return 1;
    if(out->slot[0]==out->slot[1]){out->visible=1;return 1;}
    v=cod1GraphStaged->visibility;
    if(!v)return 1; /* 71180 returns zero for an absent visibility matrix. */
    if(v->count!=g->count || v->bytes!=C1NV_Size(g->count) || !v->bits)return 0;
    out->visible=C1NV_Get(v,out->slot[0]-1,out->slot[1]-1,0);
    return out->visible>=0;
}
C1EnemyNodeResult G_Cod1NodeEnemyPair(const C1EnemyNodeQuery*q){
    C1EnemyNodeResult out={0};
    Cod1EnemyGraphPin p={q,cod1GraphReceipt,cod1GraphTopologyRevision};
    cod1NavigationResource_t resource=cod1GraphResource;
    const C1PNGraph*g;
    int ok;
    if(cod1GraphBusy || cod1NodeBusy || !G_Cod1ActorEnemyNodeCurrent(q))return out;
    cod1GraphBusy=1;
    if(!Cod1EnemyScope(&p) || !Cod1GraphResourceCurrent(&resource) || !Cod1EnemyScope(&p))goto done;
    g=Cod1RouteGraphView();
    if(!g)goto done;
#if defined(_MSC_VER)&&defined(_M_IX86)
    {
        unsigned char saved[108];uint32_t mx,nearest=0x1f80;const unsigned short cw=0x027f;
        __asm fnsave saved
        __asm stmxcsr mx
        __asm fldcw cw
        __asm ldmxcsr nearest
        ok=Cod1EnemySearch(&p,g,&out);
        __asm ldmxcsr mx
        __asm frstor saved
    }
#else
    ok=Cod1EnemySearch(&p,g,&out);
#endif
    if(ok && Cod1EnemyScope(&p) &&
       G_Cod1GameSentientCurrent(q->session,q->id,q->request,q->context,1) && Cod1EnemyScope(&p) &&
       Cod1GraphResourceCurrent(&resource) && Cod1EnemyScope(&p))out.receipt=p.receipt;
done:
    if(cod1GraphCancelled)Cod1GraphRelease();
    cod1GraphBusy=0;
    return out;
}
#include "g_cod1_actor_read_phase.h"
#include "bg_cod1_node_candidates.h"

/* No outward pointers. Pin storage with cod1GraphBusy for the resource and
 * registry calls. Retirement cancels the borrow and defers free until exit. */
static int Cod1PredictionStampCurrent(GscSession *s,uint64_t id,const GscActorMethodRequest *q,
                                      const C1PredictionStamp *stamp) {
    return stamp && stamp->receipt && stamp->revision && stamp->registry &&
        !cod1GraphCancelled && cod1GraphPublished && !cod1GraphWorld &&
        stamp->receipt==cod1GraphReceipt && stamp->revision==cod1GraphTopologyRevision &&
        cod1GraphStaged && cod1GraphPrepared && cod1GraphPrepared->sessionId==id &&
        cod1GraphPrepared->registryEpoch==stamp->registry && stamp->registry==cod1NodeEpoch &&
        stamp->incarnation>cod1NodeRetiredResource && stamp->incarnation==cod1GraphResource.incarnation &&
        !memcmp(&cod1GraphResource,&cod1NodeResource,sizeof(cod1GraphResource)) &&
        G_Cod1GamePredictionBound(s,id,q) &&
        gsc_session_prediction_graph_bound(s,id,stamp->receipt,q,Cod1GraphSessionRetire) &&
        Cod1NodePreparedOwner(stamp->registry);
}
int G_Cod1NodePredictionStamp(GscSession *s,uint64_t id,const GscActorMethodRequest *q,
                               const C1PredictionStamp *stamp) {
    return !cod1GraphBusy && !cod1NodeBusy && Cod1PredictionStampCurrent(s,id,q,stamp);
}
static int Cod1PredictionCollect(const C1DPGraphCandidate*g,const float*center,
 const C1PredictionStamp*stamp,C1PredictionNodes*out){
    C1NQCandidate hits[64];
    unsigned n,i;
    if(!g||!g->records||!g->tree||g->tree->count!=g->count||!g->count||g->count>2048||
       !C1NQQuery(g->records,(size_t)g->count*116,g->tree,center,384,128,UINT32_MAX,hits,64,&n))return 0;
    for(i=0;i<n;++i)memcpy(out->xyz[i],g->records+116*hits[i].node+0x38,12);
    out->count=n;out->stamp=*stamp;
    return 1;
}
C1PredictionNodes G_Cod1NodePredictionQuery(GscSession *s,uint64_t id,const GscActorMethodRequest *q,
                                            const float *origin) {
    C1PredictionNodes out={0};
    C1PredictionStamp stamp={cod1GraphReceipt,cod1GraphTopologyRevision,cod1NodeEpoch,cod1GraphResource.incarnation};
    GscMapExecutionCertificate map={cod1NodeEpoch,Cod1NodeScriptMapCurrent};
    cod1NavigationResource_t resource=cod1GraphResource;
    C1DPGraphCandidate *g=cod1GraphStaged;
    C1NPPrepared *p=cod1GraphPrepared;
    float center[3];
    int ok=0;
    if(!origin || !G_Cod1NodePredictionStamp(s,id,q,&stamp))return out;
    memcpy(center,origin,12);
    cod1GraphBusy=1;
    if(!Cod1GraphResourceCurrent(&resource) || !Cod1PredictionStampCurrent(s,id,q,&stamp) ||
       g!=cod1GraphStaged || p!=cod1GraphPrepared || !p->scripts ||
       !p->count || p->count>2048 || p->count!=(unsigned)cod1NodeCount || g->count!=p->count)goto done;
    cod1NodeBusy=1;
    ok=gsc_session_prediction_graph_refs(s,id,stamp.receipt,q,Cod1GraphSessionRetire,map,p->scripts,p->count);
    cod1NodeBusy=0;
    if(!ok || !Cod1PredictionStampCurrent(s,id,q,&stamp) || g!=cod1GraphStaged || p!=cod1GraphPrepared ||
       memcmp(center,origin,12)||!Cod1PredictionCollect(g,center,&stamp,&out))goto done;
done:
    if(cod1GraphCancelled)Cod1GraphRelease();
    cod1GraphBusy=0;
    return out;
}

static int Cod1OptPrepared(C1NPPrepared*p,GscSession*s,uint64_t id){
 unsigned start;int result;
 if(!cod1OptNav.active)return G_Cod1NodePreparedCurrent(p,s,id);
 start=Cod1OptNavNow();cod1OptNav.preparedCalls++;
 result=G_Cod1NodePreparedCurrent(p,s,id);Cod1OptNavAdd(&cod1OptNav.preparedMs,start);return result;
}
/* For a placement request the final world check is the first half
 * of Cod1PlacementTrace. Keep both resource calls around the prepared
 * script lookup and require a complete new acquisition after collision. */
static int Cod1GraphAcquireImpl(const C1GraphAcquire*a,const cod1SpatialTraceQuery_t*q,trace_t*out){
 if(!a||!!q!=!!out)return 0;
 if(cod1GraphLatePin.active){
  return !q&&cod1GraphBusy&&!cod1GraphCancelled&&a->session==cod1GraphLatePin.session&&a->id==cod1GraphLatePin.id&&a->receipt==cod1GraphLatePin.receipt&&
   a->prepared==cod1GraphLatePin.prepared&&a->world==cod1GraphLatePin.world&&!memcmp(&a->resource,&cod1GraphLatePin.resource,sizeof(a->resource))&&
   gsc_session_postcohort_graph_current(a->session,a->id,a->receipt)&&Cod1GraphResourceCurrent(&a->resource)&&!cod1GraphCancelled&&
   Cod1NodePreparedPostCohortCurrent(a->prepared,a->session,a->id,a->receipt)&&Cod1GraphResourceCurrent(&a->resource)&&!cod1GraphCancelled&&G_Cod1LateDisconnectCurrent(a->world);
 }
 return !cod1GraphCancelled&&gsc_session_node_graph_current(a->session,a->id,a->receipt)&&Cod1GraphResourceCurrent(&a->resource)&&
  !cod1GraphCancelled&&G_Cod1PathNodeWorldCurrent(a->world)&&
  Cod1OptPrepared(a->prepared,a->session,a->id)&&
  Cod1GraphResourceCurrent(&a->resource)&&!cod1GraphCancelled&&
  (q?Cod1PlacementTrace(a->world,q,out):G_Cod1PathNodeWorldCurrent(a->world));
}
static int Cod1GraphAcquire(const C1GraphAcquire*a,const cod1SpatialTraceQuery_t*q,trace_t*out){
 unsigned start;int result;
 if(!cod1OptNav.active)return Cod1GraphAcquireImpl(a,q,out);
 start=Cod1OptNavNow();cod1OptNav.acquireCalls++;
 result=Cod1GraphAcquireImpl(a,q,out);Cod1OptNavAdd(&cod1OptNav.acquireMs,start);return result;
}
static int Cod1GraphAcquireCurrent(const C1GraphAcquire*a){
 return Cod1GraphAcquire(a,NULL,NULL);
}
static int Cod1NodePlaceTraceWithWorld(const C1GraphAcquire*world,const float*start,const float*mins,const float*maxs,const float*end,unsigned pass,unsigned mask,C1DPPlaceTrace*out){
 cod1SpatialTraceQuery_t q;trace_t tr;C1DPPlaceTrace value;
 if(pass!=0x7ff||mask!=0x00820011u)return 0;
 memset(&q,0,sizeof(q));q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);q.contentsMask=mask;
 q.passEntity[0]=q.passEntity[1]=ENTITYNUM_NONE;
 memcpy(q.start,start,12);memcpy(q.end,end,12);memcpy(q.mins,mins,12);memcpy(q.maxs,maxs,12);
 if(world?!Cod1GraphAcquire(world,&q,&tr):!G_Cod1PathNodePlaceTrace(&q,&tr))return 0;
 memset(&value,0,sizeof(value));value.fraction=tr.fraction;memcpy(value.end,tr.endpos,12);
 value.allsolid=(uint8_t)tr.allsolid;value.startsolid=(uint8_t)tr.startsolid;*out=value;return 1;
}
static int Cod1NodePlaceTrace(const float*start,const float*mins,const float*maxs,const float*end,unsigned pass,unsigned mask,C1DPPlaceTrace*out){
 return Cod1NodePlaceTraceWithWorld(NULL,start,mins,maxs,end,pass,mask,out);
}
static int Cod1GraphPlacementFence(void*ctx,int enter){
 C1GraphAcquire*a=(C1GraphAcquire*)ctx;
 if(enter&&!Cod1GraphAcquireCurrent(a))return 0;
 return Cod1PlacementFence(a->world,enter);
}
static int Cod1GraphPlaceImpl(void*ctx,const float*start,const float*mins,const float*maxs,const float*end,unsigned pass,unsigned mask,C1DPPlaceTrace*out){
 C1GraphAcquire*a=(C1GraphAcquire*)ctx;C1DPPlaceTrace value;
 if(!a||!a->world||!Cod1NodePlaceTraceWithWorld(a,start,mins,maxs,end,pass,mask,&value)||!Cod1GraphAcquireCurrent(a))return 0;
 *out=value;return 1;
}
static int Cod1GraphPlace(void*ctx,const float*start,const float*mins,const float*maxs,const float*end,unsigned pass,unsigned mask,C1DPPlaceTrace*out){
 unsigned tick;int result;
 if(!cod1OptNav.active)return Cod1GraphPlaceImpl(ctx,start,mins,maxs,end,pass,mask,out);
 tick=Cod1OptNavNow();cod1OptNav.placeCalls++;
 result=Cod1GraphPlaceImpl(ctx,start,mins,maxs,end,pass,mask,out);Cod1OptNavAdd(&cod1OptNav.placeMs,tick);return result;
}
typedef struct {C1GraphAcquire*acquire;const cod1PathNodeOwners_t*owners;
 unsigned traces,hits,pruned,lastEntity;
} C1GraphInitial;

/* The late owner scan is synchronous. After a successful target trace
 * and its complete world check, consecutive edges for the same brush
 * have the same registered bounds until another external call. Keep
 * the first trace, all possible contacts and every post-call check.
 * Add one unit beyond the SERVER sweep (44EDB0) so even a Y/Z float
 * spill at the largest accepted coordinate cannot change a rejection. */
static int Cod1GraphDistantEdge(const C1GraphInitial*c,const GscEntityRef*ref,
 const float*start,const float*end,const float*mins,const float*maxs,unsigned mask){
 const gentity_t*e;
 unsigned i;
 int apart=0;
 if(!cod1GraphLatePin.active||!c->traces||c->lastEntity!=ref->slot||
    c->owners->rows[ref->slot].flags!=0x3000u||!G_Cod1LateDisconnectHeld(c->acquire->world)||
    !start||!end||!mins||!maxs||mask!=0x02820011u||
    mins[0]!=-15||mins[1]!=-15||mins[2]!=18||maxs[0]!=15||maxs[1]!=15||maxs[2]!=72||
    !G_Cod1EntitySameAllocation(ref))return 0;
 e=&g_entities[ref->slot];
 if(!e->r.bmodel||!e->r.linked||e->r.contents!=CONTENTS_SOLID||e->s.eType!=ET_MOVER)return 0;
 for(i=0;i<3;i++){
  const double a=start[i],b=end[i],lo=e->r.absmin[i],hi=e->r.absmax[i];
  if(!(fabs(a)<=1000000&&fabs(b)<=1000000&&lo>=-2000000&&lo<=hi&&hi<=2000000))return 0;
  if((a>b?a:b)+maxs[i]+2<lo||(a<b?a:b)+mins[i]-2>hi)apart=1;
 }
 return apart;
}
static int Cod1GraphInitialTrace(void*ctx,unsigned from,unsigned to,const float*start,const float*end,
 const float*mins,const float*maxs,unsigned entity,unsigned mask){
 C1GraphInitial*c=(C1GraphInitial*)ctx;GscEntityRef ref;int result;
 /* InitialDisconnect only edits its private owner/ring/link rows
  * between adjacent callbacks. The post-trace check below is therefore
  * also the next pre-trace check while this same late scan is running.
  * Retain the first, every post-callback and the final publication fence. */
 if(entity>=c->owners->count||!c->owners->rows[entity].active||
    ((!c->traces||!cod1GraphLatePin.active)&&!Cod1GraphAcquireCurrent(c->acquire)))return -1;
 ref=c->owners->rows[entity].ref;
 if(ref.slot!=entity)return -1;
 if(Cod1GraphDistantEdge(c,&ref,start,end,mins,maxs,mask)){
  c->pruned++;
  return 0;
 }
 result=G_Cod1PathCandidateTrace(&ref,from,to,start,end,mins,maxs,entity,mask);
 if(!Cod1GraphAcquireCurrent(c->acquire)||result<0)return -1;
 c->lastEntity=entity;c->traces++;c->hits+=(unsigned)result;
 return result;
}
/* Native6FAD0 is a later phase: after graph pool/neighbors, using actual
 * completed GAME owners. No caller-provided active/flags table is admitted.
 * The fresh late pin permits the same target-only callback after the
 * temporary placement world has retired. A failed scan discards the graph. */
#include "g_cod1_node_placement.inc"
#include "g_cod1_node_sight.inc"
static int Cod1GraphInitialOwners(C1GraphAcquire*a,C1DPGraphCandidate*g){
 cod1PathNodeOwners_t*owners=NULL;unsigned char*active=NULL;C1DPState state;C1NSInitialResult result;
 C1GraphInitial context;unsigned i;int ok=0,spans=0;
 C1GraphSightSweep sweep={0};
 if(g->owners||g->ownerCount)return 0;
 owners=malloc(sizeof(*owners));if(!owners)goto done;
 if(!Cod1GraphAcquireCurrent(a)||!(cod1GraphLatePin.active?G_Cod1LateDisconnectOwners(a->world,owners):G_Cod1PathNodeOwners(a->world,owners))||!owners->count)goto done;
 g->owners=calloc(owners->count,sizeof(*g->owners));active=calloc(owners->count,1);
 if(!g->owners||!active)goto done;g->ownerCount=owners->count;
 for(i=0;i<owners->count;i++){
  g->owners[i].entity=(uint16_t)i;g->owners[i].flags=owners->rows[i].flags;active[i]=(unsigned char)owners->rows[i].active;
 }
 state.nodes=g->nodes;state.links=g->links;state.records=g->blockRecords;state.owners=g->owners;
 state.node_count=g->count;state.link_count=g->linkCount;state.record_count=C1NS_POOL_COUNT;state.owner_count=g->ownerCount;
 memset(&context,0,sizeof(context));
 context.acquire=a;context.owners=owners;
 if(!Cod1GraphAcquireCurrent(a))goto done;
 if(cod1GraphLatePin.active){
  spans=Cod1GraphSpanSupport(a,COD1_NAV_SIGHT_PROBE);
  if(spans<0)goto done;
 }
 sweep.base=&context;sweep.state=&state;
 if(C1NS_InitialDisconnect(&state,active,owners->count,owners->time,
    spans?Cod1GraphSightTrace:Cod1GraphInitialTrace,spans?(void*)&sweep:(void*)&context,&result)!=C1DP_OK||
    sweep.consumed!=sweep.batch.count||!Cod1GraphAcquireCurrent(a))goto done;
 if(cod1GraphLatePin.active&&result.completed){
  G_Printf("[Campaign] late owners=%u dynamic=%u links=%u traces=%u blocked=%u tick=%d distant=%u spans=%u\n",
   owners->count,result.completed,g->linkCount,context.traces,context.hits,owners->time,context.pruned,sweep.calls);
  if(!Cod1GraphAcquireCurrent(a))goto done;
 }
 for(i=0;i<owners->count;i++)if(active[i])cod1PathOwnerRefs[i]=owners->rows[i].ref;
 ok=1;
done:free(active);free(owners);return ok;
}

static int Cod1GraphStageBuildImpl(GscSession*s,uint64_t id,const void*lump,size_t bytes,const cod1NavigationResource_t*resource,uint64_t*out){
 C1GraphAcquire a;C1DPGraphCandidate*g=NULL;C1DPGraphFailure failure={0};unsigned char*copy=NULL;int ok=0,spans;
 const char*phase="prepare";
 memset(&a,0,sizeof(a));a.session=s;a.id=id;a.receipt=cod1GraphPending;if(resource)a.resource=*resource;
 a.prepared=G_Cod1NodePreparedBuild(s,id);if(!a.prepared||cod1GraphCancelled)goto done;
 phase="world";if(!Cod1NodeWorldCapture(&a.world,1))goto done;
 phase="acquire";if(!Cod1GraphAcquireCurrent(&a))goto done;
 phase="copy";copy=(unsigned char*)malloc(bytes);if(!copy)goto done;memcpy(copy,lump,bytes);
 phase="placement support";spans=Cod1GraphPlacementSupport(&a);if(spans<0)goto done;
 phase="nodes";
 g=C1DP_GraphLoadV7Scoped(a.prepared->records,(size_t)a.prepared->count*116,a.prepared->count,copy,bytes,Cod1GraphPlace,&a,&failure,Cod1GraphPlacementFence,
                            spans?Cod1GraphPlaceRows:NULL);
 if(!g)goto done;
 phase="validate";if(!Cod1GraphAcquireCurrent(&a))goto done;
 phase="commit";if(!gsc_session_node_graph_end(s,id,cod1GraphPending,1))goto done;
 /* No callbacks between final validation and private ownership transfer. */
 cod1GraphPrepared=a.prepared;a.prepared=NULL;cod1GraphStaged=g;g=NULL;
 cod1GraphWorld=a.world;a.world=0;cod1GraphResource=a.resource;cod1GraphReceipt=cod1GraphPending;*out=cod1GraphReceipt;ok=1;
done:
 free(copy);C1DP_GraphDestroy(g);G_Cod1NodePreparedFree(a.prepared);G_Cod1PathNodeWorldEnd(a.world);
 if(!ok)G_Printf("[Campaign] navigation stage refused phase=%s stage=%u node=%u transition=%d cancelled=%d\n",
                 phase,failure.stage,failure.index,failure.transitionStatus,cod1GraphCancelled);
 return ok;
}
/* One summary per stage, never per trace. Off by default. */
static int Cod1GraphStageBuild(GscSession*s,uint64_t id,const void*lump,size_t bytes,const cod1NavigationResource_t*resource,uint64_t*out){
 unsigned start,elapsed;int result;
 if(!trap_Cvar_VariableIntegerValue("g_cod1OptNavProfile"))return Cod1GraphStageBuildImpl(s,id,lump,bytes,resource,out);
 memset(&cod1OptNav,0,sizeof(cod1OptNav));cod1OptNav.active=1;start=Cod1OptNavNow();
 result=Cod1GraphStageBuildImpl(s,id,lump,bytes,resource,out);
 elapsed=Cod1OptNavNow()-start;cod1OptNav.active=0;
 G_Printf("[OPT NAV] ok=%d total_ms=%u place=%u/%llu acquire=%u/%llu prepared=%u/%llu world=%u/%llu ready=%u/%llu trace=%u/%llu backend=%u/%llu (calls/ms inclusive)\n",
 result,elapsed,cod1OptNav.placeCalls,(unsigned long long)cod1OptNav.placeMs,
 cod1OptNav.acquireCalls,(unsigned long long)cod1OptNav.acquireMs,cod1OptNav.preparedCalls,(unsigned long long)cod1OptNav.preparedMs,
 cod1OptNav.worldCalls,(unsigned long long)cod1OptNav.worldMs,cod1OptNav.readyCalls,(unsigned long long)cod1OptNav.readyMs,
 cod1OptNav.traceCalls,(unsigned long long)cod1OptNav.traceMs,cod1OptNav.backendCalls,(unsigned long long)cod1OptNav.backendMs);
 return result;
}
int G_Cod1NodeGraphStage(GscSession*s,uint64_t id,const void*lump,size_t bytes,uint64_t*out){
 int ok;
 if(cod1GraphBusy){cod1GraphCancelled=1;return 0;}
 if(!s||!id||!lump||!bytes||bytes>COD1_NAV_RESOURCE_LIMIT||!out||cod1GraphReceipt||cod1GraphSerial==UINT64_MAX)return 0;
 cod1GraphBusy=1;cod1GraphCancelled=0;cod1GraphPending=++cod1GraphSerial;
 ok=gsc_session_node_graph_begin(s,id,cod1GraphPending,Cod1GraphSessionRetire)&&!cod1GraphCancelled&&Cod1GraphStageBuild(s,id,lump,bytes,NULL,out);
 if(!ok)gsc_session_node_graph_end(s,id,cod1GraphPending,0);
 cod1GraphPending=0;cod1GraphBusy=0;return ok;
}
int G_Cod1NodeGraphStageMap(GscSession*s,uint64_t id,uint64_t*out){
 cod1NavigationRequest_t q;cod1NavigationResource_t resource,copied;
 unsigned char*buffer=NULL;uint64_t epoch;int ok=0;
 if(cod1GraphBusy){cod1GraphCancelled=1;return 0;}
 if(!s||!id||!out||cod1GraphReceipt||cod1GraphSerial==UINT64_MAX)return 0;
 cod1GraphBusy=1;cod1GraphCancelled=0;cod1GraphPending=++cod1GraphSerial;epoch=G_Cod1EntityMapEpoch();
 if(!gsc_session_node_graph_begin(s,id,cod1GraphPending,Cod1GraphSessionRetire)||cod1GraphCancelled)goto done;
 memset(&q,0,sizeof(q));q.version=COD1_NAV_RESOURCE_VERSION;q.bytes=sizeof(q);q.operation=COD1_NAV_DESCRIBE;
 if(!epoch||!trap_Cod1NavigationResource(&q,&resource,NULL,0)||cod1GraphCancelled)goto done;
 if(memcmp(&resource,&cod1NodeResource,sizeof(resource)))goto done;
 if(resource.version!=COD1_NAV_RESOURCE_VERSION||resource.bytes!=sizeof(resource)||!resource.incarnation||resource.reserved||!resource.length||resource.length>COD1_NAV_RESOURCE_LIMIT)goto done;
 buffer=(unsigned char*)malloc(resource.length);if(!buffer)goto done;
 q.operation=COD1_NAV_COPY;q.incarnation=resource.incarnation;q.length=resource.length;
 if(!trap_Cod1NavigationResource(&q,&copied,buffer,resource.length)||memcmp(&resource,&copied,sizeof(resource))||
    cod1GraphCancelled||epoch!=G_Cod1EntityMapEpoch()||!Cod1GraphResourceCurrent(&resource)||cod1GraphCancelled)goto done;
 ok=Cod1GraphStageBuild(s,id,buffer,resource.length,&resource,out);
done:free(buffer);if(!ok)gsc_session_node_graph_end(s,id,cod1GraphPending,0);cod1GraphPending=0;cod1GraphBusy=0;return ok;
}
/* Native736A0+81..C5 scans 71CD0/71D10 with mask FFFFFFFF. Every
 * admitted type (including zero) participates; first physical match wins.
 * Local prepared tokens preserve equality, not the engine SL integer ABI.
 * Snapshot the input before any callback can retire its source storage. */
cod1NodeStageTarget_t G_Cod1NodeGraphStageTarget(GscSession*s,uint64_t id,uint64_t receipt,const char*target){
 cod1NodeStageTarget_t result={0},value={0};C1GraphAcquire a;
 char name[128];size_t length;unsigned i,token=0;uint16_t word;int ok;
 if(cod1GraphBusy){cod1GraphCancelled=1;return result;}
 if(!target||!Cod1NodeText(target,sizeof(name),&length)||!length)return result;
 memcpy(name,target,length+1);
 if(cod1GraphPublished||!s||!id||!receipt||receipt!=cod1GraphReceipt||!cod1GraphPrepared||!cod1GraphStaged||id!=cod1GraphPrepared->sessionId)return result;
 if(!gsc_session_node_graph_check_begin(s,id,receipt))return result;
 a.session=s;a.id=id;a.prepared=cod1GraphPrepared;a.world=cod1GraphWorld;a.resource=cod1GraphResource;a.receipt=receipt;
 cod1GraphBusy=1;cod1GraphCancelled=0;ok=Cod1GraphAcquireCurrent(&a);
 if(ok){
  value.status=1;
  for(i=0;i<a.prepared->tokenCount;i++)if(!strcmp(name,a.prepared->tokens[i])){token=i+1;break;}
  if(token)for(i=0;i<cod1GraphStaged->count;i++){
   const unsigned char*r=cod1GraphStaged->records+116*i;
   memcpy(&word,r+0x2c,2);if(word!=token)continue;
   value.status=2;value.physicalIndex=i;memcpy(&word,r+0x28,2);value.authoredIndex=word;
   memcpy(&value.type,r+0x24,4);memcpy(value.origin,r+0x38,12);break;
  }
  ok=Cod1GraphAcquireCurrent(&a);
 }
 if(!gsc_session_node_graph_end(s,id,receipt,ok))ok=0;cod1GraphBusy=0;
 if(ok)result=value;else Cod1GraphRelease();return result;
}
int G_Cod1NodeGraphStageCurrent(GscSession*s,uint64_t id,uint64_t receipt){
 C1GraphAcquire a;int ok;
 if(cod1GraphBusy){cod1GraphCancelled=1;return 0;}
 if(cod1GraphPublished||!s||!id||!receipt||receipt!=cod1GraphReceipt||!cod1GraphPrepared||!cod1GraphStaged||id!=cod1GraphPrepared->sessionId)return 0;
 if(!gsc_session_node_graph_check_begin(s,id,receipt))return 0;
 a.session=s;a.id=id;a.prepared=cod1GraphPrepared;a.world=cod1GraphWorld;a.resource=cod1GraphResource;a.receipt=receipt;
 cod1GraphBusy=1;cod1GraphCancelled=0;ok=Cod1GraphAcquireCurrent(&a);
 if(!gsc_session_node_graph_end(s,id,receipt,ok))ok=0;cod1GraphBusy=0;
 if(!ok)Cod1GraphRelease();return ok;
}

/* Explicit later phase, never folded into StageMap/6FDE0 preparation. The
 * original caller must establish its post-entity-init scheduling separately.
 * Failure consumes the entire private stage; no partial owner pool survives. */
int G_Cod1NodeGraphStageInitialOwners(GscSession*s,uint64_t id,uint64_t receipt){
 C1GraphAcquire a;int ok;
 if(cod1GraphBusy){cod1GraphCancelled=1;return 0;}
 if(cod1GraphPublished||!s||!id||!receipt||receipt!=cod1GraphReceipt||!cod1GraphPrepared||!cod1GraphStaged||
    id!=cod1GraphPrepared->sessionId||cod1GraphStaged->owners||cod1GraphStaged->ownerCount)return 0;
 if(!gsc_session_node_graph_check_begin(s,id,receipt))return 0;
 a.session=s;a.id=id;a.prepared=cod1GraphPrepared;a.world=cod1GraphWorld;a.resource=cod1GraphResource;a.receipt=receipt;
 cod1GraphBusy=1;cod1GraphCancelled=0;ok=Cod1GraphInitialOwners(&a,cod1GraphStaged);
 if(!gsc_session_node_graph_end(s,id,receipt,ok))ok=0;cod1GraphBusy=0;
 if(!ok)Cod1GraphRelease();return ok;
}

/* Publication transfers completed construction DATA out of its synchronous
 * world fence. It does not grant VM traversal/dynamic-path permission.
 * Map resource/registry/program ownership survives ordinary Actor/player
 * mutations; later native owner initialization needs a new world snapshot. */
static int Cod1GraphPublishedOwnerCurrent(GscSession*s,uint64_t id,uint64_t receipt){
 return !cod1GraphCancelled&&cod1GraphPublished&&receipt==cod1GraphReceipt&&
  cod1GraphPrepared&&cod1GraphStaged&&!cod1GraphWorld&&
  gsc_session_node_graph_current(s,id,receipt)&&Cod1GraphResourceCurrent(&cod1GraphResource)&&
  !cod1GraphCancelled&&G_Cod1NodePreparedCurrent(cod1GraphPrepared,s,id)&&
  !cod1GraphCancelled&&Cod1GraphResourceCurrent(&cod1GraphResource)&&!cod1GraphCancelled;
}
int G_Cod1NodeGraphPublish(GscSession*s,uint64_t id,uint64_t receipt){
 C1GraphAcquire a;uint64_t world;int ok;
 if(cod1GraphBusy){cod1GraphCancelled=1;return 0;}
 if(cod1GraphPublished||!s||!id||!receipt||receipt!=cod1GraphReceipt||!cod1GraphResource.incarnation||
    !cod1GraphPrepared||!cod1GraphStaged||!cod1GraphWorld)return 0;
 if(!gsc_session_node_graph_check_begin(s,id,receipt))return 0;
 a.session=s;a.id=id;a.receipt=receipt;a.prepared=cod1GraphPrepared;a.world=cod1GraphWorld;a.resource=cod1GraphResource;
 cod1GraphBusy=1;cod1GraphCancelled=0;ok=Cod1GraphAcquireCurrent(&a);
 if(!gsc_session_node_graph_end(s,id,receipt,ok))ok=0;
 if(ok){
  /* End is pure here. Consume, never refresh or recapture the old world. */
  world=cod1GraphWorld;cod1GraphWorld=0;G_Cod1PathNodeWorldEnd(world);cod1GraphPublished=1;
  cod1NodePublication=receipt;
  Cod1GraphTopologyChanged();
 }
 cod1GraphBusy=0;if(!ok)Cod1GraphRelease();return ok;
}
int G_Cod1NodeGraphPublishedCurrent(GscSession*s,uint64_t id,uint64_t receipt){int ok;
 if(cod1GraphBusy){cod1GraphCancelled=1;return 0;}
 if(!s||!id||!receipt||!cod1GraphPublished||receipt!=cod1GraphReceipt)return 0;
 if(!gsc_session_node_graph_check_begin(s,id,receipt))return 0;
 cod1GraphBusy=1;cod1GraphCancelled=0;ok=Cod1GraphPublishedOwnerCurrent(s,id,receipt);
 if(!gsc_session_node_graph_end(s,id,receipt,ok))ok=0;cod1GraphBusy=0;
 if(!ok)Cod1GraphRelease();return ok;
}
cod1NodeStageTarget_t G_Cod1NodeGraphPublishedTarget(GscSession*s,uint64_t id,uint64_t receipt,const char*target){
 cod1NodeStageTarget_t result={0},value={0};char name[128];size_t length;unsigned i,token=0;uint16_t word;int ok;
 if(cod1GraphBusy){cod1GraphCancelled=1;return result;}
 if(!target||!Cod1NodeText(target,sizeof(name),&length)||!length)return result;memcpy(name,target,length+1);
 if(!s||!id||!receipt||!cod1GraphPublished||receipt!=cod1GraphReceipt)return result;
 if(!gsc_session_node_graph_check_begin(s,id,receipt))return result;
 cod1GraphBusy=1;cod1GraphCancelled=0;ok=Cod1GraphPublishedOwnerCurrent(s,id,receipt);
 if(ok){value.status=1;
  for(i=0;i<cod1GraphPrepared->tokenCount;i++)if(!strcmp(name,cod1GraphPrepared->tokens[i])){token=i+1;break;}
  if(token)for(i=0;i<cod1GraphStaged->count;i++){const unsigned char*r=cod1GraphStaged->records+116*i;
   memcpy(&word,r+0x2c,2);if(word!=token)continue;value.status=2;value.physicalIndex=i;
   memcpy(&word,r+0x28,2);value.authoredIndex=word;memcpy(&value.type,r+0x24,4);memcpy(value.origin,r+0x38,12);break;}
  ok=Cod1GraphPublishedOwnerCurrent(s,id,receipt);
 }
 if(!gsc_session_node_graph_end(s,id,receipt,ok))ok=0;cod1GraphBusy=0;
 if(ok)result=value;else Cod1GraphRelease();return result;
}
/* Read-only DATA query under the separately pinned exact returned Actor row.
 * Never changes Session busy or gives native traversal/claim permission. */
static int Cod1GraphActorOwnerCurrent(GscSession*s,uint64_t id,uint64_t receipt,const GscEntityRef*row){
 return !cod1GraphCancelled&&cod1GraphPublished&&receipt==cod1GraphReceipt&&cod1GraphPrepared&&cod1GraphStaged&&!cod1GraphWorld&&
  gsc_session_actor_graph_current(s,id,receipt,row)&&Cod1GraphResourceCurrent(&cod1GraphResource)&&!cod1GraphCancelled&&
  Cod1NodePreparedActorCurrent(cod1GraphPrepared,s,id,receipt,row)&&!cod1GraphCancelled&&
  Cod1GraphResourceCurrent(&cod1GraphResource)&&!cod1GraphCancelled&&gsc_session_actor_graph_current(s,id,receipt,row)&&
  !cod1GraphCancelled&&cod1GraphPublished&&receipt==cod1GraphReceipt&&cod1GraphPrepared&&cod1GraphStaged&&!cod1GraphWorld;
}
static int Cod1GraphTargetPrivate(const void*p,size_t n){
 C1NPPrepared*a=cod1GraphPrepared;C1DPGraphCandidate*g=cod1GraphStaged;
 return Cod1NodeOverlap(p,n,&cod1Badplaces,sizeof(cod1Badplaces))||
  Cod1NodeOverlap(p,n,&cod1BadplacePlan,sizeof(cod1BadplacePlan))||
  Cod1RouteGraphPrivate(p,n)||G_Cod1NodeGraphPostCohortPrivate(p,n)||Cod1NodeOverlap(p,n,&cod1GraphActorPin,sizeof(cod1GraphActorPin))||Cod1NodePrivate(p,n)||Cod1NodeOverlap(p,n,&cod1GraphPrepared,sizeof(cod1GraphPrepared))||
  Cod1NodeOverlap(p,n,&cod1GraphStaged,sizeof(cod1GraphStaged))||Cod1NodeOverlap(p,n,&cod1GraphBusy,sizeof(cod1GraphBusy))||
  Cod1NodeOverlap(p,n,&cod1GraphCancelled,sizeof(cod1GraphCancelled))||Cod1NodeOverlap(p,n,&cod1GraphReceipt,sizeof(cod1GraphReceipt))||
  Cod1NodeOverlap(p,n,&cod1GraphResource,sizeof(cod1GraphResource))||
  (a&&(Cod1NodeOverlap(p,n,a,sizeof(*a))||Cod1NodeOverlap(p,n,a->records,(size_t)a->count*116)||
   Cod1NodeOverlap(p,n,a->scripts,(size_t)a->count*sizeof(*a->scripts))||Cod1NodeOverlap(p,n,a->tokens,(size_t)C1NP_TOKEN_CAPACITY*sizeof(*a->tokens))))||
  (g&&(Cod1NodeOverlap(p,n,g,sizeof(*g))||Cod1NodeOverlap(p,n,g->records,(size_t)g->count*116)||
   Cod1NodeOverlap(p,n,g->nodes,(size_t)g->count*sizeof(*g->nodes))||Cod1NodeOverlap(p,n,g->links,(size_t)g->linkCount*sizeof(*g->links))||
   Cod1NodeOverlap(p,n,g->physical,(size_t)g->count*sizeof(*g->physical))||Cod1NodeOverlap(p,n,g->authoredToPhysical,(size_t)g->count*2)||
   Cod1NodeOverlap(p,n,g->blockRecords,(size_t)C1NS_POOL_COUNT*sizeof(*g->blockRecords))||Cod1NodeOverlap(p,n,g->owners,(size_t)g->ownerCount*sizeof(*g->owners))));
}
int G_Cod1NodeGraphActorTarget(GscSession*s,uint64_t id,uint64_t receipt,const GscEntityRef*row,const char*target,GscActorBootstrapNodeTarget*out){
 GscActorBootstrapNodeTarget value={0};char name[128];size_t length;unsigned i,token=0;uint16_t word;int ok;
 if(cod1GraphBusy){cod1GraphCancelled=1;return 0;}
 if(!out||!target||!row||Cod1GraphTargetPrivate(out,sizeof(*out))||Cod1GraphTargetPrivate(row,sizeof(*row))||
    Cod1NodeOverlap(out,sizeof(*out),row,sizeof(*row))||Cod1NodeOverlap(out,sizeof(*out),target,sizeof(name))||
    !gsc_session_spawn_entry_storage_separate(s,out,sizeof(*out))||
    !Cod1NodeText(target,sizeof(name),&length)||!length)return 0;memcpy(name,target,length+1);
 if(!s||!id||!receipt||!cod1GraphPublished||receipt!=cod1GraphReceipt||!gsc_session_actor_graph_current(s,id,receipt,row))return 0;
 cod1GraphBusy=1;memset(&cod1GraphActorPin,0,sizeof(cod1GraphActorPin));
 cod1GraphActorPin.active=1;cod1GraphActorPin.session=s;cod1GraphActorPin.id=id;cod1GraphActorPin.receipt=receipt;cod1GraphActorPin.row=*row;
 cod1GraphActorPin.prepared=cod1GraphPrepared;cod1GraphActorPin.graph=cod1GraphStaged;cod1GraphActorPin.resource=cod1GraphResource;
 ok=Cod1GraphActorOwnerCurrent(s,id,receipt,row);
 if(ok){value.status=1;
  for(i=0;i<cod1GraphPrepared->tokenCount;i++)if(!strcmp(name,cod1GraphPrepared->tokens[i])){token=i+1;break;}
  if(token)for(i=0;i<cod1GraphStaged->count;i++){const unsigned char*r=cod1GraphStaged->records+116*i;
   memcpy(&word,r+0x2c,2);if(word!=token)continue;value.status=2;value.physicalIndex=i;
   memcpy(&word,r+0x28,2);value.authoredIndex=word;memcpy(&value.type,r+0x24,4);memcpy(value.origin,r+0x38,12);break;}
  ok=Cod1GraphActorOwnerCurrent(s,id,receipt,row);
 }
 if(ok){*out=value;return 1;} /* Matching end retains GAME operation. */
 memset(&cod1GraphActorPin,0,sizeof(cod1GraphActorPin));cod1GraphBusy=0;Cod1GraphRelease();return 0;
}
int G_Cod1NodeGraphActorTargetEnd(GscSession*s,uint64_t id,uint64_t receipt,const GscEntityRef*row,int keep){
 int ok;
 if(!cod1GraphBusy||!cod1GraphActorPin.active)return 0;
 if(!row||s!=cod1GraphActorPin.session||id!=cod1GraphActorPin.id||receipt!=cod1GraphActorPin.receipt||
    memcmp(row,&cod1GraphActorPin.row,sizeof(*row))){cod1GraphCancelled=1;return 0;}
 /* Pure private identity/resource/registry fence. Resource retirement is
  * delivered by its existing immediate observer; no trap/provider runs here. */
 ok=keep==1&&!cod1GraphCancelled&&cod1GraphPublished&&receipt==cod1GraphReceipt&&!cod1GraphWorld&&
  cod1GraphPrepared==cod1GraphActorPin.prepared&&cod1GraphStaged==cod1GraphActorPin.graph&&
  !memcmp(&cod1GraphResource,&cod1GraphActorPin.resource,sizeof(cod1GraphResource))&&
  cod1GraphResource.incarnation&&cod1GraphResource.incarnation>cod1NodeRetiredResource&&
  !memcmp(&cod1GraphResource,&cod1NodeResource,sizeof(cod1GraphResource))&&Cod1NodeAvailable()&&
  cod1GraphPrepared&&cod1GraphPrepared->registryEpoch==cod1NodeEpoch&&cod1GraphPrepared->sessionId==id;
 memset(&cod1GraphActorPin,0,sizeof(cod1GraphActorPin));cod1GraphBusy=0;
 if(!ok)Cod1GraphRelease();return ok;
}
/* Explicit later pass: capture this later world, then consume it on every
 * path. Publication never carries its original acquisition world forward. */
int G_Cod1NodeGraphPublishedInitialOwners(GscSession*s,uint64_t id,uint64_t receipt){
 C1GraphAcquire a;int ok=0;uint64_t world=0;
 if(cod1GraphBusy){cod1GraphCancelled=1;return 0;}
 if(!s||!id||!receipt||!cod1GraphPublished||receipt!=cod1GraphReceipt||!cod1GraphStaged||
    cod1GraphStaged->owners||cod1GraphStaged->ownerCount||cod1GraphTopologyRevision==UINT64_MAX)return 0;
 if(!gsc_session_node_graph_check_begin(s,id,receipt))return 0;
 cod1GraphBusy=1;cod1GraphCancelled=0;
 if(!Cod1GraphPublishedOwnerCurrent(s,id,receipt)||!G_Cod1PathNodeWorldBegin(&world))goto done;
 a.session=s;a.id=id;a.receipt=receipt;a.prepared=cod1GraphPrepared;a.world=world;a.resource=cod1GraphResource;
 ok=Cod1GraphInitialOwners(&a,cod1GraphStaged)&&Cod1GraphPublishedOwnerCurrent(s,id,receipt);
done:
 G_Cod1PathNodeWorldEnd(world);if(!gsc_session_node_graph_end(s,id,receipt,ok))ok=0;
 if(ok)Cod1GraphTopologyChanged();else Cod1GraphRelease();
 cod1GraphBusy=0;return ok;
}

cod1NodeGraphPublication_t G_Cod1NodeGraphPublishedInfo(GscSession*s,uint64_t id,uint64_t receipt){
 cod1NodeGraphPublication_t out={0},value={0};unsigned i;int ok;
 if(cod1GraphBusy){cod1GraphCancelled=1;return out;}
 if(!s||!id||!receipt||!cod1GraphPublished||receipt!=cod1GraphReceipt||!gsc_session_node_graph_check_begin(s,id,receipt))return out;
 cod1GraphBusy=1;cod1GraphCancelled=0;ok=Cod1GraphPublishedOwnerCurrent(s,id,receipt);
 if(ok){value.receipt=receipt;value.nodes=cod1GraphStaged->count;value.links=cod1GraphStaged->linkCount;value.owners=cod1GraphStaged->ownerCount;
  for(i=0;i<cod1GraphPrepared->count;i++)if(cod1GraphPrepared->scripts[i].cache)value.beginRefs++;
  ok=Cod1GraphPublishedOwnerCurrent(s,id,receipt);
 }
 if(!gsc_session_node_graph_end(s,id,receipt,ok))ok=0;cod1GraphBusy=0;
 if(ok)out=value;else Cod1GraphRelease();return out;
}

/* The generic public entry above stays nonbusy. This distinct fixed bridge
 * retains the fresh later world and busy graph until all VM/Session foreign
 * checks finish. The final End is pure and consumes only this exact pin. */
static int Cod1GraphLateIdentity(GscSession*s,uint64_t id,uint64_t receipt){
 return cod1GraphLatePin.active&&cod1GraphBusy&&!cod1GraphCancelled&&s==cod1GraphLatePin.session&&id==cod1GraphLatePin.id&&receipt==cod1GraphLatePin.receipt&&
  cod1GraphPublished&&receipt==cod1GraphReceipt&&!cod1GraphWorld&&cod1GraphPrepared==cod1GraphLatePin.prepared&&cod1GraphStaged==cod1GraphLatePin.graph&&
  !memcmp(&cod1GraphResource,&cod1GraphLatePin.resource,sizeof(cod1GraphResource));
}
static int Cod1GraphLateOwnersCurrent(GscSession*s,uint64_t id,uint64_t receipt){
 return Cod1GraphLateIdentity(s,id,receipt)&&gsc_session_postcohort_graph_current(s,id,receipt)&&
  Cod1GraphResourceCurrent(&cod1GraphResource)&&Cod1GraphLateIdentity(s,id,receipt)&&
  Cod1NodePreparedPostCohortCurrent(cod1GraphPrepared,s,id,receipt)&&Cod1GraphResourceCurrent(&cod1GraphResource)&&Cod1GraphLateIdentity(s,id,receipt);
}
int G_Cod1LateDisconnectGraphPrivate(const void*p,size_t n){
 return Cod1GraphTargetPrivate(p,n)||Cod1NodeOverlap(p,n,&cod1GraphSerial,sizeof(cod1GraphSerial))||
  Cod1NodeOverlap(p,n,&cod1GraphWorld,sizeof(cod1GraphWorld))||Cod1NodeOverlap(p,n,&cod1GraphPending,sizeof(cod1GraphPending))||
  Cod1NodeOverlap(p,n,&cod1GraphPublished,sizeof(cod1GraphPublished));
}
int G_Cod1NodeGraphPostCohortInitialOwners(GscSession*s,uint64_t id,uint64_t receipt,const void*grant){C1GraphAcquire a;int ok;uint64_t world=0;
 if(!gsc_session_postcohort_native_scope(s,id,receipt,grant,1))return 0;
 if(cod1GraphBusy){cod1GraphCancelled=1;return 0;}
 if(!s||!id||!receipt||!cod1GraphPublished||receipt!=cod1GraphReceipt||!cod1GraphPrepared||!cod1GraphStaged||cod1GraphWorld||
  cod1GraphLatePin.active||cod1GraphStaged->owners||cod1GraphStaged->ownerCount||
  cod1GraphTopologyRevision==UINT64_MAX)return 0;
 cod1GraphBusy=1;cod1GraphCancelled=0;memset(&cod1GraphLatePin,0,sizeof(cod1GraphLatePin));cod1GraphLatePin.active=1;
 cod1GraphLatePin.session=s;cod1GraphLatePin.grant=grant;cod1GraphLatePin.id=id;cod1GraphLatePin.receipt=receipt;cod1GraphLatePin.prepared=cod1GraphPrepared;
 cod1GraphLatePin.graph=cod1GraphStaged;cod1GraphLatePin.resource=cod1GraphResource;
 if(!Cod1GraphLateOwnersCurrent(s,id,receipt)||!G_Cod1LateDisconnectBegin(&world))return 0;
 cod1GraphLatePin.world=world;
 memset(&a,0,sizeof(a));a.session=s;a.id=id;a.receipt=receipt;a.prepared=cod1GraphPrepared;a.resource=cod1GraphResource;a.world=cod1GraphLatePin.world;
 ok=Cod1GraphInitialOwners(&a,cod1GraphStaged)&&Cod1GraphLateOwnersCurrent(s,id,receipt)&&G_Cod1LateDisconnectCurrent(a.world);
 cod1GraphLatePin.built=ok;return ok;
}
int G_Cod1NodeGraphPostCohortCurrent(GscSession*s,uint64_t id,uint64_t receipt,const void*grant){int ok;
 if(grant!=cod1GraphLatePin.grant||!gsc_session_postcohort_native_scope(s,id,receipt,grant,2))return 0;
 if(cod1GraphLatePin.checking){cod1GraphCancelled=1;return 0;}cod1GraphLatePin.checking=1;
 ok=cod1GraphLatePin.built&&Cod1GraphLateOwnersCurrent(s,id,receipt)&&G_Cod1LateDisconnectCurrent(cod1GraphLatePin.world)&&!cod1GraphCancelled;
 cod1GraphLatePin.checking=0;return ok;
}
int G_Cod1NodeGraphPostCohortEnd(GscSession*s,uint64_t id,uint64_t receipt,const void*grant,int keep){int ok;
 if(!cod1GraphLatePin.active||s!=cod1GraphLatePin.session||id!=cod1GraphLatePin.id||receipt!=cod1GraphLatePin.receipt||grant!=cod1GraphLatePin.grant||!gsc_session_postcohort_native_scope(s,id,receipt,grant,3))return 0;
 /* No provider/certificate call: the previous check ended with WorldCurrent. */
 ok=keep==1&&!cod1GraphLatePin.checking&&cod1GraphLatePin.built&&Cod1GraphLateIdentity(s,id,receipt)&&cod1GraphPrepared&&
  cod1GraphPrepared->registryEpoch==cod1NodeEpoch&&cod1GraphPrepared->sessionId==id&&Cod1NodeAvailable()&&
  cod1GraphResource.incarnation>cod1NodeRetiredResource&&!memcmp(&cod1GraphResource,&cod1NodeResource,sizeof(cod1GraphResource))&&
  cod1GraphStaged->owners&&cod1GraphStaged->ownerCount&&G_Cod1LateDisconnectHeld(cod1GraphLatePin.world);
 G_Cod1LateDisconnectEnd(cod1GraphLatePin.world);memset(&cod1GraphLatePin,0,sizeof(cod1GraphLatePin));
 if(ok)Cod1GraphTopologyChanged();else Cod1GraphRelease();
 cod1GraphBusy=0;return ok;
}

/* GAME 3AB4A sets the path bit on each vehicle allocation. The initial
 * 6FAD0 sweep captured only the allocations live then. A later constructor
 * must publish a fresh owner before any contact, connect or disconnect.
 * This is a callback-free tail of the validated vehicle commit. There is
 * no link mutation or graph publication while any graph reader is pinned. */
int G_Cod1NodeGraphVehicleBirth(GscSession*s,uint64_t id,const GscEntityRef*input){
 C1DPGraphCandidate*g=cod1GraphStaged;
 GscEntityRef ref,old;
 C1DPOwner*rows;C1DPOwner fresh={0};
 unsigned i;uint32_t flags;
 if(!cod1GraphPublished)return 1;
 if(!g)return 0;
 if(!g->owners&&!g->ownerCount)return 1; /* Pending initial sweep. */
 if(!input||!s||!id||cod1GraphBusy||cod1GraphCancelled||cod1GraphWorld||
    !cod1GraphReceipt||!cod1GraphTopologyRevision||!g->owners||!g->ownerCount||
    g->ownerCount>MAX_GENTITIES||!cod1GraphPrepared||cod1GraphPrepared->sessionId!=id||
    !Cod1NodePreparedOwner(cod1GraphPrepared->registryEpoch)||
    cod1GraphResource.incarnation<=cod1NodeRetiredResource||
    memcmp(&cod1GraphResource,&cod1NodeResource,sizeof(cod1GraphResource))||
    !gsc_session_running_path_graph(s,id,cod1GraphReceipt))return 0;
 ref=*input;
 if(ref.slot>=ENTITYNUM_WORLD||!G_Cod1EntitySameAllocation(&ref)||
    G_Cod1VehiclePathState(&ref,0)!=1||!G_Cod1PathEntityRead(&ref,&flags)||flags!=0x1000u)return 0;
 old=cod1PathOwnerRefs[ref.slot];
 if(old.epoch){
  /* EntityBirth never wraps a generation. Do not steal a live owner's
   * ring, even if a replacement has the same classname and path bit. */
  if(ref.slot>=g->ownerCount||old.slot!=ref.slot||old.epoch!=ref.epoch||
     !old.generation||old.generation>=ref.generation||G_Cod1EntitySameAllocation(&old))return 0;
 }else if(old.slot||old.generation)return 0;
 if(ref.slot<g->ownerCount){
  const C1DPOwner*o=g->owners+ref.slot;
  if(o->entity!=ref.slot||o->head||(!old.epoch&&(o->flags||o->time)))return 0;
 }else{
  /* A fresh G_Spawn may extend level.num_entities beyond the original
   * owner directory. No borrowed row survives the graph busy fence. */
  rows=realloc(g->owners,((size_t)ref.slot+1)*sizeof(*rows));
  if(!rows)return 0;
  memset(rows+g->ownerCount,0,(ref.slot+1-g->ownerCount)*sizeof(*rows));
  for(i=g->ownerCount;i<=ref.slot;i++)rows[i].entity=(uint16_t)i;
  g->owners=rows;g->ownerCount=ref.slot+1;
 }
 fresh.entity=(uint16_t)ref.slot;fresh.flags=flags;
 g->owners[ref.slot]=fresh;
 cod1PathOwnerRefs[ref.slot]=ref;
 return 1;
}

/* 726C0 stamps the dynamic owner at +2B8, including an empty
 * disconnect. 725D0 changes bit 14 without clearing this stamp. Do
 * not substitute the BSP birth flags or borrow an idle Session during
 * an Actor visit. No callbacks or pointers out of the published graph. */
cod1PathContact_t G_Cod1NodeGraphContact(const GscEntityRef*input){
 cod1PathContact_t out={0};
 const C1DPGraphCandidate*g=cod1GraphStaged;
 GscEntityRef ref;
 const C1DPOwner*o;
 uint32_t flags;
 if(!input||cod1GraphBusy||cod1GraphCancelled||!cod1GraphPublished||cod1GraphWorld||
  !cod1GraphReceipt||!cod1GraphTopologyRevision||!g||!g->owners||!cod1GraphPrepared||
  !cod1GraphPrepared->sessionId||!cod1GraphPrepared->scripts||
  cod1GraphPrepared->count!=g->count||!Cod1NodePreparedOwner(cod1GraphPrepared->registryEpoch)||
  cod1GraphResource.incarnation<=cod1NodeRetiredResource||
  memcmp(&cod1GraphResource,&cod1NodeResource,sizeof(cod1GraphResource)))return out;
 ref=*input;
 if(ref.slot>=g->ownerCount||ref.slot>=ENTITYNUM_WORLD||
  memcmp(&ref,cod1PathOwnerRefs+ref.slot,sizeof(ref))||
  !G_Cod1EntitySameAllocation(&ref)||!G_Cod1PathEntityRead(&ref,&flags)||!(flags&0x1000u))return out;
 o=g->owners+ref.slot;
 if(o->entity!=ref.slot||(o->flags&0x3000u)!=(flags&0x3000u)||
  o->time<0||o->time>level.time||o->head>=C1NS_POOL_COUNT||
  ((o->flags&0x4000u)&&o->head))return out;
 out.receipt=cod1GraphReceipt;out.revision=cod1GraphTopologyRevision;
 out.flags=o->flags&0x4000u;out.time=o->time;out.valid=1;
 return out;
}

/* A live method runs inside Session execution; the nonexecuting graph
 * preparation/query API cannot be entered here. No node-program callbacks
 * or world traversal are required to release this entity's stored edges. */
int G_Cod1NodeGraphConnectPaths(GscSession *session,uint64_t id,const GscEntityRef *entity,
                                char *error,size_t capacity,int (*current)(void *),void *lease) {
    C1DPGraphCandidate *graph;
    C1DPState state;
    const GscEntityRef *bound;
    uint32_t flags;
    int result=0;
    if(!session||!entity||!current||!current(lease)||!G_Cod1EntitySameAllocation(entity))
        return 0;
    if(!G_Cod1PathEntityRead(entity,&flags)||!(flags&0x1000u)){
        snprintf(error,capacity,"entity has no current dynamic path owner");
        return 0;
    }
    if(cod1GraphBusy){cod1GraphCancelled=1;return 0;}
    graph=cod1GraphStaged;
    if(!cod1GraphPublished||!graph||!cod1GraphPrepared||!graph->owners||
       entity->slot>=graph->ownerCount||entity->slot>=MAX_GENTITIES)
        return 0;
    bound=&cod1PathOwnerRefs[entity->slot];
    if(bound->slot!=entity->slot||bound->generation!=entity->generation||bound->epoch!=entity->epoch)
        return 0;
    cod1GraphBusy=1;
    if(cod1GraphPrepared->sessionId==id && cod1GraphResource.incarnation &&
       gsc_session_running_path_graph(session,id,cod1GraphReceipt) &&
       Cod1NodePreparedOwner(cod1GraphPrepared->registryEpoch) && Cod1GraphResourceCurrent(&cod1GraphResource) &&
       current(lease) && G_Cod1EntitySameAllocation(entity) && !cod1GraphCancelled &&
       gsc_session_running_path_graph(session,id,cod1GraphReceipt)){
        state.nodes=graph->nodes;state.links=graph->links;state.records=graph->blockRecords;state.owners=graph->owners;
        state.node_count=graph->count;state.link_count=graph->linkCount;state.record_count=C1NS_POOL_COUNT;state.owner_count=graph->ownerCount;
        int changesEdges=state.owners[entity->slot].head!=0;
        if(!changesEdges||cod1GraphTopologyRevision!=UINT64_MAX){
            result=C1DP_ConnectOwned(&state,entity->slot)==C1DP_OK;
            if(result&&changesEdges)Cod1GraphTopologyChanged();
        }
    }
    cod1GraphBusy=0;
    if(cod1GraphCancelled){Cod1GraphRelease();return 0;}
    return result;
}

#include "g_cod1_node_disconnectpaths.inc"
#include "g_cod1_badplace_graph.inc"

/* Held by the one published graph owner. A Session pin retains the exact
 * Session object, while immediate registry/resource retirement cancels the
 * graph pin before its storage can be freed. Actor/world permission is separate. */
static int Cod1RouteGraphClockCurrent(const Cod1RouteGraphPin*p){
 return p->now==level.time&&p->previousTime==level.previousTime&&p->frame==level.framenum;
}
extern int MapSessionInterruptGraphRow(GscSession*,uint64_t,uint64_t,int,GscEntityRef*);
static int Cod1RouteGraphSession(const Cod1RouteGraphPin*p){
 GscEntityRef r;
 if(!p->interrupt)return gsc_session_node_graph_check_current(p->session,p->id,p->receipt);
 return MapSessionInterruptGraphRow(p->session,p->id,p->receipt,p->now,&r)&&
    !memcmp(&p->actor,&r,sizeof(r));
}
static int Cod1RouteGraphOwner(const Cod1RouteGraphPin*p){
 if(p->interrupt)return Cod1GraphActorOwnerCurrent(p->session,p->id,p->receipt,&p->actor);
 return Cod1GraphPublishedOwnerCurrent(p->session,p->id,p->receipt);
}
static int Cod1RouteGraphPinCurrent(const Cod1RouteGraphPin*p){
 return p&&p==cod1RouteGraphPin&&cod1GraphBusy&&!cod1GraphCancelled&&cod1GraphPublished&&
  p->receipt==cod1GraphReceipt&&p->revision==cod1GraphTopologyRevision&&Cod1RouteGraphClockCurrent(p)&&
  cod1GraphStaged&&cod1GraphPrepared&&!cod1GraphWorld&&
  Cod1RouteGraphSession(p)&&
  cod1GraphResource.incarnation>cod1NodeRetiredResource&&
  !memcmp(&cod1GraphResource,&cod1NodeResource,sizeof(cod1GraphResource))&&
  Cod1NodePreparedOwner(cod1GraphPrepared->registryEpoch);
}
static int Cod1RouteGraphEnd(const Cod1RouteGraphPin*p){
 int graphCurrent,clockCurrent,valid;
 if(!p||p!=cod1RouteGraphPin)return 0;
 clockCurrent=Cod1RouteGraphClockCurrent(p);
 /* A time or enclosing operation change refuses the route. Only losing the
  * graph itself retires the published graph and its cached projection. */
 graphCurrent=Cod1RouteGraphOwner(p);
 /* Interrupts release the outer read pin in the animation host. The
  * route must not consume or retire that enclosing Session pin. */
 valid=p->interrupt?(graphCurrent&&Cod1RouteGraphSession(p)):
    gsc_session_node_graph_end(p->session,p->id,p->receipt,graphCurrent);
 cod1RouteGraphPin=NULL;
 if(!valid&&!p->interrupt)Cod1GraphRelease();
 cod1GraphBusy=0;
 return valid&&clockCurrent&&Cod1RouteGraphClockCurrent(p);
}
static int Cod1RouteGraphBegin(GscSession*s,uint64_t id,int now,Cod1RouteGraphPin*out){
 uint64_t receipt=cod1GraphReceipt;
 if(!s||!id||!out||now!=level.time||cod1NodeBusy||cod1GraphBusy||cod1GraphCancelled||
    !cod1GraphPublished||!cod1GraphTopologyRevision)return 0;
 *out=(Cod1RouteGraphPin){s,id,receipt,cod1GraphTopologyRevision,now,level.previousTime,level.framenum};
 if(MapSessionInterruptGraphRow(s,id,receipt,now,&out->actor))out->interrupt=1;
 else if(!gsc_session_node_graph_check_begin(s,id,receipt))return 0;
 cod1GraphBusy=1;cod1RouteGraphPin=out;
 if(Cod1RouteGraphPinCurrent(out)&&Cod1RouteGraphOwner(out)&&
    Cod1RouteGraphPinCurrent(out))return 1;
 Cod1RouteGraphEnd(out);
 return 0;
}

/* GAME 71C30 searches the physical chain prefix, not every authored
 * node with this name. A matching current destination takes precedence. */
static C1SentientNode Cod1TouchChainNode(const C1DPGraphCandidate*g,uint64_t receipt,
    unsigned token,uint64_t previousGraph,unsigned previousSlot){
    C1SentientNode empty={0},node;
    unsigned i;
    const unsigned char*r;
    if(!receipt||!token||!g||!g->records||!g->count||g->count>2048||
       previousSlot>g->count|| (!!previousSlot!=!!previousGraph)||
       (previousGraph&&previousGraph!=receipt))return empty;
    if(previousSlot){
        r=g->records+116*(previousSlot-1);
        if(C1NAV14_SortU16(r+0x2c)==token){
            node=Cod1ChainNodeAt(g,receipt,C1NAV14_SortU16(r+0x28));
            return node.slot==previousSlot?node:empty;
        }
    }
    for(i=0;i<g->count;i++){
        unsigned group;
        r=g->records+116*i;
        group=C1NAV14_SortU16(r+0x50);
        if(!group||group>32767)break;
        if(C1NAV14_SortU16(r+0x2c)!=token)continue;
        node=Cod1ChainNodeAt(g,receipt,C1NAV14_SortU16(r+0x28));
        return node.slot==i+1?node:empty;
    }
    return empty;
}
static C1SentientNode Cod1NamedTouchChain(uint64_t receipt,const char*name,
    uint64_t previousGraph,unsigned previousSlot){
    C1SentientNode empty={0};
    for(unsigned i=0;i<cod1GraphPrepared->tokenCount;i++){
        if(!strcmp(name,cod1GraphPrepared->tokens[i]))
            return Cod1TouchChainNode(cod1GraphStaged,receipt,i+1,previousGraph,previousSlot);
    }
    return empty;
}
/* A confirmed Actor contact runs inside UPDATE. The VM already owns
 * the Session. Resolve the name synchronously on the published graph,
 * without callbacks or a second Session graph transaction. */
extern uint64_t G_Cod1PositionGoalGraph(uint64_t);
C1SentientNode G_Cod1NodeActorTouchChain(uint64_t epoch,uint64_t id,const char*target,
    uint64_t previousGraph,unsigned previousSlot){
    C1SentientNode empty={0};
    uint64_t receipt=G_Cod1PositionGoalGraph(epoch);
    if(!receipt||!id||cod1GraphPrepared->sessionId!=id||!target||!*target||
       (previousGraph&&previousGraph!=receipt))return empty;
    return Cod1NamedTouchChain(receipt,target,previousSlot?previousGraph:0,previousSlot);
}
C1SentientNode G_Cod1NodeTouchChain(GscSession*s,uint64_t id,const char*target,
    uint64_t previousGraph,unsigned previousSlot){
    Cod1RouteGraphPin pin={0};
    C1SentientNode empty={0},node={0};
    char name[128];size_t length;
    if(!target||!Cod1NodeText(target,sizeof(name),&length)||!length)return empty;
    memcpy(name,target,length+1);
    if(!Cod1RouteGraphBegin(s,id,level.time,&pin))return empty;
    node=Cod1NamedTouchChain(pin.receipt,name,previousGraph,previousSlot);
    return Cod1RouteGraphEnd(&pin)?node:empty;
}

typedef struct {
 Cod1RouteGraphPin pin;
 const cod1ActorRouteGraphServices_t*services;
 cod1ActorRouteGraphServices_t bound;
} Cod1ActorRouteGraphCall;
static int Cod1ActorRouteServicesMatch(const Cod1ActorRouteGraphCall*c){
 return c->services->current==c->bound.current&&c->services->sight==c->bound.sight&&
  c->services->trace==c->bound.trace&&c->services->context==c->bound.context;
}
static int Cod1ActorRouteGraphCurrent(Cod1ActorRouteGraphCall*c){
 return Cod1RouteGraphPinCurrent(&c->pin)&&Cod1ActorRouteServicesMatch(c)&&
  c->bound.current(c->bound.context)==1&&Cod1RouteGraphPinCurrent(&c->pin)&&
  Cod1ActorRouteServicesMatch(c);
}
static int Cod1ActorRouteGraphSight(void*opaque,const float*a,const float*mins,const float*maxs,
 const float*b,unsigned pass,unsigned pass2,unsigned mask,int*blocked){
 Cod1ActorRouteGraphCall*c=opaque;
 return Cod1ActorRouteGraphCurrent(c)&&c->bound.sight(c->bound.context,a,mins,maxs,b,pass,pass2,mask,blocked)&&
  Cod1ActorRouteGraphCurrent(c);
}
static int Cod1ActorRouteGraphTrace(void*opaque,int capsule,const float*a,const float*b,
 const float*mins,const float*maxs,int pass,uint32_t mask,c1mmp14Trace_t*out){
 Cod1ActorRouteGraphCall*c=opaque;
 return Cod1ActorRouteGraphCurrent(c)&&c->bound.trace(c->bound.context,capsule,a,b,mins,maxs,pass,mask,out)&&
  Cod1ActorRouteGraphCurrent(c);
}
static const C1PNGraph*Cod1ActorRouteGraphBorrow(void*opaque){
 Cod1ActorRouteGraphCall*c=opaque;
 return Cod1ActorRouteGraphCurrent(c)?Cod1RouteGraphView():NULL;
}
/* Continue a truncated route against the graph that produced it. This
 * search starts at the current position, without either Sentient cache
 * or a replacement of the script destination. An unreachable search
 * retains the old path, as in C1PNUpdate. */
static int Cod1ActorRouteExtend(Cod1ActorRouteGraphCall*call,const cod1ActorRouteGraphInput_t*in,
                               cod1ActorRouteGraphPlan_t*out){
 const C1PNActorRouteRequest*r=&in->request;
 const unsigned char*p=in->path.words;
 const unsigned flags=C1PFWord(p,0x3b8)&~0x20u;
 const C1PNGraph*g;
 int built=0;
 if(in->extendPath!=1||r->tagLinked||r->pursue||r->nodeSlot||r->regionSearch||
    r->planeCount||r->moveAllowanceSquared!=0||r->team!=(int)C1PFWord(p,0x3c0)||
    r->allowTraverse!=(int)((flags>>4)&1)||memcmp(r->goal,p+0x38c,12)||
    in->path.nearestNode!=-1||in->path.nearestValid||in->path.nearestFallback||
    C1PFUpdate(out->path.words,p,r->origin,1,0,-1,NULL,NULL,NULL)!=2||
    !(g=Cod1ActorRouteGraphBorrow(call)))return 0;
 memcpy(&out->path,&in->path,sizeof(out->path));
 C1PFSetWord(out->path.words,0x3b8,flags);
 if(!C1PNRoute(out->path.words,&built,out->path.words,g,r->origin,r->goal,r->team,
               r->allowTraverse,r->now,Cod1ActorRouteGraphSight,Cod1ActorRouteGraphTrace,NULL,call)||
    !C1PFData(out->path.words,r->origin))return 0;
 out->result.action=built?C1PN_ACTOR_ROUTE_BUILT:C1PN_ACTOR_ROUTE_RETAINED;
 return 1;
}
int G_Cod1NodeGraphPlanActorPath(GscSession*s,uint64_t id,const cod1ActorRouteGraphInput_t*input,
 const cod1ActorRouteGraphServices_t*services,cod1ActorRouteGraphPlan_t*out){
 Cod1ActorRouteGraphCall call={0};
 cod1ActorRouteGraphInput_t value;
 cod1ActorRouteGraphPlan_t plan={0};
 int ok=0;
 int nearestNode,nearestValid,nearestFallback;
 if(!input||!out||!services||!services->current||!services->sight||!services->trace||
    Cod1GraphTargetPrivate(input,sizeof(*input))||Cod1GraphTargetPrivate(out,sizeof(*out))||
    Cod1GraphTargetPrivate(services,sizeof(*services))||
    G_Cod1EntityStorageProtected(out,sizeof(*out))||
    Cod1NodeOverlap(out,sizeof(*out),input,sizeof(*input))||
    Cod1NodeOverlap(out,sizeof(*out),services,sizeof(*services))||
    !gsc_session_spawn_entry_storage_separate(s,out,sizeof(*out)))return 0;
 memcpy(&value,input,sizeof(value));call.services=services;call.bound=*services;
 nearestNode=value.path.nearestNode;nearestValid=value.path.nearestValid;nearestFallback=value.path.nearestFallback;
 if(!Cod1RouteGraphBegin(s,id,value.request.now,&call.pin))return 0;
 if(!Cod1ActorRouteGraphCurrent(&call))goto done;
 /* A cached node index names a node in one graph lifetime. Blocking edges
  * changes the topology revision but keeps the physical index namespace. */
 if(value.graphReceipt!=call.pin.receipt){
  if(!value.request.tagLinked&&C1PFShort(value.path.words,0x380)>0)goto done;
  value.path.nearestNode=-1;value.path.nearestValid=value.path.nearestFallback=0;
 }
 if(value.extendPath){
  if(!Cod1ActorRouteExtend(&call,&value,&plan))goto done;
 }else if(!C1PNActorRouteKernel(&plan.path,&plan.result,&value.path,NULL,Cod1ActorRouteGraphBorrow,&value.request,
    Cod1ActorRouteGraphSight,Cod1ActorRouteGraphTrace,NULL,&call))goto done;
 if(!Cod1ActorRouteGraphCurrent(&call))goto done;
 plan.graphReceipt=call.pin.receipt;plan.topologyRevision=call.pin.revision;
 ok=1;
done:
 value.path.nearestNode=nearestNode;value.path.nearestValid=nearestValid;value.path.nearestFallback=nearestFallback;
 if(!Cod1RouteGraphEnd(&call.pin)||!ok||call.bound.current(call.bound.context)!=1||
    !Cod1ActorRouteServicesMatch(&call)||memcmp(input,&value,sizeof(value))||
    !Cod1RouteGraphClockCurrent(&call.pin)||cod1GraphCancelled||
    !cod1GraphPublished||plan.graphReceipt!=cod1GraphReceipt||
    plan.topologyRevision!=cod1GraphTopologyRevision)return 0;
 *out=plan;
 return 1;
}

extern uint64_t G_Cod1PositionGoalGraph(uint64_t);
/* Follow orders may be refreshed during a script method or a frame.
 * Bind the published topology directly. An idle Session pin is not
 * transferable to a method running in the VM. */
typedef struct {
 uint64_t id,receipt,revision;
 GscMapExecutionCertificate map;
 const C1DPGraphCandidate*graph;
 const cod1ActorRouteGraphServices_t*source;
 cod1ActorRouteGraphServices_t services;
 int now;
} Cod1FollowRouteScope;
static int Cod1FollowRouteOwner(const Cod1FollowRouteScope*c){
 return c->now==level.time&&!level.spawning&&!level.restarted&&
  c->graph==cod1GraphStaged&&Cod1PublishedRouteOwner(c->id,c->receipt,c->revision,c->map)&&
  c->source->context==c->services.context&&c->source->current==c->services.current&&
  c->source->sight==c->services.sight&&c->source->trace==c->services.trace;
}
static int Cod1FollowRouteCurrent(const Cod1FollowRouteScope*c){
 return Cod1FollowRouteOwner(c)&&c->services.current(c->services.context)==1&&Cod1FollowRouteOwner(c);
}
static int Cod1FollowRouteSight(void*opaque,const float*a,const float*mins,const float*maxs,
 const float*b,unsigned pass,unsigned pass2,unsigned mask,int*blocked){
 const Cod1FollowRouteScope*c=opaque;
 return Cod1FollowRouteCurrent(c)&&
  c->services.sight(c->services.context,a,mins,maxs,b,pass,pass2,mask,blocked)==1&&
  Cod1FollowRouteCurrent(c);
}
static int Cod1FollowRouteTrace(void*opaque,int capsule,const float*a,const float*b,
 const float*mins,const float*maxs,int pass,uint32_t mask,c1mmp14Trace_t*out){
 const Cod1FollowRouteScope*c=opaque;
 return Cod1FollowRouteCurrent(c)&&
  c->services.trace(c->services.context,capsule,a,b,mins,maxs,pass,mask,out)==1&&
  Cod1FollowRouteCurrent(c);
}
cod1FollowRouteResult_t G_Cod1NodeGraphFollowRoute(uint64_t epoch,unsigned destination,unsigned previous,
 const cod1ActorRouteGraphInput_t*input,const cod1ActorRouteGraphServices_t*services){
 cod1FollowRouteResult_t result={0},empty={0};
 Cod1FollowRouteScope c={0};
 cod1NavigationResource_t resource=cod1GraphResource;
 cod1ActorRouteGraphInput_t in;
 const C1PNGraph*g;
 unsigned char path[C1PF_BYTES];
 int found=-1;
 if(!input||!services||!services->current||!services->sight||!services->trace||
    !destination||!input->graphReceipt||input->graphReceipt!=G_Cod1PositionGoalGraph(epoch)||
    !cod1GraphPrepared||!cod1GraphPrepared->sessionId||cod1NodeBusy||cod1GraphBusy||
    input->path.nearestNode<0||input->request.now!=level.time)return empty;
 memcpy(&in,input,sizeof(in));
 c.id=cod1GraphPrepared->sessionId;c.receipt=in.graphReceipt;c.revision=cod1GraphTopologyRevision;
 c.map=(GscMapExecutionCertificate){cod1NodeEpoch,Cod1NodeScriptMapCurrent};
 c.graph=cod1GraphStaged;c.source=services;c.services=*services;c.now=in.request.now;
 cod1GraphBusy=1;
 if(!Cod1FollowRouteCurrent(&c)||!Cod1GraphResourceCurrent(&resource)||!Cod1FollowRouteCurrent(&c)||
    !(g=Cod1RouteGraphView())||destination>g->count||previous>g->count||
    (unsigned)in.path.nearestNode>=g->count||
    memcmp(in.request.goal,g->records+116*(destination-1)+0x38,12))goto done;
 if(previous){
  memcpy(result.previous,g->records+116*(previous-1)+0x38,12);
  if(!C1MMP14_Vec(result.previous))goto done;
 }
 if(!C1PNRouteFrom(path,&found,in.path.words,g,in.request.origin,in.request.goal,in.request.team,1,c.now,
    Cod1FollowRouteSight,Cod1FollowRouteTrace,NULL,&c,in.path.nearestNode)||
    (unsigned)found>1||!Cod1FollowRouteCurrent(&c)||!Cod1GraphResourceCurrent(&resource)||
    !Cod1FollowRouteCurrent(&c)||memcmp(input,&in,sizeof(in)))goto done;
 result.verified=1;result.reachable=found;
done:
 if(cod1GraphCancelled){result=empty;Cod1GraphRelease();}
 cod1GraphBusy=0;
 if(!result.verified||c.graph!=cod1GraphStaged||c.revision!=cod1GraphTopologyRevision||
    c.receipt!=G_Cod1PositionGoalGraph(epoch))return empty;
 return result;
}

/* Stationary movement can hit a wall after a travelling clip. In a
 * closed Actor visit, borrow the same graph as a post-solve replan. */
int G_Cod1NodeMapRecovery(GscSession*s,uint64_t id,int now,uint64_t graph,
 const float*origin,C1PredictionNodes*out){
 Cod1RouteGraphPin pin;
 C1PredictionStamp stamp={cod1GraphReceipt,cod1GraphTopologyRevision,cod1NodeEpoch,cod1GraphResource.incarnation};
 C1PredictionNodes nodes={0};
 float center[3];
 int ok;
 if(!origin||!out||!graph||graph!=stamp.receipt||!C1MMP14_Vec(origin)||
    Cod1GraphTargetPrivate(out,sizeof(*out))||G_Cod1EntityStorageProtected(out,sizeof(*out))||
    Cod1NodeOverlap(out,sizeof(*out),origin,12)||
    !gsc_session_spawn_entry_storage_separate(s,out,sizeof(*out)))return 0;
 memcpy(center,origin,12);
 if(!Cod1RouteGraphBegin(s,id,now,&pin))return 0;
 ok=!pin.interrupt&&graph==pin.receipt&&pin.revision==stamp.revision&&
    Cod1RouteGraphPinCurrent(&pin)&&Cod1PredictionCollect(cod1GraphStaged,center,&stamp,&nodes);
 if(!Cod1RouteGraphEnd(&pin)||!ok||!Cod1RouteGraphClockCurrent(&pin)||
    cod1GraphCancelled||!cod1GraphPublished||graph!=cod1GraphReceipt||
    pin.revision!=cod1GraphTopologyRevision||memcmp(center,origin,12))return 0;
 *out=nodes;
 return 1;
}
