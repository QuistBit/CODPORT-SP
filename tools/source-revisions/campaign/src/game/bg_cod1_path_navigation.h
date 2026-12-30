#ifndef BG_COD1_PATH_NAVIGATION_H
#define BG_COD1_PATH_NAVIGATION_H
#include "bg_cod1_path_build.h"
#include "bg_cod1_node_reachable.h"
typedef struct {const unsigned char*records;unsigned count;const C1NTree*tree;const C1PSNode*nodes;const C1PSLink*links;unsigned linkCount;} C1PNGraph;
static int C1PNSeparate(const void*out,size_t size,const C1PNGraph*g,const unsigned char*input,const float*origin,const float*goal){
 if(!out||!g||!g->records||!g->nodes||!g->tree||!g->count||g->count>2048||g->tree->count!=g->count||g->tree->used>4095||g->linkCount>g->count*32767u||(g->linkCount&&!g->links))return 0;
 return !C1PSOverlap(out,size,g,sizeof(*g))&&!C1PSOverlap(out,size,g->records,g->count*116)&&!C1PSOverlap(out,size,g->nodes,g->count*sizeof(*g->nodes))&&
  !(g->linkCount&&C1PSOverlap(out,size,g->links,g->linkCount*sizeof(*g->links)))&&!C1PSOverlap(out,size,g->tree,sizeof(*g->tree))&&
  !(g->tree->nodes&&C1PSOverlap(out,size,g->tree->nodes,g->tree->used*sizeof(*g->tree->nodes)))&&!(g->tree->order&&C1PSOverlap(out,size,g->tree->order,g->count*sizeof(*g->tree->order)))&&
  (!input||!C1PSOverlap(out,size,input,C1PF_BYTES))&&(!origin||!C1PSOverlap(out,size,origin,12))&&(!goal||!C1PSOverlap(out,size,goal,12));
}
static int C1PNGraphMatchesSearch(const C1PNGraph*g){
 for(unsigned i=0;i<g->count;i++){
  const unsigned char*record=g->records+i*116;
  if(g->nodes[i].active!=C1NQU16(record+0x20)||memcmp(g->nodes[i].origin,record+0x38,12))return 0;
 }
 return 1;
}
/* 5FE80 queries the goal and then the start. 5FF40 receives a physical
 * start from the Sentient, even when the next regular think must refresh
 * that cache. Both use 636E0 and 5FA70 on the same frozen graph. */
