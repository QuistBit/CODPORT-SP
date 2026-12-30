#include "bg_cod1_path_navigation.h"
#include <stdio.h>

#define CHECK(condition) do { if(!(condition)){ \
 fprintf(stderr,"actor-route:%d: %s\n",__LINE__,#condition);return 1; } } while(0)

typedef struct {
 unsigned char records[4][116];
 C1PSNode nodes[4];
 C1PSLink links[5];
 C1PNGraph graph;
 C1PNActorPath before,after;
 C1PNActorRouteRequest request;
 C1PNActorRouteResult result;
 unsigned sights,traces;
 int refuseSight,refuseTrace;
} Fixture;

static int sight(void*context,const float*start,const float*mins,const float*maxs,const float*end,
 unsigned pass,unsigned pass2,unsigned mask,int*blocked){
 Fixture*f=context;
 if(pass!=2047||pass2!=2047||mask!=0x820011||mins[2]!=17||maxs[2]!=72)return 0;
 f->sights++;
 if(f->refuseSight)return 0;
 *blocked=start[0]<0||end[0]!=80;
 return 1;
}

static int trace(void*context,int capsule,const float*start,const float*end,const float*mins,
 const float*maxs,int pass,uint32_t mask,c1mmp14Trace_t*out){
 Fixture*f=context;
 if(capsule!=1||pass!=2047||mask!=0x820011||mins[2]!=18||maxs[2]!=72)return 0;
 f->traces++;
 if(f->refuseTrace)return 0;
 memset(out,0,sizeof(*out));
 memcpy(out->end,end,sizeof(out->end));
 out->normal[2]=1;
 if(end[2]<start[2]){out->fraction=.25f;out->end[2]=start[2]-18;}
 else out->fraction=1;
 return 1;
}

static void reset(Fixture*f){
 f->before=(C1PNActorPath){.nearestNode=-1};
 C1PFSetShort(f->before.words,0x38a,2047);
 C1PFSetFloat(f->before.words,0x3b0,32768);
 f->after=(C1PNActorPath){.nearestNode=-2};
 memset(&f->result,0,sizeof(f->result));
 f->request=(C1PNActorRouteRequest){.goal={80,0,0},.team=2,.now=550};
 f->sights=f->traces=0;
 f->refuseSight=f->refuseTrace=0;
 for(unsigned i=0;i<5;i++)memset(f->links[i].blocked,0,sizeof(f->links[i].blocked));
}

static int compose(Fixture*f){
 const C1PSNode nodes[4]={{0,2,{0,0,0}},{2,1,{120,0,0}},{3,1,{40,20,0}},{4,1,{80,0,0}}};
 const C1PSLink links[5]={{1,{0},1},{2,{0},10},{3,{0},1},{3,{0},10},{0,{0},1}};
 memcpy(f->nodes,nodes,sizeof(nodes));
 memcpy(f->links,links,sizeof(links));
 for(unsigned i=0;i<4;i++){
  C1PFSetShort(f->records[i],0x20,nodes[i].active);
  C1PFSetWord(f->records[i],0x24,1);
  memcpy(f->records[i]+0x38,nodes[i].origin,12);
 }
 f->graph=(C1PNGraph){&f->records[0][0],4,C1NTreeBuild(&f->records[0][0],sizeof(f->records),4),f->nodes,f->links,5};
 return f->graph.tree!=NULL;
}

static void cache_start(Fixture*f){
 f->before.nearestValid=1;
 f->before.nearestNode=0;
}

static void old_path(Fixture*f,int count,int total,unsigned flags){
 C1PFSetShort(f->before.words,0x380,count);
 C1PFSetShort(f->before.words,0x382,total);
 C1PFSetShort(f->before.words,0x386,count-2);
 C1PFSetFloat(f->before.words,0x38c,80);
 C1PFSetWord(f->before.words,0x3b8,flags);
 f->before.actor0774=329;
}

static void plane(Fixture*f,unsigned i,float x,float y,float limit){
 f->request.normals[i][0]=x;
 f->request.normals[i][1]=y;
 f->request.limits[i]=limit;
 f->request.planeCount=i+1;
}

static int run(Fixture*f,const char*name,C1PNActorRouteAction action,
 unsigned startQueries,unsigned goalQueries,int count,int via,int cacheNode,int cacheFallback){
 int r=C1PNActorRoute(&f->after,&f->result,&f->before,&f->graph,&f->request,sight,trace,NULL,f);
 if(!r)fprintf(stderr,"failed provider in %s, sights=%u traces=%u\n",name,f->sights,f->traces);
 CHECK(r);
 CHECK(f->result.action==action);
 CHECK(f->result.startQueries==startQueries&&f->result.goalQueries==goalQueries);
 CHECK(C1PFShort(f->after.words,0x380)==count);
 CHECK(f->after.nearestNode==cacheNode&&f->after.nearestFallback==cacheFallback);
 if(via>=0){
  CHECK(f->result.search.found);
  CHECK(C1PFWord(f->after.words,24)==3);
  CHECK(C1PFWord(f->after.words,52)==(unsigned)via);
  CHECK(C1PFWord(f->after.words,80)==0);
  CHECK(C1PFWord(f->after.words,0x3bc)==550);
 }
 if(action==C1PN_ACTOR_ROUTE_RETAINED)
  CHECK(!memcmp(&f->before,&f->after,sizeof(f->before))&&!f->sights&&!f->traces);
 if(action==C1PN_ACTOR_ROUTE_LINKED_CLEAR||action==C1PN_ACTOR_ROUTE_EMPTY||
    (action==C1PN_ACTOR_ROUTE_BUILT&&C1PFShort(f->before.words,0x380)>0))
  CHECK(f->after.actor0774==0);
 printf("ACTOR_ROUTE %s action=%d path=%d via=%d start_query=%u goal_query=%u sight=%u trace=%u cache=%d/%d/%d expanded=%u relaxed=%u\n",
   name,action,count,via,startQueries,goalQueries,f->sights,f->traces,f->after.nearestNode,
   f->after.nearestValid,f->after.nearestFallback,f->result.search.expanded,f->result.search.relaxed);
 return 0;
}

typedef struct {
 const char*name;
 float limit;
 int teamBlocksInside,teamBlocksOutside,twoPlanes,via;
} SearchCase;

static int compare_search(const SearchCase*test){
 const C1PSNode nodes[4]={{0,2,{0,0,0}},{2,1,{12,0,0}},{3,1,{4,2,0}},{4,0,{8,0,0}}};
 C1PSLink links[4]={{1,{0},1},{2,{0},10},{3,{0},1},{3,{0},10}};
 const float normals[2][2]={{1,0},{0,1}};
 float limits[2]={test->limit,1};
 const float goal[3]={8,0,0};
 C1PSScratch scratch[4];
 C1PSResult result;
 links[0].blocked[2]=test->teamBlocksOutside;
 links[1].blocked[2]=test->teamBlocksInside;
 CHECK(C1PSSearchWithPlanes(nodes,4,links,4,0,3,2,goal,normals,limits,
   test->twoPlanes?2:1,scratch,&result));
 CHECK(result.found==(test->via>=0));
 if(result.found){
  CHECK(scratch[3].parent==test->via&&scratch[test->via].parent==0&&scratch[0].parent==-2);
  printf("PAIRED_SEARCH %s nodes=0,%d,3 expanded=%u relaxed=%u\n",
    test->name,test->via,result.expanded,result.relaxed);
 }else printf("PAIRED_SEARCH %s nodes=- expanded=%u relaxed=%u\n",test->name,result.expanded,result.relaxed);
 return 0;
}

int main(void){
 Fixture f={0};
 C1PNActorPath before,after;
 C1PNActorRouteResult result;
 CHECK(compose(&f));

 reset(&f);cache_start(&f);old_path(&f,2,2,0);f.request.goal[2]=.03125f;
 CHECK(!run(&f,"existing_goal_retained",C1PN_ACTOR_ROUTE_RETAINED,0,0,2,-1,0,0));
 reset(&f);cache_start(&f);old_path(&f,3,8,4);
 CHECK(!run(&f,"truncated_more_than_quarter",C1PN_ACTOR_ROUTE_RETAINED,0,0,3,-1,0,0));
 reset(&f);cache_start(&f);old_path(&f,2,8,4);
 CHECK(!run(&f,"truncated_exact_quarter",C1PN_ACTOR_ROUTE_BUILT,0,1,3,1,0,0));
 reset(&f);cache_start(&f);old_path(&f,2,2,0);f.request.goal[2]=.04f;
 CHECK(!run(&f,"z_change",C1PN_ACTOR_ROUTE_BUILT,0,1,3,1,0,0));
 reset(&f);cache_start(&f);old_path(&f,2,2,0);f.request.goal[2]=.04f;f.request.moveAllowanceSquared=.001f;
 CHECK(!run(&f,"caller_allows_z_change",C1PN_ACTOR_ROUTE_RETAINED,0,0,2,-1,0,0));
 reset(&f);cache_start(&f);old_path(&f,2,2,0);f.request.tagLinked=1;
 CHECK(!run(&f,"attachment_clears_path",C1PN_ACTOR_ROUTE_LINKED_CLEAR,0,0,0,-1,0,0));
 CHECK(C1PFShort(f.after.words,0x382)==0&&!f.sights&&!f.traces);

 reset(&f);f.request.origin[0]=-500;
 CHECK(!run(&f,"cold_no_node",C1PN_ACTOR_ROUTE_EMPTY,1,0,0,-1,-1,1));
 CHECK(f.after.nearestValid&&!f.result.start.candidates);
 reset(&f);
 CHECK(!run(&f,"cold_reachable_start",C1PN_ACTOR_ROUTE_BUILT,1,1,3,1,0,0));
 CHECK(f.result.start.node==0&&f.result.start.firstGeometric==0);
 reset(&f);f.request.origin[0]=-22;
 CHECK(!run(&f,"cold_geometric_start",C1PN_ACTOR_ROUTE_BUILT,1,1,3,1,0,1));
 CHECK(f.result.start.node==-1&&f.result.start.firstGeometric==0&&f.result.start.traces>0);
 reset(&f);cache_start(&f);old_path(&f,2,2,0);f.request.goal[0]=400;
 CHECK(!run(&f,"replacement_goal_missing",C1PN_ACTOR_ROUTE_EMPTY,0,1,0,-1,0,0));
 CHECK(C1PFShort(f.after.words,0x382)==0);

 reset(&f);cache_start(&f);plane(&f,0,1,0,80);
 CHECK(!run(&f,"cheaper_outside_rejected",C1PN_ACTOR_ROUTE_BUILT,0,1,3,2,0,0));
 reset(&f);cache_start(&f);plane(&f,0,1,0,120);
 CHECK(!run(&f,"cheap_node_on_plane_is_eligible",C1PN_ACTOR_ROUTE_BUILT,0,1,3,1,0,0));
 reset(&f);cache_start(&f);plane(&f,0,1,0,80);plane(&f,1,0,1,10);
 CHECK(!run(&f,"planes_can_leave_no_route",C1PN_ACTOR_ROUTE_EMPTY,0,1,0,-1,0,0));
 reset(&f);cache_start(&f);plane(&f,0,1,0,80);f.links[1].blocked[2]=1;
 CHECK(!run(&f,"team_blocks_inside_before_cost",C1PN_ACTOR_ROUTE_EMPTY,0,1,0,-1,0,0));
 reset(&f);cache_start(&f);plane(&f,0,1,0,120);f.links[0].blocked[2]=1;
 CHECK(!run(&f,"team_blocks_cheapest_even_when_plane_allows",C1PN_ACTOR_ROUTE_BUILT,0,1,3,2,0,0));
 reset(&f);cache_start(&f);plane(&f,0,1,0,120);plane(&f,1,0,1,10);f.links[0].blocked[2]=1;
 CHECK(!run(&f,"second_plane_eliminates_only_detour",C1PN_ACTOR_ROUTE_EMPTY,0,1,0,-1,0,0));
 reset(&f);cache_start(&f);plane(&f,0,1,0,60);
 CHECK(!run(&f,"outside_goal_prevents_solve",C1PN_ACTOR_ROUTE_EMPTY,0,1,0,-1,0,0));
 CHECK(!f.result.search.expanded&&!f.result.search.relaxed&&!f.traces);
 reset(&f);cache_start(&f);plane(&f,0,-1,0,-1);
 CHECK(!run(&f,"outside_cached_start_prevents_solve",C1PN_ACTOR_ROUTE_EMPTY,0,1,0,-1,0,0));
 CHECK(!f.result.search.expanded&&!f.result.search.relaxed&&!f.traces);

 reset(&f);cache_start(&f);old_path(&f,2,2,0);f.request.goal[1]=16;f.refuseSight=1;
 before=f.before;after=f.after;result=f.result;
 CHECK(!C1PNActorRoute(&f.after,&f.result,&f.before,&f.graph,&f.request,sight,trace,NULL,&f));
 CHECK(f.sights==1&&!memcmp(&after,&f.after,sizeof(after))&&!memcmp(&result,&f.result,sizeof(result)));
 CHECK(!C1PNActorRoute(&f.before,&f.result,&f.before,&f.graph,&f.request,sight,trace,NULL,&f));
 CHECK(!memcmp(&before,&f.before,sizeof(before))&&!memcmp(&result,&f.result,sizeof(result)));
 printf("ACTOR_ROUTE rejected_sight no_publication=1\n");

 reset(&f);cache_start(&f);old_path(&f,2,8,4);f.refuseTrace=1;
 before=f.before;result=f.result;
 CHECK(!C1PNActorRoute(&f.before,&f.result,&f.before,&f.graph,&f.request,sight,trace,NULL,&f));
 CHECK(f.traces==1&&!memcmp(&before,&f.before,sizeof(before))&&!memcmp(&result,&f.result,sizeof(result)));
 printf("ACTOR_ROUTE rejected_physics no_publication=1\n");

 reset(&f);cache_start(&f);old_path(&f,2,2,0);
 before=f.before;
 CHECK(C1PNActorRoute(&f.before,&f.result,&f.before,NULL,&f.request,NULL,NULL,NULL,NULL));
 CHECK(f.result.action==C1PN_ACTOR_ROUTE_RETAINED&&!memcmp(&before,&f.before,sizeof(before)));
 printf("ACTOR_ROUTE reuse_without_graph_or_callbacks no_path_write=1\n");

 reset(&f);cache_start(&f);old_path(&f,2,2,0);f.request.tagLinked=1;
 CHECK(C1PNActorRoute(&f.before,&f.result,&f.before,NULL,&f.request,NULL,NULL,NULL,NULL));
 CHECK(f.result.action==C1PN_ACTOR_ROUTE_LINKED_CLEAR&&!C1PFShort(f.before.words,0x380)&&!f.before.actor0774);
 printf("ACTOR_ROUTE linked_without_graph_or_callbacks clear=1\n");

 reset(&f);cache_start(&f);
 C1PFSetWord(f.records[1],0x24,16);
 C1PFSetWord(f.records[3],0x24,17);
 CHECK(!run(&f,"retask_refuses_negotiation",C1PN_ACTOR_ROUTE_EMPTY,0,1,0,-1,0,0));
 CHECK(f.result.search.found&&!f.traces);
 f.request.allowTraverse=1;
 CHECK(!run(&f,"ordinary_request_allows_negotiation",C1PN_ACTOR_ROUTE_BUILT,0,1,3,1,0,0));
 C1PFSetWord(f.records[1],0x24,1);
 C1PFSetWord(f.records[3],0x24,1);

 reset(&f);cache_start(&f);old_path(&f,2,2,0);
 f.nodes[0].origin[0]=1;
 CHECK(!run(&f,"retained_skips_route_graph_scan",C1PN_ACTOR_ROUTE_RETAINED,0,0,2,-1,0,0));
 f.request.goal[2]=1;
 before=f.before;result=f.result;
 CHECK(!C1PNActorRoute(&f.before,&f.result,&f.before,&f.graph,&f.request,sight,trace,NULL,&f));
 CHECK(!memcmp(&before,&f.before,sizeof(before))&&!memcmp(&result,&f.result,sizeof(result)));
 printf("ACTOR_ROUTE mismatched_graph refused_before_query=1\n");

 C1NTreeFree((C1NTree*)f.graph.tree);
 {
  const SearchCase cases[]={
   {"cheaper_outside_rejected",8,0,0,0,2},
   {"cheap_node_on_plane_is_eligible",12,0,0,0,1},
   {"planes_can_leave_no_route",8,0,0,1,-1},
   {"team_blocks_inside_before_cost",8,1,0,0,-1},
   {"team_blocks_cheapest_even_when_plane_allows",12,0,1,0,2},
   {"second_plane_eliminates_only_detour",12,0,1,1,-1},
  };
  for(unsigned i=0;i<sizeof(cases)/sizeof(cases[0]);i++)CHECK(!compare_search(cases+i));
 }
 puts("PASS native Actor navigation cases=26 paired_search=6");
 return 0;
}
