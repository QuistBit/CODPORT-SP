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
 {
  C1SentientPosition pair[2]={{42,1,1,0,{0}},{42,2,1,0,{0}}};
  int saved=retired;
  g->visibility=&v;traces=0;
#define MEMORY() G_Cod1NodeThreatPair(level.time,pair,sight,&mode)
  bits[0]=1;out=MEMORY();assert(out.receipt==42&&!out.visible&&!traces);
  bits[0]=2;out=MEMORY();assert(out.receipt==42&&out.visible&&!traces);
  pair[1].graph=44;assert(!MEMORY().receipt);pair[1].graph=42;
  v.bytes--;assert(!MEMORY().receipt);v.bytes++;
  g->visibility=NULL;out=MEMORY();assert(out.receipt==42&&!out.visible);
  pair[1].slot=1;assert(MEMORY().visible);
  pair[0]=(C1SentientPosition){0};pair[0].origin[0]=9999;
  pair[1]=(C1SentientPosition){0};pair[1].origin[0]=56;
  out=MEMORY();
  assert(out.receipt==42&&!out.visible&&!out.slot[0]&&out.refresh[0]&&!out.replace[0]);
  assert(out.slot[1]&&out.refresh[1]&&out.replace[1]&&traces==1);
  pair[0].graph=42;pair[0].slot=out.slot[1];out=MEMORY();
  assert(out.receipt==42&&out.visible&&out.refresh[0]&&!out.replace[0]&&out.fallback[0]);
  for(mode=1;mode<=5;mode++){
   assert(!MEMORY().receipt&&!cod1GraphBusy);
   cod1GraphReceipt=42;
  }
  assert(retired==saved+1);
  mode=0;
  assert(!G_Cod1NodeInterest(42,1,level.time,pair,sight,&mode,NULL,NULL).receipt);
  puts("PASS threat pair, direct split, two lookups on first miss, retained slot and stale graph rejection");
#undef MEMORY
 }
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
 ++cod1NodeEpoch;level.time=t;
