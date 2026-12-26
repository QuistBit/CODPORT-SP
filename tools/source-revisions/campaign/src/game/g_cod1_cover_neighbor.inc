static int Cod1NeighborPoint(const C1PNGraph*g,const C1SentientPosition*p,
 C1NRTrace sight,void*context,C1EnemyNodeResult*out,unsigned j){
 int nearest=(int)p->slot-1,valid=p->valid,fallback=p->fallback;
 unsigned queries=0;
 C1NRResult search={.node=-1,.firstGeometric=-1};
 if(!C1PNSentientNearest(g,p->origin,NULL,NULL,0,sight,context,1,
       &nearest,&valid,&fallback,&queries,&search))return 0;
 out->slot[j]=(unsigned)(nearest+1);
 out->refresh[j]=(unsigned char)queries;
 out->replace[j]=search.node>=0||search.firstGeometric>=0;
 out->fallback[j]=(unsigned char)fallback;
 return 1;
}
/* 583BB. This is the 711D0 neighborhood triangle, distinct from
 * canAttackEnemyNode's direct 71180 lookup. The nearest cache belongs
 * to the target Sentient, including the no-candidate case. */
static int Cod1CoverNear(const C1PNGraph*g,const C1SentientPosition*p,
 const C1AC14Node*node,C1NRTrace sight,void*context,C1EnemyNodeResult*out){
 const C1NVisibility*v;
 int nearest;
 if(!Cod1NeighborPoint(g,p,sight,context,out,0))return 0;
 nearest=(int)out->slot[0]-1;
 if(nearest<0||nearest==(int)node->index){out->visible=1;return 1;}
 v=cod1GraphStaged->visibility;
 if(!v){out->visible=0;return 1;}
 if(v->count!=g->count||v->bytes!=C1NV_Size(g->count)||!v->bits)return 0;
 out->visible=C1NV_Get(v,(unsigned)nearest,node->index,1);
 return out->visible>=0;
}
C1EnemyNodeResult G_Cod1CoverNeighborhood(uint64_t receipt,int team,int now,
 const C1SentientPosition*input,const C1AC14Node*node,C1NRTrace sight,void*context){
 const C1DPGraphCandidate*graph=cod1GraphStaged;
 const uint64_t revision=cod1GraphTopologyRevision;
 cod1NavigationResource_t resource=cod1GraphResource;
 C1EnemyNodeResult result={0};
 C1SentientPosition p;
 C1AC14Node current;
 const C1PNGraph*g;
 int ok=0;
 if(!input||!sight||!C1AC14Valid(node)||!Cod1CoverGraph(receipt,team,now)||
    graph!=cod1GraphStaged||node->index>=graph->count||cod1GraphBusy||
    cod1NodeBusy||cod1GraphCancelled||!revision)return result;
 p=*input;
 if(!C1AC14Position(p.origin)||p.slot>graph->count||
    (p.graph?p.graph!=receipt:(p.slot||p.valid||p.fallback)))return result;
 Cod1CoverRow(graph->records+116*node->index,node->index,&current);
 if(memcmp(&current,node,sizeof(current)))return result;
 cod1GraphBusy=1;
 if(!Cod1GraphResourceCurrent(&resource)||cod1GraphCancelled||
    graph!=cod1GraphStaged||revision!=cod1GraphTopologyRevision||
    !(g=Cod1RouteGraphView()))goto done;
#if defined(_MSC_VER)&&defined(_M_IX86)
 {
  unsigned char saved[108];uint32_t mx,nearest=0x1f80;const unsigned short cw=0x027f;
  __asm fnsave saved
  __asm stmxcsr mx
  __asm fldcw cw
  __asm ldmxcsr nearest
  ok=Cod1CoverNear(g,&p,&current,sight,context,&result);
  __asm ldmxcsr mx
  __asm frstor saved
 }
#else
 ok=Cod1CoverNear(g,&p,&current,sight,context,&result);
#endif
 if(ok&&(!Cod1GraphResourceCurrent(&resource)||cod1GraphCancelled))ok=0;
done:
 if(cod1GraphCancelled)Cod1GraphRelease();
 cod1GraphBusy=0;
 if(ok&&Cod1CoverGraph(receipt,team,now)&&graph==cod1GraphStaged&&
    revision==cod1GraphTopologyRevision)result.receipt=receipt;
 return result;
}

/* 60C80, live Sentient pair. Unlike 69B30, an empty owner lookup
 * returns immediately. 71100 uses the direct triangle, not 711D0. */
