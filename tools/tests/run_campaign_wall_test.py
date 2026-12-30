"""Retained movement contact, retry and finish boundaries on x86."""
import argparse
import hashlib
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

/* Reference 4FEB0 with controlled 669B0 movement results and a
 * successful rebuild retaining the same count. Test the actual
 * displacements as well as the first, last and retained contacts. */
static void planes(void){
 FILE*f=fopen("planes.bin","wb");
 assert(f);
 for(int i=0;i<32768;i++){
  int mode=i>>9,now=27400,stamp=27200,retry=now+((mode&1)?50:0);
  unsigned char p[C1PF_BYTES]={0};
  float start[3]={32,0,-12},delta[3]={8,0,1},requests[3][3]={{0}},end[3];
  unsigned flags=256u|((mode&6)<<1);
  C1PWPlane first={0},current;
  C1PWTurn turn={0};
  int k;
  C1PFSetShort(p,0x380,2);C1PFSetShort(p,0x382,3);
  C1PFSetShort(p,0x384,!!(mode&8));C1PFSetShort(p,0x38a,2047);
  C1PFSetFloat(p,12,1);memcpy(p+0x3c8,start,12);
  C1PFSetWord(p,0x3b8,16);C1PFSetWord(p,0x3bc,stamp);
  C1PFSetFloat(p,0x3b0,mode&16?.001f:84.f);
  for(k=0;k<3;k++){
   int kind=(i>>(3*k))&7;
   current=(C1PWPlane){!kind?2047:kind==1?2046:414+k,kind==3?0x4000u:0,
    kind==4?stamp:kind==5?stamp-1:kind==6?stamp+1:0,kind==7};
   if(!k)first=current;
   memcpy(requests[k],delta,12);
   memcpy(end,start,12);if(!((mode+k)&2)){end[0]=40;end[2]=-11;}
   if(k==2||(!k&&current.hit==2047)||((mode&32)&&k==!!(mode&4))||
      !C1PWRetry(&current,stamp,now,retry)||(!k&&!C1PWActive(p)))break;
   float at[2]={27,((mode+k)&4)?5.f:-5.f},normal[2]={0,1};
   assert(C1PWAdjust(p,flags,at,normal,delta,&turn));
  }
  int blocked=C1PWRebuild(p,flags,turn.side,start,end,delta);
  C1PWDecision d=C1PWResolve(p,&first,&current,blocked);
  int row[]={k+1,d.rebuild,(int)((flags&~12u)|turn.side),
   (int)C1PWPublishedHit(d,current.hit,1),C1PFShort(p,0x384),C1PFShort(p,0x38a)};
  assert(!d.rebuild||C1PWPublishedHit(d,current.hit,0)==first.hit);
  assert(fwrite(row,sizeof(row),1,f)==1&&fwrite(requests,sizeof(requests),1,f)==1);
 }
 assert(!fclose(f));
}
int main(void){
 planes();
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
        data = (path / "planes.bin").read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if len(data) != 32768 * 60 or digest != "d5db6b3ac38c68a47c6db762a6be963bbcac5fbbfb9b492d41848fa0aed53e90":
            raise ValueError(f"contact decisions {len(data)} bytes, SHA-256 {digest}")
        print("PASS 32768 wall, object, disconnect and Sentient plane sequences", digest)


if __name__ == "__main__":
    main()
