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
C1PredictionNodes G_Cod1NodePredictionQuery(GscSession *s,uint64_t id,const GscActorMethodRequest *q,
                                            const float *origin) {
    C1PredictionNodes out={0};
    C1NQCandidate hits[64];
    C1PredictionStamp stamp={cod1GraphReceipt,cod1GraphTopologyRevision,cod1NodeEpoch,cod1GraphResource.incarnation};
    GscMapExecutionCertificate map={cod1NodeEpoch,Cod1NodeScriptMapCurrent};
    cod1NavigationResource_t resource=cod1GraphResource;
    C1DPGraphCandidate *g=cod1GraphStaged;
    C1NPPrepared *p=cod1GraphPrepared;
    float center[3];
    unsigned n,i;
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
       !g->tree || g->tree->count!=g->count || memcmp(center,origin,12) ||
       !C1NQQuery(g->records,(size_t)g->count*116,g->tree,center,384,128,UINT32_MAX,hits,64,&n))goto done;
    /* Pure traversal, no edge projection and no VM or SERVER calls here. */
    for(i=0;i<n;++i)memcpy(out.xyz[i],g->records+116*hits[i].node+0x38,12);
    out.count=n;
    out.stamp=stamp;
done:
    if(cod1GraphCancelled)Cod1GraphRelease();
    cod1GraphBusy=0;
    return out;
}
