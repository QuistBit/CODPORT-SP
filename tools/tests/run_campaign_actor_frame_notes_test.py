"""Exercise GAME FaceFrame snapshots, native clock publication and note delivery in isolation."""
import argparse
from pathlib import Path
import tempfile
import subprocess

ROOT = Path(__file__).resolve().parents[2]
OVERLAY = ROOT / "tools/source-revisions/campaign/src"
HEAD = r'''
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <limits.h>
#include <string.h>
#include <assert.h>
#include "cod1_exact_bytes_r242.h"
#define COD1_ACTOR_CAPACITY 1
#define C1GA_COUNT 2u
#define C1ASB14_COUNT 32
#define C1ANC14_MAX_NOTES 256u
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity;uint64_t serial;unsigned actorIndex,sentientIndex;} cod1ActorLease_t;
typedef struct {struct {int mounted;}turretMount;unsigned char extra[17000];} cod1ActorRecord_t;
typedef struct {unsigned char data[2000];} gentity_t;
typedef struct {unsigned nameCount;uint64_t ownerIdentity,pending[2],generation[2];int pendingTick[2];
 struct {unsigned token;} flags[2];} Notice;
typedef struct {float currentWeight,goalWeight;} Node;
typedef struct {int used,tick;uint64_t runtime,catalog,revision;cod1ActorLease_t lease;
 Notice*notify;Node*nodes;void*names;} C1GARecord;
typedef struct {uint64_t revision;} Tree;
typedef struct {int present;unsigned ordinal;} c1XAnimChange_t;
typedef struct {int failed;uint64_t revision;Tree*tree;unsigned count;c1XAnimChange_t*changes;} c1XAnimTxn_t;
typedef struct {unsigned count;char payload[2][128];} c1anm14Metadata_t;
typedef struct {unsigned node,notify,leaf,payload;} c1agc14Event_t;
typedef struct {unsigned count,resume;c1agc14Event_t event[256];} c1agc14Step_t;
typedef struct {unsigned count,resume,payload[256];float usedDt;} c1anc14Step_t;
typedef struct {int unused;} c1ClockChanges_t;

@TYPES@
static int ActorOverlap(const void*a,size_t n,const void*b,size_t m){
 return n&&m&&(uintptr_t)a<(uintptr_t)b+m&&(uintptr_t)b<(uintptr_t)a+n;
}
#include "g_cod1_face_frame_workspace45.h"
@OPERATION@
static struct {int busy,cancelled;void*stage,*notifyStage,*nameStage;size_t bytes,notifyBytes,nameBytes;}cod1GenericOperation;
static struct {int time,previousTime,framenum,spawning,restarted;}level;
static struct {uint64_t revision;c1anm14Metadata_t metadata[2];}cod1FaceResources,cod1ScriptedResources;
static struct {const c1anm14Metadata_t*metadata[2];}cod1LocoResources;
static struct {struct {uint64_t selectedFrame;}phase;} cod1ActorReserve;
static struct {struct {uint64_t tree,record;}projection[1];}cod1MapTrees;
static struct {unsigned children;}cod1GenericDefinitions[2];
static int cod1EntityReady=1,cod1NativeAnimEnabled;
static uint64_t cod1EntityEpoch=19,cod1GenericEpoch=19;
static cod1ActorRecord_t cod1Actors[1];
static gentity_t g_entities[1];
static C1GARecord cod1GenericActors[1];
static Notice notice;
static Node nodes[2];
static c1agc14Step_t pending;
static c1anm14Metadata_t metadata;
static char eventName[64]="pulse";
static Tree tree;
static GscEntityRef input;
static int denied,fault,when,checks,delivered,failDelivery,legacy,stale;
static int ActorClockLease(const GscEntityRef*p,cod1ActorLease_t*out){
 if(stale||memcmp(p,&input,sizeof(input)))return 0;
 *out=cod1GenericActors[0].lease;
 return 1;
}
static int ActorGoalBuffers(const void*p,size_t n,void*t,size_t m,char*error,size_t size){
 return !ActorFaceFrameWorkspacePrivate(p,n)&&!ActorFaceFrameWorkspacePrivate(t,m)&&!ActorOverlap(p,n,t,m);
}
#define ActorGenericPrivate(p,n) ActorFaceFrameWorkspacePrivate(p,n)
#define ActorControllerProviderEnter(...) 1
#define ActorControllerMapFrame(c) 0
#define ActorMapClockFrame(c) (!legacy)
#define ActorMapClockInput(c) NULL
#define ActorMapClockFrameAfter(c,checked) ActorMapClockFrame(c)
#define ActorMapClockCallBound(c) (!legacy)
#define ActorMapClockRead(c,r) 1
#define ActorMapMountedPhysical(l) 0
#define ActorFaceFrameClosure(r) 1
#define ActorFaceFrameClosureNative(r,t) 1
#define ActorGenericFreeOwned(r) assert(!(r)->nodes)
#define ActorFaceReady(e) 1
#define ActorScriptedReady(e) 1
#define ActorGenericName(r,i) eventName
#define ActorGenericNameSet(...) abort()
#define ActorReserveFrameMetadata(...) 1
#define ActorXAnimAcceptMetadata(...) ((void)0)
#define ActorMapClockCommitOwner(c,checked) NULL
#define ActorMapClockChanges(c,t,checked) 1
#define ActorXAnimFrameMirror(...) ((void)0)
#define G_Cod1ActorReserveSettled() 1
#define ActorReserveExchange(...) (abort(),0)
#define C1XAnimApply(t) (!denied)
#define C1XAnimBegin(t,dt) 1
#define C1XAnimDiscard(t) ((void)0)
#define ActorGenericDt(i,t) (*(t)=.05f,1)
#define C1AFW601_Project(...) 1
#define ActorGeneralClockActive(r) 1
#define ActorScriptedFrameAdvance(...) (abort(),0)
#define ActorFaceFrameAdvanceNode(...) (abort(),0)
#define ActorFaceLeafIndex(n) 0
#define C1ANM14_Resolve(...) (abort(),0)
#define ActorStandingBody(r) 0
#define ActorRunnerFaceOwner(r) 0
#define C1ClockDispose(c) ((void)0)
#define G_Printf(...) abort()
/* Supply a clock proposal and deterministic note packets. Row updates
 * and rollback have a separate live-tree test in prediction_reserve. */
static int ActorXAnimFrameStart(C1FaceFrameCall*c,c1XAnimTxn_t*t){
 c->xanim=t;t->tree=&tree;t->revision=tree.revision;return 1;
}
@DECODE@
#define ActorXAnimFrameAdvance(r,f,dt,tx) ActorLocomotionDecodeFrame(r,f,&pending)
#define ActorLocomotionFrameAdvance(r,f,dt,c) ActorLocomotionDecodeFrame(r,f,&pending)
@CALLS@
'''
DRIVER = r'''
static unsigned char *tail(void){return (unsigned char*)(cod1FaceFrames+1)-1;}
static int current(void*ctx){
 C1FaceFrameCall*c=cod1FaceFrameOperation;
 assert(c&&c->ctx==ctx&&ActorFaceFrameWorkspacePrivate(c,sizeof(*c)));
 if(++checks!=when)return 1;
 switch(fault){
 case 1:return 0;
 case 2:*tail()^=1;break;
 case 3:cod1Actors[0].extra[16999]^=1;break;
 case 4:g_entities[0].data[sizeof(g_entities[0].data)-1]^=1;break;
 case 5:stale=1;break;
 case 6:++cod1GenericActors[0].revision;break;
 case 7:cod1GenericOperation.cancelled=1;break;
#if defined(COD1_ACTOR_FACE_BATCH) && COD1_ACTOR_FACE_BATCH
 /* Corrupt the same owner stamp in both headers. The tail may be padding. */
 case 8:++cod1FaceFrames[0].batch;++c->frame.batch;break;
#else
 case 8:(++*tail());((unsigned char*)&c->frame)[sizeof(c->frame)-1]++;break;
#endif
 case 9:ActorFaceFrameWorkspaceClear();break;
 case 10:++notice.ownerIdentity;break;
 }
 return 1;
}
static int deliver(void*ctx,const cod1ActorFaceNote_t*packet){
 assert(packet->ordinal==1&&!strcmp(packet->event,eventName)&&packet->generation==31);
 assert(packet->frame_generation==2&&packet->produced_ms==100&&!strcmp(packet->payload,"active"));
 if(++delivered==failDelivery)return 0;
 return 1;
}
static void setup(unsigned count,int dirty,int step){
 C1GARecord*r=cod1GenericActors;C1FaceFrame*f=cod1FaceFrames;
 assert(!cod1FaceFrameOperation&&!cod1GenericOperation.busy&&!actorFaceActive45);
 checks=when=fault=delivered=failDelivery=denied=stale=legacy=0;
 memset(f,0,sizeof(*f));memset(r,0,sizeof(*r));memset(&pending,0,sizeof(pending));
 input=(GscEntityRef){19,0,3};
 level.time=100;level.previousTime=50;level.framenum=2;
 notice.ownerIdentity=22;notice.generation[1]=31;
 f->selected=f->scripted=r->used=1;f->tick=r->tick=step?100:50;
 f->gameFrame=(int)(f->frame=step?2:1);f->open=step;f->runtime=r->runtime=33;
 f->catalog=r->catalog=44;f->identity=22;r->revision=42;
 r->lease.entity=input;r->lease.serial=1;f->lease=r->lease;
 r->notify=&notice;r->nodes=nodes;r->names=eventName;
 if(dirty)*tail()=0x65;
 metadata.count=1;strcpy(metadata.payload[0],"active");cod1LocoResources.metadata[1]=&metadata;
 pending.count=count;
 for(unsigned i=0;i<count&&i<256;i++)pending.event[i]=(c1agc14Event_t){1,2,1,1};
}
static int invoke(int step){
 int resume=77;
 int ok=step?G_Cod1ActorFaceFrameStep(&input,100,2,&resume,current,NULL):
             G_Cod1ActorFaceFrameBegin(&input,100,2,current,NULL);
 assert(!cod1FaceFrameOperation&&!actorFaceActive45&&!cod1GenericOperation.busy);
 assert(resume==(ok&&step?(int)pending.resume:77));return ok;
}
static void verify(void){
 C1FaceFrame*f=cod1FaceFrames;
 unsigned good=0,bad=0;
 assert(sizeof(f->notes)==65536&&sizeof(*f)==offsetof(C1FaceFrame,notes)+sizeof(f->notes));
 for(int path=0;path<2;path++)for(int dirty=0;dirty<2;dirty++){
  for(unsigned n=0;n<=256;n++){
   setup(n,dirty,0);legacy=path;
   assert(invoke(0)&&f->tick==100&&f->open&&f->frame==2);
   assert(*tail()==(dirty?0x65:0));checks=0;
   assert(invoke(1)&&f->done&&f->count==n&&f->open==!!n);
   assert(cod1GenericActors[0].revision==44);
   for(unsigned j=0;j<n;j++){
    assert(f->notes[j].ordinal==1&&!strcmp(f->notes[j].payload,"active"));
    assert(f->notes[j].generation==31&&f->notes[j].frame_generation==2);
   }
   for(size_t k=n*sizeof(f->notes[0]);k<sizeof(f->notes);k++){
    assert(((unsigned char*)f->notes)[k]==(dirty&&k==sizeof(f->notes)-1?0x65:0));
   }
   ++good;
  }
 }
 for(int step=0;step<2;step++)for(int dirty=0;dirty<2;dirty++){
  for(int i=1;i<=10;i++)for(int at=1;at<=(step?2:3);at++){
   setup(3,dirty,step);fault=i;when=at;
   int ok=invoke(step);
   assert(ok==(i==8||i==9));
   if(ok){
    assert(*tail()==(unsigned char)((dirty?0x65:0)+(i==8&&at==1)));
    assert(checks==(step?2:3));++good;
   }else{assert(checks==at);++bad;}
  }
  setup(3,dirty,step);denied=1;
  assert(!invoke(step)&&cod1GenericActors[0].revision==42&&*tail()==(dirty?0x65:0));++bad;
 }
 setup(257,0,1);assert(!invoke(1));++bad;
 setup(3,1,1);assert(invoke(1));
 failDelivery=2;
 assert(!G_Cod1ActorFaceFrameDrain(&input,100,2,current,deliver,NULL)&&f->nextNote==1);
 assert(G_Cod1ActorFaceFrameDrain(&input,100,2,current,deliver,NULL));
 assert(delivered==4&&!f->open&&!f->count&&!f->nextNote&&!*tail());
 setup(1,0,1);pending.resume=1;
 assert(invoke(1)&&!f->done);
 assert(G_Cod1ActorFaceFrameDrain(&input,100,2,current,deliver,NULL)&&f->open);
 pending.resume=pending.count=0;assert(invoke(1)&&f->done&&!f->open);
 assert(actorFaceIdle45);memset(&actorFaceIdle45->call,0x55,sizeof(actorFaceIdle45->call));
 setup(0,0,0);stale=1;assert(!invoke(0));stale=0;assert(invoke(0));
 ActorFaceFrameWorkspaceClear();
 printf("PASS %u publications, %u refusals, 65536-byte payload, retry, resume and dirty reentry\n",good,bad);
}
int main(void){verify();return 0;}
'''