static int C1PNRouteInner(unsigned char*out,int*nativeResult,const unsigned char*input,const C1PNGraph*g,const float*origin,const float*goal,int team,int allowTraverse,int now,C1NRTrace sight,c1mmp14Query_t trace,C1PRContact contact,void*ctx,int startNode){
 C1NRResult start,end;C1PSResult search;C1PSScratch*scratch=0;int*parents=0;unsigned i;int ok=0,value=0;unsigned char p[C1PF_BYTES];
 if(!out||!nativeResult||!input||!g||!g->records||!g->nodes||!g->tree||g->count!=g->tree->count||!g->count||g->count>2048||!sight||!trace||!C1MMP14_Vec(origin)||!C1MMP14_Vec(goal)||team<0||team>3||(allowTraverse!=0&&allowTraverse!=1)||
    (out!=input&&C1PSOverlap(out,C1PF_BYTES,input,C1PF_BYTES))||C1PSOverlap(out,C1PF_BYTES,nativeResult,sizeof(int)))return 0;
 if(startNode< -1||startNode>=(int)g->count||!C1PNGraphMatchesSearch(g))return 0;
 if(!C1PNSeparate(out,C1PF_BYTES,g,out==input?0:input,origin,goal)||!C1PNSeparate(nativeResult,sizeof(*nativeResult),g,input,origin,goal))return 0;
 memcpy(p,input,sizeof(p));
 if(!C1NRNearest(g->records,g->count*116,g->tree,goal,192,0xfffffffeu,64,0,0,0,sight,ctx,&end))goto done;
 if(end.node<0){ok=1;goto done;}
 if(startNode>=0)start.node=startNode;
 else if(!C1NRNearest(g->records,g->count*116,g->tree,origin,192,0xfffffffeu,64,0,0,0,sight,ctx,&start))goto done;
 if(start.node<0){ok=1;goto done;}
 scratch=malloc(g->count*sizeof(*scratch));parents=malloc(g->count*sizeof(*parents));if(!scratch||!parents)goto done;
 if(!C1PSSearch(g->nodes,g->count,g->links,g->linkCount,start.node,end.node,team,goal,scratch,&search))goto done;
 if(!search.found){ok=1;goto done;}
 for(i=0;i<g->count;i++)parents[i]=scratch[i].parent;
 if(!C1PBBuild(p,&value,p,g->records,g->count,parents,end.node,start.node,team,origin,goal,1,allowTraverse,now,trace,contact,ctx))goto done;
 ok=1;
done:free(scratch);free(parents);if(ok){memcpy(out,p,sizeof(p));*nativeResult=value;}return ok;
}
static int C1PNRouteFrom(unsigned char*out,int*nativeResult,const unsigned char*input,const C1PNGraph*g,const float*origin,const float*goal,int team,int allowTraverse,int now,C1NRTrace sight,c1mmp14Query_t trace,C1PRContact contact,void*ctx,int startNode){
 int ok;
#if defined(_MSC_VER)&&defined(_M_IX86)
 {unsigned char saved[108];uint32_t mx,nearMx=0x1f80;const unsigned short cw=0x027f;
 __asm fnsave saved
 __asm stmxcsr mx
 __asm fldcw cw
 __asm ldmxcsr nearMx
 ok=C1PNRouteInner(out,nativeResult,input,g,origin,goal,team,allowTraverse,now,sight,trace,contact,ctx,startNode);
 __asm ldmxcsr mx
 __asm frstor saved
 }
#else
 ok=C1PNRouteInner(out,nativeResult,input,g,origin,goal,team,allowTraverse,now,sight,trace,contact,ctx,startNode);
#endif
 return ok;
}
static int C1PNRoute(unsigned char*out,int*nativeResult,const unsigned char*input,const C1PNGraph*g,const float*origin,const float*goal,int team,int allowTraverse,int now,C1NRTrace sight,c1mmp14Query_t trace,C1PRContact contact,void*ctx){
 return C1PNRouteFrom(out,nativeResult,input,g,origin,goal,team,allowTraverse,now,sight,trace,contact,ctx,-1);
}
/* 52160 stages the Actor path and the Sentient nearest-node cache separately
 * from the map/world transaction. The caller owns a frozen graph, actual Actor
 * link/plane inputs, and publication after the last callback. Cache node IDs
 * are meaningful only within that graph's lifetime. */
typedef struct {
 unsigned char words[C1PF_BYTES];
 uint32_t actor0774;
 int nearestNode,nearestValid,nearestFallback;
} C1PNActorPath;
typedef struct {
 float origin[3],goal[3];
 float moveAllowanceSquared;
 float normals[4][2],limits[4];
 unsigned planeCount;
 int tagLinked,team,allowTraverse,now;
 unsigned nodeSlot;
 /* 52440 resolves both sentients. A point endpoint never consults this
  * cache and a physical endpoint keeps the 52270 substitution rules. */
 int pursue,targetNode,targetValid,targetFallback;
 int regionSearch;
 C1PSRegion region;
} C1PNActorRouteRequest;
typedef enum {
 C1PN_ACTOR_ROUTE_EMPTY,
 C1PN_ACTOR_ROUTE_RETAINED,
 C1PN_ACTOR_ROUTE_BUILT,
 C1PN_ACTOR_ROUTE_LINKED_CLEAR
} C1PNActorRouteAction;
typedef struct {
 C1PNActorRouteAction action;
 unsigned startQueries,goalQueries;
 C1NRResult start,goal;
 C1PSResult search;
 int targetNode,targetValid,targetFallback;
} C1PNActorRouteResult;

