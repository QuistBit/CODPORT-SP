"""Verify the Actor think boundary and next nearest-node query on a physical tree."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
/* Select the campaign search ABI before the base path builder includes it. */
#include "bg_cod1_path_search.h"
#include "bg_cod1_path_navigation.h"
enum { COD1_ACTOR_CAPACITY=2, COD1_SENTIENT_CAPACITY=3, COD1_ACTOR_NO_INDEX=99,
       COD1_ACTOR_LEASE_PLAYER=1, COD1_ACTOR_LEASE_ACTOR=2 };
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity;uint64_t serial;unsigned actorIndex,sentientIndex,kind;} cod1ActorLease_t;
typedef struct {GscEntityRef owner;uint64_t serial;unsigned sentientIndex;int activation;
 struct {uint64_t frame;}mapPath;} cod1ActorRecord_t;
typedef struct {GscEntityRef owner;uint64_t serial;unsigned actorIndex,kind;int activation;
 uint64_t nearestGraphReceipt;unsigned observation54;unsigned char observation58,observation59;} cod1SentientRecord_t;
typedef struct {struct {struct {cod1ActorLease_t lease;} owner;} clock;} C1MapPoseCall;
static cod1ActorRecord_t cod1Actors[COD1_ACTOR_CAPACITY];
static cod1SentientRecord_t cod1Sentients[COD1_SENTIENT_CAPACITY];
static unsigned cod1ActorByEntity[8],cod1SentientByEntity[8];
static int motion,visits,change,queries,blocked;
static int ActorMapAvailable(void){return change!=3;}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 return r->epoch==17&&r->slot==5&&r->generation==29&&change!=4;
}
@LEASE@
static int ActorMapPublishCurrent(C1MapPoseCall*c){++visits;return c&&change!=2;}
static int ActorMapMotionStep(C1MapPoseCall*c){
 ++motion;
 assert(c->clock.owner.lease.actorIndex==1);
 assert(cod1Sentients[2].observation58);
 if(change==5)cod1Sentients[2].serial++;
 if(change==6)cod1Actors[1].serial++;
 if(change==7)cod1ActorByEntity[5]=0;
 if(change==8)cod1SentientByEntity[5]=0;
 if(change==9)cod1Sentients[2].owner.generation++;
 return change!=1;
}
@END@
static int sight(void*p,const float*a,const float*b,const float*c,const float*d,
                 unsigned pass,unsigned skip,unsigned mask,int*hit){
 assert(!p&&a&&b&&c&&d&&pass==2047&&skip==2047&&mask==0x820011);
 *hit=blocked;++queries;return 1;
}
static void setup(C1MapPoseCall*c,int mode,int fallback){
 cod1ActorLease_t l={{17,5,29},37,1,2,COD1_ACTOR_LEASE_ACTOR};
 c->clock.owner.lease=l;motion=visits=change=queries=blocked=0;
 cod1ActorByEntity[5]=2;cod1SentientByEntity[5]=3;
 cod1Actors[1]=(cod1ActorRecord_t){l.entity,37,2,1,{mode?81:0}};
 cod1Sentients[2]=(cod1SentientRecord_t){l.entity,37,1,l.kind,1,41,1,1,(unsigned char)fallback};
 cod1Sentients[1].observation58=1;
}
static void cases(const C1PNGraph*g,int mode,int before,int scenario){
 C1MapPoseCall c;
 unsigned count=0;
 C1NRResult answer={0};
 float where[3]={scenario==0?400.f:scenario==1?470.f:scenario==2?700.f:0.f,0,0};
 setup(&c,mode,before);
 cod1SentientRecord_t*s=cod1Sentients+2;
 int node=(int)s->observation54-1,valid=s->observation58,fallback=s->observation59;
 assert(C1PNSentientNearest(g,where,NULL,NULL,0,sight,NULL,0,&node,&valid,&fallback,&count,&answer));
 assert(!count&&node==0&&valid&&fallback==before);
 assert(ActorMapEndThink(&c,mode?15:0,mode==2));
 assert(visits==1&&motion==(mode==1)&&!s->observation58&&s->nearestGraphReceipt==41);
 assert(s->observation54==1&&s->observation59==before&&cod1Sentients[1].observation58);
 valid=s->observation58;
 blocked=scenario==1;
 assert(C1PNSentientNearest(g,where,NULL,NULL,0,sight,NULL,0,&node,&valid,&fallback,&count,&answer));
 assert(count==1&&valid&&node==(scenario<2)&&fallback==(scenario==1||scenario==2));
 assert(queries==(scenario==1));
 assert(C1PNSentientNearest(g,where,NULL,NULL,0,sight,NULL,0,&node,&valid,&fallback,&count,&answer));
 assert(count==1&&queries==(scenario==1));
}
int main(void){
 unsigned char records[232]={0};
 C1PSNode nodes[2]={0};
 for(int i=0;i<2;i++){
  nodes[i].active=1;nodes[i].origin[0]=400.f*i;
  records[116*i+0x20]=records[116*i+0x24]=1;
  memcpy(records+116*i+0x38,nodes[i].origin,12);
 }
 C1NTree*tree=C1NTreeBuild(records,sizeof(records),2);
 C1PNGraph g={records,2,tree,nodes};
 assert(tree&&C1PNGraphMatchesSearch(&g));
 for(int i=0;i<3;i++)for(int j=0;j<2;j++)for(int k=0;k<4;k++)cases(&g,i,j,k);
 C1MapPoseCall c;
 for(int i=1;i<=9;i++){
  setup(&c,1,1);change=i;
  assert(!ActorMapEndThink(&c,1,0)&&cod1Sentients[2].observation58);
 }
 setup(&c,1,0);
 assert(!ActorMapEndThink(&c,0,0)&&!motion&&cod1Sentients[2].observation58);
 c.clock.owner.lease.kind=COD1_ACTOR_LEASE_PLAYER;
 assert(!ActorMapEndThink(&c,1,0)&&!motion&&cod1Sentients[2].observation58);
 C1NTreeFree(tree);
 puts("PASS 24 Actor tails and nearest queries, moved, stationary, fallback, no candidates, 11 refusals");
 return 0;
}
"""


def source():
    def function(text, token):
        start = text.index("static int " + token + "(")
        return text[start:text.index("\n}", start) + 2]

    ready = (ROOT / "src/game/gsc_host/g_cod1_actor_map_ready.inc").read_text(encoding="utf-8")
    registry = (GAME / "gsc_host/g_cod1_actor_registry.inc").read_text(encoding="utf-8")
    lease = "\n".join(function(registry, key) for key in
                      ("ActorRefEqual", "ActorLeaseRecordsValid", "ActorLeaseValid"))
    return CHECK.replace("@LEASE@", lease).replace("@END@", function(ready, "ActorMapEndThink"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "nearest.c").write_text(source(), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "nearest.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "nearest.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
