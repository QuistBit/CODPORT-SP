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
typedef struct {unsigned count;unsigned char*records;C1NTree*tree;} C1DPGraphCandidate;
static C1DPGraphCandidate*cod1GraphStaged;
static uint64_t cod1GraphReceipt=42,cod1NodeEpoch=3;
static int calls,stale;
static int Cod1PlacedGraphCurrent(void){return ++calls!=stale;}
#include "g_cod1_actor_cover_graph.inc"
static void row(unsigned char*p,unsigned kind,float x,float z){
 float xyz[4]={x,0,z,90};
 uint32_t none=UINT32_MAX;
 memcpy(p+0x24,&kind,4);memcpy(p+0x38,xyz,16);memcpy(p+0x4c,&none,4);
}
int main(void){
 unsigned char data[6*116]={0};
 C1DPGraphCandidate g={6,data,NULL};
 C1AC14List list={0},before;
 C1AC14Score weight={0};
 C1AC14Node close;
 float goal[3]={0};
 row(data,6,175,0);row(data+116,6,92,0);
 row(data+232,1,1,0);row(data+348,3,200.01f,0);
 row(data+464,3,2,80.1f);row(data+580,6,10,0);data[580+0x2a]=1;
 g.tree=C1NTreeBuild(data,sizeof(data),g.count);assert(g.tree);cod1GraphStaged=&g;
 level.time=301;
#define QUERY(team) G_Cod1CoverSearch(42,team,level.time,goal,200,&weight,&list)
 assert(QUERY(1)&&list.count==2&&list.nodes[1].index==1);
 close=list.nodes[1];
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
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"),
                        "cover_graph.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "cover_graph.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
