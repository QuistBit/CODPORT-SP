"""Exercise shared damage scaling, bullet locations and protected actor states."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "gsc_host/g_cod1_script_damage_plan.h"
int main(void){
 static const float table[19]={1,.25f,4,4,.9f,.8f,.75f,.75f,.6f,.6f,.4f,.4f,.7f,.7f,.5f,.5f,.35f,.35f,0};
 const float dir[3]={3,4,0},zero[3]={0},bad[3]={0,NAN,0};
 C1ScriptDamage p,old;
 cod1ActorCriticalState_t q={0};
 int i,j,h,co,protect,tests=0;
 unsigned loc=99;
 q.stack[0]=2;
 for(i=0;i<19;++i)for(j=0;j<2;++j)for(h=1;h<=120;h+=7)
 for(co=0;co<3;++co)for(protect=0;protect<2;++protect){
  int wanted=i==1&&j?2:i;
  int take=(int)(96.0*table[wanted]),guard;
  if(take<1)take=1;
  q.top=!!co;q.stack[1]=co==1?9:11;
  guard=co&&protect&&take>=h;
  if(guard)take=h-1;
  assert(SDBulletPlan(96,dir,j?0x2000:0,i,table,19,h,!protect,&q,&p,&loc));
  assert(p.prevented==guard&&p.take==take&&p.after==h-take&&loc==wanted);
  assert(!memcmp(p.request,dir,sizeof(dir))&&p.hasDirection&&
     p.direction[0]==.6f&&p.direction[1]==.8f&&p.direction[2]==0);
  assert(SDPlan(SD_ACTOR,96,dir,zero,h,!protect,table[wanted],&q,&old));
  assert(old.prevented==p.prevented&&old.take==p.take&&old.after==p.after);
  ++tests;
 }
 q.top=0;q.stack[0]=6;
 for(i=0;i<19;++i)for(h=0;h>=-999;h-=3){
  int hp,take=(int)(96.0*table[i]);
  if(take<1)take=1;
  assert(SDBulletPlan(96,dir,0,i,table,19,h,0,&q,&p,&loc));
  assert(p.take==take&&p.after==h-take&&!p.prevented&&loc==(unsigned)i);
  assert(SDDeath(p.after,&hp)&&hp==(h-take< -999?-999:h-take));
  ++tests;
 }
 loc=40;old=p;
 assert(!SDBulletPlan(96,dir,0,1,table,19,INT32_MIN,1,&q,&p,&loc));
 for(i=1;i<=11;++i)if(i!=6){
  q.stack[0]=i;
  assert(!SDBulletPlan(96,dir,0,1,table,19,-1,1,&q,&p,&loc));
  assert(!SDBulletPlan(96,dir,0,1,table,19,0,1,&q,&p,&loc));
 }
 assert(!SDBulletPlan(96,zero,0,1,table,19,100,1,&q,&p,&loc));
 assert(!SDBulletPlan(96,bad,0,1,table,19,100,1,&q,&p,&loc));
 assert(!SDBulletPlan(96,dir,0,19,table,19,100,1,&q,&p,&loc));
 assert(!SDBulletPlan(96,dir,0x2000,1,table,2,100,1,&q,&p,&loc));
 assert(!SDBulletPlan(INT32_MAX,dir,0,2,table,19,100,1,&q,&p,&loc));
 q.top=COD1_CRITICAL_STACK_CAPACITY;
 assert(!SDBulletPlan(96,dir,0,1,table,19,100,1,&q,&p,&loc));
 assert(loc==40&&!memcmp(&p,&old,sizeof(p)));
 printf("PASS %d script and player damage cases, hit groups, direction, falling actors and critical protection\n",tests);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    code = FIXTURE
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "work.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/I" + str(ROOT / "tools/source-revisions/campaign/src/game"),
                        "/I" + str(ROOT / "src/game"), *flags, "work.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "work.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
