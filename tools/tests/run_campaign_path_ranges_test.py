"""Exercise campaign path and nearest checks against native floating-point predicates."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <xmmintrin.h>
#include "bg_cod1_path_search.h"
#include "bg_cod1_node_candidates.h"

static C1PSNode nodes[3];
static C1PSLink link;
static float zero[3];
static unsigned char store[116*3+1];
static unsigned char *records=store+1; /* physical records may be unaligned */
static unsigned order[3]={0,1,2};
static C1NTreeNode leaf={-1,0,0,3};
static C1NTree tree={3,1,order,&leaf};

static void search(int expected){
 C1PSScratch scratch[3],before[3]; C1PSResult result,prior;
 memset(scratch,0x93,sizeof(scratch));memcpy(before,scratch,sizeof(scratch));
 memset(&result,0x35,sizeof(result));memcpy(&prior,&result,sizeof(result));
 /* The last node and its active link must be checked even for start == goal. */
 assert(C1PSRunQuery(nodes,3,&link,1,0,0,0,zero,NULL,NULL,0,
       scratch,&result,NULL,NULL,NULL)==expected);
 if(!expected){
  assert(!memcmp(scratch,before,sizeof(scratch))&&!memcmp(&result,&prior,sizeof(result)));
 }else{
  assert(result.found&&!result.expanded&&!result.relaxed&&!result.reopened);
  assert(!scratch[2].seen&&scratch[2].next==-1&&scratch[2].parent==-1);
 }
}

static void nearest(int expected){
 C1NQCandidate candidates[3],before[3];unsigned count=0x5a5a5a5au;
 memset(candidates,0x6a,sizeof(candidates));memcpy(before,candidates,sizeof(candidates));
 /* The mask excludes the last row, which still must be checked. */
 assert(C1NQQuery(records,116*3,&tree,zero,1,1,1,candidates,3,&count)==expected);
 if(!expected){
  assert(!memcmp(candidates,before,sizeof(candidates))&&count==0x5a5a5a5au);
 }else{
  assert(count==2&&candidates[0].node==0&&candidates[1].node==1);
  assert(candidates[0].distanceSquared==0&&candidates[1].distanceSquared==0);
  assert(!memcmp(candidates+2,before+2,sizeof(*candidates)));
 }
}

static void check(unsigned bits,unsigned axis){
 float value;int coordinate,distance;
 memcpy(&value,&bits,4);
 coordinate=!(!isfinite(value)||fabsf(value)>1000000);
 distance=!(!isfinite(value)||value<0||value>1000000);
 memcpy(nodes[2].origin+axis,&bits,4);
 memcpy(records+2*116+0x38+4*axis,&bits,4);
 search(coordinate);nearest(coordinate);
 memset(nodes[2].origin+axis,0,4);memset(records+2*116+0x38+4*axis,0,4);
 memcpy(&link.distance,&bits,4);search(distance);
 if(!distance){
  nodes[2].active=0;search(1);nodes[2].active=1;search(0);
 }
 link.distance=0;
}

int main(void){
 static const unsigned words[]={0u,1u,0x007fffffu,0x00800000u,0x00800001u,
   0x3f800000u,0x497423ffu,0x49742400u,0x49742401u,0x7f7fffffu,0x7f800000u,
   0x7f800001u,0x7fbfffffu,0x7fc00000u,0x7fffffffu};
 unsigned previous=_mm_getcsr(),mask=0x8040u,one=1,cases=0;
 nodes[2].active=1;
 memcpy(records+2*116+0x24,&one,4);
 search(1);nearest(1);
 for(unsigned mode=0;mode<4;mode++){
  unsigned random=2003;
  _mm_setcsr((previous&~mask)|((mode&1)?0x40u:0)|((mode&2)?0x8000u:0));
  for(unsigned i=0;i<sizeof(words)/sizeof(words[0]);i++){
   for(unsigned sign=0;sign<2;sign++)for(unsigned j=0;j<3;j++){
    check(words[i]^(sign<<31),j);cases++;
   }
  }
  for(unsigned j=0;j<1024;j++){
   random^=random<<13;random^=random>>17;random^=random<<5;
   check(random,j%3);cases++;
  }
 }
 _mm_setcsr(previous);
 /* Confirm fresh shape and order checks after alternating successful reads. */
 search(1);link.target=3;search(0);link.target=0;search(1);
 nearest(1);order[2]=0;nearest(0);order[2]=2;nearest(1);
 leaf.b=2;nearest(0);leaf.b=3;nearest(1);
 printf("path and node ranges: %u values across four MXCSR modes\n",cases);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "ranges.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"),
                        "ranges.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "ranges.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
