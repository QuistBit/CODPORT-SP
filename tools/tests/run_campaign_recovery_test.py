"""Exercise map recovery with real node selection and the movement correction."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include "bg_cod1_actor_physics.h"
#include "bg_cod1_node_candidates.h"
#include "g_cod1_actor_read_phase.h"
typedef struct {unsigned count;unsigned char*records;C1NTree*tree;} C1DPGraphCandidate;
typedef int (*C1PredictionFind)(void *,const float *,C1PredictionNodes *);
/* collector */
/* recovery */
static int query(void*ctx,const float*origin,C1PredictionNodes*out){
 const C1PredictionStamp stamp={42,7,10,12};
 if(!Cod1PredictionCollect(ctx,origin,&stamp,out))return 0;
 assert(!memcmp(&out->stamp,&stamp,sizeof(stamp)));
 return 1;
}
static void row(unsigned char*p,float x,float z){
 unsigned kind=6;
 float xyz[4]={x,0,z,90};
 uint32_t none=UINT32_MAX;
 memcpy(p+0x24,&kind,4);memcpy(p+0x38,xyz,16);memcpy(p+0x4c,&none,4);
}
static void correction(float dz,float expected,int hit){
 float origin[3]={10,0,50};
 unsigned char records[3*116]={0},p[C1AP_BYTES]={0},initial[C1AP_BYTES];
 C1DPGraphCandidate g={3,records,NULL};
 row(records,9,50+dz);row(records+116,395,52);row(records+232,10,-79);
 g.tree=C1NTreeBuild(records,sizeof(records),3);assert(g.tree);
 C1APSetF(p,8,7);C1APSetF(p,0x14,24);C1APSetU(p,0x18,2047);
 memcpy(initial,p,sizeof(p));g.count=2;
 assert(!ActorPredictionRecover(p,origin,query,&g)&&!memcmp(p,initial,sizeof(p)));
 g.count=3;
 assert(ActorPredictionRecover(p,origin,query,&g));
 if(hit){
  assert(C1APF(p,0)==10&&C1APF(p,4)==0&&C1APF(p,8)==50+expected);
  assert(!C1APU(p,0x14)&&C1APU(p,0x18)==2047);
 }else assert(!memcmp(p,initial,sizeof(p)));
 C1NTreeFree(g.tree);
}
int main(void){
 unsigned char records[96*116]={0},p[C1AP_BYTES]={0};
 float origin[3]={0};
 C1DPGraphCandidate g={96,records,NULL};
 C1PredictionNodes selected={0};
 correction(4,4,1);correction(0,0,1);correction(100,8,1);
 correction(-18,0,1);correction(-19,-8,1);correction(130,0,0);
 for(unsigned i=0;i<96;i++)row(records+i*116,0,i%2?7.f:-7.f);
 g.tree=C1NTreeBuild(records,sizeof(records),96);assert(g.tree);
 assert(query(&g,origin,&selected)&&selected.count==64);
 assert(ActorPredictionRecover(p,origin,query,&g));
 assert(C1APF(p,8)==(selected.xyz[63][2]>0?7:0));
 C1NTreeFree(g.tree);
 puts("PASS recovery radius and height, 64 candidates, last equal, empty, stale tree and vertical limits");
 return 0;
}
"""


def function(text, name):
    first = text.index("static int " + name + "(")
    return text[first:text.index("\n}", first) + 2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    graph = (GAME / "g_cod1_node_graph_stage.inc").read_text(encoding="utf-8")
    movement = (GAME / "gsc_host/g_cod1_actor_locomotion_resources.inc").read_text(encoding="utf-8")
    code = CHECK.replace("/* collector */", function(graph, "Cod1PredictionCollect"))
    code = code.replace("/* recovery */", function(movement, "ActorPredictionRecover"))
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "recovery.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "recovery.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "recovery.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
