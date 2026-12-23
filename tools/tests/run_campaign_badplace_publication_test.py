"""Exercise GAME publication, cached search invalidation and live path retirement."""
import argparse
from run_campaign_badplace_geometry_test import CAMPAIGN, run_check

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include "bg_cod1_path_search.h"
#include "bg_cod1_path_follow.h"
#include "g_cod1_badplace_links.h"

@REQUEST@
typedef struct {unsigned epoch,slot,generation;} GscEntityRef;
typedef struct {int running,pin;} GscSession;
typedef struct {unsigned count,used;void *order,*nodes;} Tree;
typedef struct {
 const unsigned char *records;unsigned count;Tree *tree;
 C1PSNode *nodes;C1PSLink *links;unsigned linkCount;
} C1PNGraph;
typedef struct {
 C1DPNode *nodes;C1DPLink *links;unsigned count,linkCount;
 unsigned char *records;Tree *tree;
} C1DPGraphCandidate;
typedef struct {uint64_t sessionId,registryEpoch;} C1NPPrepared;
static struct {int time;}level;
static struct {uint64_t incarnation;}cod1GraphResource={1};
static C1NPPrepared prepared={31,24},*cod1GraphPrepared=&prepared;
static C1DPNode nodes[]={{0,1,1,{30,-1,0}},{1,1,1,{5,-1,0}}};
static C1DPLink links[]={{1,0,0,{0,0x41c80000}},{0,0,0,{0,0x41c80000}}};
static Tree tree={2,1,nodes,nodes};
static unsigned char records[232];
static C1DPGraphCandidate g={nodes,links,2,2,records,&tree},*cod1GraphStaged=&g;
static C1BPPool cod1Badplaces;
static const C1BPPlan *cod1BadplacePlan;
static uint64_t cod1GraphReceipt=23,cod1GraphWorld;
static int cod1NodeBusy,cod1GraphBusy,cod1GraphCancelled,cod1GraphPublished=1;
static int Cod1NodeOverlap(const void *p,size_t n,const void *q,size_t m){return 0;}
@VIEW@
static int invalid,calls,resources,queries;
static GscSession session={1};
static int gsc_session_running_path_graph(GscSession*s,uint64_t id,uint64_t receipt){
 return s==&session&&id==31&&receipt==23&&s->running&&!s->pin;
}
static int gsc_session_node_graph_check_begin(GscSession*s,uint64_t id,uint64_t receipt){
 if(s!=&session||id!=31||receipt!=23||s->pin||s->running)return 0;
 s->pin=1;return 1;
}
static int gsc_session_node_graph_end(GscSession*s,uint64_t id,uint64_t receipt,int keep){
 assert(s->pin);s->pin=0;return keep;
}
static int Cod1GraphResourceCurrent(const void *p){resources++;return p==&cod1GraphResource&&invalid!=5;}
static int Cod1GraphPublishedOwnerCurrent(GscSession*s,uint64_t id,uint64_t receipt){
 return s==&session&&s->pin&&id==31&&receipt==23&&cod1GraphBusy;
}
static void Cod1GraphRelease(void){abort();}
static int Cod1NodePreparedOwner(uint64_t epoch){return epoch==24;}
static int Cod1GraphTargetPrivate(const void *p,size_t n){return 0;}
enum {COD1_ACTOR_CAPACITY=32,COD1_ACTOR_LEASE_ACTOR=2};
typedef struct {
 int activation,pathPlanning;uint64_t pathGraphReceipt;GscEntityRef owner;
 struct {unsigned pathWords[C1PF_BYTES/4];int cell0774;}defaults;
 unsigned goal;
}cod1ActorRecord_t;
typedef struct {GscEntityRef entity;unsigned kind,actorIndex,sentientIndex;}cod1ActorLease_t;
static cod1ActorRecord_t cod1Actors[32];
static struct {struct {unsigned team;}defaults;}cod1Sentients[36];
static struct {struct {float currentOrigin[3];}r;}g_entities[1024];
static int SentientLeaseForEntity(const GscEntityRef *q,cod1ActorLease_t *l){
 unsigned i=q->slot-40;
 queries++;
 if(i>=32||q->epoch!=18||q->generation!=8||(invalid==1&&i==2))return 0;
 *l=(cod1ActorLease_t){*q,COD1_ACTOR_LEASE_ACTOR,i,i+4};return 1;
}
#include "gsc_host/g_cod1_actor_badplace.inc"
#include "g_cod1_badplace_graph.inc"
static int current(void *p){return ++calls!=2||invalid!=2;}
static int command(int kind,int teams,int mode){
 GscBadplaceRequest q={0};
 char error[128]={0};
 q.kind=kind;q.teams=teams;memcpy(q.name,"gate A",7);
 q.radius=16;q.height=32;q.direction[0]=1;q.right=20;q.duration=0.125f;
 invalid=mode;calls=0;
 return G_Cod1NodeBadplace(&session,31,23,&q,error,sizeof(error),current,NULL);
}
static unsigned char *path(int i){return (unsigned char*)cod1Actors[i].defaults.pathWords;}
static void seed(int i,unsigned team,int reverse){
 unsigned char *p=path(i);
 cod1ActorRecord_t *a=cod1Actors+i;
 a->activation=0;a->owner=(GscEntityRef){18,40+i,8};a->goal=91;
 a->pathGraphReceipt=23;a->defaults.cell0774=2090;
 cod1Sentients[i+4].defaults.team=team;
 C1PFSetWord(p,24,!reverse);C1PFSetWord(p,52,reverse);
 C1PFSetShort(p,0x380,2);C1PFSetShort(p,0x382,2);
 C1PFSetFloat(p,4,4);C1PFSetFloat(p,12,1);C1PFSetFloat(p,20,25);
 C1PFSetFloat(p,0x3c4,5);C1PFSetFloat(p,0x3b0,7);
}
static int route(unsigned team){
 C1PSScratch scratch[2];C1PSResult result;
 const C1PNGraph *v;
 cod1GraphBusy=1;
 v=Cod1RouteGraphView();
 assert(v&&C1PSSearch(v->nodes,2,v->links,2,0,1,team,nodes[1].origin,scratch,&result));
 cod1GraphBusy=0;
 return result.found;
}
static void refused(int mode){
 cod1ActorRecord_t before[4];C1BPPool saved=cod1Badplaces;
 memcpy(before,cod1Actors,sizeof(before));
 assert(!command(GSC_BP_CYLINDER,4,mode)&&!cod1GraphBusy&&!cod1BadplacePlan);
 assert(!memcmp(before,cod1Actors,sizeof(before))&&!memcmp(&saved,&cod1Badplaces,sizeof(saved)));
 assert(!links[0].payload[0]&&cod1RouteGraph.view.nodes);
}
int main(void){
 int n;
 cod1GraphTopologyRevision=1;level.time=700;
 for(int i=0;i<2;i++)memcpy(records+116*i+0x38,nodes[i].origin,12);
 seed(0,2,0);seed(1,1,0);seed(2,2,0);seed(3,2,1);
 /* Only the adjacent pairs matter. A single goal has no graph edge. */
 C1PFSetShort(path(4),0x380,1);
 assert(route(1)&&route(2));
 refused(1);refused(2);refused(5);
 cod1Actors[2].pathGraphReceipt++;refused(0);cod1Actors[2].pathGraphReceipt--;
 C1PFSetShort(path(2),0x382,1);refused(0);C1PFSetShort(path(2),0x382,2);
 cod1GraphTopologyRevision=UINT64_MAX;refused(0);cod1GraphTopologyRevision=1;
 assert(command(GSC_BP_ARC,4,0)&&cod1GraphTopologyRevision==2&&!cod1RouteGraph.view.nodes);
 assert(route(1)&&!route(2));
 for(unsigned i=0;i<4;i++){
  const cod1ActorRecord_t *a=cod1Actors+i;
  assert(a->goal==91);
  if(i==0||i==2){
   assert(!C1PFWord(path(i),0x380)&&!a->pathGraphReceipt&&!a->defaults.cell0774);
   assert(C1PFFloat(path(i),0x3b0)==87);
  }else assert(C1PFShort(path(i),0x380)==2&&a->pathGraphReceipt==23&&a->defaults.cell0774==2090);
 }
 assert(C1PFShort(path(4),0x380)==1);
 session.running=0;level.time=824;n=resources;
 assert(G_Cod1NodeBadplaceFrame(&session,31,23,824)&&resources==n&&!route(2));
 level.time=825;n=queries;
 assert(!G_Cod1NodeBadplaceFrame(&session,31,44,825)&&!route(2));
 assert(G_Cod1NodeBadplaceFrame(&session,31,23,825)&&route(2)&&queries==n);
 assert(cod1GraphTopologyRevision==3&&!session.pin&&!C1PFWord(path(0),0x380));
 session.running=1;
 assert(command(GSC_BP_CYLINDER,2,0)&&!route(1)&&!C1PFWord(path(1),0x380));
 n=queries;
 assert(command(GSC_BP_DELETE,0,0)&&route(1)&&queries==n);
 assert(command(GSC_BP_DELETE,0,0)&&cod1GraphTopologyRevision==5&&queries==n);
 Cod1RouteGraphClear();
 puts("PASS GAME publication, 6 atomic refusals, selective retirement, carry, expiry, cached directed routes");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    game = CAMPAIGN / "src/game"
    stage = (game / "g_cod1_node_graph_stage.inc").read_text(encoding="utf-8")
    view = stage[stage.index("static uint64_t cod1GraphTopologyRevision;"):
                 stage.index("static cod1NavigationResource_t cod1GraphResource;")]
    api = (game / "cod1_gsc/gsc_fixture.h").read_text(encoding="utf-8")
    block = api[api.index("enum {GSC_BP_DELETE"):api.index("int gsc_program_select_badplace")]
    run_check(CHECK.replace("@VIEW@", view).replace("@REQUEST@", block), args.asan)


if __name__ == "__main__":
    main()
