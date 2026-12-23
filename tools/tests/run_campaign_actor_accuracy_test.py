"""Exercise player and actor accuracy, seeded target offsets and muzzle rotation on x86."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <math.h>
#include <string.h>
#include "bg_cod1_actor_accuracy14.h"
static void sample(c1ash14Aim_t q,float chance,float ratio){
 float a=-7,b=-7;
 assert(C1ASH14_Chance(&q,&a,&b));
 assert(a==chance&&b==ratio);
}
static void reject(c1ash14Aim_t q){
 float a=-7,b=-7;
 assert(!C1ASH14_Chance(&q,&a,&b)&&a==-7&&b==-7);
}
static void chance(void){
 c1ash14Aim_t q={0},used;
 q.target[0]=q.eye[0]=q.previousEye[0]=100;
 q.eye[2]=q.previousEye[2]=40;
 q.speed=190;q.elapsed=500;q.skill=2;q.accuracy=.2f;q.stationary=.7f;
 q.effective=1000;q.miss=2500;q.scale=1;q.exposure=3;
 q.proneMod=.5f;q.crouchMod=.75f;
 sample(q,.7f,0);
 q.previousEye[1]=150;sample(q,-.08947363495826721f,0);
 q.previousEye[1]=0;
 q.target[0]=q.eye[0]=q.previousEye[0]=1100;sample(q,.5973333120346069f,1.f/15);
 q.target[0]=q.eye[0]=q.previousEye[0]=2500;sample(q,.46666666865348816f,1);
 q.target[0]=q.eye[0]=q.previousEye[0]=3000;sample(q,.41999998688697815f,1.2f);
 q.target[0]=q.eye[0]=q.previousEye[0]=100;q.stationary=1;
 for(int stance=0;stance<4;stance++)for(int skill=0;skill<4;skill++)
 for(int parts=0;parts<4;parts++){
  float mod=stance&1?.5f:stance&2?.75f:1;
  q.stance=stance;q.skill=skill;q.exposure=parts;
  sample(q,(parts==3?mod:parts==2?.8f*mod:parts==1?.5f*mod:.1f)*(skill<2?.5f:1),0);
 }
 for(int i=0;i<32768;i++){
  assert(!C1ASH14_Hit(i/32768.f,i));
  assert(C1ASH14_Hit((i+1)/32768.f,i));
 }
 used=q;used.elapsed=0;reject(used);
 used=q;used.elapsed=INT32_MAX;reject(used);
 used=q;used.speed=0;reject(used);
 used=q;used.eye[1]=NAN;reject(used);
 used=q;used.previousEye[0]=INFINITY;reject(used);
 used=q;used.scale=INFINITY;reject(used);
 used=q;used.miss=0;reject(used);
 used=q;used.stance=-1;reject(used);
 used=q;used.exposure=4;reject(used);
 puts("PASS accuracy range, speed, stance, skill, exposure, strict draw and invalid samples");
}
static void direction(void){
 const float from[]={10,20,30},eye[]={800,10,90},fwd[]={0,1,0},up[]={0,0,1};
 const float raw[][3]={{.9954017401f,-.029963173f,.0909810588f},
                       {.9982169271f,-.00255290838f,.0596364699f}};
 const float end[][3]={{.2577446401f,.9659258127f,.0235582069f},
                       {.2583583891f,.9659258127f,.0154351043f}};
 for(int hit=0;hit<=1;hit++){
  float aim[3];
  uint32_t seed=1,qr=6969;
  assert(C1ASH14_PlayerDirection(from,up,eye,60,hit,&seed,&qr,aim));
  assert(!memcmp(aim,raw[hit],12));
  assert(seed==(hit?3357800067u:2745024u));
  assert(qr==(hit?6969u:2754195439u));
  assert(C1ASH14_Clamp(fwd,aim)&&!memcmp(aim,end[hit],12));
  memcpy(aim,fwd,12);assert(C1ASH14_Clamp(fwd,aim)&&!memcmp(aim,fwd,12));
  assert(!C1ASH14_PlayerDirection(from,up,from,60,hit,&seed,&qr,aim));
 }
 puts("PASS direct and offset shots, independent random streams, 15-degree muzzle cone");
}
static void actors(void){
 const float up[3]={0,0,1};
 const float muzzle[][3]={{0},{0},{-2236.f,6648.75f,51.875f}};
 const float eye[][3]={{1500,0,0},{306,481,84},{-1135.125f,8405.91f,86.36f}};
 const uint32_t expected[][2][3]={
  {{1065347530,3167404487u,3154385886u},{1065350367,3131481240u,3163987449u}},
  {{1058420786,1061999575,1040120062},{1057282039,1062819489,1036803633}},
  {{1057735209,1062631283,1009852632},{1057412917,1062837161,995814682}}
 };
 c1ash14Aim_t q={0};
 float a=-7,b=-7;
 q.accuracy=.75f;q.scale=.5f;q.effective=1000;q.miss=2500;
 q.stationary=NAN;q.previousEye[2]=NAN;q.skill=-10;
 q.target[1]=1000;
 assert(C1ASH14_ActorChance(&q,&a,&b)&&a==.375f&&b==0);
 q.target[1]=1750;
 assert(C1ASH14_ActorChance(&q,&a,&b)&&a==.1875f&&b==.5f);
 q.target[1]=2500;
 assert(C1ASH14_ActorChance(&q,&a,&b)&&a==0&&b==1);
 q.target[1]=3125;
 assert(C1ASH14_ActorChance(&q,&a,&b)&&a==0&&b==1.25f);
 q.target[1]=100;q.accuracy=-.25f;
 assert(C1ASH14_ActorChance(&q,&a,&b)&&a==0&&b==0);
 q.accuracy=.25f;a=b=-7;
 assert(!C1ASH14_ActorChance(&q,&a,&a)&&a==-7);
 for(unsigned i=0;i<6;i++){
  c1ash14Aim_t bad=q;
  switch(i){
   case 0:bad.origin[2]=NAN;break;
   case 1:bad.target[0]=INFINITY;break;
   case 2:bad.accuracy=NAN;break;
   case 3:bad.scale=INFINITY;break;
   case 4:bad.effective=-1;break;
   case 5:bad.miss=0;break;
  }
  assert(!C1ASH14_ActorChance(&bad,&a,&b)&&a==-7&&b==-7);
 }
 for(int hit=0;hit<2;hit++)for(unsigned i=0;i<3;i++){
  float dir[3];
  uint32_t seed=1,qr=6969;
  assert(!C1ASH14_ActorDirection(muzzle[i],up,muzzle[i],hit,&seed,&qr,dir));
  assert(seed==1&&qr==6969);
  assert(C1ASH14_ActorDirection(muzzle[i],up,eye[i],hit,&seed,&qr,dir));
  assert(!memcmp(dir,expected[i][hit],12));
  assert(seed==(hit?3884216597u:2745024u)&&qr==(hit?6969u:481341862u));
 }
 puts("PASS actor range, no player terms, direct and offset vectors and both random streams");
}
int main(void){chance();direction();actors();return 0;}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    code = CHECK
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
