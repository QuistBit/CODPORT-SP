"""Differential GAME route publication with real path kernels and bounded graph services."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
SRC = ROOT / "src/game"


def source():
    def read(name):
        p = GAME / name
        return (p if p.is_file() else SRC / name).read_text(encoding="utf-8")

    def part(text, start, end):
        pos = text.index(start)
        return text[pos:text.index(end, pos)]

    def routine(text, start):
        return part(text, start, "\n}") + "\n}\n"

    def record(text, end):
        stop = text.index("} " + end + ";")
        return text[text.rindex("typedef struct {", 0, stop):text.index(";", stop) + 1]

    registry = read("gsc_host/g_cod1_actor_registry.inc")
    links = read("gsc_host/g_cod1_entity_links.inc")
    goals = read("gsc_host/g_cod1_actor_goal.inc")
    host = read("gsc_host/g_cod1_entity_host.c")
    stage = read("g_cod1_node_graph_stage.inc")
    route = read("gsc_host/g_cod1_actor_route.inc")
    path = read("gsc_host/g_cod1_actor_path_contents.inc")
    api = read("g_cod1_navigation_route.h")
    pieces = {
        "PLANE": record(registry, "Cod1ActorSuppressionPlane").replace("vec2_t normal;", "float normal[2];"),
        "API": part(api, "typedef struct {", "int G_Cod1NodeGraphPlanActorPath(") + record(api, "cod1ActorRouteRequest_t"),
        "POSITION": record(read("g_cod1_node_host.h"), "C1SentientPosition"),
        "LEASE": (routine(host, "int G_Cod1EntitySameAllocation( const") +
                  "".join(routine(registry, "static int " + n + "(") for n in
                          ("ActorRefEqual", "ActorLeaseRecordsValid", "ActorLeaseValid", "ActorArguments"))),
        "LINK": part(links, "typedef struct {GscEntityRef owner,parent;", "/* Owned by the same edge"),
        "LINKS": part(links, "static int EntityLinkSame(", "static int ScriptMotionParent("),
        "OVERLAP": routine(registry, "static inline int ActorOverlap("),
        "PATH": part(path, "static int ActorPathOutputPrivate(", "int G_Cod1ActorPathRetired("),
        "BUFFERS": part(goals, "static int ActorGoalPrivate(", "static int ActorClockLease("),
        "GRAPH": (record(stage, "Cod1ActorRouteGraphCall") +
                  part(stage, "static int Cod1ActorRouteServicesMatch(", "extern uint64_t G_Cod1PositionGoalGraph(")),
        "CHECKS": part(route, "typedef struct {", "static void ActorRouteQuery("),
        "PUBLISH": route[route.index("static int ActorRoutePublishBody("):],
    }
    text = FIXTURE
    for name, value in pieces.items():
        text = text.replace("@" + name + "@", value)
    return text


FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "bg_cod1_path_search.h"
#include "bg_cod1_path_navigation.h"
#include "bg_cod1_actor_path_step14.h"

enum {MAX_GENTITIES=8, COD1_ACTOR_CAPACITY=2, COD1_SENTIENT_CAPACITY=3, COD1_ACTOR_NO_INDEX=99,
      COD1_ACTOR_LEASE_PLAYER=1, COD1_ACTOR_LEASE_ACTOR=2, SLOT=5, PARENT=6};
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity;uint64_t serial;unsigned actorIndex,sentientIndex,kind;} cod1ActorLease_t;
typedef struct {cod1ActorLease_t lease;uint32_t flags,contents;int linked;} cod1ActorPathView_t;
@PLANE@
@LINK@
@API@
@POSITION@
typedef struct {
 GscEntityRef owner;uint64_t serial,pathGraphReceipt,goalGraphReceipt;unsigned sentientIndex;
 int activation,nativeDataInitialized,pathPlanning;
 struct {struct {uint32_t nativeEntityFlags,nativeContents;}entity;}nativeData;
 struct {int linked;}spatial;
 struct {int cell0774;unsigned char pathWords[C1PF_BYTES];}defaults;
 Cod1ActorSuppressionPlane suppressionPlanes[4];
}cod1ActorRecord_t;
typedef struct {
 GscEntityRef owner,enemy;uint64_t serial,nearestGraphReceipt;
 unsigned actorIndex,kind,observation54;
 unsigned char observation58,observation59;
 int activation,enemyKnown;
 struct {unsigned team;}defaults;
}cod1SentientRecord_t;
typedef struct {
 int inuse,tagParent,tagName;
 struct {int number;}s;
 struct {float currentOrigin[3];}r;
}gentity_t;
static struct {int time,previousTime,framenum,spawning,restarted,num_entities;} level;
static gentity_t g_entities[MAX_GENTITIES];
static int g_clients[1];
static int cod1EntityActive=1,cod1EntityReady=1,cod1EntityLinkBusy,cod1ActorGoalBusy,cod1ActorGoalCancelled;
static uint64_t cod1EntityEpoch=17;
static unsigned cod1EntityRetired[MAX_GENTITIES],cod1EntityGeneration[MAX_GENTITIES];
static cod1ActorRecord_t cod1Actors[COD1_ACTOR_CAPACITY];
static cod1SentientRecord_t cod1Sentients[COD1_SENTIENT_CAPACITY];
static unsigned cod1ActorByEntity[MAX_GENTITIES],cod1SentientByEntity[MAX_GENTITIES];
static C1EntityLink cod1EntityLinks[MAX_GENTITIES];
static GscEntityRef cod1EntityLinkParents[MAX_GENTITIES];
static int ActorMapAvailable(void){return cod1EntityReady;}
@OVERLAP@
@LEASE@
@LINKS@
@PATH@
typedef int GscActorGoalHost;
static GscActorGoalHost goalHost;
#define G_Cod1ActorGoalHost() (&goalHost)
static int aliases,emptyAliases;
static char protectedStorage[2048];
static const void *extraOwner;
static size_t extraBytes;
static int G_Cod1EntityStorageProtected(const void *p,size_t n){
 if(n)++aliases;else ++emptyAliases;
 return ActorOverlap(p,n,protectedStorage,sizeof(protectedStorage))||ActorOverlap(p,n,extraOwner,extraBytes);
}
@BUFFERS@
static int PriorGoalBuffers(const void *p,size_t n,void *out,size_t bytes,char *error,size_t size){
 return !ActorGoalPrivate(p,n)&&!ActorGoalPrivate(out,bytes)&&!ActorGoalPrivate(error,size)&&
    !ActorOverlap(p,n,out,bytes)&&ActorArguments(p,n,out,bytes,error,size);
}
static void BatchProof(void){
 char *block=malloc(3*65536);
 assert(block);
 char *s=block+(65536-((uintptr_t)block&65535))%65536;
 memset(s,61,512);
 /* Control an extra live range while keeping the real overlap predicate. */
 aliases=0;
 assert(ActorGoalBuffers(s+12,8,s+32,8,s+64,32)&&aliases==1);
 /* Two immutable inputs may be unaligned, nested or identical. */
 assert(ActorGoalRanges(s+12,8,s+15,4,NULL,0));
 assert(ActorGoalRanges(s+12,8,s+12,8,NULL,0));
 assert(ActorGoalRanges(s+32,8,s+12,8,s+64,32));
 assert(!ActorGoalRanges(NULL,4,s+12,8,NULL,0));
 assert(!ActorGoalRanges(s+12,8,NULL,2,NULL,0));
 assert(!ActorGoalRanges(s+12,8,(const void*)(UINTPTR_MAX-3),4,NULL,0));
 assert(!ActorGoalRanges((const void*)(UINTPTR_MAX-2),4,s+30,4,NULL,0));
 assert(ActorGoalRanges(s+65532,4,s+65535,1,NULL,0));
 aliases=0;
 assert(ActorGoalRanges(s+65532,4,s+65536,1,NULL,0)&&aliases==2);
 extraOwner=s+65535;extraBytes=1;
 assert(!ActorGoalRanges(s+65532,4,s+65536,1,NULL,0));
 assert(ActorGoalRanges(s+65532,3,s+65536,1,NULL,0));
 extraOwner=s+24;extraBytes=1;aliases=0;
 assert(ActorGoalBuffers(s+12,8,s+32,8,s+64,32)&&aliases==4);
 extraOwner=s+32;
 assert(!ActorGoalBuffers(s+12,8,s+32,8,s+64,32));
 extraOwner=s+24;
 assert(ActorGoalBuffers(s+12,8,s+32,8,s+64,32));
 assert(!ActorGoalBuffers(s+12,8,s+13,1,s+64,32));
 assert(!ActorGoalBuffers(s+12,8,s+32,8,s+18,1));
 assert(!ActorGoalBuffers(s+12,8,s+32,8,s+37,8));
 assert(!ActorGoalBuffers(s+12,8,NULL,1,s+64,32));
 assert(!ActorGoalBuffers(s+12,8,(void *)(UINTPTR_MAX-1),2,NULL,0));
 assert(!ActorGoalBuffers(s+12,8,s+32,8,(char *)UINTPTR_MAX,1));
 for(unsigned owner=0;owner<100;owner++){
  extraOwner=s+owner;
  for(unsigned width=1;width<=17;width+=8){
   extraBytes=width;
   for(unsigned mode=0;mode<8;mode++)for(unsigned j=0;j<4;j++){
    char *a=s+12,*b=s+19+j,*c=s+27+j;
    size_t an=(mode&1)?8:0,bn=(mode&2)?8:0,cn=(mode&4)?68:0;
    int paired=PriorGoalBuffers(a,an,NULL,0,NULL,0)&&PriorGoalBuffers(b,bn,NULL,0,NULL,0);
    assert(paired==ActorGoalRanges(a,an,b,bn,NULL,0));
    assert(paired==ActorGoalRanges(b,bn,a,an,NULL,0));
    int expected=PriorGoalBuffers(a,an,b,bn,c,cn);
    assert(expected==ActorGoalBuffers(a,an,b,bn,c,cn));
    assert(PriorGoalBuffers(c,cn,a,an,b,bn)==ActorGoalBuffers(c,cn,a,an,b,bn));
   }
  }
 }
 extraOwner=NULL;extraBytes=0;
 for(unsigned i=0;i<512;i++)assert(s[i]==61);
 assert(!emptyAliases);
 free(block);
 aliases=0;
}
@CHECKS@

/* Only the session pin and unrelated service owners are synthetic.
 * Keep the graph's before/after checks, real nearest search and path kernel. */
typedef struct {int active;}GscSession;
typedef struct {uint64_t receipt,revision;}Cod1RouteGraphPin;
static GscSession session={1};
static int cod1GraphCancelled,cod1GraphPublished=1,graphBusy,started,ended,borrowed,sights;
static uint64_t cod1GraphReceipt=41,cod1GraphTopologyRevision=51;
static C1PNGraph graph;
static int Cod1GraphTargetPrivate(const void *p,size_t n){return ActorOverlap(p,n,&graph,sizeof(graph));}
#define Cod1NodeOverlap ActorOverlap
static int gsc_session_spawn_entry_storage_separate(const GscSession *s,const void*p,size_t n){
 return s==&session&&s->active&&!ActorOverlap(p,n,s,sizeof(*s));
}
static int Cod1RouteGraphBegin(GscSession*s,uint64_t id,int now,Cod1RouteGraphPin*p){
 ++started;
 if(s!=&session||id!=11||now!=level.time||graphBusy)return 0;
 p->receipt=cod1GraphReceipt;p->revision=cod1GraphTopologyRevision;graphBusy=1;return 1;
}
static int Cod1RouteGraphClockCurrent(const Cod1RouteGraphPin*p){
 return p->receipt==cod1GraphReceipt&&p->revision==cod1GraphTopologyRevision;
}
static int Cod1RouteGraphPinCurrent(const Cod1RouteGraphPin*p){
 return graphBusy&&Cod1RouteGraphClockCurrent(p)&&!cod1GraphCancelled;
}
static int Cod1RouteGraphEnd(Cod1RouteGraphPin*p){
 int valid=Cod1RouteGraphPinCurrent(p);assert(graphBusy);graphBusy=0;++ended;return valid;
}
static const C1PNGraph *Cod1RouteGraphView(void){++borrowed;return &graph;}
@GRAPH@
static int ActorEnemyEndpoint(const cod1ActorLease_t*l,C1SentientPosition*p){
 if(!l||l->serial!=71||l->sentientIndex!=3)return 0;
 memset(p,0,sizeof(*p));p->graph=41;p->slot=2;p->valid=1;p->origin[0]=14;
 return 1;
}
static int ActorRouteSight(void*opaque,const float*a,const float*mins,const float*maxs,const float*b,
                           unsigned pass,unsigned skip,unsigned mask,int*hit){
 assert(opaque&&a&&mins&&maxs&&b&&pass==2047&&skip==2047&&mask==0x820011);
 *hit=0;++sights;return 1;
}
static int ActorRouteTrace(void*p,int cap,const float*a,const float*b,const float*lo,const float*hi,
                           int pass,uint32_t mask,c1mmp14Trace_t*t){abort();return 0;}
@PUBLISH@

static cod1ActorRouteRequest_t request;
static cod1ActorRecord_t *const actor=cod1Actors+1;
static cod1SentientRecord_t *const sentient=cod1Sentients+2;
static int checks,edit,when,offset;
static void setup(int scenario){
 memset(cod1Actors,0,sizeof(cod1Actors));memset(cod1Sentients,0,sizeof(cod1Sentients));
 memset(g_entities,0,sizeof(g_entities));memset(cod1EntityLinks,0,sizeof(cod1EntityLinks));
 memset(cod1EntityLinkParents,0,sizeof(cod1EntityLinkParents));memset(&request,0,sizeof(request));
 level.num_entities=MAX_GENTITIES;level.framenum=7;level.time=350;level.previousTime=300;
 level.spawning=level.restarted=cod1EntityRetired[SLOT]=cod1EntityLinkBusy=0;
 cod1GraphReceipt=41;cod1GraphTopologyRevision=51;cod1GraphCancelled=0;cod1GraphPublished=1;
 cod1EntityReady=1;cod1EntityGeneration[SLOT]=29;cod1EntityGeneration[PARENT]=8;
 g_entities[SLOT].inuse=g_entities[PARENT].inuse=1;
 g_entities[SLOT].s.number=SLOT;g_entities[PARENT].s.number=PARENT;
 actor->owner=sentient->owner=request.actor=(GscEntityRef){17,SLOT,29};
 actor->serial=sentient->serial=37;actor->sentientIndex=2;sentient->actorIndex=1;
 actor->nativeDataInitialized=1;sentient->kind=COD1_ACTOR_LEASE_ACTOR;sentient->defaults.team=1;
 cod1ActorByEntity[SLOT]=2;cod1SentientByEntity[SLOT]=3;
 actor->pathGraphReceipt=sentient->nearestGraphReceipt=41;sentient->observation54=1;
 actor->defaults.cell0774=297;request.time=350;request.allowTraverse=1;request.moveAllowanceSquared=25;
 C1PFSetShort(actor->defaults.pathWords,0x380,2);C1PFSetShort(actor->defaults.pathWords,0x382,2);
 C1PFSetFloat(actor->defaults.pathWords,0x38c,10.f);request.goal[0]=14;
 if(scenario==1){
  cod1EntityLinks[SLOT].owner=request.actor;
  cod1EntityLinks[SLOT].parent=cod1EntityLinkParents[PARENT]=(GscEntityRef){17,PARENT,8};
 }
 if(scenario==2){
  memset(actor->defaults.pathWords,0,C1PF_BYTES);
  actor->pathGraphReceipt=0;request.goal[0]=900;
 }
 checks=aliases=emptyAliases=started=ended=borrowed=sights=edit=when=0;
 assert(!graphBusy);
}
static int current(void *ctx){
 assert(ctx==&checks&&actor->pathPlanning);
 if(++checks!=when)return 1;
 switch(edit){
 case 1:return 0;
 case 2:actor->serial++;break;
 case 3:sentient->serial++;break;
 case 4:cod1EntityRetired[SLOT]=1;break;
 case 5:cod1EntityGeneration[SLOT]++;break;
 case 6:level.framenum++;break;
 case 7:level.previousTime++;break;
 case 8:level.time++;break;
 case 9:cod1EntityLinkBusy=1;break;
 case 10:cod1GraphTopologyRevision++;break;
 case 11:cod1GraphReceipt++;break;
 case 12:cod1GraphCancelled=1;break;
 case 13:cod1GraphPublished=0;break;
 case 14:g_entities[SLOT].r.currentOrigin[2]=5;break;
 case 15:actor->suppressionPlanes[3].source.generation++;break;
 case 16:actor->pathGraphReceipt++;break;
 case 17:sentient->nearestGraphReceipt++;break;
 case 18:sentient->observation59=1;break;
 case 19:actor->defaults.cell0774++;break;
 case 20:actor->defaults.pathWords[offset]^=0x40;break;
 case 21:request.goal[2]=8;break;
 case 22:cod1EntityGeneration[PARENT]++;break;
 case 23:cod1EntityLinkParents[PARENT].generation++;break;
 case 24:level.restarted=1;break;
 case 25:cod1SentientByEntity[SLOT]=0;break;
 case 26:cod1ActorByEntity[SLOT]=0;break;
 case 27:sentient->defaults.team++;break;
 case 28:actor->nativeDataInitialized=0;break;
 case 29:actor->pathPlanning=0;break;
 case 30:cod1EntityReady=0;break;
 case 31:++sentient->enemy.generation;break;
 case 32:++actor->goalGraphReceipt;break;
 default:abort();
 }
 return 1;
}
typedef struct {
 cod1ActorRecord_t a;
 cod1SentientRecord_t s;
 int count,opens,closes,reads,traces;
} Observation;
static void observe(int local,int scenario,int mutation,int point,Observation *snap){
 C1PNActorRouteResult out,before;
 int ok;
 setup(scenario);edit=mutation;when=point;
 memset(&out,0x55,sizeof(out));memcpy(&before,&out,sizeof(before));
 ok=local?ActorRoutePublishValue(&session,11,request,current,&checks):
          G_Cod1ActorRoutePublish(&session,11,&request,current,&checks,&out);
 assert(ok==!edit&&!graphBusy&&started==1&&ended==1);
 assert(aliases==(local?1:3)&&emptyAliases==0);
 if(local||!ok)assert(!memcmp(&before,&out,sizeof(out)));
 if(!edit){
  assert(!actor->pathPlanning);
  if(scenario==0){
   assert(!borrowed&&!sights&&checks==3&&actor->pathGraphReceipt==41&&actor->defaults.cell0774==297);
   assert(local||out.action==C1PN_ACTOR_ROUTE_RETAINED);
  }else if(scenario==1){
   assert(!borrowed&&!sights&&checks==3&&!actor->pathGraphReceipt&&!actor->defaults.cell0774);
   assert(local||out.action==C1PN_ACTOR_ROUTE_LINKED_CLEAR);
   assert(C1PFShort(actor->defaults.pathWords,0x380)==0);
  }else{
   assert(borrowed==1&&checks>=4&&sentient->observation58);
   assert(local||out.startQueries==1);
  }
 }else{
  assert(checks>=point);
  if(edit==2||edit==3||edit==4||edit==5||edit==25||edit==26||edit==30)
   assert(actor->pathPlanning); /* stale lease must not clear a replacement */
 }
 memset(snap,0,sizeof(*snap));
 memcpy(&snap->a,actor,sizeof(*actor));memcpy(&snap->s,sentient,sizeof(*sentient));
 snap->count=checks;snap->opens=started;snap->closes=ended;snap->reads=borrowed;snap->traces=sights;
}
static void compare(int scenario,int mutation,int point){
 Observation a,b;
 observe(0,scenario,mutation,point,&a);observe(1,scenario,mutation,point,&b);
 assert(!memcmp(&a,&b,sizeof(a)));
}
typedef struct {int mode,calls,reads,action;} Extension;
static int extendCurrent(void*p){
 Extension*c=p;
 /* The final service check runs after the graph has been released. */
 assert(graphBusy||c->reads>2);c->reads++;
 if(c->mode==8&&c->reads==2)++cod1GraphTopologyRevision;
 return !(c->mode==9&&c->reads==3);
}
static int extendTrace(void*p,int cap,const float*a,const float*b,const float*lo,const float*hi,
                       int pass,uint32_t mask,c1mmp14Trace_t*t){
 assert(cap==1&&pass==2047);
 memset(t,0,sizeof(*t));t->fraction=1;memcpy(t->end,b,12);
 if(a[2]!=b[2]){
  assert(a[2]-b[2]==72);t->fraction=.25f;t->normal[2]=1;t->end[2]=a[2]-18;
 }
 return 1;
}
static int extendPath(void*ctx,const unsigned char*p,const float*pos,unsigned char*out){
 Extension*c=ctx;
 cod1ActorRouteGraphInput_t in={0};
 cod1ActorRouteGraphServices_t services={ActorRouteSight,extendTrace,extendCurrent,c};
 cod1ActorRouteGraphPlan_t plan,before;
 c->calls++;in.extendPath=1;in.graphReceipt=41;
 in.request.now=level.time;in.request.team=C1PFWord(p,0x3c0);
 in.request.allowTraverse=(C1PFWord(p,0x3b8)>>4)&1;in.path.nearestNode=-1;
 memcpy(in.request.origin,pos,12);memcpy(in.request.goal,p+0x38c,12);
 memcpy(in.path.words,p,C1PF_BYTES);
 switch(c->mode){
 case 1:in.graphReceipt++;break;
 case 2:in.request.goal[0]++;break;
 case 3:in.path.nearestNode=0;break;
 case 4:in.request.team=3-in.request.team;break;
 case 5:in.request.allowTraverse=!in.request.allowTraverse;break;
 case 6:in.extendPath=2;break;
 case 7:C1PFSetShort(in.path.words,0x380,9);break;
 case 10:in.request.nodeSlot=1;break;
 case 11:in.request.now++;break;
 case 12:in.request.tagLinked=1;break;
 }
 memset(&plan,0x53,sizeof(plan));memcpy(&before,&plan,sizeof(before));
 if(!G_Cod1NodeGraphPlanActorPath(&session,11,&in,&services,&plan)){
  assert(!memcmp(&before,&plan,sizeof(before)));
  return 0;
 }
 assert(plan.graphReceipt==41&&plan.topologyRevision==51);
 c->action=plan.result.action;
 memcpy(out,plan.path.words,C1PF_BYTES);
 return 1;
}
static void partial(void){
 const float pos[]={0,0,0},root[]={10.5f,-.2f,0};
 for(int count=2;count<=8;count++)for(int team=1;team<=2;team++)
 for(int traverse=0;traverse<=1;traverse++)for(int lost=0;lost<=1;lost++)
 for(int bad=0;bad<=12;bad++){
  unsigned char p[C1PF_BYTES]={0},old[C1PF_BYTES],reference[C1PF_BYTES];
  Extension x={bad};
  C1PathStepTrace t={1,-1,NULL,NULL,&x,extendPath};
  C1PathHeading h={0};C1PathStep step,before;
  setup(0);
  for(int j=0;j<32;j++){
   C1PFSetFloat(p,28*j,16.f*(count-1-j));C1PFSetFloat(p,28*j+12,1);C1PFSetFloat(p,28*j+20,16);
  }
  C1PFSetShort(p,0x380,count);C1PFSetShort(p,0x382,32);C1PFSetShort(p,0x38a,2047);
  C1PFSetFloat(p,0x38c,lost?400:60);C1PFSetFloat(p,0x398,1);C1PFSetFloat(p,0x3a4,1);
  C1PFSetFloat(p,0x3ac,64);C1PFSetFloat(p,0x3b0,32768);C1PFSetFloat(p,0x3c4,16);
  C1PFSetWord(p,0x3b8,0x24|(traverse<<4));C1PFSetWord(p,0x3bc,200);C1PFSetWord(p,0x3c0,team);
  memcpy(old,p,sizeof(p));memset(&step,0x55,sizeof(step));memcpy(&before,&step,sizeof(step));
  assert(C1PFUpdate(reference,p,pos,1,0,-1,NULL,NULL,NULL)==2);
  int ok=C1PathStepPrepare(&step,p,&h,pos,root,t);
  if(ok!=!bad)fprintf(stderr,"extension refused count=%d team=%d traverse=%d missing=%d fault=%d calls=%d action=%d reads=%d started=%d borrowed=%d sights=%d\n",count,team,traverse,lost,bad,x.calls,x.action,x.reads,started,borrowed,sights);
  assert(ok==!bad&&x.calls==1&&!graphBusy&&!h.next&&!memcmp(old,p,sizeof(p)));
  if(!ok){assert(!memcmp(&before,&step,sizeof(step)));continue;}
  assert(step.history.next==1&&step.step>10&&step.step<11);
  assert(C1PNUpdate(reference,p,&graph,pos,1,0,-1,level.time,ActorRouteSight,extendTrace,NULL,&x));
  assert(!memcmp(reference,step.path,sizeof(reference)));
  assert(x.action==(lost?C1PN_ACTOR_ROUTE_RETAINED:C1PN_ACTOR_ROUTE_BUILT));
  assert(!C1PFShort(step.path,0x384)&&C1PFWord(step.path,0x3bc)==(lost?200:350));
  t.extend=NULL;assert(!C1PathStepPrepare(&step,p,&h,pos,root,t));
 }
 puts("PASS 56 partial route steps against navigation, 672 stale or malformed extensions");
}
int main(void){
 unsigned char records[232]={0};
 C1PSNode nodes[2]={0};
 C1PNActorRouteResult output;
 Observation actual;
 unsigned n=0;
 BatchProof();
 assert(!ActorGoalPrivate(NULL,0)&&!ActorGoalPrivate(protectedStorage,0));
 assert(ActorGoalBuffers(protectedStorage,0,protectedStorage,0,protectedStorage,0));
 assert(!aliases&&!emptyAliases);
 assert(ActorGoalPrivate(NULL,1)&&ActorGoalPrivate((void *)(UINTPTR_MAX-1),2));
 assert(!aliases&&!emptyAliases);
 assert(ActorGoalPrivate(protectedStorage+sizeof(protectedStorage)-1,1));
 assert(aliases==1&&!emptyAliases);
 for(int i=0;i<2;++i){
  nodes[i].active=1;nodes[i].origin[0]=400.f*i;
  records[116*i+0x20]=records[116*i+0x24]=1;
  memcpy(records+116*i+0x38,nodes[i].origin,12);
 }
 C1NTree*tree=C1NTreeBuild(records,sizeof(records),2);
 graph=(C1PNGraph){records,2,tree,nodes};
 assert(tree&&C1PNGraphMatchesSearch(&graph));
 {
  C1PSLink links[2]={{1,{1,1,1,1},400},{0,{1,1,1,1},400}};
  graph.links=links;graph.linkCount=2;nodes[1].first=1;
  partial();
  graph.links=NULL;graph.linkCount=0;nodes[1].first=0;
 }
 for(int i=0;i<3;i++)compare(i,0,0);
 for(int i=0;i<3;i++){
  setup(i);edit=when=0;
  cod1ActorRecord_t prior=*actor;
  cod1SentientRecord_t member=*sentient;
  prior.pathPlanning=1;
  assert(ActorRoutePublishValue(&session,11,request,current,&checks));
  if(actor->pathGraphReceipt||C1PFWord(actor->defaults.pathWords,0x380)){
   assert(!ActorRouteEmptyResult(&prior,&member,actor,sentient));
   continue;
  }
#define STALE_EMPTY(field) do{++(field);assert(!ActorRouteEmptyResult(&prior,&member,actor,sentient));--(field);}while(0)
  STALE_EMPTY(prior.pathPlanning);STALE_EMPTY(actor->pathPlanning);STALE_EMPTY(actor->pathGraphReceipt);
  STALE_EMPTY(prior.owner.generation);STALE_EMPTY(prior.serial);STALE_EMPTY(prior.sentientIndex);
  STALE_EMPTY(prior.goalGraphReceipt);STALE_EMPTY(member.serial);STALE_EMPTY(member.actorIndex);
  STALE_EMPTY(member.owner.generation);STALE_EMPTY(actor->defaults.pathWords[0x380]);
  STALE_EMPTY(actor->defaults.pathWords[0x382]);
#undef STALE_EMPTY
  /* The subsequent actor comparison must still see unrelated changes. */
  ++actor->nativeData.entity.nativeContents;++sentient->defaults.team;
  assert(ActorRouteEmptyResult(&prior,&member,actor,sentient));
  assert(memcmp(&prior,actor,sizeof(prior))&&memcmp(&member,sentient,sizeof(member)));
  --actor->nativeData.entity.nativeContents;--sentient->defaults.team;
  assert(!memcmp(&prior,actor,sizeof(prior))&&!memcmp(&member,sentient,sizeof(member)));
  assert(!ActorRouteEmptyResult(&prior,&member,actor,sentient));
  printf("PASS empty route commit %d, preserved owners and rejected stale publications\n",i);
 }
 for(int bounded=0;bounded<=1;bounded++)for(int k=0;k<4;k++){
  C1PSRegion region={0};
  cod1ActorLease_t target={{17,4,10},71,2,3,COD1_ACTOR_LEASE_ACTOR};
  setup(1);actor->goalGraphReceipt=41;
  sentient->enemyKnown=1;sentient->enemy=target.entity;
  edit=k==1?22:k==2?31:k==3?32:0;when=edit?2:0;
  assert(ActorRoutePublish(&session,11,&request,&target,bounded?&region:NULL,current,&checks,&output)==!edit);
  assert(!borrowed&&!sights&&!actor->pathPlanning);
  if(!edit){
   assert(output.action==C1PN_ACTOR_ROUTE_LINKED_CLEAR&&!actor->pathGraphReceipt);
   assert(!actor->defaults.cell0774&&!C1PFWord(actor->defaults.pathWords,0x380));
  }else assert(actor->pathGraphReceipt==41&&actor->defaults.cell0774==297);
 }
 puts("PASS linked pursuit and region search clear without borrowing a route, 6 changed owners");
 for(int e=1;e<=30;e++)for(int p=1;p<=3;p++){
  if(e==21)observe(0,0,e,p,&actual); /* only the caller's pointer can be mutated */
  else compare(e==22||e==23,e,p);
  n++;
 }
 for(offset=0;offset<C1PF_BYTES;++offset)compare(0,20,3);
 setup(0);
 assert(!ActorRoutePublishValue(&session,11,request,NULL,&checks));
 assert(!G_Cod1ActorRoutePublish(&session,11,NULL,current,&checks,&output));
 assert(!G_Cod1ActorRoutePublish(&session,11,&request,current,&checks,NULL));
 assert(!G_Cod1ActorRoutePublish(&session,11,&request,NULL,&checks,&output));
 assert(!G_Cod1ActorRoutePublish(&session,11,&request,current,&checks,(C1PNActorRouteResult*)&request));
 assert(!G_Cod1ActorRoutePublish(&session,11,&request,current,&checks,(C1PNActorRouteResult*)protectedStorage));
 assert(!G_Cod1ActorRoutePublish(&session,11,&request,current,&checks,(C1PNActorRouteResult*)cod1Actors));
 assert(!G_Cod1ActorRoutePublish(&session,11,(cod1ActorRouteRequest_t*)protectedStorage,current,&checks,&output));
 assert(!started&&!checks);
 actor->pathPlanning=1;
 assert(!ActorRoutePublishValue(&session,11,request,current,&checks)&&!checks&&!started);
 actor->pathPlanning=0;request.time++;
 assert(!ActorRoutePublishValue(&session,11,request,current,&checks)&&!checks&&!started);
 C1NTreeFree(tree);
 printf("PASS retained, linked clear and nearest, %u callback refusals and %u path bytes\n",n,C1PF_BYTES);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/fsanitize=address", "/Zi"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "route.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/I" + str(GAME), "/I" + str(SRC), "/I" + str(ROOT / "src/qcommon"),
                        "route.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "route.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
