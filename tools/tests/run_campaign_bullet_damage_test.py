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
#include "../qcommon/cod1_actor_damage_yaw14.h"
#include <xmmintrin.h>
static void origin_hit(void){
 /* GAME_RUN_FRAME, native field reader, owner at (4,6,8), entry ESP+4. */
 const float angles[]={0,-1,-90,45,89.5f,90,105,180,270,314,360,478,135.5f,47,-76.25f,150.5f};
 const int32_t yaw[]={85,86,175,40,-3,-4,-19,-94,175,131,85,-32,-49,38,162,-64};
 const float amount[]={150,1,25,150.1f,150.9f,-12.25f,150.5f,151.5f,-151.5f,-150.5f,0.75f,-0.75f};
 const uint32_t z[]={0,0,0,0x3dccd000,0xbdccd000,0xbe800000,0x3f000000,0xbf000000,
                     0x3f000000,0xbf000000,0xbe800000,0x3e800000};
 const float missing[]={0,0.5f,-0.5f,0.1f,-0.1f};
 const float point[]={4,6,8},elsewhere[]={3,6,8};
 cod1ActorCriticalState_t q={0};
 C1ScriptDamage p,old;
 int i,j,mode;
 int32_t result;
 unsigned control=_mm_getcsr();
 q.stack[0]=3;
 for(i=0;i<sizeof(amount)/sizeof(*amount);i++){
  assert(SDPlan(SD_ACTOR,amount[i],point,point,100,1,4,&q,&p));
  assert(!p.hasDirection&&!p.hasActorVector);
  old=p;
  SDInlineOrigin(&p,0,amount[i],point,point);
  SDInlineOrigin(&p,1,amount[i],elsewhere,point);
  SDInlineOrigin(&p,1,NAN,point,point);
  SDInlineOrigin(&p,1,200,point,point);
  assert(!memcmp(&p,&old,sizeof(p)));
  SDInlineOrigin(&p,1,amount[i],point,point);
  uint32_t bits[]={1,14,z[i]};
  assert(p.hasActorVector==1&&!p.hasDirection&&!memcmp(p.direction,bits,sizeof(bits)));
  assert(old.amount==p.amount&&old.take==p.take&&old.after==p.after&&!memcmp(p.request,old.request,sizeof(p.request)));
  for(mode=0;mode<2;mode++){
   _mm_setcsr(mode?control|0x8040u:control&~0x8040u);
   for(j=0;j<sizeof(yaw)/sizeof(*yaw);j++)
    assert(C1ADY14_Compute(p.direction,angles[j],&result)&&result==yaw[j]);
   _mm_setcsr(control);
  }
 }
 for(i=0;i<sizeof(missing)/sizeof(*missing);i++){
  assert(SDPlan(SD_ACTOR,missing[i],point,point,100,1,4,&q,&p));
  SDInlineOrigin(&p,1,missing[i],point,point);
  assert(!p.hasActorVector&&!p.hasDirection);
 }
 assert(SDPlan(SD_ACTOR,150,elsewhere,point,100,1,4,&q,&p)&&p.hasDirection);
 old=p;SDInlineOrigin(&p,1,150,point,point);
 assert(!p.hasActorVector&&!memcmp(&p,&old,sizeof(p)));
 assert(C1ADY14_Compute(p.direction,0,&result)&&result==180);
 assert(C1ADY14_Compute(p.request,90,&result)&&result==90);
 printf("PASS inline origin damage, 12 vectors, 16 headings, both denormal modes, unknown slot and directed hits\n");
}
int main(void){
 origin_hit();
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
