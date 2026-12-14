/* Native735D0. No candidates leaves the previous pointer intact even
 * after invalidation. The two flag bytes are still written on every miss.
 * The caller pins a current topology and supplies PC53 / nearest mode. */
static int C1PNSentientNearest(const C1PNGraph*g,const float origin[3],
 const float (*normals)[2],const float*limits,unsigned planeCount,C1NRTrace sight,
 void*context,int borrowed,int*node,int*valid,int*fallback,unsigned*queries,C1NRResult*search){
 if(*node< -1||*node>=(int)g->count||(unsigned)*valid>1||(unsigned)*fallback>1)return 0;
 if(*valid&&*node>=0&&g->nodes[*node].active)return 1;
 ++*queries;
 if(!C1NRNearestInner(g->records,g->count*116,g->tree,origin,192,0xfffffffeu,64,
     normals,limits,planeCount,sight,context,search,borrowed))return 0;
 if(search->node>=0)*node=search->node;
 else if(search->firstGeometric>=0)*node=search->firstGeometric;
 *fallback=search->node<0;
 *valid=1;
 return 1;
}