#define FIND(team) G_Cod1ReacquireSearch(42,team,level.time,77,goal,200,origin,&list)
 assert(FIND(1)&&list.count==10&&list.nodes[9].index==0&&list.nodes[0].index==10);
 assert(FIND(2)&&list.count==10&&list.nodes[9].index==1);
 n=list.nodes[9];assert(C1AC14Arc(&n,origin)==-1&&!G_Cod1CoverInvalid(42,1,t,77,&n));
 assert(G_Cod1CoverAvailable(42,1,t,77,&n,&available)&&!available);
 assert(G_Cod1CoverAvailable(42,2,t,77,&n,&available)&&available);
 level.time++;
 assert(G_Cod1CoverAvailable(42,1,t+1,77,&n,&available)&&available);
 assert(FIND(1)&&list.count==10&&list.nodes[9].index==1&&list.nodes[8].index==0);
 n.position[0]++;assert(!G_Cod1CoverAvailable(42,1,t+1,77,&n,&available));n.position[0]--;
 assert(!G_Cod1CoverAvailable(41,1,t+1,77,&n,&available));
 assert(!G_Cod1CoverAvailable(42,1,t,77,&n,&available));
 assert(!G_Cod1CoverAvailable(42,0,t+1,77,&n,&available));
 before=list;calls=0;stale=2;assert(!FIND(1)&&!memcmp(&before,&list,sizeof(list)));stale=0;
 assert(G_Cod1CoverSearch(42,1,t+1,77,goal,200,&weight,&list)&&list.count==1&&list.nodes[0].index==15);
 assert(G_Cod1ReacquireSearch(42,1,t+1,77,origin,1,origin,&list)&&!list.count);
 C1NTreeFree(g.tree);
 puts("PASS reacquire mask, top ten, pop order, expiration, team, exclusion, stale row, empty");
}
static void adjacent(unsigned char*r,short first,short second){
 memcpy(r+0x4c,&first,2);memcpy(r+0x4e,&second,2);
}
static void claims(void){
 unsigned char data[7*116]={0},saved[sizeof(data)];
 C1DPGraphCandidate g={7,data,NULL};
 C1AC14Node n[7];
 unsigned char before[sizeof(cod1Cover)];
 int available=-1;
 uint64_t a=UINT64_C(0x100000086),b=134;
 cod1GraphStaged=&g;++cod1NodeEpoch;level.time=550;
 for(int i=0;i<7;i++){
  row(data+i*116,i==4?13:6,(float)i*10,20);
  Cod1CoverRow(data+i*116,i,&n[i]);
 }
 adjacent(data,1,2);adjacent(data+3*116,1,-1);
 adjacent(data+5*116,1,8);adjacent(data+6*116,-1,1);
 memcpy(saved,data,sizeof(data));
#define CHANGE(who,old,nxt) G_Cod1CoverChange(42,1,level.time,who,old,nxt)
#define OPEN(team,who,node) (G_Cod1CoverAvailable(42,team,level.time,who,n+node,&available)&&available)
 assert(CHANGE(a,0,n));
 assert(G_Cod1CoverOwned(42,1,550,a,1).kind==6&&!G_Cod1CoverOwned(42,1,550,b,1).kind);
 assert(OPEN(1,a,0)&&!OPEN(1,b,0)&&!OPEN(2,b,0)&&!OPEN(1,a,1));
 assert(!G_Cod1CoverUnderFire(42,550,b,1)&&!G_Cod1CoverUnderFire(42,551,a,1));
 assert(!G_Cod1CoverUnderFire(42,550,a,0)&&!G_Cod1CoverUnderFire(42,550,a,2));
 assert(G_Cod1CoverUnderFire(42,550,a,1));
 assert(cod1Cover.rows[0].penaltyUntil[1]==5550&&!cod1Cover.rows[0].penaltyUntil[2]);
 assert(OPEN(1,a,0)&&!OPEN(1,b,0)&&cod1Cover.rows[0].globalUntil==INT_MAX);
 assert(CHANGE(a,1,n)&&cod1Cover.rows[1].overlaps==1);
 assert(CHANGE(b,0,n+3)&&cod1Cover.rows[1].overlaps==2);
 memcpy(before,&cod1Cover,sizeof(before));
 assert(!CHANGE(b,1,NULL)&&!CHANGE(a,1,n+5)&&!CHANGE(0,0,n));
 calls=0;stale=2;assert(!CHANGE(a,1,n+4));stale=0;
 assert(!memcmp(before,&cod1Cover,sizeof(before)));
 assert(CHANGE(a,1,n+4)&&cod1Cover.rows[1].overlaps==1);
 assert(!G_Cod1CoverUnderFire(42,550,a,1)&&cod1Cover.rows[0].penaltyUntil[1]==5550);
 assert(OPEN(1,a,2)&&!OPEN(1,b,2)&&!OPEN(1,a,1)&&!OPEN(1,b,1));
 assert(CHANGE(b,4,NULL)&&!cod1Cover.rows[1].overlaps&&OPEN(1,b,1));
 assert(!OPEN(1,a,1)&&!OPEN(2,b,0)&&OPEN(1,a,0));
 assert(CHANGE(a,5,NULL)&&!G_Cod1CoverOwned(42,1,550,a,5).kind);
 assert(G_Cod1CoverInvalid(42,1,550,a,n)&&!OPEN(1,a,0)&&OPEN(2,b,0));
 assert(OPEN(2,a,1)&&OPEN(2,b,2));
 assert(CHANGE(a,0,n+6)&&!cod1Cover.rows[1].overlaps);
 level.time=5550;assert(!OPEN(1,a,0)&&!OPEN(2,b,4));
 level.time++;assert(OPEN(1,a,0)&&OPEN(2,b,4));
 ++cod1NodeEpoch;
 assert(OPEN(2,b,6)&&!G_Cod1CoverOwned(42,1,level.time,a,7).kind);
 /* Actor and player share overlap 1. Slot 3 must immediately drop its
  * reservation without unblocking node 1 or losing unrelated timers. */
 assert(CHANGE(a,0,n)&&CHANGE(b,0,n+3)&&cod1Cover.rows[1].overlaps==2);
 assert(G_Cod1CoverUnderFire(42,level.time,a,1));
 memcpy(before,&cod1Cover,sizeof(before));
#define GIVE(src,slot,dst,old,deny) G_Cod1CoverGive(42,1,level.time,src,slot,dst,old,deny)
 assert(!GIVE(a,1,b,5,0)&&!GIVE(b,1,a,4,0)&&!GIVE(a,1,a,0,0)&&!GIVE(a,8,b,4,0));
 assert(!G_Cod1CoverGive(42,2,level.time,a,1,b,4,0));
 calls=0;stale=2;assert(!GIVE(a,1,b,4,0));stale=0;
 assert(!memcmp(before,&cod1Cover,sizeof(before)));
 assert(GIVE(a,1,b,4,0)&&OPEN(1,b,0)&&!OPEN(1,a,0)&&OPEN(1,a,3));
 assert(cod1Cover.rows[1].overlaps==1&&cod1Cover.rows[2].overlaps==1);
 assert(cod1Cover.rows[0].penaltyUntil[1]==level.time+5000&&!cod1Cover.rows[0].rejected[1]);
 assert(G_Cod1CoverOwned(42,1,level.time,b,1).kind==6);
 assert(CHANGE(a,0,n+3)&&GIVE(a,4,b,1,1)&&OPEN(1,b,3)&&OPEN(1,a,0));
 assert(cod1Cover.rows[1].overlaps==1&&!cod1Cover.rows[2].overlaps&&OPEN(1,a,2));
 assert(cod1Cover.rows[3].rejected[1]==level.time+5000);
 ++cod1NodeEpoch;
 assert(CHANGE(a,0,n)&&GIVE(a,1,b,0,0)&&OPEN(1,b,0)&&!OPEN(1,a,0));
 assert(!memcmp(saved,data,sizeof(data)));
 puts("PASS player transfer, old claim, shared neighbor and rejection rollback");
#undef GIVE
#undef OPEN
#undef CHANGE
 puts("PASS claims, two overlaps, release, owner priority, expiry, invalidation and atomic rejection");
}
int main(void){
 unsigned char data[6*116]={0};
 C1DPGraphCandidate g={6,data,NULL};
 C1AC14List list={0},before;
 C1AC14Score weight={0};
 C1AC14Node close;
 float goal[3]={0};
 claims();reacquire();
 row(data,6,175,0);row(data+116,6,92,0);
 row(data+232,1,1,0);row(data+348,3,200.01f,0);
 row(data+464,3,2,80.1f);row(data+580,6,10,0);data[580+0x2a]=1;
 g.tree=C1NTreeBuild(data,sizeof(data),g.count);assert(g.tree);cod1GraphStaged=&g;
 level.time=301;
#define QUERY(team) G_Cod1CoverSearch(42,team,level.time,77,goal,200,&weight,&list)
 assert(QUERY(1)&&list.count==2&&list.nodes[1].index==1);
 close=list.nodes[1];neighborhood(&g,&close);
 weight.retrySlot=2;
 assert(!QUERY(1)); /* no reservation */
 assert(G_Cod1CoverChange(42,1,level.time,77,0,&close));
 assert(QUERY(1)&&list.count==1&&list.nodes[0].index==0);
 weight.origin[0]=160;
 assert(QUERY(1)&&!list.count);
 assert(G_Cod1CoverOwned(42,1,level.time,77,2).index==1);
 weight.origin[0]=159;
 assert(QUERY(1)&&list.count==1&&list.nodes[0].index==0);
 weight.retrySlot=0;weight.origin[0]=0;
 assert(QUERY(1)&&list.count==2);
 assert(G_Cod1CoverChange(42,1,level.time,77,2,NULL));
 cod1NodeEpoch++;
 assert(G_Cod1CoverInvalid(42,1,301,77,&close));
 assert(QUERY(1)&&list.count==1&&list.nodes[0].index==0);
 assert(QUERY(2)&&list.count==2);
 level.time=5301;assert(QUERY(1)&&list.count==1);
 level.time=5302;assert(QUERY(1)&&list.count==2);
 assert(G_Cod1CoverInvalid(42,1,5302,77,&close));
 cod1NodeEpoch++;assert(QUERY(1)&&list.count==2);
 close.position[0]++;assert(!G_Cod1CoverInvalid(42,1,5302,77,&close));close.position[0]--;
 assert(!G_Cod1CoverInvalid(41,1,5302,77,&close));
 assert(!G_Cod1CoverInvalid(42,2,5301,77,&close));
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