static int Cod1InterestFind(const C1PNGraph*g,const C1SentientPosition*p,
 unsigned team,C1NRTrace sight,void*context,C1EnemyNodeResult*out,int*index){
 const C1NVisibility*v=cod1GraphStaged->visibility;
 int from,to;
 C1PSInterest interest;
 C1PSResult result;
 C1PSScratch*scratch;
 unsigned j;
 int ok;
 *index=-1;
 for(j=0;j<2;j++){
  if(!Cod1NeighborPoint(g,p+j,sight,context,out,j))return 0;
  if(!out->slot[j])return 1;
 }
 from=(int)out->slot[0]-1;to=(int)out->slot[1]-1;
 if(v&&(v->count!=g->count||v->bytes!=C1NV_Size(g->count)||!v->bits))return 0;
 if(from==to||(v&&C1NV_Get(v,from,to,0)==1)){*index=to;return 1;}
 if(g->count>sizeof(interest.visible))return 0;
 for(j=0;j<g->count;j++)interest.visible[j]=(unsigned char)(v?C1NV_Get(v,from,j,0):0);
 scratch=malloc(g->count*sizeof(*scratch));
 if(!scratch)return 0;
 /* Search from the opposing endpoint using its team's link blocks.
  * The observer's own node is always an admissible endpoint. */
 ok=C1PSRun(g->nodes,g->count,g->links,g->linkCount,to,from,team,p[0].origin,
          NULL,NULL,0,scratch,&result,&interest);
 free(scratch);
 if(ok)*index=interest.selected;
 return ok;
}
/* 6B80A. Query both endpoints even when the first is empty. This
 * checks direct node visibility. No interest point or path is needed. */
static int Cod1ThreatNodes(const C1PNGraph*g,const C1SentientPosition*p,
 C1NRTrace sight,void*context,C1EnemyNodeResult*out){
 const C1NVisibility*v;
 if(!Cod1NeighborPoint(g,p,sight,context,out,0)||
    !Cod1NeighborPoint(g,p+1,sight,context,out,1))return 0;
 if(!out->slot[0]||!out->slot[1])return 1;
 if(out->slot[0]==out->slot[1]){out->visible=1;return 1;}
 v=cod1GraphStaged->visibility;
 if(!v)return 1;
 if(v->count!=g->count||v->bytes!=C1NV_Size(g->count)||!v->bits)return 0;
 out->visible=C1NV_Get(v,out->slot[0]-1,out->slot[1]-1,0);
 return out->visible>=0;
}
static C1EnemyNodeResult Cod1NeighborPair(uint64_t receipt,int team,int now,
 const C1SentientPosition input[2],C1NRTrace sight,void*context,int*index,float position[3]){
 const C1DPGraphCandidate*graph=cod1GraphStaged;
 const uint64_t revision=cod1GraphTopologyRevision;
 cod1NavigationResource_t resource=cod1GraphResource;
 C1EnemyNodeResult result={0};
 C1SentientPosition p[2];
 const C1PNGraph*g;
 float origin[3]={0};
 int ok=0,selected=-1;
 if(!input||!sight||!!index!=!!position||!Cod1CoverGraph(receipt,team,now)||
    graph!=cod1GraphStaged||cod1GraphBusy||cod1NodeBusy||cod1GraphCancelled||!revision)return result;
 memcpy(p,input,sizeof(p));
 for(int i=0;i<2;i++)
  if(!C1AC14Position(p[i].origin)||p[i].slot>graph->count||
     (p[i].graph?p[i].graph!=receipt:(p[i].slot||p[i].valid||p[i].fallback)))return result;
 cod1GraphBusy=1;
 if(!Cod1GraphResourceCurrent(&resource)||cod1GraphCancelled||graph!=cod1GraphStaged||
    revision!=cod1GraphTopologyRevision||!(g=Cod1RouteGraphView()))goto done;
#if defined(_MSC_VER)&&defined(_M_IX86)
 {
  unsigned char saved[108];uint32_t mx,nearest=0x1f80;const unsigned short cw=0x027f;
  __asm fnsave saved
  __asm stmxcsr mx
  __asm fldcw cw
  __asm ldmxcsr nearest
  ok=index?Cod1InterestFind(g,p,(unsigned)team,sight,context,&result,&selected):
     Cod1ThreatNodes(g,p,sight,context,&result);
  __asm ldmxcsr mx
  __asm frstor saved
 }
#else
 ok=index?Cod1InterestFind(g,p,(unsigned)team,sight,context,&result,&selected):
     Cod1ThreatNodes(g,p,sight,context,&result);
#endif
 if(ok&&selected>=0){
  if((unsigned)selected>=g->count)ok=0;
  else memcpy(origin,g->nodes[selected].origin,sizeof(origin));
 }
 if(ok&&(!Cod1GraphResourceCurrent(&resource)||cod1GraphCancelled))ok=0;
done:
 if(cod1GraphCancelled)Cod1GraphRelease();
 cod1GraphBusy=0;
 if(ok&&Cod1CoverGraph(receipt,team,now)&&graph==cod1GraphStaged&&
    revision==cod1GraphTopologyRevision){
  if(index){
   *index=selected;
   memcpy(position,origin,sizeof(origin));
  }
  result.receipt=receipt;
 }
 return result;
}

C1EnemyNodeResult G_Cod1NodeInterest(uint64_t receipt,int team,int now,
 const C1SentientPosition input[2],C1NRTrace sight,void*context,int*index,float position[3]){
 C1EnemyNodeResult empty={0};
 if(!index||!position)return empty;
 return Cod1NeighborPair(receipt,team,now,input,sight,context,index,position);
}
/* An airborne observation can predate the first route. A path owner
 * must use its own publication. In both cases Cod1NeighborPair pins the
 * resource and topology across the synchronous world callbacks. */
C1EnemyNodeResult G_Cod1NodeThreatPair(uint64_t graph,int now,const C1SentientPosition input[2],
 C1NRTrace sight,void*context){
 return Cod1NeighborPair(graph?graph:cod1GraphReceipt,2,now,input,sight,context,NULL,NULL);
}
