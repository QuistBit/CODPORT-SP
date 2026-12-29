"""Differential checks for synchronous clock ownership across the frame-current callback."""
from pathlib import Path
import argparse
import subprocess
import tempfile

import run_campaign_map_clock_owner_test as base

ENTRY = r"""
#include <stdlib.h>
#include "cod1_exact_bytes_r242.h"
typedef int c1XAnimTxn_t;
@CALL@
enum {C1MC_BEGIN_CALL=1,C1MC_STEP_CALL,C1MC_DRAIN_CALL,C1MC_PREPARE=1,C1MC_STEP};
static C1MCOperation *cod1MapActorCall,second;
static C1MCRequest alternate;
static C1FaceFrameCall *cod1FaceFrameOperation,call;
static struct {int busy,cancelled;} cod1GenericOperation;
static struct {uint64_t revision;} cod1FaceResources,cod1ScriptedResources;
static uint64_t cod1GenericEpoch;
static struct {const void *base;} cod1TurretWatches[2];
static GscEntityRef input,other;
static gentity_t image;
static cod1ActorRecord_t snapshot;
static int faceReady,scriptReady,controller,step,update;
static unsigned ownerReads,externalCalls,vmCalls;
static int mode;
static int ActorFaceReady(uint64_t e){return faceReady;}
static int ActorScriptedReady(uint64_t e){return scriptReady;}
static int ActorControllerMapFrame(const C1FaceFrameCall*c){return cod1ControllerOperation.busy&&controller;}
static int ActorMapStepCallBound(const C1FaceFrameCall*c){return step;}
static int ActorMapUpdateBound(const C1FaceFrameCall*c){return update;}
static int ActorMapStepFrame(const C1FaceFrameCall*c){return step;}
static int ActorMapUpdateFrame(const C1FaceFrameCall*c){return update;}
static int G_Cod1GscMapClockCurrent(const C1MCRequest*,const void*,int);
#define ActorMapClockOwner(o) (++ownerReads,(ActorMapClockOwner)(o))
@CURRENT@
@CLOCK@
@FACE@
#undef ActorMapClockOwner

static int fullCurrent(C1FaceFrameCall*c){
 return c->current(c->ctx)==1&&ActorFaceFrameFence(c);
}
static int external(void*p){
 ++externalCalls;
 switch(mode){
  case 1:call.current=ActorMapClockCurrent;call.ctx=&op;return 1;
  case 2:call.current=ActorMapClockCurrent;call.ctx=&op;model=0;return 1;
  case 3:call.current=ActorMapClockCurrent;call.ctx=&op;return -1;
  case 4:call.current=ActorMapClockCurrent;call.ctx=&op;return 0;
  default:return 1;
 }
}
static int G_Cod1GscMapClockCurrent(const C1MCRequest*q,const void*out,int inputFlag){
 ++vmCalls;
 switch(mode){
  case 5:return 0;
  case 6:call.current=external;break;
  case 7:call.ctx=&second;break;
  case 8:cod1MapActorCall=&second;call.ctx=&second;break;
  case 9:cod1MapActorCall=&second;call.ctx=&second;alternate=request;alternate.gameFrame++;second.q=&alternate;break;
  case 10:level.time++;break;
  case 11:level.framenum++;break;
  case 12:cod1Actors[6].serial++;break;
  case 13:cod1ControllerOperation.busy=1;break;
  case 14:cod1GenericActors[6].notify->ownerIdentity++;break;
  case 15:cod1ActorXAnim[6].tree.revision++;break;
  case 16:op.before.revision++;break;
  case 17:request.stage=42;break;
  case 18:op.borrowed=&other;break;
  case 19:cod1MapActorCall=NULL;break;
  case 20:cod1MapActorCall=NULL;step=1;break;
  case 21:live.bankGeneration++;break;
  case 22:cod1Actors[6].turretMount.mounted=1;mount=0;break;
  case 23:cod1MapActorCall=&second;call.ctx=&second;second.owner.lease.sentientIndex++;break;
 }
 return 1;
}
static void init(int phase){
 setup(6,19,214);memset(&call,0,sizeof(call));
 cod1ControllerOperation.busy=controller=step=update=0;
 faceReady=scriptReady=1;mode=0;externalCalls=vmCalls=ownerReads=0;
 cod1GenericEpoch=0;cod1GenericOperation.busy=1;cod1GenericOperation.cancelled=0;
 cod1FaceResources.revision=cod1ScriptedResources.revision=0;
 op.operation=phase;request.stage=phase==C1MC_BEGIN_CALL?C1MC_PREPARE:C1MC_STEP;
 op.before=cod1ActorXAnim[6].tree;
 input=other=op.owner.lease.entity;op.borrowed=&input;
 second=op;cod1MapActorCall=&op;cod1FaceFrameOperation=&call;
 call.owner=input;call.lease=op.owner.lease;call.tree=cod1GenericActors+6;
 call.treeIdentity=op.owner.identity;call.saved=*call.tree;
 call.actor=&snapshot;snapshot=cod1Actors[6];call.entity=&image;image=g_entities[214];
 call.frame=cod1FaceFrames[6];call.current=ActorMapClockCurrent;call.ctx=&op;
 call.epoch=cod1EntityEpoch;call.now=level.time;call.borrowed=&input;
}
static unsigned cases;
static void check(int phase){
 unsigned a,b,reads,externalBefore,vmBefore;
 #define TEST(want,change,skip) do{ \
  init(phase);change;a=fullCurrent(&call);reads=ownerReads;externalBefore=externalCalls;vmBefore=vmCalls; \
  init(phase);change;b=ActorFaceFrameReadCurrent(&call); \
  if(a!=(want)||b!=a||ownerReads+(skip)!=reads||externalBefore!=externalCalls||vmBefore!=vmCalls){ \
   fprintf(stderr,"case %d phase %d got %u %u owner %u %u\n",__LINE__,phase,a,b,reads,ownerReads);abort(); \
  }++cases; \
 }while(0)
 TEST(1,(void)0,1);assert(vmCalls==1&&ownerReads==1);
 TEST(0,call.ctx=&second,0);assert(vmCalls==0&&ownerReads==0);
 TEST(0,call.ctx=NULL,0);
 TEST(0,call.current=external,0);
 TEST(1,call.current=external;mode=1,0);assert(externalCalls==1&&ownerReads==1);
 TEST(1,call.current=external;call.ctx=&second;mode=1,0);
 TEST(0,call.current=external;call.ctx=&second;mode=2,0);assert(ownerReads==1);
 TEST(0,call.current=external;mode=3,0);
 TEST(0,call.current=external;mode=4,0);
 for(int k=5;k<=23;k++){
  TEST(k==8||k==20,mode=k,k==16);
  if(k==8||k==9)assert(ownerReads==2);
 }
 TEST(1,cod1GenericEpoch=cod1EntityEpoch,0);assert(ownerReads==1);
 TEST(1,call.current=external;cod1MapActorCall=NULL;step=1,0);
 TEST(1,call.current=external;cod1MapActorCall=NULL;update=1,0);
 TEST(1,call.current=external;cod1ControllerOperation.busy=controller=1,0);
 TEST(0,cod1FaceFrameOperation=NULL,0);TEST(0,cod1GenericOperation.cancelled=1,0);
 TEST(0,cod1GenericOperation.busy=0,0);TEST(0,call.now++,0);TEST(0,call.epoch++,0);
 TEST(0,call.lease.serial++,0);TEST(0,call.owner.generation++,0);
 TEST(0,call.stage.nodes=&op,0);TEST(0,call.treeIdentity++,0);TEST(0,call.tree++,0);
 TEST(0,call.borrowed=&other,0);TEST(0,op.operation=-1,0);
 TEST(0,request.previous++,0);TEST(0,cod1Actors[6].criticalBusy=1,0);
 TEST(0,cod1Sentients[19].actorIndex++,0);TEST(0,cod1ScriptReservation[214]=23,0);
 TEST(0,cod1FaceFrames[6].poisoned=1,0);TEST(0,cod1FaceFrames[6].scripted=0,0);
 TEST(0,input.generation++,1);TEST(0,faceReady=0,1);TEST(0,scriptReady=0,1);
 TEST(0,cod1ScriptedResources.revision++,1);TEST(0,cod1FaceResources.revision++,1);
 for(unsigned k=0;k<sizeof(call.saved);k++)TEST(0,((unsigned char*)&call.saved)[k]^=1,1);
 for(unsigned k=0;k<sizeof(call.frame);k++)TEST(0,((unsigned char*)&call.frame)[k]^=1,1);
 for(unsigned k=0;k<sizeof(snapshot);k++)TEST(0,((unsigned char*)&snapshot)[k]^=1,1);
 for(unsigned k=0;k<sizeof(image);k++)TEST(0,((unsigned char*)&image)[k]^=1,1);
 init(phase);assert(ActorFaceFrameFence(&call)&&ownerReads==1);
 assert(ActorMapClockCommitOwner(&call,&op)==&op);
 for(unsigned w=0;w<2;w++){
  cod1TurretWatches[w].base=&image;
  assert(!ActorMapClockCommitOwner(&call,&op));cod1TurretWatches[w].base=NULL;
 }
 assert(!ActorMapClockCommitOwner(&call,&second));
 model=0;assert(!ActorFaceFrameFence(&call)&&ownerReads==2);
 assert(!ActorMapClockFrame(&call)&&ownerReads==3);
 #undef TEST
}
int main(void){
 check(C1MC_BEGIN_CALL);check(C1MC_STEP_CALL);check(C1MC_DRAIN_CALL);
 printf("PASS %u paired frame-current cases\n",cases);
 return 0;
}
"""


