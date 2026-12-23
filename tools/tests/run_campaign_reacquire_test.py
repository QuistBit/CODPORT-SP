"""Reacquisition side selection, sight, reach and goal boundaries on x86."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include <string.h>
#include "bg_cod1_actor_reacquire.h"
typedef struct {
 struct {unsigned char pathWords[C1PF_BYTES];} defaults;
 uint64_t pathGraphReceipt,goalGraphReceipt;
} cod1ActorRecord_t;
typedef struct {struct {unsigned slot;} entity;} Lease;
typedef struct {const Lease*owner;cod1ActorRecord_t*actor;} C1MapEngagement;
static struct {struct {float currentOrigin[3];} r;} g_entities[3];
/* route on entry */
static void carried(void){
 cod1ActorRecord_t actor={0},before;
 Lease owner={{2}};
 C1MapEngagement c={&owner,&actor};
 unsigned char*p=actor.defaults.pathWords;
 uint64_t graph=UINT64_C(0x100000008);
 assert(ActorMapSearchPath(&c));
 for(int n=1;n<=32;n++)for(int k=0;k<n;k++){
  actor.pathGraphReceipt=actor.goalGraphReceipt=graph;
  C1PFSetShort(p,0x380,n);C1PFSetShort(p,0x382,n);
  C1PFSetShort(p,0x386,k);C1PFSetShort(p,0x388,n-1);
  C1PFSetFloat(p,0,(float)n);
  before=actor;
  assert(ActorMapSearchPath(&c)&&!memcmp(&before,&actor,sizeof(actor)));
  actor.pathGraphReceipt=8;assert(!ActorMapSearchPath(&c));
  actor.pathGraphReceipt=actor.goalGraphReceipt=0;assert(!ActorMapSearchPath(&c));
  actor=before;g_entities[2].r.currentOrigin[1]=NAN;assert(!ActorMapSearchPath(&c));
  g_entities[2].r.currentOrigin[1]=0;
  C1PFSetFloat(p,(n-1)*28,INFINITY);assert(!ActorMapSearchPath(&c));
  actor=before;C1PFSetShort(p,0x382,n-1);assert(!ActorMapSearchPath(&c));
  actor=before;C1PFSetShort(p,0x386,n);assert(!ActorMapSearchPath(&c));
 }
 C1PFSetShort(p,0x380,-1);assert(!ActorMapSearchPath(&c));
 C1PFSetShort(p,0x380,33);assert(!ActorMapSearchPath(&c));
 puts("PASS 528 carried routes, stale graph, invalid rows, bounds and owner origin");
}
typedef struct {int draw,mask,failed,mode,distance,queries,steps,plans,k;} Trial;
enum { ENTITYNUM_NONE=1023 };
typedef struct {struct {unsigned lifeWords[64];} defaults;} Body;
typedef struct {Body*actor;} Owner;
typedef struct {Owner*c;int calls,live;} C1MapSide;
static int ActorMapSideCurrent(const C1MapSide*v){return v->live;}
static int ActorMapSideTrace(void*ctx,int capsule,const float*a,const float*b,
 const float*mins,const float*maxs,int pass,uint32_t mask,c1mmp14Trace_t*out){
 C1MapSide*v=ctx;
 assert(pass==2047&&pass!=ENTITYNUM_NONE&&capsule&&mask==0x806815);
 assert(mins[0]==-15&&maxs[0]==15&&mins[2]==18&&maxs[2]==72);
 memset(out,0,sizeof(*out));memcpy(out->end,b,12);out->normal[2]=1;
 if(!v->calls++){assert(b[2]==a[2]);out->fraction=1;}
 else{assert(b[2]==a[2]-72);out->fraction=.25f;out->end[2]=a[2]-18;}
 return 1;
}
/* movement service */
static void movement(void){
 Body actor={0};
 Owner o={&actor};
 C1MapSide side={&o,0,1};
 C1PRResult r={0};
 float a[3]={10,20,30},b[3]={42,20,30};
 actor.defaults.lifeWords[(0x2d0-0x26c)/4]=0x806811;
 assert(ActorMapSideReach(&side,a,b,&r)&&side.calls==2&&r.reachable&&!memcmp(b,r.end,12));
 side.calls=0;side.live=0;
 assert(!ActorMapSideReach(&side,a,b,&r));
}
static int accept(Trial*t,int phase,int*out){
 int bit=t->k*3+phase-1;
 if(t->failed==phase){
  if(t->mode)*out=2;
  return t->mode;
 }
 *out=(t->mask>>bit)&1;return 1;
}
static int sight(void*ctx,const float*eye,const float*to,int*ok){
 Trial*t=ctx;
 t->k=t->queries++;
 assert(t->k<=1);
 assert(eye[0]==1&&eye[2]==65&&eye[1]==2+((t->k^(t->draw&1))?-1:1)*t->distance);
 assert(to[0]==500&&to[1]==0&&to[2]==57);
 return accept(t,1,ok);
}
static int reach(void*ctx,const float*from,const float*to,C1PRResult*out){
 Trial*t=ctx;
 t->steps++;
 assert(!from[0]&&!from[1]&&!from[2]);
 assert(!to[0]&&to[1]==((t->k^(t->draw&1))?-1:1)*t->distance&&!to[2]);
 memcpy(out->end,to,12);
 out->end[2]=80;
 return accept(t,2,&out->reachable);
}
static int route(void*ctx,const float*to,int*ok){
 Trial*t=ctx;
 t->plans++;
 assert(to[0]==0&&fabs(to[1])==t->distance&&to[2]==80);
 return accept(t,3,ok);
}
int main(void){
 C1RAView v={0},before;
 float dir[2];
 int action,next,count=0;
 carried();movement();
 v.eye[0]=1;v.eye[1]=2;v.eye[2]=65;
 v.target[0]=500;v.target[2]=57;
 v.enemy[0]=.999f;
 assert(C1RADirection(v.origin,v.enemy,dir)==0);
 v.enemy[0]=1;
 assert(C1RADirection(v.origin,v.enemy,dir)==1&&dir[0]==1&&dir[1]==0);
 for(action=202;action<=204;action++)for(int draw=0;draw<8;draw++)for(int m=0;m<64;m++){
  int dist=(action-201)*32;
  Trial t={draw,m,0,0,dist};
  C1RAServices s={sight,reach,route,&t};
  const int second=(m&7)!=7;
  v.radiusSquared=(float)(dist*dist);before=v;next=-1;
  assert(C1RAPlan(&v,dir,action,draw,&s,&next));
  assert(next==(!second||(m&56)==56?211:action+1));
  assert(t.queries==1+second);
  assert(t.steps==!!(m&1)+(second&&!!(m&8)));
  assert(t.plans==((m&3)==3)+(second&&(m&24)==24));
  assert(!memcmp(&before,&v,sizeof(v)));
  count++;
 }
 for(int phase=1;phase<=3;phase++)for(int mode=0;mode<=1;mode++){
  Trial t={0,63,phase,mode,32};
  C1RAServices s={sight,reach,route,&t};
  next=78;
  assert(!C1RAPlan(&v,dir,202,0,&s,&next)&&next==78&&t.queries==1);
 }
 {
  Trial t={0,63,0,0,32};
  C1RAServices s={sight,reach,route,&t};
  float eye[]={500,3,61};
  v.maxSquared=25;v.fogSquared=25;
  assert(C1RAInSight(&v,eye));
  v.fogSquared=24;assert(!C1RAInSight(&v,eye));
  v.maxSquared=24;v.fogSquared=25;assert(!C1RAInSight(&v,eye));
  assert(C1RAPlan(&v,dir,202,0,&s,&next)&&next==203&&!t.queries);
  v.maxSquared=0;assert(C1RAInSight(&v,eye));
  v.radiusSquared=1023;
  assert(C1RAPlan(&v,dir,202,0,&s,&next)&&next==203&&t.steps==2&&!t.plans);
  assert(!C1RAPlan(&v,dir,205,0,&s,&next));
  v.enemy[0]=NAN;assert(C1RADirection(v.origin,v.enemy,dir)<0);
 }
 printf("PASS %d reacquisition paths, sight and radius boundaries, six invalid providers\n",count);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    text = (ROOT / "src/game/gsc_host/g_cod1_actor_reacquire.inc").read_text(encoding="utf-8")
    a = text.index("static int ActorMapSideReach(")
    b = text.index("static int ActorMapSideRoute(", a)
    code = FIXTURE.replace("/* movement service */", text[a:b])
    a = text.index("static int ActorMapSearchPath(")
    b = text.index("static int ActorMapSideCurrent(", a)
    code = code.replace("/* route on entry */", text[a:b])
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "side.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/I" + str(ROOT / "tools/source-revisions/campaign/src/game"),
                        "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"), *flags, "side.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "side.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
