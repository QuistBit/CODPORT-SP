"""Directed bad-place geometry and native command parameter conversions."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, CAMPAIGN

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include "bg_cod1_badplace.h"
static const float zero[3]={0},east[3]={1,0,0};
static int hit(const C1BPVolume *v,float ax,float ay,float az,float bx,float by,float bz){
 float a[]={ax,ay,az},b[]={bx,by,bz};
 C1BPSource from;
 return C1BPSourceNear(v,a,&from)&&C1BPEnters(v,&from,a,b);
}
/* Integer 2D check, separate from the quadratic roots. Use a center for
 * which the full-circle trig residual rounds away. Degenerate equal-length
 * links, tangency, endpoints on the boundary and both directions included. */
static int grid(void){
 const float o[]={1000,2000,300};
 C1BPShape s;
 C1BPVolume v;
 int count=0;
 assert(C1BPDefine(&s,o,4,8,NULL,0,0)&&C1BPPrepare(&v,&s));
 assert(!memcmp(v.center,o,8));
 for(int x=-8;x<=8;x++)for(int y=-8;y<=8;y++){
  for(int a=-8;a<=8;a++)for(int b=-8;b<=8;b++){
   int aa=x*x+y*y,bb=a*a+b*b,dx=a-x,dy=b-y;
   int t=-(x*dx+y*dy),length=dx*dx+dy*dy,cross=x*b-y*a;
   int inside=aa<=16||bb<=16||(t>0&&t<length&&cross*cross<16*length);
   int truth=bb<=aa&&inside;
   assert(hit(&v,x+1000.0f,y+2000.0f,300,a+1000.0f,b+2000.0f,300)==truth);
   count++;
  }
 }
 return count;
}
static void cylinder(void){
 C1BPShape s;
 C1BPVolume v;
 assert(C1BPDefine(&s,zero,8,10,NULL,0,0)&&C1BPPrepare(&v,&s));
 assert(v.full&&!v.narrow&&s.halfHeight==5&&s.end==360);
 assert(hit(&v,-16,0,0,1,0,0)&&!hit(&v,1,0,0,-16,0,0));
 assert(!hit(&v,0,-16,5,0,0,5)&&!hit(&v,0,-16,-5,0,0,-5));
 assert(hit(&v,0,-16,5,0,0,4)&&hit(&v,0,-16,-5,0,0,-4));
 assert(!hit(&v,-264,0,0,0,0,0)&&hit(&v,-263,0,0,0,0,0));
 assert(!hit(&v,-16,0,133,0,0,-10)&&hit(&v,-16,0,132,0,0,-10));
 assert(!hit(&v,0,-24,0,0,-9,0));
 assert(!hit(&v,8,-24,0,8,12,0)&&hit(&v,7,-24,0,7,12,0));
 assert(hit(&v,0,-24,0,0,12,0));
 assert(hit(&v,0,-24,-20,0,12,20));
 assert(hit(&v,0,-24,17,0,12,1));
 assert(!hit(&v,0,-24,60,0,12,0));
 assert(!hit(&v,0,-24,-60,0,12,0));
 assert(!C1BPDefine(&s,NULL,1,2,NULL,0,0)&&!C1BPDefine(&s,zero,NAN,2,NULL,0,0));
 s.end=361;assert(!C1BPPrepare(&v,&s));
}
static void arc(void){
 float direction[]={0,-1,50};
 C1BPShape s;
 C1BPVolume v;
 assert(C1BPDefine(&s,zero,1500,400,east,20,0)&&C1BPPrepare(&v,&s));
 assert(v.narrow&&!v.full&&s.start==340&&s.end==0&&v.center[0]>970&&v.center[1]<-160);
 assert(hit(&v,1600,-30,0,1400,-20,0));
 assert(!hit(&v,1600,30,0,1400,20,0));
 assert(!hit(&v,1600,-900,0,1100,-800,0));
 assert(hit(&v,100,0,0,200,0,0)&&!hit(&v,200,0,0,100,0,0));
 assert(C1BPDefine(&s,zero,64,100,direction,0,90)&&s.start==270&&s.end==0);
 assert(C1BPDefine(&s,zero,64,100,zero,0,360)&&s.start==0&&s.end==360);
 assert(C1BPDefine(&s,zero,64,100,east,0,180)&&C1BPPrepare(&v,&s)&&!v.narrow);
 assert(C1BPDefine(&s,zero,64,100,east,0,270)&&C1BPPrepare(&v,&s));
 assert(hit(&v,-60,-8,0,-50,-8,0)&&!hit(&v,60,-8,0,50,-8,0));
 assert(C1BPDefine(&s,zero,64,100,east,0,0)&&C1BPPrepare(&v,&s)&&v.zero);
 assert(hit(&v,5,-2,0,10,2,0)&&!hit(&v,5,2,0,10,4,0));
 assert(!C1BPDefine(&s,zero,1,2,east,-1,5)&&!C1BPDefine(&s,zero,1,2,east,5,-1));
}
int main(void){
 int n,ms;
 assert(C1BPDuration(-1,&ms)&&ms==-1000);
 assert(C1BPDuration(3,&ms)&&ms==3000);
 assert(C1BPDuration(0,&ms)&&ms==0);
 assert(C1BPDuration(0.00001f,&ms)&&ms==1);
 assert(C1BPDuration(0.1234f,&ms)&&ms==124);
 assert(!C1BPDuration(NAN,&ms)&&!C1BPDuration(3e7f,&ms)&&ms==124);
 n=grid();cylinder();arc();
 printf("PASS %d directed grid checks, cylinder and arc boundaries, durations\n",n);
 return 0;
}
"""


def run_check(source, asan):
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "links.c").write_text(source, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", *flags,
                        "/I", CAMPAIGN / "src/game", "/I", ROOT / "src/game",
                        "links.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "links.exe"], cwd=path, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    run_check(CHECK, parser.parse_args().asan)
