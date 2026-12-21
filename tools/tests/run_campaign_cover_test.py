"""Exercise cover direction, scoring, candidate ordering and guarded writes."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include "bg_cod1_actor_cover14.h"
int main(void){
 static const int roots[]={9,5,7,8,6,11,10,4,2,3};
 C1AC14Score s={0};
 C1AC14Hit hits[256]={0};
 C1AC14List list={0},before;
 C1AC14Node arc={0,6,{0,0,0},0};
 float enemy[3]={1000,0,0};
 unsigned i,j;
 for(i=0;i<10;i++){
  int shortArc=i==2||i==3||i==5||i==9;
  int longArc=i==0||i==1||i==3||i==5||i==7||i==8;
  arc.kind=i+2;
  for(j=0;j<360;j++){
   arc.yaw=(float)(360-j);
   /* With a negative yaw delta, truncation moves +30 to 30.00488. */
   int want=(j<=(shortArc?29u:45u)||j>=(longArc?315u:330u))?roots[i]:0;
   assert(C1AC14Arc(&arc,enemy)==want);
  }
  arc.yaw=0;enemy[0]=i==2?800.f:285.f;
  assert(C1AC14Arc(&arc,enemy)==roots[i]);
  enemy[0]-=.001f;assert(C1AC14Arc(&arc,enemy)==0);
  enemy[0]=1000;
 }
 for(i=0;i<256;i++){
  C1AC14Hit*h=hits+i;
  h->available=1;h->node.kind=2;h->node.index=i;
  h->node.position[0]=(float)(256-i);
  assert(C1AC14Rank(&s,hits,i+1,&list)&&list.count==(i<10?i+1:10));
  for(j=0;j<list.count;j++)assert(list.nodes[list.count-1-j].index==i-j);
 }
 /* A retry must refill the shortlist even when the nearest ten are
  * all inside the exclusion sphere. Slot 241 is exactly 16 units out. */
 s.retrySlot=240;
 assert(C1AC14Rank(&s,hits,256,&list)&&list.count==10);
 assert(list.nodes[9].index==240&&list.nodes[8].index==238&&list.nodes[0].index==230);
 s.retrySlot=241;
 assert(C1AC14Rank(&s,hits,256,&list)&&list.count==10&&list.nodes[9].index==239);
 {
  C1AC14Hit z={0};
  z.available=1;z.node.kind=10;z.node.index=139;
  z.node.position[2]=16;
  assert(C1AC14Rank(&s,&z,1,&list)&&list.count==1);
  z.node.position[2]=15.999f;
  assert(C1AC14Rank(&s,&z,1,&list)&&!list.count);
  z.node.position[2]=500;s.retrySlot=140;
  assert(C1AC14Rank(&s,&z,1,&list)&&!list.count);
  s.retrySlot=2049;
  assert(!C1AC14Rank(&s,&z,1,&list));
 }
 s.retrySlot=0;
 hits[255].penalty=1;hits[254].available=0;
 assert(C1AC14Rank(&s,hits,256,&list)&&list.nodes[9].index==253);
 s.planes=1;s.plane[0][0]=1;s.plane[0][2]=2;
 assert(C1AC14Weight(&s,hits+253)==81);
 s.lastSlot=254;s.last[0]=3;
 assert(C1AC14Weight(&s,hits+253)==(float)(81*.3f));
 assert(C1AC14Weight(&s,hits+252)==126);
 before=list;
 hits[255].node.index=251;
 assert(!C1AC14Rank(&s,hits,256,&list));
 hits[255].node.index=255;
 s.planes=5;assert(!C1AC14Rank(&s,hits,256,&list));
 s.planes=0;assert(!C1AC14Rank(&s,hits,257,&list));
 hits[100].node.yaw=NAN;assert(!C1AC14Rank(&s,hits,256,&list));
 assert(C1AC14Arc(&hits[100].node,enemy)<0);
 assert(!memcmp(&before,&list,sizeof(list)));
 assert(C1AC14Rank(&s,NULL,0,&list)&&!list.count);
 puts("PASS cover angles=3600 distances=20 sorted sizes=256 filters and retirement");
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
        (path / "cover.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"),
                        "cover.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "cover.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
