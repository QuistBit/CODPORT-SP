/* 583BB. This is the 711D0 neighborhood triangle, distinct from
 * canAttackEnemyNode's direct 71180 lookup. The nearest cache belongs
 * to the target Sentient, including the no-candidate case. */
static int Cod1CoverNear(const C1PNGraph*g,const C1SentientPosition*p,
 const C1AC14Node*node,C1NRTrace sight,void*context,C1EnemyNodeResult*out){
 const C1NVisibility*v;
 int nearest=(int)p->slot-1,valid=p->valid,fallback=p->fallback;
 unsigned queries=0;
 C1NRResult search={.node=-1,.firstGeometric=-1};
 if(!C1PNSentientNearest(g,p->origin,NULL,NULL,0,sight,context,1,
       &nearest,&valid,&fallback,&queries,&search))return 0;
 out->slot[0]=(unsigned)(nearest+1);
 out->refresh[0]=(unsigned char)queries;
 out->replace[0]=search.node>=0||search.firstGeometric>=0;
 out->fallback[0]=(unsigned char)fallback;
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
