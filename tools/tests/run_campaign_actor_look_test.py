"""Exercise the map Look arithmetic and node commands on Windows x86."""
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
#include "bg_cod1_actor_look14.h"
int main(void){
 c1al14State_t state={0};
 c1al14Result_t change;
 uint32_t nodes[]={4,2040,2059};
 float eye[]={77,21,64};
 float w[]={1,0,0};
 int clear=0,set=0,negative=0,positive=0;
 for(int k=0;k<720;k++){
  memset(&state,0,sizeof(state));w[0]=1;w[1]=w[2]=0;
  state.limits[0]=state.limits[1]=60;
  assert(C1AL14_Nodes(&state,nodes,1000,&change));
  assert(change.count==3&&change.command[0].kind==97&&change.command[1].kind==97&&change.command[2].kind==109);
  state=change.state;
  float goal[]={eye[0]+300,eye[1]+50,eye[2]};
  assert(C1AL14_Target(&state,goal,1600,&change));
  state=change.state;assert(state.active&&state.ready&&change.count==0);
  assert(C1AL14_Limits(&state,45,65,.1f,1050,&change));
  state=change.state;assert(change.count==0);
  for(int t=1050;t<1550;t+=50){
   if(t==1250){
    assert(C1AL14_Stop(&state,1600,&change));state=change.state;
    assert(!state.active&&!change.count);
   }
   assert(C1AL14_Step(&state,t,eye,(float)(k-360)*.5f,w,&change));
   assert(change.count<=3);
   for(unsigned j=0;j<change.count;j++){
    c1al14Command_t c=change.command[j];
    assert(c.kind==97||c.kind==109);
    assert(c.node==4||c.node==2040||c.node==2059);
    assert(c.weight>=0&&c.weight<=1&&isfinite(c.rate)&&isfinite(c.blend));
    for(unsigned u=0;u<3;u++)if(nodes[u]==c.node)w[u]=c.kind==97?0:c.weight;
    clear+=c.kind==97;set+=c.kind==109;
   }
   state=change.state;
   negative+=state.yaw<0;positive+=state.yaw>0;
  }
 }
 assert(positive==3419&&negative==3417&&!clear&&set==12724);
 printf("PASS 7200 Look steps positive=%d negative=%d clear=%d set=%d\n",positive,negative,clear,set);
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
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
