#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "g_cod1_actor.h"
#include "g_cod1_navigation_route.h"
#include <stdio.h>

#define CHECK(condition) do { if(!(condition)){ \
 fprintf(stderr,"actor_route_owner:%d: %s\n",__LINE__,#condition);return 1; } } while(0)

gentity_t g_entities[MAX_GENTITIES];
gclient_t g_clients[MAX_CLIENTS];
level_locals_t level;
vmCvar_t g_gametype;
static qboolean g_cod1MapEntities;
static uint64_t cod1EntityEpoch;
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static unsigned char cod1EntityRetired[MAX_GENTITIES];
static int cod1EntityReady,cod1EntityActive;
static int ActorGoalBuffers(const void*,size_t,void*,size_t,char*,size_t);
#include "actor_route_owner_bodies.inc"

static int ActorGoalBuffers(const void*p,size_t n,void*out,size_t bytes,char*error,size_t size){
 (void)error;(void)size;
 return !ActorOverlap(p,n,out,bytes)&&!ActorPathOutputPrivate(p,n)&&!ActorPathOutputPrivate(out,bytes);
}

static const GscEntityRef actor={5,MAX_CLIENTS+13,11},parent={5,MAX_CLIENTS+14,21};
static C1PNGraph graph;
static unsigned char records[4][116];
static const C1PSNode nodes[4]={{0,2,{0,0,0}},{2,1,{120,0,0}},{3,1,{40,20,0}},{4,1,{80,0,0}}};
static const C1PSLink links[5]={{1,{0},1},{2,{0},10},{3,{0},1},{3,{0},10},{0,{0},1}};
static cod1ActorRouteRequest_t request;
static C1PNActorRouteResult result,empty;
static unsigned traces,sights,calls,nested;
static enum {NORMAL,REPLACE_ENTITY,MUTATE_WORDS,MUTATE_CACHE,NESTED,MUTATE_PLANE} mode;

static int physical_current(void*context){return context==&request;}

static void set_entity(const GscEntityRef*ref){
    gentity_t*e=g_entities+ref->slot;
    e->inuse=qtrue;e->s.number=(int)ref->slot;
    e->r.linked=qtrue;
    cod1EntityGeneration[ref->slot]=ref->generation;
}
static void reset(void){
    memset(g_entities,0,sizeof(g_entities));memset(&level,0,sizeof(level));
    memset(cod1Actors,0,sizeof(cod1Actors));memset(cod1Sentients,0,sizeof(cod1Sentients));
    memset(cod1ActorByEntity,0,sizeof(cod1ActorByEntity));memset(cod1SentientByEntity,0,sizeof(cod1SentientByEntity));
    memset(cod1EntityRetired,0,sizeof(cod1EntityRetired));
    memset(cod1EntityLinks,0,sizeof(cod1EntityLinks));memset(cod1EntityLinkParents,0,sizeof(cod1EntityLinkParents));
    cod1EntityReady=cod1EntityActive=1;cod1EntityEpoch=actor.epoch;
    g_cod1MapEntities=qtrue;g_gametype.integer=GT_SINGLE_PLAYER;
    level.num_entities=parent.slot+1;level.time=550;level.previousTime=500;level.framenum=7;
    set_entity(&actor);set_entity(&parent);
    cod1Actors[0].owner=actor;cod1Actors[0].serial=101;cod1Actors[0].sentientIndex=0;
    cod1Actors[0].nativeDataInitialized=1;cod1ActorByEntity[actor.slot]=1;
    cod1Sentients[0].owner=actor;cod1Sentients[0].serial=101;cod1Sentients[0].kind=COD1_ACTOR_LEASE_ACTOR;
    cod1Sentients[0].defaults.team=2;cod1SentientByEntity[actor.slot]=1;
    C1PFSetShort((unsigned char*)cod1Actors[0].defaults.pathWords,0x38a,2047);
    C1PFSetFloat((unsigned char*)cod1Actors[0].defaults.pathWords,0x3b0,32768);
    request=(cod1ActorRouteRequest_t){.actor=actor,.goal={80,0,0},.time=550};
    result=empty;
    traces=sights=calls=nested=0;mode=NORMAL;
}

int trap_Cod1PathWorldSight(const cod1SpatialTraceQuery_t*q,int*blocked){
 if(q->passEntity[0]!=ENTITYNUM_NONE||q->passEntity[1]!=ENTITYNUM_NONE||
    q->contentsMask!=0x820011||q->mins[2]!=17||q->maxs[2]!=72)return COD1_SPATIAL_INVALID;
 sights++;
 *blocked=q->start[0]<0||q->end[0]!=80?-1:0;
 return COD1_SPATIAL_OK;
}

int trap_Cod1SpatialCapsuleTrace(const cod1SpatialTraceQuery_t*q,trace_t*out){
 if(q->passEntity[0]!=ENTITYNUM_NONE||q->passEntity[1]!=ENTITYNUM_NONE||
    q->contentsMask!=0x820011||q->mins[2]!=18||q->maxs[2]!=72)return COD1_SPATIAL_INVALID;
 traces++;
 if(mode==REPLACE_ENTITY){
    cod1EntityGeneration[actor.slot]++;
    cod1Actors[0].owner.generation++;
    cod1Sentients[0].owner.generation++;
    cod1Actors[0].pathPlanning=42;
 }
 memset(out,0,sizeof(*out));
 memcpy(out->endpos,q->end,12);out->plane.normal[2]=1;
 out->entityNum=ENTITYNUM_WORLD;
 if(q->end[2]<q->start[2]){out->fraction=.25f;out->endpos[2]=q->start[2]-18;}
 else out->fraction=1;
 return COD1_SPATIAL_OK;
}

static int bound_sight(void*opaque,const float*a,const float*mins,const float*maxs,const float*b,
 unsigned pass,unsigned pass2,unsigned mask,int*blocked){
 const cod1ActorRouteGraphServices_t*s=opaque;
 return s->current(s->context)&&s->sight(s->context,a,mins,maxs,b,pass,pass2,mask,blocked)&&s->current(s->context);
}
static int bound_trace(void*opaque,int capsule,const float*a,const float*b,
 const float*mins,const float*maxs,int pass,uint32_t mask,c1mmp14Trace_t*out){
 const cod1ActorRouteGraphServices_t*s=opaque;
 return s->current(s->context)&&s->trace(s->context,capsule,a,b,mins,maxs,pass,mask,out)&&s->current(s->context);
}

int G_Cod1NodeGraphPlanActorPath(GscSession*s,uint64_t id,const cod1ActorRouteGraphInput_t*input,
 const cod1ActorRouteGraphServices_t*services,cod1ActorRouteGraphPlan_t*out){
 cod1ActorRouteGraphInput_t copy=*input;
 cod1ActorRouteGraphServices_t binding=*services;

 (void)s;
 if(id!=9||!binding.current(binding.context))return 0;
 calls++;
 if(mode==NESTED){
    C1PNActorRouteResult ignored;
    if(G_Cod1ActorRoutePublish(s,id,&request,physical_current,&request,&ignored))return 0;
    nested++;
 }
 if(input->graphReceipt!=71){
    if(!input->request.tagLinked&&C1PFShort(input->path.words,0x380)>0)return 0;
    copy.path.nearestNode=-1;copy.path.nearestFallback=copy.path.nearestValid=0;
 }
 if(!C1PNActorRoute(&out->path,&out->result,&copy.path,&graph,&copy.request,bound_sight,bound_trace,NULL,&binding)||
    !binding.current(binding.context))return 0;
 if(mode==MUTATE_WORDS)cod1Actors[0].defaults.pathWords[16]=321;
 if(mode==MUTATE_CACHE)cod1Sentients[0].observation58=7;
 if(mode==MUTATE_PLANE)cod1Actors[0].suppressionPlanes[1].since=556;
 out->graphReceipt=71;out->topologyRevision=2;
 return 1;
}

static int run(void){return G_Cod1ActorRoutePublish(NULL,9,&request,physical_current,&request,&result);}
static int count(void){return C1PFShort((unsigned char*)cod1Actors[0].defaults.pathWords,0x380);}
static unsigned via(void){return C1PFWord((unsigned char*)cod1Actors[0].defaults.pathWords,52);}

int main(void){
 static unsigned char snapshot[C1PF_BYTES];
 for(unsigned i=0;i<4;i++){
    C1PFSetShort(records[i],0x20,nodes[i].active);C1PFSetWord(records[i],0x24,1);
    memcpy(records[i]+0x38,nodes[i].origin,12);
 }
 graph=(C1PNGraph){&records[0][0],4,C1NTreeBuild(&records[0][0],sizeof(records),4),nodes,links,5};
 CHECK(graph.tree!=NULL);
 reset();
 CHECK(run()&&count()==3&&via()==1&&calls==1&&!cod1Actors[0].pathPlanning&&traces==2);
 CHECK(cod1Actors[0].pathGraphReceipt==71&&cod1Sentients[0].nearestGraphReceipt==71&&
       cod1Sentients[0].observation54==1&&cod1Sentients[0].observation58==1);
 puts("ACTOR_STORAGE route_commit_path_and_nearest_index_zero=1");
 memcpy(snapshot,cod1Actors[0].defaults.pathWords,sizeof(snapshot));sights=traces=0;
 CHECK(run()&&result.action==C1PN_ACTOR_ROUTE_RETAINED&&!sights&&!traces&&
       !memcmp(snapshot,cod1Actors[0].defaults.pathWords,sizeof(snapshot)));
 puts("ACTOR_STORAGE retained_path_preserves_both_owners=1");

 cod1Sentients[0].nearestGraphReceipt=70;cod1Sentients[0].observation54=3;
 request.goal[2]=.04f;
 CHECK(run()&&result.startQueries==1&&cod1Sentients[0].observation54==1);
 puts("ACTOR_STORAGE distinct_actor_and_sentient_graph_lifetimes=1");
 cod1Actors[0].pathGraphReceipt=70;sights=traces=0;result=empty;
 CHECK(!run()&&count()==3&&!sights&&!traces&&!memcmp(&result,&empty,sizeof(result)));
 puts("ACTOR_STORAGE foreign_retained_path_refused_without_write=1");

 reset();
 cod1Actors[0].suppressionPlanes[2]=(Cod1ActorSuppressionPlane){.since=400,.source=parent,.normal={1,0},.limit=80};
 CHECK(run()&&count()==3&&via()==2);
 puts("ACTOR_STORAGE stored_actor_plane_selects_constrained_route=1");
 cod1EntityLinks[actor.slot].owner=actor;
 cod1EntityLinks[actor.slot].parent=parent;
 cod1EntityLinkParents[parent.slot]=parent;
 sights=traces=0;
 CHECK(run()&&result.action==C1PN_ACTOR_ROUTE_LINKED_CLEAR&&!count()&&!sights&&!traces&&
       cod1Sentients[0].observation54==1);
 puts("ACTOR_STORAGE structural_attachment_clears_path_without_releasing_nearest=1");

 reset();g_entities[actor.slot].tagParent=g_entities+parent.slot;
 CHECK(!run()&&!calls&&!count());
 puts("ACTOR_STORAGE foreign_legacy_attachment_refused=1");
 reset();mode=REPLACE_ENTITY;
 CHECK(!run()&&!count()&&cod1Actors[0].pathPlanning==42&&!memcmp(&result,&empty,sizeof(result)));
 puts("ACTOR_STORAGE new_generation_not_written_or_released=1");
 reset();mode=MUTATE_WORDS;
 CHECK(!run()&&!count()&&cod1Actors[0].defaults.pathWords[16]==321&&!cod1Actors[0].pathPlanning);
 puts("ACTOR_STORAGE changed_native_path_bytes_preserved=1");
 reset();mode=MUTATE_CACHE;
 CHECK(!run()&&!count()&&cod1Sentients[0].observation58==7&&!cod1Actors[0].pathPlanning);
 puts("ACTOR_STORAGE changed_sentient_cache_preserved=1");
 reset();mode=MUTATE_PLANE;
 CHECK(!run()&&!count()&&cod1Actors[0].suppressionPlanes[1].since==556&&!cod1Actors[0].pathPlanning);
 puts("ACTOR_STORAGE changed_actor_plane_preserved=1");
 reset();mode=NESTED;
 CHECK(run()&&count()==3&&nested==1&&calls==1&&!cod1Actors[0].pathPlanning);
 puts("ACTOR_STORAGE nested_same_actor_refused_outer_plan_kept=1");
 C1NTreeFree((C1NTree*)graph.tree);
 puts("PASS native actor route storage cases=12");
 return 0;
}
