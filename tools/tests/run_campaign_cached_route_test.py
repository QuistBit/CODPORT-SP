"""Check the cached physical start used to test a change of formation point."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include "bg_cod1_path_search.h"
#include "bg_cod1_path_navigation.h"
typedef struct {int sight,physics,hide,refuse;} Test;
static int sight(void*p,const float*a,const float*b,const float*c,const float*d,
                 unsigned pass,unsigned skip,unsigned mask,int*hit){
 Test*t=p;
 assert(a&&b&&c&&d&&pass==2047&&skip==2047&&mask==0x820011);
 t->sight++;*hit=t->hide;return !t->refuse;
}
static int trace(void*p,int capsule,const float*a,const float*b,const float*lo,const float*hi,
                 int pass,uint32_t mask,c1mmp14Trace_t*out){
 Test*t=p;
 assert(a&&b&&lo&&hi&&pass>=0&&pass<=2047);
 t->physics++;memset(out,0,sizeof(*out));
 out->world=1;out->normal[2]=1;
 if(b[2]<a[2]&&b[0]==a[0]&&b[1]==a[1]){
  out->fraction=0;memcpy(out->end,a,12);
 }else{
  out->fraction=1;memcpy(out->end,b,12);
 }
 return 1;
}
static int run(const C1PNGraph*g,int start,int team,const float*goal,int hidden,int refused,int route){
 Test ctx={0,0,hidden,refused};
 float origin[3]={0};
 unsigned char input[C1PF_BYTES]={0},saved[C1PF_BYTES],out[C1PF_BYTES],prior[C1PF_BYTES];
 int native=-7,ok;
 C1PFSetShort(input,0x38a,2047);
 C1PFSetFloat(input,0x3b0,32768);
 C1PFSetWord(input,0x3bc,1123);
 memcpy(saved,input,sizeof(saved));
 memset(out,0x59,sizeof(out));memcpy(prior,out,sizeof(out));
 if(start==-1)ok=C1PNRoute(out,&native,input,g,origin,goal,team,1,7100,sight,trace,NULL,&ctx);
 else ok=C1PNRouteFrom(out,&native,input,g,origin,goal,team,1,7100,sight,trace,NULL,&ctx,start);
 assert(!memcmp(saved,input,sizeof(saved)));
 if(route<0)assert(!ok&&native==-7&&!memcmp(prior,out,sizeof(out)));
 else{
  assert(ok&&native==route);
  if(!route)assert(!memcmp(saved,out,sizeof(out)));
  else assert(C1PFShort(out,0x380)>0&&C1PFWord(out,0x3bc)==7100);
 }
 return ctx.sight;
}
int main(void){
 /* Origin is in a separate component from the cached start. The
  * component containing the goal can also be blocked for one team. */
 unsigned char records[4*116]={0};
 C1PSNode nodes[4]={0};
 C1PSLink links[4]={0};
 for(int i=0;i<4;i++){
  nodes[i].active=1;nodes[i].first=i;nodes[i].origin[0]=400.f*i;
  links[i].distance=400;links[i].target=i^1;
  records[116*i+0x20]=records[116*i+0x24]=1;
  memcpy(records+116*i+0x38,nodes[i].origin,12);
 }
 C1NTree*tree=C1NTreeBuild(records,sizeof(records),4);
 C1PNGraph g={records,4,tree,nodes,links,4};
 assert(tree&&C1PNGraphMatchesSearch(&g));
 for(int team=0;team<=3;team++){
  for(int n=0;n<8;n++){
   float goal[3]={1200,0,0};
   assert(!run(&g,-1,team,goal,0,0,0));
   assert(!run(&g,0,team,goal,0,0,0));
   assert(!run(&g,2,team,goal,0,0,1));
   assert(!run(&g,3,team,goal,0,0,1));
   links[2].blocked[team]=1;
   assert(!run(&g,2,team,goal,0,0,0));
   assert(!run(&g,2,team^1,goal,0,0,1));
   links[2].blocked[team]=0;
   goal[1]=(float)(32+n*20);
   assert(run(&g,2,team,goal,0,0,1)==1);
   assert(run(&g,2,team,goal,1,0,0)==1);
   assert(run(&g,2,team,goal,0,1,-1)==1);
   assert(!run(&g,-2,team,goal,0,0,-1));
   assert(!run(&g,4,team,goal,0,0,-1));
   goal[1]=193;
   assert(!run(&g,2,team,goal,0,0,0));
  }
 }
 C1NTreeFree(tree);
 puts("PASS 384 route probes, separate start components, team blocking, misses and provider failures");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "cached.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "cached.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "cached.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
