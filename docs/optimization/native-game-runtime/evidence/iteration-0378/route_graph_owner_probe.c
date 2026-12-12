#include "g_local.h"
#include "g_cod1_node_host.h"
#include "g_cod1_path_entity_host.h"
#include "g_cod1_dynamic_path_graph.h"
#include "g_cod1_navigation_route.h"
#include <stdio.h>

#define CHECK(condition) do { if(!(condition)){ \
 fprintf(stderr,"graph_route:%d: %s\n",__LINE__,#condition);return 1; } } while(0)

struct GscSession {
 GscSessionSnapshot view;
 void *runtime;
 int busy,abort_requested,node_script_phase,connectpaths;
 uint64_t node_graph_id,node_graph_receipt,node_graph_pin,node_graph_pin_id;
 void (*node_graph_retire)(uint64_t);
};
level_locals_t level;
static int cod1NodeBusy;
static uint64_t cod1NodeRetiredResource;
static cod1NavigationResource_t cod1NodeResource;
static unsigned worldEnds,programChecks,resourceChecks,blockedQueries,retireCalls;
static int resourceAvailable=1;
static GscEntityRef pathOwner;
static GscSession*currentSession;

static void session_node_graph_retire(GscSession*s){
 uint64_t receipt=s->node_graph_receipt;
 void(*retire)(uint64_t)=s->node_graph_retire;
 s->node_graph_receipt=s->node_graph_id=0;
 s->node_graph_retire=NULL;
 if(retire){retireCalls++;retire(receipt);}
}
static int Cod1NodePrivate(const void*p,size_t n){(void)p;(void)n;return 0;}
static int Cod1NodeAvailable(void){return 1;}
static int Cod1NodePreparedOwner(uint64_t epoch){return epoch==23;}
int G_Cod1NodePreparedCurrent(C1NPPrepared*p,GscSession*s,uint64_t id){
 programChecks++;
 return p&&s==currentSession&&id==p->sessionId&&Cod1NodePreparedOwner(p->registryEpoch);
}
void G_Cod1NodePreparedFree(C1NPPrepared*p){free(p);}
int G_Cod1EntitySameAllocation(const GscEntityRef*ref){
 return (ref&&ref->epoch==pathOwner.epoch&&ref->slot==pathOwner.slot&&ref->generation==pathOwner.generation)?qtrue:qfalse;
}
int G_Cod1EntityStorageProtected(const void*p,size_t n){(void)p;(void)n;return 0;}
int G_Cod1PathEntityRead(const GscEntityRef*ref,uint32_t*flags){
 if(!G_Cod1EntitySameAllocation(ref))return 0;
 *flags=0x1000;
 return 1;
}
int G_Cod1PathNodeWorldBegin(uint64_t*out){*out=7;return 1;}
void G_Cod1PathNodeWorldEnd(uint64_t receipt){if(receipt)worldEnds++;}
int G_Cod1PathCandidateTrace(void*context,unsigned from,unsigned to,const float*start,const float*end,
 const float*mins,const float*maxs,unsigned entity,unsigned mask){
 const GscEntityRef*ref=context;
 if(!G_Cod1EntitySameAllocation(ref)||ref->slot!=entity||mask!=0x02820011||
    mins[2]!=18||maxs[2]!=72||!start||!end)return -1;
 blockedQueries++;
 return from==0&&to==1;
}
int gsc_session_spawn_entry_storage_separate(const GscSession*s,const void*p,size_t n){
 return s==currentSession&&p&&n;
}
int gsc_session_running_path_graph(const GscSession*s,uint64_t id,uint64_t receipt){
 return s==currentSession&&s->view.session_id==id&&s->busy&&s->connectpaths&&
  s->node_graph_receipt==receipt&&receipt&&!s->node_graph_pin;
}
int trap_Cod1NavigationResource(const cod1NavigationRequest_t*q,cod1NavigationResource_t*r,void*p,uint32_t n){
 (void)p;(void)n;resourceChecks++;
 if(!resourceAvailable||q->operation!=COD1_NAV_CURRENT||q->incarnation!=cod1NodeResource.incarnation||
    q->length!=cod1NodeResource.length)return 0;
 *r=cod1NodeResource;
 return 1;
}
#include "graph_owner_bodies.inc"

static int RawCurrent(void*ctx){return ctx!=NULL;}

static int Cod1GraphAcquireCurrent(const C1GraphAcquire*a){
 return a->session==currentSession&&a->id==a->session->view.session_id&&
    gsc_session_node_graph_check_current(a->session,a->id,a->receipt)&&a->world==7&&
    a->prepared==cod1GraphPrepared&&Cod1GraphResourceCurrent(&a->resource);
}
static int Cod1GraphInitialOwners(C1GraphAcquire*a,C1DPGraphCandidate*g){
 if(!Cod1GraphAcquireCurrent(a))return 0;
 g->owners=calloc(1,sizeof(*g->owners));g->ownerCount=1;
 if(!g->owners)return 0;
 g->owners[0].flags=0x1000;cod1PathOwnerRefs[0]=pathOwner;
 return 1;
}

typedef struct {
 GscSession session;
 cod1ActorRouteGraphInput_t input;
 cod1ActorRouteGraphServices_t services;
 cod1ActorRouteGraphPlan_t plan;
 unsigned sightings,traces,nested;
 int act;
} Fixture;
enum {NORMAL,REENTER,TIME_MOVES,FRAME_MOVES,RETIRE,REFUSE,TOUCH_REQUEST,CHANGE_SERVICES};

static int clear_sight(void*context,const float*start,const float*mins,const float*maxs,const float*end,
 unsigned pass,unsigned pass2,unsigned mask,int*blocked){
 Fixture*f=context;
 if(pass!=2047||pass2!=2047||mask!=0x820011||mins[2]!=17||maxs[2]!=72)return 0;
 f->sightings++;
 *blocked=start[0]<0||end[0]!=80;
 return 1;
}

static int clear_trace(void*context,int capsule,const float*start,const float*end,const float*mins,
 const float*maxs,int pass,uint32_t mask,c1mmp14Trace_t*out){
 Fixture*f=context;
 if(capsule!=1||pass!=2047||mask!=0x820011||mins[2]!=18||maxs[2]!=72)return 0;
 f->traces++;
 switch(f->act){
  case REENTER:{
   cod1ActorRouteGraphPlan_t nested;
   if(G_Cod1NodeGraphPlanActorPath(&f->session,19,&f->input,&f->services,&nested))return 0;
   f->nested++;break;
  }
  case TIME_MOVES:level.time+=50;break;
  case FRAME_MOVES:level.framenum++;break;
  case RETIRE:session_node_graph_retire(&f->session);break;
  case REFUSE:return 0;
  case TOUCH_REQUEST:f->input.request.goal[0]=82;break;
  case CHANGE_SERVICES:f->services.trace=NULL;break;
  default:break;
 }
 memset(out,0,sizeof(*out));
 memcpy(out->end,end,sizeof(out->end));
 out->normal[2]=1;
 if(end[2]<start[2]){out->fraction=.25f;out->end[2]=start[2]-18;}
 else out->fraction=1;
 return 1;
}

static int construct(Fixture*f,uint64_t receipt){
 const C1DPNode nodes[4]={{0,2,2,{0,0,0}},{2,1,1,{120,0,0}},{3,1,1,{40,20,0}},{4,1,1,{80,0,0}}};
 const unsigned target[5]={1,2,3,3,0};
 const float cost[5]={1,10,1,10,1};
 C1DPGraphCandidate*g=calloc(1,sizeof(*g));
 if(!g)return 0;
 cod1GraphStaged=g;
 cod1GraphPrepared=calloc(1,sizeof(*cod1GraphPrepared));
 if(!cod1GraphPrepared)return 0;
 cod1GraphPrepared->registryEpoch=23;
 cod1GraphPrepared->sessionId=19;
 g->count=4;g->linkCount=5;
 g->records=calloc(g->count,116);
 g->nodes=malloc(sizeof(nodes));
 g->links=calloc(g->linkCount,sizeof(*g->links));
 g->blockRecords=calloc(C1NS_POOL_COUNT,sizeof(*g->blockRecords));
 if(!g->records||!g->nodes||!g->links||!g->blockRecords)return 0;
 if(!C1NS_PoolInit(g->blockRecords,C1NS_POOL_COUNT))return 0;
 memcpy(g->nodes,nodes,sizeof(nodes));
 for(unsigned i=0;i<4;i++){
  unsigned char*record=g->records+i*116;
  C1PFSetWord(record,0x24,1);
  memcpy(record+0x38,nodes[i].origin,12);
 }
 for(unsigned i=0;i<5;i++){
  g->links[i].target=(uint16_t)target[i];
  memcpy(&g->links[i].payload[1],cost+i,4);
 }
 g->tree=C1NTreeBuild(g->records,4*116,4);
 if(!g->tree)return 0;
 cod1GraphResource=cod1NodeResource=(cod1NavigationResource_t){.incarnation=77,.length=256};
 cod1GraphReceipt=receipt;cod1GraphWorld=7;cod1GraphCancelled=0;
 pathOwner=(GscEntityRef){.epoch=42,.generation=11,.slot=0};
 currentSession=&f->session;
 f->session=(GscSession){.runtime=f,.node_script_phase=3,.connectpaths=1,.node_graph_id=19,
                         .node_graph_receipt=receipt,.node_graph_retire=Cod1GraphSessionRetire};
 f->session.view.state=GSC_SESSION_RUNNING;
 f->session.view.session_id=19;
 f->services=(cod1ActorRouteGraphServices_t){clear_sight,clear_trace,RawCurrent,f};
 return G_Cod1NodeGraphPublish(&f->session,19,receipt)&&
   G_Cod1NodeGraphPublishedInitialOwners(&f->session,19,receipt);
}

static void fresh(Fixture*f){
 f->input=(cod1ActorRouteGraphInput_t){.path={.nearestNode=-1},
  .request={.goal={80,0,0},.team=2,.now=level.time},.graphReceipt=f->session.node_graph_receipt};
 C1PFSetShort(f->input.path.words,0x38a,2047);
 C1PFSetFloat(f->input.path.words,0x3b0,32768);
 f->traces=f->sightings=0;f->act=NORMAL;
 f->services=(cod1ActorRouteGraphServices_t){clear_sight,clear_trace,RawCurrent,f};
}

static int plan(Fixture*f){return G_Cod1NodeGraphPlanActorPath(&f->session,19,&f->input,&f->services,&f->plan);}
static int chain(Fixture*f,unsigned via){
 CHECK(f->plan.result.action==C1PN_ACTOR_ROUTE_BUILT);
 CHECK(C1PFShort(f->plan.path.words,0x380)==3);
 CHECK(C1PFWord(f->plan.path.words,52)==via);
 return 0;
}

static int disconnect(Fixture*f){
 char error[128]={0};
 int ok;
 f->session.busy=1;
 ok=G_Cod1NodeGraphDisconnectPaths(&f->session,19,&pathOwner,level.time,error,sizeof(error),RawCurrent,f);
 f->session.busy=0;
 return ok;
}
static int connect(Fixture*f){
 char error[128]={0};
 int ok;
 f->session.busy=1;
 ok=G_Cod1NodeGraphConnectPaths(&f->session,19,&pathOwner,error,sizeof(error),RawCurrent,f);
 f->session.busy=0;
 return ok;
}

int main(void){
 Fixture f={0};
 cod1ActorRouteGraphPlan_t snapshot;
 const unsigned char*view;
 uint64_t stable;
 level.time=550;
 CHECK(construct(&f,31));
 CHECK(cod1GraphTopologyRevision==2&&!cod1RouteGraph.records&&worldEnds==2);
 fresh(&f);programChecks=resourceChecks=0;
 CHECK(plan(&f)&&!chain(&f,1)&&f.plan.graphReceipt==31&&f.plan.topologyRevision==2&&f.traces==2);
 CHECK(programChecks==2&&resourceChecks==4);
 view=cod1RouteGraph.records;
 CHECK(view&&f.plan.path.nearestNode==0&&f.plan.path.nearestValid);
 printf("ROUTE_OWNER initial_revision=%llu search_via=1 scope_checks=%u/%u traces=%u\n",
   (unsigned long long)f.plan.topologyRevision,programChecks,resourceChecks,f.traces);

 fresh(&f);
 CHECK(plan(&f)&&cod1RouteGraph.records==view&&!chain(&f,1));
 puts("ROUTE_OWNER same_revision_reuses_projection=1");

 snapshot=f.plan;
 CHECK(disconnect(&f)&&blockedQueries==5&&cod1GraphReceipt==31&&cod1GraphTopologyRevision==3&&!cod1RouteGraph.records);
 fresh(&f);f.input.path=snapshot.path;
 CHECK(plan(&f)&&f.plan.result.action==C1PN_ACTOR_ROUTE_RETAINED&&!cod1RouteGraph.records&&!f.sightings&&!f.traces);
 CHECK(f.plan.path.nearestNode==0&&!memcmp(&f.plan.path,&snapshot.path,sizeof(f.plan.path)));
 puts("ROUTE_OWNER retained_in_new_revision_has_zero_projection_and_trace=1");
 fresh(&f);
 CHECK(plan(&f)&&!chain(&f,2)&&f.plan.topologyRevision==3&&f.plan.graphReceipt==31);
 CHECK(cod1RouteGraph.nodes[0].active==1&&cod1RouteGraph.links[0].target==2);
 puts("ROUTE_OWNER disconnect_native_partition_changes_new_route=1");

 CHECK(connect(&f)&&cod1GraphTopologyRevision==4&&!cod1RouteGraph.records);
 fresh(&f);
 CHECK(plan(&f)&&!chain(&f,1));
 view=cod1RouteGraph.records;
 CHECK(connect(&f)&&cod1GraphTopologyRevision==4&&cod1RouteGraph.records==view);
 puts("ROUTE_OWNER connect_restores_path_and_empty_connect_retains_view=1");

 fresh(&f);f.input.path=f.plan.path;f.input.graphReceipt=30;snapshot=f.plan;
 CHECK(!plan(&f)&&!memcmp(&f.plan,&snapshot,sizeof(snapshot))&&!f.traces);
 puts("ROUTE_OWNER foreign_retained_path_refused_without_callback=1");
 fresh(&f);f.input.graphReceipt=30;f.input.path.nearestNode=2;f.input.path.nearestValid=1;
 CHECK(plan(&f)&&f.plan.path.nearestNode==0&&f.plan.result.startQueries==1);
 puts("ROUTE_OWNER foreign_cache_rebuilt_without_reusing_index=1");

 fresh(&f);f.act=REENTER;
 CHECK(plan(&f)&&!chain(&f,1)&&f.nested==f.traces&&f.traces==2&&!cod1GraphBusy);
 puts("ROUTE_OWNER reentry_refused_outer_plan_kept=1");
 fresh(&f);snapshot=f.plan;f.act=TIME_MOVES;
 CHECK(!plan(&f)&&!memcmp(&f.plan,&snapshot,sizeof(snapshot))&&cod1GraphPublished&&cod1RouteGraph.records==view);
 puts("ROUTE_OWNER new_clock_refused_without_retiring_graph=1");
 fresh(&f);f.act=FRAME_MOVES;
 CHECK(!plan(&f)&&!memcmp(&f.plan,&snapshot,sizeof(snapshot))&&cod1GraphPublished&&cod1RouteGraph.records==view);
 puts("ROUTE_OWNER same_time_new_frame_refused_without_retiring_graph=1");
 fresh(&f);f.act=REFUSE;
 CHECK(!plan(&f)&&!memcmp(&f.plan,&snapshot,sizeof(snapshot))&&cod1GraphPublished&&cod1RouteGraph.records==view);
 puts("ROUTE_OWNER trace_refusal_preserves_published_projection=1");
 fresh(&f);f.act=TOUCH_REQUEST;
 CHECK(!plan(&f)&&!memcmp(&f.plan,&snapshot,sizeof(snapshot))&&cod1GraphPublished&&f.input.request.goal[0]==82);
 puts("ROUTE_OWNER changed_borrowed_request_refused_at_publish=1");
 fresh(&f);f.act=CHANGE_SERVICES;
 CHECK(!plan(&f)&&!memcmp(&f.plan,&snapshot,sizeof(snapshot))&&cod1GraphPublished);
 puts("ROUTE_OWNER changed_service_identity_refused=1");

 fresh(&f);stable=cod1GraphTopologyRevision;cod1GraphTopologyRevision=UINT64_MAX;blockedQueries=0;
 CHECK(!disconnect(&f)&&!blockedQueries&&cod1RouteGraph.records==view);
 cod1GraphTopologyRevision=stable;
 puts("ROUTE_OWNER overflow_refuses_before_mutation=1");
 fresh(&f);f.act=RETIRE;
 CHECK(!plan(&f)&&!memcmp(&f.plan,&snapshot,sizeof(snapshot))&&!cod1GraphPublished&&!cod1RouteGraph.records);
 CHECK(!cod1GraphBusy&&!cod1RouteGraphPin&&!f.session.node_graph_pin&&retireCalls==1);
 puts("ROUTE_OWNER session_retirement_consumes_view_after_callback=1");

 CHECK(construct(&f,32));
 fresh(&f);
 CHECK(plan(&f)&&!chain(&f,1)&&f.plan.graphReceipt==32&&f.plan.topologyRevision==2);
 puts("ROUTE_OWNER new_map_gets_distinct_receipt_and_fresh_revision=1");
 fresh(&f);snapshot=f.plan;resourceAvailable=0;
 CHECK(!plan(&f)&&!memcmp(&f.plan,&snapshot,sizeof(snapshot))&&!cod1GraphPublished&&!f.traces);
 CHECK(!cod1GraphBusy&&!cod1RouteGraphPin&&!cod1RouteGraph.records&&!f.session.node_graph_pin);
 puts("ROUTE_OWNER resource_refusal_retires_graph_before_route=1");

 puts("PASS navigation graph owner cases=17");
 return 0;
}
