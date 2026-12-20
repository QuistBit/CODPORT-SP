"""Check visible target angles and strict teammate firing-line crossings."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <math.h>
#include <string.h>
static float ActorFloatFromBits(uint32_t x){float y;memcpy(&y,&x,4);return y;}
/* pure functions */
static int degree(float ang){return (int)(ang*65536./360.+.5);}
int main(void){
 float a[]={-2,0,350},b[]={2,0,0},p[]={0,3,-90},q[]={0,-3,850};
 float keep[]={30,42,42},from[]={0,0,0},to[]={0,1,1};
 int count=0;
 for(int y=-100;y<=100;y++)for(int x=-100;x<=100;x++){
  p[0]=q[0]=(float)x;p[1]=(float)y;q[1]=(float)-y;
  int cross=(x>-2&&x<2&&y!=0);
  assert(ActorMoveCross(a,b,p,q)==cross&&ActorMoveCross(q,p,b,a)==cross);
  count++;
 }
 assert(ActorVisibleAngles(from,to,0,keep));
 assert(degree(keep[1])==16384&&keep[2]==keep[1]&&degree(keep[0])==57344);
 to[1]=.9f;
 assert(ActorVisibleAngles(from,to,90,keep)&&degree(keep[1])==16384);
 to[1]=-2;to[2]=0;
 assert(ActorVisibleAngles(from,to,90,keep)&&keep[1]==0&&keep[0]==0);
 to[0]=NAN;
 assert(!ActorVisibleAngles(from,to,0,keep)&&keep[1]==0&&keep[0]==0);
 printf("PASS crossings=%d facing, clipping, horizontal cutoff and finite output\n",count);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    code = CHECK
    host = GAME / "gsc_host"
    def function(name, prefix):
        body = (host / name).read_text(encoding="utf-8")
        start = body.index("static " + prefix + "(")
        return body[start:body.index("\n}", start) + 2]
    code = CHECK.replace("/* pure functions */", "\n".join((
        function("g_cod1_actor_registry.inc", "int ActorQuantizeAngle"),
        function("g_cod1_actor_locomotion_resources.inc", "int ActorVisibleAngles"),
        function("g_cod1_actor_may_move.inc", "double ActorMoveSide"),
        function("g_cod1_actor_may_move.inc", "int ActorMoveCross"))))
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"),
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
