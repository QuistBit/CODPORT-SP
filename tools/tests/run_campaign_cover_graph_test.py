"""Verify the published graph, expiry and team ownership of rejected cover."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <limits.h>
#include "bg_cod1_actor_cover14.h"
static struct {int time,spawning,restarted;} level;
#include "g_cod1_node_visibility.h"
#include "bg_cod1_path_navigation.h"
typedef struct {unsigned count;unsigned char*records;C1NTree*tree;C1NVisibility*visibility;} C1DPGraphCandidate;
static C1DPGraphCandidate*cod1GraphStaged;
static uint64_t cod1GraphReceipt=42,cod1NodeEpoch=3;
static int calls,stale;
static int Cod1PlacedGraphCurrent(void){return ++calls!=stale;}
#include "g_cod1_actor_cover_graph.inc"
typedef struct {uint64_t graph;unsigned slot;unsigned char valid,fallback;float origin[3];} C1SentientPosition;
typedef struct {uint64_t receipt;unsigned slot[2];unsigned char refresh[2],replace[2],fallback[2];int visible;} C1EnemyNodeResult;
typedef struct {unsigned revision;} cod1NavigationResource_t;
static cod1NavigationResource_t cod1GraphResource={9};
static int cod1NodeBusy,cod1GraphBusy,cod1GraphCancelled,retired,traces;
static uint64_t cod1GraphTopologyRevision=17;
static C1PNGraph view;
static int Cod1GraphResourceCurrent(const cod1NavigationResource_t*r){
 return cod1GraphBusy&&r->revision==cod1GraphResource.revision;
}
static const C1PNGraph*Cod1RouteGraphView(void){return cod1GraphBusy?&view:NULL;}
static void Cod1GraphRelease(void){cod1GraphCancelled=0;++retired;}
#include "g_cod1_cover_neighbor.inc"
static int sight(void*ctx,const float*a,const float*mins,const float*maxs,const float*b,
 unsigned pass,unsigned pass2,unsigned mask,int*blocked){
 assert(cod1GraphBusy&&pass==2047&&pass2==2047&&mask==0x820011);
 ++traces;
 switch(*(int*)ctx){
 case 1:return 0;
 case 2:cod1GraphCancelled=1;break;
 case 3:++cod1GraphTopologyRevision;break;
 case 4:++cod1GraphResource.revision;break;
 case 5:++cod1GraphReceipt;break;
 }
 *blocked=*(int*)ctx==6;
 return 1;
}
static void neighborhood(C1DPGraphCandidate*g,const C1AC14Node*n){
 C1PSNode nodes[6]={0};
 unsigned char bits[4]={0};
 C1NVisibility v={6,4,bits};
 C1SentientPosition p={42,1,1,0,{0}};
 C1EnemyNodeResult out;
 int mode=0;
 view.records=g->records;view.nodes=nodes;view.count=g->count;view.tree=g->tree;
 g->visibility=&v;nodes[0].active=1;
 assert(n->index==1);
#define NEAR() G_Cod1CoverNeighborhood(42,1,level.time,&p,n,sight,&mode)
 assert(!NEAR().visible);
 bits[0]=2;assert(C1NV_Get(&v,0,1,0)==1&&!NEAR().visible);
 bits[0]=1;assert(C1NV_Get(&v,0,1,0)==0&&NEAR().visible);
 out=NEAR();assert(out.receipt==42&&out.slot[0]==1&&!out.refresh[0]&&!traces);
 v.bytes--;assert(!NEAR().receipt);v.bytes++;
 g->visibility=NULL;out=NEAR();assert(out.receipt==42&&!out.visible);
 p.slot=2;nodes[1].active=1;assert(NEAR().visible);
 p.graph=41;assert(!NEAR().receipt);p.graph=42;
 p.slot=7;assert(!NEAR().receipt);
 p.slot=0;p.valid=0;p.graph=0;p.origin[0]=9999;
 out=NEAR();assert(out.receipt==42&&out.visible&&!out.slot[0]&&out.refresh[0]&&!out.replace[0]&&out.fallback[0]);
 p.graph=42;p.slot=1;out=NEAR();
 assert(out.receipt==42&&!out.visible&&out.slot[0]==1&&out.refresh[0]&&!out.replace[0]&&out.fallback[0]);
 p.origin[0]=175;out=NEAR();assert(out.receipt==42&&out.replace[0]&&out.slot[0]==1&&!out.fallback[0]&&!traces);
 p.origin[0]=56;
 g->visibility=&v;
 for(mode=1;mode<=5;mode++){
  assert(!NEAR().receipt&&!cod1GraphBusy);
  assert(traces==mode);
  cod1GraphReceipt=42;
 }
 assert(retired==1);
 out=NEAR();assert(out.receipt==42&&out.refresh[0]&&out.replace[0]&&out.fallback[0]);
 mode=0;out=NEAR();assert(out.receipt==42&&out.refresh[0]&&!out.fallback[0]);
 g->visibility=NULL;
 puts("PASS neighborhood, split visibility, nearest cache, empty, blocked, trace and stale owners");
}
static void row(unsigned char*p,unsigned kind,float x,float z){
 float xyz[4]={x,0,z,90};
 uint32_t none=UINT32_MAX;
 memcpy(p+0x24,&kind,4);memcpy(p+0x38,xyz,16);memcpy(p+0x4c,&none,4);
}
static void reacquire(void){
 unsigned char data[18*116]={0};
 C1DPGraphCandidate g={18,data,NULL};
 C1AC14List list={0},before;
 C1AC14Score weight={0};
 C1AC14Node n;
 float goal[3]={0},origin[3]={10,0,0};
 unsigned i;
 int t=210,available=-1;
 for(i=0;i<14;i++)row(data+116*i,13,16.f*i,0);
 row(data+116*14,13,1,80.1f);row(data+116*15,6,1,0);
 row(data+116*16,13,0,0);data[116*16+0x2a]=1;
 row(data+116*17,13,201,0);
 memcpy(data+116+8,&t,4);
 g.tree=C1NTreeBuild(data,sizeof(data),g.count);assert(g.tree);cod1GraphStaged=&g;
 level.time=t;
#define FIND(team) G_Cod1ReacquireSearch(42,team,level.time,goal,200,origin,&list)
 assert(FIND(1)&&list.count==10&&list.nodes[9].index==0&&list.nodes[0].index==10);
 assert(FIND(2)&&list.count==10&&list.nodes[9].index==1);
 n=list.nodes[9];assert(C1AC14Arc(&n,origin)==-1&&!G_Cod1CoverInvalid(42,1,t,&n));
 assert(G_Cod1ReacquireAvailable(42,1,t,&n,&available)&&!available);
 assert(G_Cod1ReacquireAvailable(42,2,t,&n,&available)&&available);
 level.time++;
 assert(G_Cod1ReacquireAvailable(42,1,t+1,&n,&available)&&available);
 assert(FIND(1)&&list.count==10&&list.nodes[9].index==1&&list.nodes[8].index==0);
 n.position[0]++;assert(!G_Cod1ReacquireAvailable(42,1,t+1,&n,&available));n.position[0]--;
 assert(!G_Cod1ReacquireAvailable(41,1,t+1,&n,&available));
 assert(!G_Cod1ReacquireAvailable(42,1,t,&n,&available));
 assert(!G_Cod1ReacquireAvailable(42,0,t+1,&n,&available));
 before=list;calls=0;stale=2;assert(!FIND(1)&&!memcmp(&before,&list,sizeof(list)));stale=0;
 assert(G_Cod1CoverSearch(42,1,t+1,goal,200,&weight,&list)&&list.count==1&&list.nodes[0].index==15);
 assert(G_Cod1ReacquireSearch(42,1,t+1,origin,1,origin,&list)&&!list.count);
 C1NTreeFree(g.tree);
 puts("PASS reacquire mask, top ten, pop order, expiration, team, exclusion, stale row, empty");
}
int main(void){
 unsigned char data[6*116]={0};
 C1DPGraphCandidate g={6,data,NULL};
 C1AC14List list={0},before;
 C1AC14Score weight={0};
 C1AC14Node close;
 float goal[3]={0};
 reacquire();
 row(data,6,175,0);row(data+116,6,92,0);
 row(data+232,1,1,0);row(data+348,3,200.01f,0);
 row(data+464,3,2,80.1f);row(data+580,6,10,0);data[580+0x2a]=1;
 g.tree=C1NTreeBuild(data,sizeof(data),g.count);assert(g.tree);cod1GraphStaged=&g;
 level.time=301;
#define QUERY(team) G_Cod1CoverSearch(42,team,level.time,goal,200,&weight,&list)
 assert(QUERY(1)&&list.count==2&&list.nodes[1].index==1);
 close=list.nodes[1];neighborhood(&g,&close);
 assert(G_Cod1CoverInvalid(42,1,301,&close));
 assert(QUERY(1)&&list.count==1&&list.nodes[0].index==0);
 assert(QUERY(2)&&list.count==2);
 level.time=5301;assert(QUERY(1)&&list.count==1);
 level.time=5302;assert(QUERY(1)&&list.count==2);
 assert(G_Cod1CoverInvalid(42,1,5302,&close));
 cod1NodeEpoch++;assert(QUERY(1)&&list.count==2);
 close.position[0]++;assert(!G_Cod1CoverInvalid(42,1,5302,&close));close.position[0]--;
 assert(!G_Cod1CoverInvalid(41,1,5302,&close));
 assert(!G_Cod1CoverInvalid(42,2,5301,&close));
 assert(QUERY(1)&&list.count==2);before=list;
 calls=0;stale=2;assert(!QUERY(1)&&!memcmp(&before,&list,sizeof(list)));
 stale=0;level.restarted=1;assert(!QUERY(1));level.restarted=0;
 weight.lastSlot=7;assert(!QUERY(1));weight.lastSlot=0;
 assert(!QUERY(3));cod1GraphReceipt++;assert(!QUERY(1));
 C1NTreeFree(g.tree);
 puts("PASS cover tree, goal cylinder, arc mask, cooldown, team, epoch and stale graph");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    code = CHECK
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "cover_graph.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "cover_graph.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "cover_graph.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
