"""Exercise only owner validation up to the first XAnim commit write."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CLOCK = ROOT / "src/game/gsc_host/g_cod1_actor_map_clock.inc"
FACE = ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_face_frame.inc"


def piece(s, start, end):
    return s[s.index(start):s.index(end, s.index(start))]


def fixture(read):
    m, f = read(CLOCK), read(FACE)
    # Test the production proof and row walk. The callback and allocation
    # adapters record observations and simulate provider-side retirement.
    routines = [
        piece(m, "static int ActorMapClockCurrent(", '#include "g_cod1_actor_map_step.inc"'),
        piece(m, "static const void*ActorMapClockInput(", "/* Shared pre-edit review."),
        piece(f, "static int ActorFaceFrameFenceAfter(", "static void ActorFaceFrameLeave("),
        piece(m, "static int ActorMapClockChanges(", "static int ActorMapClockDeliver("),
        piece(f, "static int ActorXAnimFrameCommit(", " for(i=0;i<tx->count;i++){")
        + " (void)sizeof(i);(void)sizeof(previous);return map ? 1 : 2;\n}\n",
    ]
    baseline = routines[3].replace("ActorMapClockChanges(", "baseRows(")
    baseline = baseline.replace("const c1XAnimTxn_t*tx,const void*checked)", "const c1XAnimTxn_t*tx)")
    baseline = baseline.replace("ActorMapClockFrameAfter(c,checked)", "ActorMapClockFrame(c)")
    assert "checked" not in baseline and "ActorMapClockFrame(c)" in baseline
    return HEADER + "\n".join(routines + [baseline]) + DRIVER


HEADER = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef struct {int actorIndex;} cod1ActorLease_t;
typedef struct {int slot;} GscEntityRef;
typedef struct {int token;} Flag;
typedef struct {int server,registrationGeneration,client;Flag flag;} c1XAnimRow_t;
typedef struct {int revision;c1XAnimRow_t row;} Tree;
typedef struct {int ordinal,present,created;c1XAnimRow_t row;} c1XAnimChange_t;
typedef struct {Tree*tree;int revision,failed;unsigned count;c1XAnimChange_t*changes;} c1XAnimTxn_t;
typedef struct {int scripted;unsigned count;int notes[2];} C1FaceFrame;
typedef struct {int alive;struct{int mounted;}turretMount;} Actor;
typedef struct {int ownerIdentity,pending[1];Flag flags[1];} Notify;
typedef struct {Notify*notify;int*nodes;} C1GARecord;
typedef struct {
 int (*current)(void*);void*ctx;int now,epoch,faceRevision,scriptedRevision,treeIdentity;
 C1GARecord*tree,stage,saved;GscEntityRef*borrowed,owner;C1FaceFrame frame;
 cod1ActorLease_t lease;Actor*actor;int*entity;c1XAnimTxn_t*xanim;
} C1FaceFrameCall;
typedef struct {void*q,*out;struct{int identity;}owner;Tree before;} C1MCOperation;
static struct {int base;} cod1TurretWatches[2];
static C1MCOperation op,*cod1MapActorCall;
static C1FaceFrameCall call,*cod1FaceFrameOperation;
static C1GARecord cod1GenericActors[1];
static C1FaceFrame cod1FaceFrames[1],next;
static struct {Tree tree;}cod1ActorXAnim[1];
static struct {int busy,cancelled;}cod1GenericOperation;
static struct {int time,spawning,restarted;}level;
static struct {int revision;}cod1FaceResources,cod1ScriptedResources;
static int cod1EntityEpoch=7,cod1GenericEpoch,cod1EntityReady=1,g_entities[1],entity;
static Actor cod1Actors[1],snapshot;
static int ownerReads,callbacks,boundReads,ownerValid,mode,rowReads,node;
static c1XAnimTxn_t tx;
static c1XAnimChange_t change;
static Notify notice;
static int ActorMapClockOwner(const C1MCOperation*o){++ownerReads;return o==&op&&ownerValid;}
static int G_Cod1GscMapClockCurrent(void*q,void*out,int unused){++callbacks;return mode!=15;}
static int ActorMapClockCallBound(const C1FaceFrameCall*c){++boundReads;return c==&call&&c->ctx==&op&&mode!=16;}
static int ActorMapStepFrame(const C1FaceFrameCall*c){return mode==8;}
static int ActorMapUpdateFrame(const C1FaceFrameCall*c){return mode==9;}
static int ActorClockLease(const GscEntityRef*e,cod1ActorLease_t*l){l->actorIndex=0;return mode!=17;}
static c1XAnimRow_t*C1XAnimGet(Tree*t,int ordinal){++rowReads;return ordinal?NULL:&t->row;}
#define ActorFaceReady(e) 1
#define ActorScriptedReady(e) 1
#define ActorControllerMapFrame(c) 0
#define R242ExactATRBytesEqual(a,b,n) (!memcmp(a,b,n))
"""
DRIVER = r"""
static int provider(void*ctx){
 ++callbacks;
 if(mode==6||mode==7)call.current=ActorMapClockCurrent;
 if(mode==7)ownerValid=0;
 return mode!=10;
}
static int original(C1FaceFrameCall*c,const C1FaceFrame*n,c1XAnimTxn_t*t){
 int map;
 if(!ActorFaceFrameReadCurrent(c)||t->failed||t->revision!=t->tree->revision||
    n->count>sizeof(n->notes)/sizeof(n->notes[0]))return 0;
 map=ActorMapClockFrame(c);
 if(map&&!baseRows(c,t))return 0;
 return map?1:2;
}
static int attempt(int candidate,int route,int edit){
 Tree*t=&cod1ActorXAnim[0].tree;
 mode=route;ownerReads=callbacks=boundReads=rowReads=0;ownerValid=route!=11;
 memset(&call,0,sizeof(call));memset(&op,0,sizeof(op));memset(t,0,sizeof(*t));
 memset(&change,0,sizeof(change));memset(&tx,0,sizeof(tx));memset(&notice,0,sizeof(notice));
 cod1FaceFrameOperation=&call;call.epoch=7;call.current=ActorMapClockCurrent;call.ctx=&op;
 cod1MapActorCall=&op;op.owner.identity=notice.ownerIdentity=call.treeIdentity=1;
 cod1TurretWatches[0].base=route==1;cod1TurretWatches[1].base=route==2;
 snapshot.alive=route!=3;snapshot.turretMount.mounted=route==4;cod1Actors[0]=snapshot;
 call.actor=&snapshot;call.entity=&entity;call.borrowed=&call.owner;
 call.tree=cod1GenericActors;call.tree->notify=&notice;call.tree->nodes=&node;call.saved=*call.tree;
 cod1GenericOperation.busy=1;cod1GenericOperation.cancelled=0;
 if(route>=5&&route<=10)call.current=provider;
 if(route==8||route==9)cod1MapActorCall=NULL;
 t->revision=tx.revision=1;op.before=*t;call.xanim=&tx;tx.tree=t;tx.count=1;tx.changes=&change;change.present=1;
 next.count=0;entity=0;g_entities[0]=0;node=0;
 switch(edit){
 case 1:tx.failed=1;break;
 case 2:++tx.revision;break;
 case 3:++t->revision;break;
 case 4:next.count=3;break;
 case 5:++notice.ownerIdentity;break;
 case 6:++cod1Actors[0].alive;break;
 case 7:++entity;break;
 case 8:cod1GenericOperation.cancelled=1;break;
 case 9:cod1FaceFrameOperation=NULL;break;
 case 10:call.stage.nodes=&node;break;
 case 11:++node;break;
 case 12:++notice.pending[0];break;
 case 13:++notice.flags[0].token;break;
 case 14:++change.row.client;break;
 case 15:++change.row.registrationGeneration;break;
 case 16:++change.created;break;
 case 17:++change.ordinal;break;
 case 18:call.xanim=NULL;break;
 case 19:++call.treeIdentity;break;
 case 20:++change.row.flag.token;break;
 case 21:++op.before.revision;break;
 case 22:++call.frame.scripted;break;
 }
 return candidate?ActorXAnimFrameCommit(&call,&next,&tx,0):original(&call,&next,&tx);
}
int main(void){
 int n=0,r,e;
 for(r=0;r<=17;++r)for(e=0;e<=22;++e){
  int baseline=attempt(0,r,e),reads=ownerReads,invoked=callbacks,checks=boundReads,rows=rowReads;
  int candidate=attempt(1,r,e);
  assert(candidate==baseline&&invoked==callbacks&&checks==boundReads&&rows==rowReads);
  if(r>=1&&r<=10)assert(reads==ownerReads);
  if(!r&&!e)assert(candidate==1&&reads==3&&ownerReads==1&&callbacks==1&&boundReads==3&&rowReads==1);
  if(!r&&e)assert(!candidate);
  ++n;
 }
 printf("%d paired map commit gates, ordinary owner reads 3 to 1\n",n);
 return 0;
}
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Zi", "/Od", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)
        (folder / "test.c").write_text(fixture(lambda p: p.read_text(encoding="utf-8")), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/W3", *flags, "test.c"], cwd=folder, check=True)
        subprocess.run([folder / "test.exe"], cwd=folder, check=True)
