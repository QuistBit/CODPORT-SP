/* Consume an authored class-2 reference under its own active method.
 * Other VM entries cannot borrow this scope. Link revisions are pinned
 * for this read. The physical node index itself lives for the publication. */
static int Cod1ChainScope(GscSession*s,uint64_t id,const GscActorMethodRequest*q,
                          void*context,uint64_t receipt,uint64_t revision){
    return cod1GraphBusy && !cod1GraphCancelled && cod1GraphPublished && !cod1GraphWorld &&
        receipt && receipt==cod1GraphReceipt && revision && revision==cod1GraphTopologyRevision &&
        cod1GraphStaged && cod1GraphPrepared && cod1GraphPrepared->sessionId==id &&
        cod1GraphPrepared->registryEpoch==cod1NodeEpoch && cod1GraphPrepared->scripts &&
        cod1GraphPrepared->count==(unsigned)cod1NodeCount && cod1GraphPrepared->count<=2048 &&
        cod1GraphStaged->count==cod1GraphPrepared->count &&
        cod1GraphResource.incarnation>cod1NodeRetiredResource &&
        !memcmp(&cod1GraphResource,&cod1NodeResource,sizeof(cod1GraphResource)) &&
        G_Cod1GameChainCurrent(s,id,q,context,0) &&
        gsc_session_chain_graph_bound(s,id,receipt,q,Cod1GraphSessionRetire) &&
        Cod1NodeRefCurrent(&q->operand.node) && Cod1NodePreparedOwner(cod1NodeEpoch);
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
    if(cod1GraphBusy || cod1NodeBusy || !q || !G_Cod1GameChainCurrent(s,id,q,context,0))return out;
    cod1GraphBusy=1;
    if(!Cod1ChainScope(s,id,q,context,receipt,revision))goto done;
    ref=cod1GraphPrepared->scripts[q->operand.node.index];
    cod1NodeBusy=1;
    ok=gsc_session_chain_graph_ref(s,id,receipt,q,Cod1GraphSessionRetire,map,ref);
    cod1NodeBusy=0;
    if(!ok || !Cod1ChainScope(s,id,q,context,receipt,revision) ||
       !G_Cod1GameChainCurrent(s,id,q,context,1) || !Cod1ChainScope(s,id,q,context,receipt,revision) ||
       !Cod1GraphResourceCurrent(&resource) || !Cod1ChainScope(s,id,q,context,receipt,revision))goto done;
    /* No further callbacks between this translation and the Sentient store. */
    out=Cod1ChainNodeAt(cod1GraphStaged,receipt,q->operand.node.index);
done:
    if(cod1GraphCancelled)Cod1GraphRelease();
    cod1GraphBusy=0;
    return out;
}
