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
