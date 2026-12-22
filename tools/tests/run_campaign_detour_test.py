"""GAME 53500 and 63140 on a synthetic three-point path and a flat floor."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <math.h>
#include "bg_cod1_actor_detour14.h"
#include "bg_cod1_actor_gait14.h"

typedef struct {int block,probe,world,fail,invalid;} Scene;

static int probe(void*ctx,const float*a,const float*b,const float*lo,const float*hi,int target,int*hit){
 Scene*s=ctx;
 assert(target==81&&lo[0]==-15&&lo[2]==18&&hi[2]==72&&b[2]==a[2]);
 if(++s->probe==s->fail)return 0;
 *hit=(s->block&(1<<(s->probe-1)))!=0;
 return 1;
}
static int trace(void*ctx,int capsule,const float*a,const float*b,const float*lo,
 const float*hi,int pass,uint32_t mask,c1mmp14Trace_t*t){
 Scene*s=ctx;
 ++s->world;
 if(s->world==s->invalid)return 0;
 assert(capsule==1&&((pass==80&&mask==0x2820015)||(pass==2047&&mask==0x820011)));
 assert(lo[0]==-15&&lo[2]==18&&hi[2]==72);
 memset(t,0,sizeof(*t));memcpy(t->end,b,12);t->fraction=1;
 if(a[2]!=b[2]){
  assert(a[2]-b[2]==72);
  t->fraction=.25f;t->normal[2]=1;t->end[2]=a[2]-18;
 }
 return 1;
}
static void setup(unsigned char*p,C1AF14Frame*v){
 int i;
 memset(p,0,C1PF_BYTES);memset(v,0,sizeof(*v));
 for(i=0;i<C1AF14_ROWS;i++)v->members[i].kind=C1AF14_FREE;
 v->members[0].kind=C1AF14_ACTOR;v->members[0].team=1;v->members[0].slot=80;
 v->members[1]=v->members[0];v->members[1].slot=81;v->members[1].motionKnown=1;
 v->members[1].trBase[0]=63;v->members[1].hit=2047;
 v->delta[0]=4;v->interval=30;v->velocity[0]=80;
 v->now=6500;v->category=v->empty778=v->inRange=1;v->mask=0x02820011;
 for(i=0;i<2;++i){
  C1PFSetFloat(p,28*i,(float)(320-160*i));
  C1PFSetFloat(p,28*i+12,1);
  C1PFSetFloat(p,28*i+20,160);
 }
 C1PFSetShort(p,0x380,3);C1PFSetShort(p,0x382,3);C1PFSetShort(p,0x388,1);
 C1PFSetShort(p,0x38a,2047);C1PFSetFloat(p,0x38c,320);
 C1PFSetFloat(p,0x398,1);C1PFSetFloat(p,0x3a4,1);C1PFSetFloat(p,0x3ac,140);
 C1PFSetFloat(p,0x3b0,400);C1PFSetFloat(p,0x3b4,20);C1PFSetFloat(p,0x3c4,160);
}
static int run(unsigned char*out,const unsigned char*p,C1AF14Frame*v,C1AF14Stage*stage,Scene*s){
 assert(C1AF14Scan(p,v,stage)&&stage->classified==-1);
 return C1AD14Try(out,p,v,stage,v->members[1].trBase,211,trace,probe,s);
}
int main(void){
 unsigned char p[C1PF_BYTES],out[C1PF_BYTES],old[C1PF_BYTES],before[C1PF_BYTES];
 C1AF14Frame v;
 C1AF14Stage step,saved;
 Scene scene={0};
 int i,legs,queries;
 /* A follower uses the ordinary gait with the detour result. The route
  * still ends at the original formation point, at either gait. */
 {
  C1AG14Input in={0};
  C1AG14Result gait;
  Scene along={0};
  setup(p,&v);memcpy(old,p,sizeof(p));
  assert(C1AF14Scan(p,&v,&step)&&step.classified==-1);
  assert(C1AD14Try(out,p,&v,&step,v.members[1].trBase,1,trace,probe,&along));
  assert(step.classified==0&&step.tail==81&&step.deadline==7500&&along.probe);
  assert(!memcmp(p,old,sizeof(p))&&!memcmp(out+0x38c,p+0x38c,12));
  assert(C1PFShort(out,0x380)==4&&C1PFShort(out,0x384)==2);
  in.now=v.now;in.classified=step.classified;in.inRange=1;in.walkdist=30;
  assert(C1AG14Decide(out,&in,&gait)&&gait.action==C1AG14_RUN&&gait.cell0120==4);
  in.walkdist=400;
  assert(C1AG14Decide(out,&in,&gait)&&gait.action==C1AG14_WALK&&gait.cell0120==4);
 }
 setup(p,&v);memcpy(old,p,sizeof(p));
 assert(run(out,p,&v,&step,&scene));
 assert(!memcmp(old,p,sizeof(p))&&step.classified==0&&step.tail==81&&step.deadline==7500);

 assert(C1PFShort(out,0x380)==4&&C1PFShort(out,0x384)==2&&C1PFShort(out,0x38a)==81);
 assert(C1PFFloat(out,0x3c8)==25.5&&C1PFFloat(out,0x3cc)==-37.5);
 legs=scene.probe;queries=scene.world;
 assert(legs==4&&queries==8);
 memset(out,0x5a,sizeof(out));memcpy(before,out,sizeof(out));
 assert(C1AF14Scan(p,&v,&saved));
 for(i=1;i<=legs+queries;i++){
  scene=(Scene){0};if(i<=legs)scene.fail=i;else scene.invalid=i-legs;
  assert(!run(out,p,&v,&step,&scene));
  assert(!memcmp(old,p,sizeof(p))&&!memcmp(out,before,sizeof(out))&&!memcmp(&step,&saved,sizeof(step)));
 }
 scene=(Scene){1};
 assert(run(out,p,&v,&step,&scene)&&step.deadline==7500&&C1PFFloat(out,0x3cc)==37.5);
 scene=(Scene){3};
 assert(run(out,p,&v,&step,&scene)&&scene.probe==2&&!scene.world&&step.deadline==0);
 C1PFSetShort(old,0x38a,81);assert(!memcmp(out,old,sizeof(out)));
 scene=(Scene){0};v.deadline=7500;
 assert(run(out,old,&v,&step,&scene)&&!scene.probe&&!scene.world&&step.deadline==7500);
 assert(!memcmp(old,out,sizeof(out)));
 v.members[2]=v.members[1];v.members[2].slot=82;v.members[2].trBase[0]=52;
 assert(C1AF14Scan(p,&v,&step)&&step.nearIndex==2);
 v.members[2].trBase[0]=63;
 assert(C1AF14Scan(p,&v,&step)&&step.nearIndex==1);
 v.members[2].kind=C1AF14_FREE;
 C1PFSetShort(old,0x384,2);v.members[1].trBase[0]=-59;
 assert(run(out,old,&v,&step,&scene)&&step.tail==81&&step.deadline==7500&&!scene.probe);
 v.members[1].trBase[0]=-60;
 assert(run(out,old,&v,&step,&scene)&&step.tail==2047&&!step.deadline&&!scene.probe);
 /* A short lookahead can still leave enough room for both side legs.
  * With both sides blocked the caller retains the original path. */
 setup(p,&v);
 C1PFSetFloat(p,0x3ac,12.7f);C1PFSetFloat(p,0x3b0,0.001f);
 C1PFSetWord(p,0x3b8,16);
 for(i=0;i<2;++i){
  v.members[1].trBase[0]=i?37.5f:63;
  scene=(Scene){0};
  assert(run(out,p,&v,&step,&scene)&&step.tail==81&&step.deadline==7500);
  assert(C1PFShort(out,0x384)==2&&scene.probe==4&&scene.world==8);
  scene=(Scene){3};
  assert(run(out,p,&v,&step,&scene)&&step.tail==81&&!step.deadline&&scene.probe==2);
  memcpy(old,p,sizeof(old));C1PFSetShort(old,0x38a,81);
  assert(!memcmp(old,out,sizeof(out)));
 }
 /* The selected peer can cross the 37.5 boundary during a live
  * retry. A stationary peer at the owner's goal needs a paired stop.
  * None of these cases can renew the deadline or imply a fresh trace. */
 {
  int retry=0,yield=0;
  /* For each offset, the eight nibbles give the four occupied
   * distances for each radius pair, before height and arrival. */
  static const unsigned occupied[8]={0x44444444u,0x77777777u,0x77777007u,0x77007000u,
                                     0u,0x77777777u,0x70007000u,0x55555555u};
  static const float limits[8][2]={{50,40},{20,40},{10,9},{56,82},{40,120},{110,40},{48,41},{80,80}};
  static const float off[8][2]={{-18,0},{0,0},{30,0},{40,0},{-35,0},{7,3},{41,0},{-16,0}};
  static const float dz[8]={0,80,-80,79.8f,-79.75f,0,32,1};
  static const float d[4]={35.731f,32,37.4998f,37.5f};
  C1AF14Member*r=v.members+1;
  C1PFSetShort(p,0x38a,81);C1PFSetShort(p,0x384,2);
  v.deadline=7300;
  scene=(Scene){0};memcpy(old,p,sizeof(p));
  memset(out,0xa5,sizeof(out));memcpy(before,out,sizeof(out));
  r->trBase[0]=35.73f;
  assert(!run(out,p,&v,&step,&scene)&&!memcmp(out,before,sizeof(out)));
  r->goalKnown=1;
  for(i=0;i<4096;i++){
   const int a=(i/8)%8,b=(i/64)%8;
   float x=(float)(-1069.25867f+d[(i/2)%4]);
   float y=4818.92383f;
   int mustYield;
   r->trBase[0]=x-(-1069.25867f);r->inRange=i&1;
   v.goal[0]=(float)(x+off[b][0])-(-1069.25867f);
   v.goal[1]=(float)(y+off[b][1])-y;
   v.goal[2]=(float)(-23.875f+dz[i/512])+23.875f;
   v.goalRadius=limits[a][0];v.personalSpace=limits[a][1];
   assert(C1AF14Scan(p,&v,&saved)&&saved.classified==-1);
   mustYield=(i&1)&&i/512!=1&&i/512!=2&&((occupied[b]>>((i/2)%32))&1u);
   assert(mustYield==(saved.nearSquared<1406.25f&&C1AD14YieldGoal(&v,r,r->trBase)==1));
   memcpy(out,before,sizeof(out));
   if(mustYield){
    assert(!run(out,p,&v,&step,&scene)&&!memcmp(out,before,sizeof(out))&&!memcmp(&saved,&step,sizeof(step)));
    yield++;
   }else{
    assert(run(out,p,&v,&step,&scene)&&!memcmp(out,old,sizeof(out)));
    assert(step.tail==81&&!step.classified&&step.deadline==7300&&!step.store774&&!step.store770);
    retry++;
   }
   assert(!scene.probe&&!scene.world&&!memcmp(p,old,sizeof(p)));
  }
  assert(retry==3466&&yield==630);
  r->inRange=1;v.goalRadius=50;v.personalSpace=40;
  v.goal[0]=35;v.goal[1]=v.goal[2]=0;r->trBase[0]=35;
  assert(!run(out,p,&v,&step,&scene));
  {float actual[3]={35,0,80};
   assert(C1AD14Try(out,p,&v,&step,actual,500,trace,probe,&scene));
   assert(!scene.probe&&!scene.world&&step.deadline==7300&&!memcmp(out,old,sizeof(out)));
  }
  v.goal[0]=NAN;
  assert(!run(out,p,&v,&step,&scene));
  printf("PASS short detour retained=%d paired-stop=%d independent live height and trajectory\n",retry,yield);
 }
 printf("PASS detour short=4 sides=2 blocked=1 nearest=2 retention=2 atomic-failures=%d\n",legs+queries);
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
        (path / "detour.c").write_text(FIXTURE, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        *flags, "detour.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "detour.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
