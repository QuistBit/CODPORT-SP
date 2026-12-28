"""Verify the live scripted prone command and Session claim under stale frames."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
SESSION = ROOT / "src/game/cod1_gsc"
FIXTURE = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
enum { C1GA_COUNT=12, MAIN=2, GSC_ACTOR_ANIMATION_PRONE_NODES=3,
 GSC_ACTOR_ANIMATION_ENTER_PRONE=4,GSC_ACTOR_ANIMATION_EXIT_PRONE=5,
 GSC_ACTOR_ANIMATION_UPDATE_PRONE=9 };
typedef struct {int now_ms,method;} GscActorAnimationRequest;
typedef struct {int host_now_ms,vm_bucket_ms,frame_open;uint64_t frame_generation;} GscR237FrameView;
typedef struct {int actor_construct_complete,r237_frame_buckets_enabled,r243_controller_enabled;} Session;
typedef struct {
 GscActorAnimationRequest q;
 const GscActorAnimationRequest *borrowed;
 int taken,checking,initialSetTaken,hostNow,now,live;
 uintptr_t nonce;
 Session *s;
 GscR237FrameView *r;
} SessionMapActorAnimationLease;
static SessionMapActorAnimationLease *sessionMapValidation;
static int session_map_actor_animation_scope(SessionMapActorAnimationLease*l){return l->live;}
static int session_map_validation_current(void*unused){(void)unused;return 1;}
static int gsc_runtime_r237_frame_view(GscR237FrameView*r,GscR237FrameView*out){*out=*r;return 1;}
typedef struct {unsigned actorIndex;} Lease;
typedef struct {Lease lease;const GscActorAnimationRequest*q;int(*current)(void*);void*ctx;} C1ActorMapCommand;
typedef struct {uint64_t frame,identity;} C1FaceFrame;
typedef struct {struct {unsigned clip;} value;unsigned clipNative;} C1NormalRecord;
typedef struct {uint64_t generation,registrationGeneration;int flag,server;} c1XAnimRow_t;
typedef struct {int flags[C1GA_COUNT];} Notes;
typedef struct {int nodes[C1GA_COUNT];Notes*notify;} C1GARecord;
typedef struct {
 const void*record;
 struct {uint64_t lastSelectionFrame;} controller;
 uint64_t slot,registration,tree,revision;
} C1MapGoalOwner;
static C1MapGoalOwner owner;
static C1FaceFrame cod1FaceFrames[1];
static C1GARecord cod1GenericActors[1];
static struct {struct {uint64_t frame;} mapPath;} cod1Actors[1];
static C1NormalRecord*cod1NormalRecords[1];
static struct {unsigned order[C1GA_COUNT];} cod1GenericSourceOrder;
static struct {c1XAnimRow_t tree[C1GA_COUNT];} cod1ActorXAnim[1];
static int clockLive=1,claim=1;
static int ActorMapBlendClock(C1ActorMapCommand*m){return clockLive;}
static int ActorMapGoalCapture(Lease*l,C1MapGoalOwner*out){*out=owner;return claim;}
static const c1XAnimRow_t*C1XAnimGet(c1XAnimRow_t(*tree)[C1GA_COUNT],unsigned n){return (*tree)+n;}
@ACTUAL@
int main(void){
 const int methods[]={GSC_ACTOR_ANIMATION_PRONE_NODES,GSC_ACTOR_ANIMATION_ENTER_PRONE,
                      GSC_ACTOR_ANIMATION_EXIT_PRONE,GSC_ACTOR_ANIMATION_UPDATE_PRONE};
 int k,i,checks=0;
 for(k=0;k<4;k++)for(i=0;i<32;i++){
  const int method=methods[k];
  Session s={1,1,1};
  GscR237FrameView r={800+i,750+i,1,123+i};
  SessionMapActorAnimationLease l={{900+i,method},NULL,2,0,0,900+i,800+i,1,111,&s,&r};
  C1ActorMapCommand m={{0},&l.q,session_map_validation_current,(void*)111};
  C1NormalRecord p={{MAIN},88};
  C1MapGoalOwner before;
  c1XAnimRow_t *row=cod1ActorXAnim[0].tree+MAIN;
  Notes notes={0};
  cod1GenericSourceOrder.order[MAIN]=88;
  cod1NormalRecords[0]=&p;cod1GenericActors[0].notify=&notes;
  cod1FaceFrames[0].frame=123+i;cod1FaceFrames[0].identity=223+i;
  owner.record=&p;owner.controller.lastSelectionFrame=122+i;
  owner.slot=row->generation=12+i;owner.registration=row->registrationGeneration=42+i;
  owner.tree=223+i;owner.revision=82+i;
  l.borrowed=&l.q;sessionMapValidation=&l;
  assert(ActorMapScriptedProne(&m,&before,0)&&!l.initialSetTaken);
#define REFUSE(field,value) do{unsigned char stash[sizeof(field)];memcpy(stash,&(field),sizeof(field));\
  field=value;assert(!ActorMapScriptedProne(&m,&before,1)&&!l.initialSetTaken);\
  memcpy(&(field),stash,sizeof(field));checks++;}while(0)
  REFUSE(claim,0);REFUSE(claim,2);REFUSE(claim,-1);REFUSE(clockLive,0);
  REFUSE(cod1Actors[0].mapPath.frame,99);REFUSE(cod1NormalRecords[0],NULL);
  REFUSE(owner.record,NULL);REFUSE(owner.revision,1);REFUSE(owner.tree,1);
  REFUSE(owner.controller.lastSelectionFrame,0);REFUSE(owner.controller.lastSelectionFrame,200);
  REFUSE(p.value.clip,0);REFUSE(p.value.clip,12);REFUSE(p.clipNative,44);
  REFUSE(row->generation,11);REFUSE(row->registrationGeneration,11);REFUSE(row->server,1);
  REFUSE(row->flag,2);REFUSE(l.q.method,2);REFUSE(l.q.method,6);REFUSE(l.q.method,7);REFUSE(l.q.now_ms,0);
  REFUSE(m.q,NULL);REFUSE(l.nonce,0);REFUSE(l.borrowed,NULL);REFUSE(l.checking,1);
  REFUSE(l.taken,1);REFUSE(l.live,0);REFUSE(l.now,0);REFUSE(m.current,NULL);
  REFUSE(s.r237_frame_buckets_enabled,0);REFUSE(s.actor_construct_complete,0);
  REFUSE(s.r243_controller_enabled,0);REFUSE(r.frame_open,0);REFUSE(r.frame_generation,199);
  REFUSE(r.vm_bucket_ms,-1);REFUSE(r.vm_bucket_ms,r.host_now_ms+1);
  assert(ActorMapScriptedProne(&m,&before,1)&&l.initialSetTaken);
  assert(!ActorMapScriptedProne(&m,&before,1));
  assert(!ActorMapScriptedProne(&m,&before,0));
 }
 printf("PASS 128 paired scripted pose changes, %d changed inputs and double claims\n",checks);
 return 0;
}
"""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    def function(text, name):
        import re
        start = re.search(r"^(?:static )?int " + name + r"\([^;]*\)\s*\{", text, re.M).start()
        return text[start:text.index("\n}", start) + 2]

    update = (HOST / "g_cod1_actor_active_prone.inc").read_text(encoding="utf-8")
    session = (SESSION / "gsc_session_map_main.inc").read_text(encoding="utf-8")
    actual = [function(session, "MapSessionScriptedProne"), function(update, "ActorMapScriptedProne")]
    code = FIXTURE.replace("@ACTUAL@", "\n".join(actual))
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
