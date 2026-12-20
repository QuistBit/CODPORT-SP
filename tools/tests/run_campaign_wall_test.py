"""Retained movement contact, retry and finish boundaries on x86."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include <string.h>
#include "bg_cod1_actor_path_wall.h"

int main(void){
 unsigned char p[C1PF_BYTES]={0},old[C1PF_BYTES],body[C1AP_BYTES];
 float from[3]={10,20,30},to[3]={12,20,-999},delta[3]={8,0,3};
 int i,k;
 C1PFSetShort(p,0x380,2);C1PFSetShort(p,0x382,2);
 C1PFSetFloat(p,0x3b0,8);
 C1PFSetFloat(p,12,1);
 assert(!C1PWActive(p));
 C1PFSetFloat(p,0x3d0,1);
 assert(C1PWActive(p));
 C1PFSetFloat(p,0x3d0,0);
 C1PFSetShort(p,0x382,3);
 assert(C1PWActive(p));
 memcpy(old,p,sizeof(p));
 for(i=0;i<9;i++){
  switch(i){
   case 0:C1PFSetShort(p,0x380,1);break;
   case 1:C1PFSetShort(p,0x382,1);break;
   case 2:C1PFSetShort(p,0x382,33);break;
   case 3:C1PFSetShort(p,0x386,-1);break;
   case 4:C1PFSetShort(p,0x386,1);break;
   case 5:C1PFSetWord(p,24,~0u);break;
   case 6:C1PFSetWord(p,52,~0u);break;
   case 7:C1PFSetWord(p,0x3b8,32);break;
   case 8:C1PFSetFloat(p,0x3b0,.001f);break;
  }
  assert(!C1PWActive(p));
  memcpy(p,old,sizeof(p));
 }
 for(i=-1;i<=1;i++)for(k=0;k<16;k++){
  C1PWTurn turn={0};
  float hit[2]={0,(float)i},normal[2]={0,3},v[3]={8,0,3};
  unsigned side=i<0?4:8;
  double x=i<0?6:-6;
  int mixed=k&(side^12);
  float expect=mixed?(float)(x*.33f+8): (float)x;
  assert(C1PWAdjust(p,k,hit,normal,v,&turn));
  assert(turn.side==side&&turn.length==6&&normal[1]==1);
  assert(v[0]==expect&&v[1]==0&&v[2]==3);
  assert(C1PWAdjust(p,k,hit,normal,v,&turn));
  expect=mixed?(float)(x*.75*.33f+expect):(float)(x*.75);
  assert(v[0]==expect&&v[1]==0&&v[2]==3&&turn.length==6);
 }
 assert(!memcmp(p,old,sizeof(p)));
 assert(!C1PWRebuild(p,0,4,from,to,delta));
 assert(!C1PWRebuild(p,4,0,from,to,delta));
 assert(!C1PWRebuild(p,4,4,from,to,delta));
 assert(C1PWRebuild(p,5,8,from,to,delta));
 to[0]=11.999f;
 assert(C1PWRebuild(p,0,4,from,to,delta));
 to[0]=12;
 C1PFSetFloat(p,0x3b0,.001f);
 assert(C1PWRebuild(p,0,0,from,to,delta));
 C1PFSetFloat(p,0x3b0,.00101f);
 assert(!C1PWRebuild(p,0,0,from,to,delta));
 for(i=0;i<64;i++){
  int valid=!!(i&1),fallback=!!(i&2);
  int adjust=!valid||fallback||((i&28)==28);
  float budget=(i&32)?96.f:.001f;
  memset(body,0,sizeof(body));
  C1PFSetFloat(p,0x3b0,budget);
  C1PFSetFloat(p,0x3a0,(i&4)?4.001f:4);
  C1PFSetShort(p,0x38a,38);
  C1APSetF(body,8,(i&8)?30.f:31.f);C1APSetF(body,0x14,77);
  C1APSetF(body,0x2c,1);C1APSetF(body,0x30,-3);C1APSetF(body,0x34,(i&16)?3.f:0.f);
  C1PWFinish(p,body,from,valid,fallback);
  assert(C1APF(body,0)==(adjust?11:0)&&C1APF(body,4)==(adjust?17:0));
  assert(C1APF(body,8)==(adjust?((i&16)?33:30):((i&8)?30:31)));
  assert(C1APF(body,0x14)==(adjust?0:77));
  assert(C1PFShort(p,0x38a)==(adjust?2047:38));
  assert(C1PFFloat(p,0x3b0)==(adjust&&budget<64?64:budget));
 }
 puts("PASS segment bounds, both retries, progress threshold, 64 movement finishes");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "wall.c").write_text(FIXTURE, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/I" + str(ROOT / "tools/source-revisions/campaign/src/game"),
                        "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"), *flags, "wall.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "wall.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