def source(clock=None, frame=None):
    if clock is None:
        clock = (base.HOST / "g_cod1_actor_map_clock.inc").read_text("utf8")
    if frame is None:
        frame = (base.LIVE / "g_cod1_actor_face_frame.inc").read_text("utf8")

    def part(text, begin, end):
        start = text.index(begin)
        return text[start:text.index(end, start)]

    fixture = base.source(clock).split("static unsigned checks;")[0]
    tree = "typedef struct {uint64_t revision;} Tree;"
    fixture = fixture.replace(tree, "").replace("int now,previous,gameFrame;", "int now,previous,gameFrame,stage;")
    fixture = fixture.replace("typedef struct {C1MCRequest*q;Prepared owner;} C1MCOperation;",
                              tree + """
typedef struct {
 C1MCRequest*q;void*out;const GscEntityRef*borrowed;Prepared owner;Tree before;int operation;
} C1MCOperation;
""")
    call = part(frame, "typedef struct {\n GscEntityRef owner;cod1ActorLease_t lease;C1GARecord",
                '#include "g_cod1_face_frame_workspace45.h"')
    current = part(clock, "static int ActorMapClockCurrent(", '#include "g_cod1_actor_map_step.inc"')
    binding = part(clock, "static int ActorMapClockCallBound(", "/* Shared pre-edit review.")
    fence = part(frame, "static int ActorFaceFrameFenceAfter(", "static void ActorFaceFrameLeave(")
    return fixture + ENTRY.replace("@CALL@", call).replace("@CURRENT@", current).replace(
        "@CLOCK@", binding).replace("@FACE@", fence)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "frame.c").write_text(source(), encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", *flags,
                        "/I" + str(base.ROOT / "src/qcommon"), "frame.c", "/link",
                        "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "frame.exe"], cwd=path, check=True)