static int C1PNActorPathRetained(const C1PNActorPath*path,const C1PNActorRouteRequest*request){
 int count=C1PFShort(path->words,0x380);
 float dx=(float)((double)C1PFFloat(path->words,0x38c)-request->goal[0]);
 double dy=(double)C1PFFloat(path->words,0x390)-request->goal[1];
 double dz=(double)C1PFFloat(path->words,0x394)-request->goal[2];
 double allowance=(double)request->moveAllowanceSquared+0.001f;
 return dz*dz+dy*dy+(double)dx*dx<=allowance&&
  (!(C1PFWord(path->words,0x3b8)&4)||4*count>C1PFShort(path->words,0x382));
}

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
typedef const C1PNGraph*(*C1PNGraphBorrow)(void*);
static int C1PNActorRouteInner(C1PNActorPath*out,C1PNActorRouteResult*result,const C1PNActorPath*before,
 const C1PNGraph*graph,C1PNGraphBorrow borrow,const C1PNActorRouteRequest*input,C1NRTrace sight,
 c1mmp14Query_t trace,C1PRContact contact,void*context){
 C1PNActorPath path;
 C1PNActorRouteRequest request;
 C1PNActorRouteResult route={.start={.node=-1,.firstGeometric=-1},.goal={.node=-1,.firstGeometric=-1}};
 C1PSScratch*scratch=NULL;int*parents=NULL;int built,success=0;
 int count,retained,startNode;
 if(!out||!result||!before||!input||
    (out!=before&&C1PSOverlap(out,sizeof(*out),before,sizeof(*before)))||
    C1PSOverlap(out,sizeof(*out),input,sizeof(*input))||
    C1PSOverlap(result,sizeof(*result),out,sizeof(*out))||
    C1PSOverlap(result,sizeof(*result),before,sizeof(*before))||
    C1PSOverlap(result,sizeof(*result),input,sizeof(*input))||
    (graph&&(!C1PNSeparate(out,sizeof(*out),graph,NULL,NULL,NULL)||
     !C1PNSeparate(result,sizeof(*result),graph,NULL,NULL,NULL))))return 0;
 request=*input;
 if((unsigned)request.regionSearch>1||
    (request.regionSearch&&(request.pursue||request.nodeSlot||request.tagLinked))||
    (unsigned)request.pursue>1||
    (request.pursue&&(request.nodeSlot||request.tagLinked||request.targetNode< -1||
     request.targetNode>=2048||(unsigned)request.targetValid>1||(unsigned)request.targetFallback>1)))return 0;
 if(request.nodeSlot&&(request.nodeSlot>2048||request.tagLinked||request.moveAllowanceSquared!=0))return 0;
 if((request.tagLinked!=0&&request.tagLinked!=1)||!C1MMP14_Vec(request.origin))return 0;
 if(!request.tagLinked&&(!C1MMP14_Vec(request.goal)||!isfinite(request.moveAllowanceSquared)))return 0;
 count=C1PFShort(before->words,0x380);
 retained=!request.regionSearch&&!request.tagLinked&&count>0&&C1PNActorPathRetained(before,&request);
 if(borrow&&(request.nodeSlot||(!retained&&!request.tagLinked))){
  graph=borrow(context);
  if(!C1PNSeparate(out,sizeof(*out),graph,NULL,NULL,NULL)||
     !C1PNSeparate(result,sizeof(*result),graph,NULL,NULL,NULL))return 0;
 }
 if(request.nodeSlot&&(!graph||request.nodeSlot>graph->count||
    memcmp(request.goal,graph->records+(request.nodeSlot-1)*116+0x38,12)))return 0;
 if(retained){
  route.action=C1PN_ACTOR_ROUTE_RETAINED;
  if(out!=before)*out=*before;
  *result=route;
  return 1;
 }
 path=*before;
 /* 52270 builds into scratch when a path exists. A miss leaves the
  * current route and deadline intact. Ordinary point goals retire first. */
 if(!request.nodeSlot&&(request.regionSearch||request.tagLinked||count>0)){
  if(!C1PFRetire(path.words,path.words,request.origin))return 0;
  C1PFSetShort(path.words,0x380,0);
  C1PFSetShort(path.words,0x382,0);
  path.actor0774=0;
  if(request.tagLinked){
   route.action=C1PN_ACTOR_ROUTE_LINKED_CLEAR;
   goto publish;
  }
 }
 if(!graph||!sight||!trace||request.team<0||request.team>3||
    (request.allowTraverse!=0&&request.allowTraverse!=1)||request.planeCount>4||
    !C1PSPlanesValid(request.normals,request.limits,request.planeCount)||
    path.nearestNode< -1||path.nearestNode>=(int)graph->count||
    (path.nearestValid!=0&&path.nearestValid!=1)||
    (path.nearestFallback!=0&&path.nearestFallback!=1)||
    (!borrow&&!C1PNGraphMatchesSearch(graph)))return 0;
 if(request.regionSearch){
  ++route.startQueries;
  if(!C1NRNearestInner(graph->records,graph->count*116,graph->tree,request.origin,192,0xfffffffeu,64,
      request.normals,request.limits,request.planeCount,sight,context,&route.start,borrow!=NULL))return 0;
  startNode=route.start.node;
 }else{
  if(!C1PNSentientNearest(graph,request.origin,request.normals,request.limits,request.planeCount,
     sight,context,borrow!=NULL,&path.nearestNode,&path.nearestValid,&path.nearestFallback,
     &route.startQueries,&route.start))return 0;
  startNode=path.nearestNode;
 }
 if(startNode<0)goto publish;
 if(request.pursue){
  route.targetNode=request.targetNode;route.targetValid=request.targetValid;
  route.targetFallback=request.targetFallback;
  if(!C1PNSentientNearest(graph,request.goal,request.normals,request.limits,request.planeCount,
     sight,context,borrow!=NULL,&route.targetNode,&route.targetValid,&route.targetFallback,
     &route.goalQueries,&route.goal))return 0;
  route.goal.node=route.targetNode;
 }else if(request.nodeSlot){
  const unsigned index=request.nodeSlot-1;
  const unsigned char*record=graph->records+index*116;
  /* 5230F keeps the selected physical endpoint except when the node
   * explicitly requests a nearest-node lookup without exclusions. */
  if(record[0x2a]&1){
   ++route.goalQueries;
   if(!C1NRNearestInner(graph->records,graph->count*116,graph->tree,request.goal,192,0xfffffffeu,64,
       NULL,NULL,0,sight,context,&route.goal,borrow!=NULL))return 0;
   if(route.goal.node<0)goto publish;
   memcpy(request.goal,graph->nodes[route.goal.node].origin,12);
  }else route.goal.node=(int)index;
 }else if(!request.regionSearch){
  ++route.goalQueries;
  if(!C1NRNearestInner(graph->records,graph->count*116,graph->tree,request.goal,192,0xfffffffeu,64,
      request.normals,request.limits,request.planeCount,sight,context,&route.goal,borrow!=NULL))return 0;
 }
 if(!request.regionSearch&&(route.goal.node<0||
    C1PSOutsidePlanes(request.normals,request.limits,request.planeCount,graph->nodes[startNode].origin)||
    C1PSOutsidePlanes(request.normals,request.limits,request.planeCount,graph->nodes[route.goal.node].origin)))
  goto publish;
 scratch=malloc(graph->count*sizeof(*scratch));
 parents=malloc(graph->count*sizeof(*parents));
 if(!scratch||!parents)goto done;
 if(request.regionSearch){
  if(!C1PSRunQuery(graph->nodes,graph->count,graph->links,graph->linkCount,startNode,0,request.team,
     request.goal,request.normals,request.limits,request.planeCount,scratch,&route.search,
     NULL,&request.region,&route.goal.node))goto done;
 }else if(!C1PSSearchWithPlanes(graph->nodes,graph->count,graph->links,graph->linkCount,startNode,
     route.goal.node,request.team,request.goal,request.normals,request.limits,request.planeCount,
     scratch,&route.search))goto done;
 if(route.search.found){
  for(unsigned i=0;i<graph->count;i++)parents[i]=scratch[i].parent;
  if(!C1PBBuild(path.words,&built,path.words,graph->records,graph->count,parents,
      route.goal.node,startNode,request.team,request.origin,request.goal,!request.regionSearch,
      request.allowTraverse,request.now,trace,contact,context))goto done;
  if((!request.nodeSlot||built)&&C1PFShort(path.words,0x380)>0)route.action=C1PN_ACTOR_ROUTE_BUILT;
 }
publish:
 if(request.nodeSlot&&count>0){
  int size=route.action==C1PN_ACTOR_ROUTE_BUILT?C1PFShort(path.words,0x382):0;
  if(size<0||size>32)return 0;
  /* 52940 publishes only the new point prefix and 88-byte descriptor. */
  if(!size)memcpy(path.words,before->words,C1PF_BYTES);
  else if(size<32)memcpy(path.words+28*size,before->words+28*size,(32-size)*28);
 }
 *out=path;
 *result=route;
 success=1;
done:
 free(scratch);
 free(parents);
 return success;
}