def source(relative):
    path = OVERLAY / relative
    return (path if path.exists() else ROOT / "src" / relative).read_text(encoding="utf-8")


def part(text, begin, end):
    start = text.index(begin)
    return text[start:text.index(end, start)]


def routine(text, name):
    return part(text, name, "\n}") + "\n}\n"


def build(driver=DRIVER):
    code = source("game/gsc_host/g_cod1_actor_face_frame.inc")
    notices = source("game/g_cod1_actor_face_frame.h")
    types = (part(notices, "typedef struct {", "const GscActorAnimationHost") +
             part(code, "typedef struct {\n int selected", "static int ActorLocomotionFrameAdvance") +
             part(code, "static C1FaceFrame cod1FaceFrames[", "#if defined(_MSC_VER)") +
             part(code, "typedef struct {\n GscEntityRef owner;cod1ActorLease_t lease;C1GARecord",
                  '#include "g_cod1_face_frame_workspace45.h"'))
    decode = routine(source("game/gsc_host/g_cod1_actor_locomotion_resources.inc"),
                     "static int ActorLocomotionDecodeFrame(")
    calls = (part(code, "static int ActorFaceFrameFenceAfter(", "static int ActorFaceFrameStage(") +
             part(code, "static void ActorFaceFramePublish(", "static void ActorFaceFramePublishStage(") +
             routine(code, "static int ActorFrameCadence(") +
             routine(code, "static int ActorXAnimFrameCommit(") +
             routine(code, "static int ActorXAnimRunFrame(") +
             r'''
static int ActorFaceClockCommit(C1FaceFrameCall*c,const C1FaceFrame*next,c1ClockChanges_t*unused,int now){
 if(!ActorFaceFrameReadCurrent(c))return 0;
 cod1GenericActors[0].tick=now;ActorFaceFramePublish(c,next);return 1;
}
''' +
             routine(code, "int G_Cod1ActorFaceFrameBegin(") +
             routine(code, "int G_Cod1ActorFaceFrameStep(") +
             routine(code, "static void ActorFaceFramePoison(") +
             routine(code, "int G_Cod1ActorFaceFrameDrain("))
    operation = part(code, "static C1FaceFrameCall*cod1FaceFrameOperation;", "/* Only cod1GenericActors owns")
    return (HEAD.replace("@TYPES@", types).replace("@DECODE@", decode).replace("@CALLS@", calls)
            .replace("@OPERATION@", operation)) + driver


def compile_case(folder, asan, program=None):
    flags = ["/Od", "/Zi", "/fsanitize=address"] if asan else ["/O2", "/Ob2", "/arch:SSE2"]
    (folder / "test.c").write_text(program if program is not None else build(), encoding="utf-8")
    (folder / "g_cod1_face_frame_workspace45.h").write_text(
        source("game/gsc_host/g_cod1_face_frame_workspace45.h"), encoding="utf-8")
    includes = ["/I" + str(base / "qcommon") for base in (OVERLAY, ROOT / "src")]
    subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise", *includes, *flags,
                    "test.c", "/link", "/incremental:no", "/stack:8388608"], cwd=folder, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        compile_case(path, args.asan)
        subprocess.run([path / "test.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
