"""Exercise physical cover endpoints, live path replacement and enemy proximity."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#define main test_ordinary
#include "actor_route_probe.c"
#undef main
/* cover distance */
static int openSight(void*context,const float*start,const float*mins,const float*maxs,const float*end,
 unsigned pass,unsigned pass2,unsigned mask,int*blocked){
 if(!sight(context,start,mins,maxs,end,pass,pass2,mask,blocked))return 0;
 *blocked=0;
 return 1;
}
#define ROUTE() C1PNActorRoute(&f.after,&f.result,&f.before,&f.graph,&f.request,sight,trace,NULL,&f)
int main(void){
 Fixture f={0};
 int i;
 CHECK(!test_ordinary());
 CHECK(compose(&f));
#define AREA() C1PNActorRoute(&f.after,&f.result,&f.before,&f.graph,&f.request,openSight,trace,NULL,&f)
 reset(&f);cache_start(&f);
 f.request.regionSearch=1;
 f.request.region=(C1PSRegion){400,80,0,16384,6400};
 CHECK(AREA()&&f.result.action==C1PN_ACTOR_ROUTE_EMPTY&&f.result.startQueries==1&&!f.result.goalQueries);
 CHECK(f.result.start.node==0&&!f.result.search.found);
 f.request.region=(C1PSRegion){2500,40,20,64,6400};
 CHECK(AREA()&&f.result.action==C1PN_ACTOR_ROUTE_BUILT&&f.result.goal.node==2);
 CHECK(C1PFFloat(f.after.words,0)==40&&C1PFFloat(f.after.words,4)==20);
 CHECK(C1PFWord(f.after.words,24)==2);
 f.request.region.distanceSquared=2000;
 CHECK(AREA()&&!f.result.search.found);
 f.request.region.distanceSquared=2500;
 f.request.normals[0][0]=1;f.request.limits[0]=25;f.request.planeCount=1;
 CHECK(AREA()&&!f.result.search.found);
 f.request.planeCount=0;f.request.pursue=1;CHECK(!AREA());
 f.request.pursue=0;f.request.region.distanceSquared=NAN;CHECK(!AREA());
 f.request.region.distanceSquared=4096;f.request.regionSearch=2;CHECK(!AREA());
 puts("PASS regional search, strict distance, height field, suppressed links and physical endpoint");
 reset(&f);cache_start(&f);
 f.request.pursue=1;f.request.targetNode=3;f.request.targetValid=1;
 CHECK(ROUTE()&&!f.result.goalQueries&&f.result.targetNode==3&&f.result.goal.node==3);
 CHECK(f.result.action==C1PN_ACTOR_ROUTE_BUILT);
 f.request.targetNode=4;CHECK(!ROUTE());
 f.request.targetNode=-2;CHECK(!ROUTE());
 f.request.targetNode=3;f.request.nodeSlot=4;CHECK(!ROUTE());
 f.request.nodeSlot=0;f.request.tagLinked=1;CHECK(!ROUTE());
 f.request.tagLinked=0;f.request.targetValid=2;CHECK(!ROUTE());
 f.request.targetValid=0;f.request.targetFallback=2;CHECK(!ROUTE());
 f.request.targetFallback=0;f.request.pursue=2;CHECK(!ROUTE());
 reset(&f);cache_start(&f);
 f.request.pursue=1;f.request.targetNode=-1;
 CHECK(ROUTE()&&f.result.goalQueries==1&&f.result.targetNode==3&&f.result.targetValid);
 CHECK(f.result.goal.node==3&&f.result.action==C1PN_ACTOR_ROUTE_BUILT);
 reset(&f);cache_start(&f);old_path(&f,3,3,0);
 f.request.pursue=1;f.request.targetNode=-1;
 CHECK(ROUTE()&&!f.result.goalQueries&&f.result.action==C1PN_ACTOR_ROUTE_RETAINED);
 puts("PASS pursuit, both caches, invalid target, linked, mixed and retained route");
 reset(&f);cache_start(&f);
 f.request.nodeSlot=4;
 CHECK(!run(&f,"physical_endpoint",C1PN_ACTOR_ROUTE_BUILT,0,0,3,1,0,0));
 CHECK(f.result.goal.node==3);
 f.request.nodeSlot=5;CHECK(!ROUTE());
 f.request.nodeSlot=1;CHECK(!ROUTE());
 f.request.nodeSlot=4;f.request.moveAllowanceSquared=1;CHECK(!ROUTE());
 f.request.moveAllowanceSquared=0;f.request.tagLinked=1;CHECK(!ROUTE());
 reset(&f);cache_start(&f);old_path(&f,3,3,0);
 f.request.nodeSlot=4;
 CHECK(!run(&f,"physical_retained",C1PN_ACTOR_ROUTE_RETAINED,0,0,3,-1,0,0));
 f.request.nodeSlot=1;CHECK(!ROUTE());
 f.request.nodeSlot=5;CHECK(!ROUTE());
 f.request.nodeSlot=4;
 C1PFSetFloat(f.before.words,0x38c,112);
 memset(f.before.words+28*4,0x5a,28*28);
 f.links[0].blocked[2]=f.links[1].blocked[2]=1;
 CHECK(ROUTE()&&f.result.action==C1PN_ACTOR_ROUTE_EMPTY&&!memcmp(&f.before,&f.after,sizeof(f.before)));
 f.links[0].blocked[2]=f.links[1].blocked[2]=0;
 CHECK(ROUTE()&&f.result.action==C1PN_ACTOR_ROUTE_BUILT&&f.after.actor0774==329);
 CHECK(!memcmp(f.before.words+4*28,f.after.words+4*28,28*28));
 reset(&f);cache_start(&f);f.request.nodeSlot=4;f.records[3][0x2a]=1;
 CHECK(ROUTE()&&f.result.goalQueries==1&&f.result.action==C1PN_ACTOR_ROUTE_EMPTY);
 CHECK(C1PNActorRoute(&f.after,&f.result,&f.before,&f.graph,&f.request,openSight,trace,NULL,&f));
 CHECK(f.result.goalQueries==1&&f.result.action==C1PN_ACTOR_ROUTE_BUILT);
 CHECK(f.result.goal.node!=3);
 C1NTreeFree((C1NTree*)f.graph.tree);
 {
  unsigned char p[984]={0};
  float start[3]={0},target[3]={0};
  C1PFSetFloat(p,0x398,1);C1PFSetFloat(p,0x3ac,80);
  C1PFSetShort(p,0x388,0);
  for(i=-100;i<=100;i++){
   target[0]=85;target[1]=(float)i;
   CHECK(C1AC14PathNear(p,start,target,100)==(i>-10&&i<10));
  }
  target[0]=505;target[1]=0;
  CHECK(!C1AC14PathNear(p,start,target,100));
  C1PFSetFloat(p,0,500);C1PFSetFloat(p,12,1);C1PFSetFloat(p,20,20);
  C1PFSetShort(p,0x388,1);
  CHECK(C1AC14PathNear(p,start,target,100)==1);
  C1PFSetShort(p,0x388,32);
  CHECK(C1AC14PathNear(p,start,target,100)==-1);
 }
 puts("PASS physical endpoint, no-route retention, replacement, substitution, deadline and enemy radius");
 return 0;
}
"""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--evidence", type=Path, default=ROOT / "docs/optimization/native-game-runtime/evidence/iteration-0376",
                        help="Directory holding actor_route_probe.c")
    args = parser.parse_args()
    host = (GAME / "gsc_host/g_cod1_actor_map_combat.inc").read_text(encoding="utf-8")
    a = host.index("static int C1AC14Segment(")
    b = host.index("\n}", host.index("static int C1AC14PathNear(", a)) + 2
    code = CHECK.replace("/* cover distance */", host[a:b])
    archived = args.evidence / "actor_route_probe.c"
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        # Match the campaign overlay for relative includes inside shared headers.
        for folder in (ROOT / "src/game", GAME):
            for header in folder.glob("bg_cod1_*.h"):
                (path / header.name).write_bytes(header.read_bytes())
        (path / archived.name).write_bytes(archived.read_bytes())
        (path / "travel.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "travel.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "travel.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
