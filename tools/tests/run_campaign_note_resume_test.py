"""Resume a locomotion MAIN without borrowing a scripted attachment record."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <stdlib.h>
#include <stdio.h>
#include <assert.h>
#include <string.h>
#include <stdint.h>
#include "gsc_map_ordinary_source.h"
enum { COD1_ACTOR_CAPACITY=2 };
typedef struct {unsigned actorIndex;uint64_t serial;} cod1ActorLease_t;
typedef struct {int dobj,assignedModel,modelComposition,registeredAttachments;} cod1ActorRecord_t;
typedef struct {int dobj,assigned,models,parts;void*before;} C1MapMethodWake;
typedef struct {int open,done,count,nextNote;} C1FaceFrame;
typedef struct {
 struct {int mapped;C1MapMethodWake*wake;void*address;struct {uint64_t identity;} owner;} map;
 struct {int(*run_current)(void*);void*context;} api;
 cod1ActorLease_t lease;
 struct {int locomotion_source;uint64_t frame_generation;} q;
 int dobj,vm_running,framePermit,checking,sourceActive,lookSourceActive;
} C1ControllerAnimationOperation;
static C1ControllerAnimationOperation cod1ControllerAnimation;
static C1FaceFrame cod1FaceFrames[2];
static cod1ActorRecord_t cod1Actors[2];
static int *cod1NormalRecords[2];
static unsigned oldChecks,currentChecks,visits,change;
static int ActorMapMethodRead(const C1ControllerAnimationOperation*o,const C1MapMethodWake*w,uint64_t serial){
 if(o==&cod1ControllerAnimation)return o->map.mapped&&o->vm_running&&o->map.wake==w&&o->lease.actorIndex==1;
 assert(o->vm_running&&o->map.wake==w&&!o->q.locomotion_source);++oldChecks;
 return o->map.address&&o->map.address==cod1NormalRecords[1];
}
static int ActorMapStepOwner(const C1ControllerAnimationOperation*o){
 assert(!o->vm_running&&!o->map.wake&&o->q.locomotion_source);
 ++currentChecks;
 return change!=1&&o->map.mapped;
}
@FUNCTIONS@
static void checkLookWake(void){
 C1ControllerAnimationOperation*o=&cod1ControllerAnimation;
 C1MapMethodWake w={0};
 cod1ActorLease_t lease={0};
 lease.actorIndex=1;lease.serial=42;
 cod1Actors[1]=(cod1ActorRecord_t){123,2,3,4};
 ActorMapMethodCapture(&w,cod1Actors+1);
 o->map.mapped=o->vm_running=1;o->lease=lease;o->dobj=w.dobj;
 o->map.wake=&w;o->map.owner.identity=75;o->q.frame_generation=301;o->q.locomotion_source=GSC_MAP_COMBAT;
#define LOOK() ActorMapLookWake(&lease,75,301,0,0)
#define CHANGE(x,v) do{unsigned char keep[sizeof(x)];memcpy(keep,&(x),sizeof(x)); \
 (x)=(v);assert(!LOOK());memcpy(&(x),keep,sizeof(x));assert(LOOK());}while(0)
 assert(LOOK()&&!ActorMapLookWake(NULL,75,301,0,0));
 for(int source=-1;source<=GSC_MAP_TRAVERSE_LIMIT;source++){
  o->q.locomotion_source=source;
  assert(ActorMapLookWake(&lease,75,301,GSC_MAP_WAKE_FACE,0)==
        (source==0||source==GSC_MAP_COMBAT));
  assert(ActorMapLookWake(&lease,75,301,GSC_MAP_WAKE_SCRIPT_EYE,0)==(source==0));
  assert(ActorMapLookWake(&lease,75,301,GSC_MAP_WAKE_SCRIPT_TARGET,0)==(source==0));
  assert(ActorMapLookWake(&lease,75,301,GSC_MAP_WAKE_EYE_POSE,0)==
        (source==0||source==GSC_MAP_COMBAT));
  assert(!ActorMapLookWake(&lease,75,301,GSC_MAP_WAKE_EYE_POSE+1,0));
  assert(ActorMapLookWake(&lease,75,301,GSC_MAP_WAKE_SHOT,1)==(source==0));
  assert(LOOK()==(source==GSC_MAP_COMBAT));
 }
 o->q.locomotion_source=GSC_MAP_COMBAT;
 assert(!ActorMapLookWake(&lease,75,301,1,1));
 o->q.locomotion_source=0;
 assert(ActorMapLookWake(&lease,75,301,1,1)&&!LOOK());
 o->q.locomotion_source=GSC_MAP_COMBAT;
 CHANGE(lease.actorIndex,0);CHANGE(lease.serial,41);CHANGE(o->map.wake,NULL);
 CHANGE(w.before,o);CHANGE(o->dobj,1);CHANGE(o->map.owner.identity,74);
 CHANGE(o->q.frame_generation,302);CHANGE(o->q.locomotion_source,0);
 CHANGE(o->map.mapped,0);CHANGE(o->vm_running,0);
 CHANGE(o->sourceActive,1);CHANGE(o->lookSourceActive,1);CHANGE(w.parts,5);
 puts("PASS look target in a resumed combat note, 14 invalid wake owners");
#undef CHANGE
#undef LOOK
 memset(o,0,sizeof(*o));
}
static int wake(void*user){
 C1ControllerAnimationOperation*o=user;
 assert(o->vm_running&&o->map.wake);
 ++visits;
 switch(change){
 case 0:break;
 case 1:break;
 case 2:return 0;
 case 3:o->map.wake->before=o;break;
 case 4:o->framePermit=1;break;
 case 5:o->checking=1;break;
 case 6:o->map.address=o;break;
 case 7:cod1NormalRecords[1]=&o->dobj;break;
 case 8:cod1FaceFrames[1].open=0;break;
 case 9:cod1FaceFrames[1].done=1;break;
 case 10:cod1FaceFrames[1].count=1;break;
 case 11:cod1FaceFrames[1].nextNote=1;break;
 case 12:o->dobj++;break;
 case 13:cod1Actors[1].dobj++;break;
 case 14:cod1Actors[1].assignedModel++;break;
 case 15:cod1Actors[1].modelComposition++;break;
 case 16:cod1Actors[1].registeredAttachments++;break;
 case 17:o->q.locomotion_source=0;break;
 case 18:o->lease.actorIndex=1000;break;
 case 19:o->map.mapped=0;break;
 case 20:case 21:case 22:
  /* A verified hand change rebuilds the model twice during one wake. */
  for(int j=0;j<2;j++){
   cod1ActorRecord_t*a=cod1Actors+1;
   assert(ActorMapMethodSame(o->map.wake,a)&&a->dobj==o->dobj);
   a->dobj++;a->assignedModel++;a->modelComposition++;
   a->registeredAttachments+=j?1:-1;
   ActorMapMethodAccept(o,o->map.wake,a);
  }
  if(change==21)cod1Actors[1].modelComposition++;
  if(change==22)cod1Actors[1].dobj--;
  break;
 }
 return 1;
}
int main(void){
 int count=0;
 checkLookWake();
 for(unsigned source=1;source<=17;source++){
  for(change=0;change<=22;change++){
   C1ControllerAnimationOperation o={0};
   cod1Actors[1]=(cod1ActorRecord_t){123,2,3,4};
   cod1NormalRecords[1]=NULL;
   cod1FaceFrames[1]=(C1FaceFrame){1,0,0,0};
   visits=oldChecks=currentChecks=0;
   o.api.context=&o;o.api.run_current=wake;o.dobj=123;o.map.mapped=1;
   o.lease.actorIndex=1;o.q.locomotion_source=source;
   assert(ActorMapMethodRun(&o)==(!change||change==20));
   if(change==20)assert(currentChecks==1&&o.dobj==125&&cod1Actors[1].registeredAttachments==4);
   assert(!o.vm_running&&!o.map.wake&&!oldChecks&&visits==1);
   if(!change)assert(currentChecks==1);
   ++count;
  }
 }
 {
  C1ControllerAnimationOperation o={0};
  cod1Actors[1].dobj=123;cod1NormalRecords[1]=&o.dobj;
  o.api.context=&o;o.api.run_current=wake;o.dobj=123;o.map.mapped=1;
  o.lease.actorIndex=1;o.map.address=&o.dobj;change=0;oldChecks=currentChecks=0;
  assert(ActorMapMethodRun(&o)&&!o.vm_running&&!o.map.wake&&oldChecks==1&&!currentChecks);
  o.map.address=NULL;
  assert(!ActorMapMethodRun(&o)&&oldChecks==2&&!currentChecks);
 }
 printf("PASS %d note wake cases, hand changes, stale callbacks and scripted record ownership\n",count);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    source = (ROOT / "src/game/gsc_host/g_cod1_actor_map_attachment.inc").read_text(encoding="utf-8")
    a = source.index("static void ActorMapMethodCapture(")
    b = source.index("static int ActorMapMethodRead(", a)
    c = source.index("static int ActorMapMethodFrame(", b)
    d = source.index("static int ActorMapMethodRun(", c)
    code = FIXTURE.replace("@FUNCTIONS@", source[a:b] + source[c:source.index("\n}", d) + 2])
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "resume.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I" + str(ROOT / "src/qcommon"), "/I" + str(ROOT / "src/game/cod1_gsc"), *flags, "resume.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "resume.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
