"""Deterministic x86 path displacements with independent XAnim samples."""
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
#include "bg_cod1_actor_path_step14.h"

static void straight(unsigned char*p,int d,float length,float dz){
 memset(p,0,C1PF_BYTES);
 C1PFSetShort(p,0x380,1);C1PFSetShort(p,0x382,1);
 C1PFSetFloat(p,0x3b0,64);
 C1PFSetFloat(p,0x3c8+4*(d&1),d>=2?-length:length);C1PFSetFloat(p,0x3d0,dz);
}
int main(void){
 static const float strides[7][3]={{0,0,0},{.5f,0,.25f},{0,1.5f,0},{3,4,0},{4,-3,8},{10,0,0},{0,-300,0}};
 static const float lengths[7]={0,.5f,1.5f,5,5,10,300};
 unsigned char path[C1PF_BYTES],saved[C1PF_BYTES];
 float position[3]={0},root[3]={3,4,1};
 int d,i,j,k,cases=0,invalid=0;
 C1PathStep next,before;
 C1PathHeading h={0},old;
 for(d=0;d<4;d++)for(i=0;i<7;i++)for(j=1;j<=4;j++){
  const float distance=(float)(j*j),sign=d>=2?-1.f:1.f;
  const float travel=lengths[i]<distance?lengths[i]:distance;
  straight(path,d,distance,distance*.25f);memcpy(saved,path,sizeof(saved));
  memset(&h,0,sizeof(h));
  for(k=0;k<23;k++){
   float diff;
   old=h;
   assert(C1PathStepPrepare(&next,path,&h,position,strides[i]));
   assert(!memcmp(saved,path,sizeof(path))&&!memcmp(&h,&old,sizeof(h)));
   assert(next.step==lengths[i]&&next.history.next==(unsigned)((k+1)%10));
   assert(next.delta[d&1]==sign*travel&&next.delta[(d&1)^1]==0&&next.delta[2]==travel*.25f);
   assert(next.history.direction[k%10][d&1]==sign);
   if(k>0)assert(fabsf(next.history.direction[(k+9)%10][d&1]-.9f*sign)<1e-6f);
   diff=fabsf(next.heading-90*d);
   assert(diff<.006f||diff>359.994f);
   h=next.history;++cases;
  }
 }
 straight(path,0,64,0);memset(&h,0,sizeof(h));
 for(i=0;i<10;i++){
  assert(C1PathStepPrepare(&next,path,&h,position,root));h=next.history;
 }
 straight(path,1,64,0);
 for(i=0;i<10;i++){
  float last=i?next.heading:0;
  assert(C1PathStepPrepare(&next,path,&h,position,root));
  assert(next.heading>last&&next.heading<=90.006f);h=next.history;++cases;
 }
 assert(next.heading>89.994f);
 before=next;
#define REJECT(test) do { assert(!(test));assert(!memcmp(&next,&before,sizeof(next)));++invalid; } while(0)
 h.next=10;REJECT(C1PathStepPrepare(&next,path,&h,position,root));h.next=0;
 h.direction[3][0]=INFINITY;REJECT(C1PathStepPrepare(&next,path,&h,position,root));h.direction[3][0]=0;
 root[0]=NAN;REJECT(C1PathStepPrepare(&next,path,&h,position,root));root[0]=3;
 REJECT(C1PathStepPrepare(&next,next.path,&h,position,root));
 REJECT(C1PathStepPrepare(&next,path,&next.history,position,root));
 REJECT(C1PathStepPrepare(&next,path,&h,next.delta,root));
 REJECT(C1PathStepPrepare(&next,path,&h,position,next.delta));
 REJECT(C1PathStepPrepare(&next,NULL,&h,position,root));
 C1PFSetShort(path,0x380,0);REJECT(C1PathStepPrepare(&next,path,&h,position,root));
 C1PFSetShort(path,0x380,2);C1PFSetShort(path,0x382,8);C1PFSetWord(path,0x3b8,4);
 REJECT(C1PathStepPrepare(&next,path,&h,position,root));
 printf("PASS path step=%d atomic rejection=%d\n",cases,invalid);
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
        # Resolve nested path headers in the same order as --campaign.
        for folder in (ROOT / "src/game", ROOT / "tools/source-revisions/campaign/src/game"):
            for header in folder.glob("bg_cod1_*.h"):
                (path / header.name).write_bytes(header.read_bytes())
        (path / "step.c").write_text(FIXTURE, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/I" + str(ROOT / "tools/source-revisions/campaign/src/game"),
                        "/I" + str(ROOT / "src/game"), *flags, "step.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "step.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