static int C1PNActorRouteKernel(C1PNActorPath*out,C1PNActorRouteResult*result,const C1PNActorPath*before,
 const C1PNGraph*graph,C1PNGraphBorrow borrow,const C1PNActorRouteRequest*request,C1NRTrace sight,
 c1mmp14Query_t trace,C1PRContact contact,void*context){
 int ok;
#if defined(_MSC_VER)&&defined(_M_IX86)
 unsigned char saved[108];uint32_t mx,nearMx=0x1f80;const unsigned short cw=0x027f;
 __asm fnsave saved
 __asm stmxcsr mx
 __asm fldcw cw
 __asm ldmxcsr nearMx
#endif
 ok=C1PNActorRouteInner(out,result,before,graph,borrow,request,sight,trace,contact,context);
#if defined(_MSC_VER)&&defined(_M_IX86)
 __asm ldmxcsr mx
 __asm frstor saved
#endif
 return ok;
}

static int C1PNActorRoute(C1PNActorPath*out,C1PNActorRouteResult*result,const C1PNActorPath*before,
 const C1PNGraph*graph,const C1PNActorRouteRequest*request,C1NRTrace sight,
 c1mmp14Query_t trace,C1PRContact contact,void*context){
 return C1PNActorRouteKernel(out,result,before,graph,NULL,request,sight,trace,contact,context);
}

