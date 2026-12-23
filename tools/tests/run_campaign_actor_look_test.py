"""Exercise the map Look arithmetic and node commands on Windows x86."""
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
#include "bg_cod1_actor_look14.h"
/* Isolate the admission predicate with a fixed identity and an
 * independently variable response from the STEP bucket owner. */
typedef struct {unsigned actorIndex;} Lease;
typedef struct {uint64_t frame;struct {uint64_t generation;}phase;} C1ActorPoseRead;
enum {GSC_ACTOR_ANIMATION_SET=2,GSC_ACTOR_INTERRUPT_POINT=15};
typedef struct {unsigned method;char notify[8];} Command;
typedef struct {Lease lease;int now;C1ActorPoseRead*triggerPose;Command*q;int lookNodes;} C1ActorMapCommand;
static int wave,cod1GenericActors[1];
static int ActorMapTriggerPoseCurrent(const C1ActorMapCommand*m,const int*r){
 return m->triggerPose&&r==cod1GenericActors&&wave;
}
/* Body blend staging has its own live-body fixture in the facial
 * test. This clock test uses a plain SetAnim with no notification. */
static int ActorMapTriggerPathEdit(const C1ActorMapCommand*m,const int*r){
 return 0;
}
typedef struct {struct {uint64_t frame;}mapPath;} cod1ActorRecord_t;
typedef struct {int open,done,count,nextNote,tick,gameFrame;uint64_t identity,frame;} C1FaceFrame;
static cod1ActorRecord_t cod1Actors[1];
static C1FaceFrame cod1FaceFrames[1];
static struct {int time,framenum;}level={500,10};
static int bound,partial;
static int ActorMapFaceBound(unsigned i){return i==0&&bound;}
static int G_Cod1GscMapPathPartial(const Lease*l,uint64_t identity,uint64_t frame){
 return l->actorIndex==0&&identity==11&&frame==10&&partial;
}
/* clock */
static void blend_clocks(void){
 int total=0,passed=0;
 for(unsigned bits=0;bits<1024;bits++)for(int last=9;last<=11;last++){
  C1ActorMapCommand c={{0},500-50*!!(bits&1)};
  C1FaceFrame f={!!(bits&2),!!(bits&4),!!(bits&8),!!(bits&16),
   500-50*!!(bits&32),10-!!(bits&64),11-!!(bits&128),10};
  cod1FaceFrames[0]=f;cod1Actors[0].mapPath.frame=last;
  partial=!!(bits&256);bound=!!(bits&512);
  int ok=ActorMapBlendClock(&c);
  int expected=bound&&!(bits&(1|8|16|32|64))&&last<=10&&
    ((f.done&&!f.open)||(!f.done&&f.open&&last==9&&partial&&f.identity==11));
  assert(ok==expected);total++;passed+=ok;
 }
 printf("PASS %d blend clock combinations, %d admitted\n",total,passed);
}
static void movement_wave(void){
 C1ActorPoseRead p={10,{11}};
 Command q={GSC_ACTOR_ANIMATION_SET};
 C1ActorMapCommand c={{0},500,&p,&q};
 C1FaceFrame f={0,1,0,0,450,9,11,10};
 cod1FaceFrames[0]=f;cod1Actors[0].mapPath.frame=10;
 partial=0;wave=bound=1;
 assert(ActorMapPathDispatch(&c)==11);
#define REFUSE(x,y) do{ unsigned char saved[sizeof(x)]; memcpy(saved,&(x),sizeof(x)); \
 (x)=(y);assert(!ActorMapPathDispatch(&c));memcpy(&(x),saved,sizeof(x)); }while(0)
 REFUSE(bound,0);REFUSE(wave,0);REFUSE(c.now,450);REFUSE(c.lookNodes,1);
 REFUSE(q.method,6);REFUSE(q.notify[0],1);REFUSE(p.phase.generation,10);
 REFUSE(p.phase.generation,12);REFUSE(p.frame,9);REFUSE(cod1Actors[0].mapPath.frame,11);
 REFUSE(cod1FaceFrames[0].count,1);REFUSE(cod1FaceFrames[0].nextNote,1);
 REFUSE(cod1FaceFrames[0].open,1);
#undef REFUSE
 assert(ActorMapPathDispatch(&c)==11&&cod1FaceFrames[0].frame==10&&cod1FaceFrames[0].tick==450);
 c.triggerPose=NULL;assert(!ActorMapPathDispatch(&c));
 cod1FaceFrames[0].tick=level.time;cod1FaceFrames[0].gameFrame=level.framenum;
 assert(ActorMapPathDispatch(&c)==10);
 puts("PASS movement resume on trigger wave, 13 invalid states, current and prior clocks");
}
int main(void){
 blend_clocks();movement_wave();
 c1al14State_t state={0};
 c1al14Result_t change;
 uint32_t nodes[]={4,2040,2059};
 float eye[]={77,21,64};
 float w[]={1,0,0};
 int clear=0,set=0,negative=0,positive=0;
 for(int k=0;k<720;k++){
  memset(&state,0,sizeof(state));w[0]=1;w[1]=w[2]=0;
  state.limits[0]=state.limits[1]=60;
  assert(C1AL14_Nodes(&state,nodes,1000,&change));
  assert(change.count==3&&change.command[0].kind==97&&change.command[1].kind==97&&change.command[2].kind==109);
  state=change.state;
  float goal[]={eye[0]+300,eye[1]+50,eye[2]};
  assert(C1AL14_Target(&state,goal,1600,&change));
  state=change.state;assert(state.active&&state.ready&&change.count==0);
  assert(C1AL14_Limits(&state,45,65,.1f,1050,&change));
  state=change.state;assert(change.count==0);
  for(int t=1050;t<1550;t+=50){
   if(t==1250){
    assert(C1AL14_Stop(&state,1600,&change));state=change.state;
    assert(!state.active&&!change.count);
   }
   assert(C1AL14_Step(&state,t,eye,(float)(k-360)*.5f,w,&change));
   assert(change.count<=3);
   for(unsigned j=0;j<change.count;j++){
    c1al14Command_t c=change.command[j];
    assert(c.kind==97||c.kind==109);
    assert(c.node==4||c.node==2040||c.node==2059);
    assert(c.weight>=0&&c.weight<=1&&isfinite(c.rate)&&isfinite(c.blend));
    for(unsigned u=0;u<3;u++)if(nodes[u]==c.node)w[u]=c.kind==97?0:c.weight;
    clear+=c.kind==97;set+=c.kind==109;
   }
   state=change.state;
   negative+=state.yaw<0;positive+=state.yaw>0;
  }
 }
 assert(positive==3419&&negative==3417&&!clear&&set==12724);
 printf("PASS 7200 Look steps positive=%d negative=%d clear=%d set=%d\n",positive,negative,clear,set);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    source = (ROOT / "src/game/gsc_host/g_cod1_actor_map_route.inc").read_text(encoding="utf-8")
    index = source.rindex("static int ActorMapBlendClock(")
    stop = source.index("static int ActorMapPathCommandCurrent(", index)
    code = CHECK.replace("/* clock */", source[index:stop])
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
