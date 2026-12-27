"""Exercise repeated setgoalnode with native path counts and a retained cursor."""
from pathlib import Path
import argparse
import hashlib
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
static void vectors(void){
 static const float targets[][3]={
  {400,0,30},{400,-0.f,30},{-600,30,20},{-573,30,20},{-573.0625f,30,20},
  {-600,30,100},{-600,30,99.999f},{10,20,30}};
 static const unsigned words[]={0,0,1|(4<<16),32|(32<<16)};
 static const short cursors[]={0,5,0,31};
 static const float radii[]={0,27,72};
 FILE *stream=fopen("vectors.bin","wb");
 assert(stream);
 for(int state=0;state<3;state++)for(int claim=0;claim<3;claim++)
 for(int enemy=0;enemy<2;enemy++)for(int c=0;c<4;c++)
 for(int r=0;r<3;r++)for(int g=0;g<8;g++)for(int oldrange=0;oldrange<2;oldrange++){
  C1PostinitPosition p={0},before;
  p.position[0]=-600;p.position[1]=30;p.position[2]=20;
  p.goal[0]=400;p.goal[2]=30;p.radius=radii[r];p.cell20=124;
  p.plannedBase=4;p.node8=state!=0;p.node4c=state==2?3:0;p.node40=claim==2?3:claim?4:0;p.enemy=enemy;
  p.path6f4=words[c];p.cursor6fa=cursors[c];p.cell774=1000;p.cell7e4=0x11223344;
  p.cell78f=(unsigned char)oldrange;
  before=p;
  assert(!C1MappedPositionTargetApply(&p,targets[g],1,!enemy,state,claim));
  assert(!C1MappedPositionTargetApply(&p,targets[g],1,enemy,!state,claim));
  assert(!C1MappedPositionTargetApply(&p,targets[g],1,enemy,state,!claim));
  assert(!memcmp(&before,&p,sizeof(p)));
  assert(C1MappedPositionTargetApply(&p,targets[g],1,enemy,state,claim));
  assert(p.node40==(state==2&&claim==2&&g>=2?0:before.node40));
  assert(!p.node4c||p.node4c==before.node4c);
  {
   uint32_t row[13]={p.node8,!!p.node40,!!p.node4c,p.enemy};
   memcpy(row+4,p.goal,12);memcpy(row+7,&p.cell20,4);
   row[8]=p.path6f4;row[9]=(unsigned)p.cursor6fa;
   row[10]=p.cell774;row[11]=p.cell7e4;row[12]=p.cell78f;
   assert(fwrite(row,sizeof(row),1,stream)==1);
  }
 }
 assert(!fclose(stream));
}
int main(void){
 vectors();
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
        # Controlled 739A0 results. The rows contain state flags, coordinates and
        # path cells only. There are no native addresses or mission resources.
        rows = (path / "vectors.bin").read_bytes()
        assert len(rows) == 3456 * 13 * 4
        assert hashlib.sha256(rows).hexdigest() == "c02c361ba09109cfe0878875dc042e630524e776c9f362d5451582c72d49749b"
        print("PASS 3456 position writes with follow, claim, radius and path boundaries")


if __name__ == "__main__":
    main()