/* Complete629C0 including the real native5FE80 repath boundary. A completed
 * repath search may return native false and retain the path, as in GAME. */
static int C1PNUpdateInner(unsigned char*out,const unsigned char*input,const C1PNGraph*g,const float*origin,int skipTrace,int retireBudget,int passedIsActor,int now,C1NRTrace sight,c1mmp14Query_t trace,C1PRContact contact,void*ctx){
 unsigned char p[C1PF_BYTES];float goal[3];int status,nativeResult;
 if(!out||!input||!C1PNSeparate(out,C1PF_BYTES,g,out==input?0:input,origin,0))return 0;
 memcpy(p,input,sizeof(p));status=C1PFUpdate(p,p,origin,skipTrace,retireBudget,passedIsActor,trace,contact,ctx);
 if(!status)return 0;
 if(status==2){
  unsigned flags=C1PFWord(p,0x3b8)&~0x20u;C1PFSetWord(p,0x3b8,flags);memcpy(goal,p+0x38c,12);
  if(!C1PNRoute(p,&nativeResult,p,g,origin,goal,C1PFWord(p,0x3c0),(flags>>4)&1,now,sight,trace,contact,ctx))return 0;
 }
 memcpy(out,p,sizeof(p));return 1;
}
static int C1PNUpdate(unsigned char*out,const unsigned char*input,const C1PNGraph*g,const float*origin,int skipTrace,int retireBudget,int passedIsActor,int now,C1NRTrace sight,c1mmp14Query_t trace,C1PRContact contact,void*ctx){
 int ok;
#if defined(_MSC_VER)&&defined(_M_IX86)
 {unsigned char saved[108];uint32_t mx,nearMx=0x1f80;const unsigned short cw=0x027f;
 __asm fnsave saved
 __asm stmxcsr mx
 __asm fldcw cw
 __asm ldmxcsr nearMx
 ok=C1PNUpdateInner(out,input,g,origin,skipTrace,retireBudget,passedIsActor,now,sight,trace,contact,ctx);
 __asm ldmxcsr mx
 __asm frstor saved
 }
#else
 ok=C1PNUpdateInner(out,input,g,origin,skipTrace,retireBudget,passedIsActor,now,sight,trace,contact,ctx);
#endif
 return ok;
}
#endif
