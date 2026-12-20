"""Exercise repeated setgoalnode with native path counts and a retained cursor."""
from pathlib import Path
import argparse
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include "g_cod1_actor_postinit_target.h"

static const float nearGoal[3]={12,7,9},farGoal[3]={2000,300,0};
static unsigned reject,accepted,bound;
static void checkBound(C1PostinitPosition p,const float*goal,int running){
 C1PostinitPosition other=p,old;
 assert(C1MappedNodeTargetApply(&other,goal,running,0));
 p.enemy=1;
 old=p;
 assert(!C1MappedNodeTargetApply(&p,goal,running,0)&&!memcmp(&old,&p,sizeof(p)));
 assert(C1MappedNodeTargetApply(&p,goal,running,1));
 other.enemy=1;
 assert(!memcmp(&other,&p,sizeof(p)));
 old=p;p.enemy=old.enemy=0;
 assert(!C1MappedNodeTargetApply(&p,goal,running,1)&&!memcmp(&old,&p,sizeof(p)));
 bound++;
}
static void check(C1PostinitPosition p,const float *target,int expected) {
 C1PostinitPosition before=p;
 assert(C1RunningNodeTargetApply(&p,target)==expected);
 if(!expected){
  ++reject;assert(!memcmp(&before,&p,sizeof(p)));return;
 }
 ++accepted;
 assert(p.cell20==-1&&p.cursor6fa==before.cursor6fa);
 if(target==nearGoal||target==farGoal){
  assert(!memcmp(p.goal,target,12)&&!p.path6f4&&!p.cell774&&!p.cell7e4&&!p.node8);
  assert(p.cell78f==(target==nearGoal));
 }else{
  before.cell20=-1;
  assert(!memcmp(&before,&p,sizeof(p)));
 }
}
int main(void){
 C1PostinitPosition p={0};
 float equivalent[3]={-0.0f,20,7},bad[3]={1,NAN,4};
 int total,count,lower;
 p.goal[1]=20;p.goal[2]=7;p.cell20=90;p.cell7e4=9;
 p.cell774=771;p.cell78f=15;p.radius=512;
 checkBound(p,equivalent,0);checkBound(p,nearGoal,0);checkBound(p,farGoal,0);
 for(total=1;total<=32;total++)
  for(count=1;count<=total;count++)for(lower=0;lower<count;lower++){
   C1PostinitPosition before;
   p.path6f4=(total<<16)|count;p.cursor6fa=(int16_t)lower;
   check(p,equivalent,1);check(p,nearGoal,1);check(p,farGoal,1);
   checkBound(p,equivalent,1);checkBound(p,nearGoal,1);checkBound(p,farGoal,1);
   before=p;assert(!C1PostinitTargetApply(&p,nearGoal)&&!memcmp(&before,&p,sizeof(p)));
  }
 p.path6f4=0;p.cursor6fa=3;check(p,nearGoal,1);
 p.path6f4=7|(7<<16);p.cursor6fa=7;check(p,nearGoal,0);
 p.cursor6fa=-1;check(p,nearGoal,0);p.cursor6fa=0;
 p.path6f4=8|(7<<16);check(p,nearGoal,0);
 p.path6f4=1|(33<<16);check(p,nearGoal,0);
 p.path6f4=1|(7<<16);p.node40=1;check(p,nearGoal,0);p.node40=0;
 p.node4c=1;check(p,nearGoal,0);p.node4c=0;p.enemy=1;check(p,nearGoal,0);p.enemy=0;
 check(p,bad,0);check(p,NULL,0);p.radius=-1;check(p,nearGoal,0);p.radius=NAN;check(p,nearGoal,0);
 p.radius=512;p.goal[0]=INFINITY;check(p,nearGoal,0);p.goal[0]=0;
 p.position[2]=NAN;check(p,nearGoal,0);p.position[2]=0;
 p.path6f4=0;assert(C1PostinitTargetApply(&p,nearGoal)&&p.cell78f==1);
 assert(!C1RunningNodeTargetApply(NULL,nearGoal));
 assert(bound==17955);
 printf("PASS mapped targets with bound enemies=%u\n",bound);
 printf("PASS reissued path target cases=%u, rejected without change=%u\n",accepted,reject);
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
        (path / "target.c").write_text(FIXTURE, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:strict",
                        "/I" + str(ROOT / "src/game"), *flags, "target.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "target.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
