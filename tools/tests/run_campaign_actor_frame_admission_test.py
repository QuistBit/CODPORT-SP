"""Verify the frame gates, including the private-range path through the entity host."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
SETUP = r"""
#include <assert.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef int GscActorGoalHost;
static struct {int busy;} cod1GenericOperation;
static struct {int time;} level = {50};
static int cod1ActorGoalBusy,cod1ActorGoalCancelled;
static int cod1Actors[2],cod1Sentients[2],g_entities[2],g_clients[2],host;
static int *G_Cod1ActorGoalHost(void){return &host;}
static const void*reserved;
static int family,scans,entries,mode;
/* overlap */
static int ActorSightPrivate(const void*p,size_t n){
 return family==1&&ActorOverlap(p,n,reserved,1);
}
static int ActorGenericPrivate(const void*p,size_t n){
 ++scans;return family==2&&ActorOverlap(p,n,reserved,1);
}
static int FreshStoragePrivate(const void*p,size_t n){
 return family==3&&ActorOverlap(p,n,reserved,1);
}
/* storage */
/* goal */
enum { C1CP_FRAME_ENTER=17 };
static int current(void *ctx){assert(0);return 0;}
static int ActorControllerProviderEnter(int kind,const GscEntityRef*input,int now,
 int(*callback)(void*),void*ctx){
 assert(kind==C1CP_FRAME_ENTER);++entries;
 if(mode==1)return 0;
 if(mode==2){reserved=input;family=2;}
 if(mode==3)cod1GenericOperation.busy=1;
 return 1;
}
static const void *admit(const GscEntityRef*input,int now,int(*current)(void*),void*ctx){
 /* read */
 return input;
}
static int step(const GscEntityRef*input,int*resume){
 /* step */
 return admit(input,50,current,NULL)!=NULL;
}
static int reference(const GscEntityRef*input,int*resume){
 if(!resume||!ActorGoalBuffers(input,input?sizeof(*input):0,resume,sizeof(*resume),NULL,0)||
    ActorGenericPrivate(resume,sizeof(*resume))||ActorOverlap(input,input?sizeof(*input):0,resume,sizeof(*resume)))return 0;
 if(!ActorControllerProviderEnter(C1CP_FRAME_ENTER,input,50,current,NULL))return 0;
 return input&&!cod1GenericOperation.busy&&
    ActorGoalBuffers(input,sizeof(*input),NULL,0,NULL,0)&&!ActorGenericPrivate(input,sizeof(*input));
}
static void reset(int area,const void*addr,int action){
 family=area;reserved=addr;mode=action;
 cod1GenericOperation.busy=entries=scans=0;
}
static int cases;
static void check(const GscEntityRef*in,int*out,int area,const void*addr,int action){
 int expected,attempts,reads;
 reset(area,addr,action);
 expected=reference(in,out);attempts=entries;reads=scans;
 reset(area,addr,action);
 assert(step(in,out)==expected&&entries==attempts&&scans<=reads);
 ++cases;
}
int main(void){
 union {GscEntityRef align;int words[24];} arena={0};
 int previous,next;
 const GscEntityRef*in=(GscEntityRef*)(arena.words+4);
 int*out=arena.words+12;
 for(int k=0;k<4;k++){
  for(int j=0;j<20;j++)check(in,arena.words+j,0,NULL,k);
  for(int i=1;i<=3;i++)for(size_t b=0;b<sizeof(arena);b++)
   check(in,out,i,(const unsigned char*)&arena+b,k);
  check(NULL,out,0,NULL,k);
  check(in,NULL,0,NULL,k);
  check(in,(int*)(UINTPTR_MAX-3),0,NULL,k);
  check((GscEntityRef*)(UINTPTR_MAX-7),out,0,NULL,k);
  check((GscEntityRef*)cod1Actors,out,0,NULL,k);
  check(in,g_clients,0,NULL,k);
 }
 reset(2,in,0);assert(!step(in,out)&&!entries);
 reset(2,out,0);assert(!step(in,out)&&!entries);
 reset(0,NULL,2);assert(!step(in,out)&&entries==1);
 reset(0,NULL,0);assert(reference(in,out)&&entries==1);previous=scans;
 reset(0,NULL,0);assert(step(in,out)&&entries==1);next=scans;
 printf("%d matched frame admissions, generic range scans %d -> %d\n",cases,previous,next);
 /* Adjacent spans share one query only within a single address block.
  * Both paths still revisit the input after the provider. */
 int batched=((uintptr_t)in>>16)==(((uintptr_t)out+sizeof(*out)-1)>>16);
 return previous==5-batched&&next==3-batched?0:71;
}
"""


def routine(text, start):
    i = text.index(start)
    return text[i:text.index("\n}", i)+2]


def fixture(read):
    registry = read(HOST / "g_cod1_actor_registry.inc")
    goal = read(HOST / "g_cod1_actor_goal.inc")
    entity = read(HOST / "g_cod1_entity_host.c")
    user = read(HOST / "g_cod1_turret_host.inc")
    frame = read(HOST / "g_cod1_actor_face_frame.inc")
    overlap = routine(registry, "static inline int ActorOverlap(")
    private = routine(user, "static int TurretStoragePrivate(const void *p,size_t n) {")
    private += "\n" + routine(entity, "int G_Cod1EntityStorageProtected(const void *pointer,size_t size) {")
    # Exercise the actual dispatch order through the host and turret. Ignore
    # unrelated globals, preserving one predicate on either side of the scan.
    names = set(re.findall(r"\b(\w+(?:Private|StorageProtected))\(", private))
    names -= {"TurretStoragePrivate", "ActorGenericPrivate", "ActorSightPrivate",
              "FreshStoragePrivate", "G_Cod1EntityStorageProtected"}
    stubs = "".join(f"#define {name}(...) 0\n" for name in sorted(names))
    protected = (stubs + "#define ActorOverlap(...) 0\n" + private +
                 "\n#undef ActorOverlap\n")
    buffers = "\n".join((routine(registry, "static int ActorArguments("),
                         routine(goal, "static int ActorGoalPrivate("),
                         routine(goal, "static int ActorGoalRanges("),
                         routine(goal, "static int ActorGoalBuffers(")))
    first = routine(frame, "static C1FaceFrameCall *ActorFaceFrameRead(")
    second = routine(frame, "int G_Cod1ActorFaceFrameStep(")
    entry = first[first.index(" if(!ActorControllerProviderEnter("):first.index(" /* Admission reads")]
    step = second[second.index(" if(!resume||"):second.index(" c=ActorFaceFrameRead(")]
    return (SETUP.replace("/* overlap */", overlap).replace("/* storage */", protected)
            .replace("/* goal */", buffers).replace("/* read */", entry).replace("/* step */", step))


def run(path, read, asan, expected=0):
    (path / "admit.c").write_text(fixture(read), encoding="utf-8")
    flags = ["/Zi", "/Od", "/fsanitize=address"] if asan else ["/O2"]
    subprocess.run(["cl", "/nologo", "/W3", "/std:c11", *flags, "admit.c"], cwd=path, check=True)
    rc = subprocess.run([str(path / "admit.exe")], cwd=path).returncode
    if rc != expected:
        raise RuntimeError(f"frame admission fixture returned {rc}, expected {expected}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        run(Path(work), lambda p: p.read_text(encoding="utf-8"), args.asan)
