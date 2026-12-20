"""Clip an Actor route to the horizontal and vertical limits of the scripted goal."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include "bg_cod1_path_goal.h"
static void line(unsigned char*p,int n){
 memset(p,0,C1PF_BYTES);
 C1PFSetShort(p,0x380,n);C1PFSetShort(p,0x382,n);
 C1PFSetShort(p,0x384,-1);C1PFSetShort(p,0x388,n-1);
 C1PFSetFloat(p,0x3b4,200);C1PFSetWord(p,0x3b8,5);
 for(int i=0;i<n;i++){
  unsigned k=i*28;
  C1PFSetFloat(p,k,(float)(n-1-i)*64);C1PFSetWord(p,k+24,(unsigned)i+10);
  if(i+1<n){C1PFSetFloat(p,k+12,1);C1PFSetFloat(p,k+20,64);}
 }
 memcpy(p+0x38c,p,12);C1PFSetFloat(p,0x3c4,64);
}
int main(void){
 unsigned char p[C1PF_BYTES],saved[C1PF_BYTES];
 float g[3]={0};
 int keep,count=0;
 for(int n=2;n<=32;n++)for(int k=0;k<n-1;k++){
  line(p,n);
  int radius=64*k+32;
  assert(C1PGClip(p,g,(float)radius,&keep)&&keep);
  assert(C1PFShort(p,0x380)==k+2&&C1PFShort(p,0x382)==k+2);
  assert(C1PFShort(p,0x384)==-1&&C1PFFloat(p,0)==radius&&C1PFFloat(p,20)==32);
  assert(C1PFWord(p,24)==UINT32_MAX&&C1PFFloat(p,0x38c)==radius&&C1PFWord(p,0x3b8)==1);
  count++;
 }
 line(p,3);C1PFSetFloat(p,8,160);
 assert(C1PGClip(p,g,200,&keep)&&keep&&C1PFFloat(p,0)==96&&C1PFFloat(p,8)==80);
 line(p,3);C1PFSetShort(p,0x386,1);
 assert(C1PGClip(p,g,96,&keep)&&keep&&C1PFShort(p,0x380)==2&&C1PFFloat(p,0)==64);
 line(p,3);memcpy(saved,p,sizeof(p));g[2]=81;
 assert(C1PGClip(p,g,500,&keep)&&!keep&&!memcmp(p,saved,sizeof(p)));g[2]=0;
 assert(C1PGClip(p,g,128,&keep)&&keep&&!memcmp(p,saved,sizeof(p)));
 assert(!C1PGClip(p,g,-1,&keep)&&!C1PGClip(p,g,NAN,&keep)&&!memcmp(p,saved,sizeof(p)));
 C1PFSetShort(p,0x380,33);memcpy(saved,p,sizeof(p));
 assert(!C1PGClip(p,g,50,&keep)&&!memcmp(p,saved,sizeof(p)));
 printf("PASS %d path clips, height, traversal, limits and rejected geometry\n",count);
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
        (path / "path_goal.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "path_goal.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "path_goal.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
