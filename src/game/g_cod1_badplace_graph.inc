/* GAME 57AD0 and 57EA0 share the published, physical link array. Neither
 * operation changes the graph receipt. The topology revision invalidates
 * search views copied before a counter change. */
int G_Cod1BadplacePublishing(const C1BPPlan *p,uint64_t receipt){
 return p&&p==cod1BadplacePlan&&receipt&&receipt==cod1GraphReceipt&&
    cod1GraphBusy&&!cod1GraphCancelled&&cod1GraphPublished&&cod1GraphStaged&&
    p->graph.nodes==cod1GraphStaged->nodes&&p->graph.links==cod1GraphStaged->links&&
    p->graph.count==cod1GraphStaged->count&&p->graph.linkCount==cod1GraphStaged->linkCount;
}
static int Cod1BadplacePlan(C1BPPlan *p,const GscBadplaceRequest *q,int now,char *error,size_t cap){
 C1DPGraphCandidate *g=cod1GraphStaged;
 C1BPGraph graph={g->nodes,g->links,g->count,g->linkCount};
 C1BPShape shape;
 int ms=0;
 if(q){
  if(q->kind<GSC_BP_DELETE||q->kind>GSC_BP_ARC||!memchr(q->name,0,sizeof(q->name)))return 0;
  if(q->kind!=GSC_BP_DELETE){
   if(!C1BPDuration(q->duration,&ms)||
      !C1BPDefine(&shape,q->origin,q->radius,q->height,q->kind==GSC_BP_ARC?q->direction:NULL,q->right,q->left))return 0;
   if(ms<=0&&!q->name[0]){
    if(cap)snprintf(error,cap,"an anonymous bad place requires positive duration");
    return 0;
   }
  }
 }
 if(!C1BPBegin(p,&cod1Badplaces,&graph))return 0;
 if(q){
  if(!C1BPChange(p,q->name,now,ms,q->kind==GSC_BP_DELETE?NULL:&shape,q->teams)){
   if(cap)snprintf(error,cap,"bad place '%s' refused by the 32 slots or team counters",q->name);
   return 0;
  }
 }else if(!C1BPExpire(p,now))return 0;
 return !p->changed||cod1GraphTopologyRevision!=UINT64_MAX;
}
static int Cod1BadplaceCommit(C1BPPlan *p,uint64_t receipt){
 int ok;
 cod1BadplacePlan=p;
 ok=G_Cod1BadplacePublishing(p,receipt)&&(!p->added||G_Cod1ActorsBadplace(p,receipt));
 cod1BadplacePlan=NULL;
 if(!ok)return 0;
 C1BPPublish(p,&cod1Badplaces,cod1GraphStaged->links);
 if(p->changed)Cod1GraphTopologyChanged();
 return 1;
}
int G_Cod1NodeBadplace(GscSession *s,uint64_t id,uint64_t receipt,const GscBadplaceRequest *q,
                       char *error,size_t cap,int(*current)(void*),void *lease){
 C1BPPlan plan={0};
 int now=level.time,ok;
 if(!s||!q||!id||!receipt||!current||(cap&&!error)||!current(lease)||
    cod1GraphBusy||cod1NodeBusy||cod1GraphCancelled||!cod1GraphPublished||cod1GraphWorld||
    !cod1GraphStaged||!cod1GraphPrepared||!cod1GraphResource.incarnation||!cod1GraphTopologyRevision||
    receipt!=cod1GraphReceipt||cod1GraphPrepared->sessionId!=id||
    Cod1GraphTargetPrivate(q,sizeof(*q))||(cap&&Cod1GraphTargetPrivate(error,cap)))return 0;
 cod1GraphBusy=1;
 ok=gsc_session_running_path_graph(s,id,receipt)&&Cod1NodePreparedOwner(cod1GraphPrepared->registryEpoch)&&
    Cod1GraphResourceCurrent(&cod1GraphResource)&&!cod1GraphCancelled&&current(lease)&&
    !cod1GraphCancelled&&now==level.time&&gsc_session_running_path_graph(s,id,receipt)&&
    Cod1BadplacePlan(&plan,q,now,error,cap)&&Cod1BadplaceCommit(&plan,receipt);
 C1BPEnd(&plan);
 cod1GraphBusy=0;
 if(cod1GraphCancelled){Cod1GraphRelease();return 0;}
 return ok;
}
/* The original checks >= end immediately before phase 6 (1F727).
 * The idle Session needs its own pin. Nothing due means no pin, allocation,
 * actor traversal, graph copy or resource syscall. */
int G_Cod1NodeBadplaceFrame(GscSession *s,uint64_t id,uint64_t receipt,int now){
 C1BPPlan plan={0};
 int owner,ready,ok;
 if(!C1BPDue(&cod1Badplaces,now))return 1;
 if(!s||!id||!receipt||now!=level.time||cod1GraphBusy||cod1NodeBusy||
    cod1GraphCancelled||!cod1GraphPublished||receipt!=cod1GraphReceipt||
    !gsc_session_node_graph_check_begin(s,id,receipt))return 0;
 cod1GraphBusy=1;
 owner=Cod1GraphPublishedOwnerCurrent(s,id,receipt);
 ready=owner&&level.time==now&&Cod1BadplacePlan(&plan,NULL,now,NULL,0);
 ok=gsc_session_node_graph_end(s,id,receipt,owner);
 if(!ok||cod1GraphCancelled){Cod1GraphRelease();ok=0;}
 else ok=ready&&Cod1BadplaceCommit(&plan,receipt);
 C1BPEnd(&plan);
 cod1GraphBusy=0;
 return ok;
}
