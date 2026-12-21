"""Independent facial pose and dialog clip admission on x86."""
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
#include <stdint.h>
enum { C1GA_COUNT=12, GSC_ACTOR_ANIMATION_SET=2, GSC_ACTOR_ANIMATION_FLAGGED_RESTART=6 };
typedef struct { unsigned ordinal; } Bound;
typedef struct { unsigned method; Bound animation[1]; char notify[80]; } GscActorAnimationRequest;
typedef struct { char name[64]; } C1ActorXAnimCommand;
typedef struct {
 struct { unsigned actorIndex;struct {unsigned epoch;} entity; } lease;
 struct { unsigned instance; } view;
 GscActorAnimationRequest*q;
} C1ActorMapCommand;
typedef struct { unsigned frames,frequencyBits,flags,notes,identity; } C1MapClipRead;
typedef struct { struct { unsigned clientType,descendant,token; int cursor; } flag;
 unsigned registrationGeneration; } c1XAnimRow_t;
typedef struct { unsigned pending[C1GA_COUNT],pendingTick[C1GA_COUNT],generation[C1GA_COUNT]; } Notes;
typedef struct { Notes*notify; } C1GARecord;
static struct { unsigned parent,children; } cod1GenericDefinitions[C1GA_COUNT];
static struct { char name[24]; } cod1GenericNames[C1GA_COUNT];
static struct { unsigned tree; } cod1ActorXAnim[1];
static Notes notes;
static C1GARecord cod1GenericActors[1]={{&notes}};
static C1MapClipRead clip;
static c1XAnimRow_t row;
static const char*name="";
static int live=1,selected=1;
static int ActorMapBlendClock(const C1ActorMapCommand*m){return live;}
static int ActorGenericBinding(const Bound*b,unsigned id){return id==3;}
static int ActorMapClipRead(unsigned n,unsigned epoch,C1MapClipRead*v){*v=clip;return epoch==4;}
static const c1XAnimRow_t*C1XAnimGet(const unsigned*t,unsigned n){return selected?&row:NULL;}
static const char*ActorGenericName(const C1GARecord*r,unsigned n){return name;}
typedef struct { int current; } cod1ActorRecord_t;
static int ActorMapPendingCommand(const cod1ActorRecord_t*a,const GscActorAnimationRequest*q){
 return !q&&a->current;
}
/* facial validation */

int main(void){
 C1ActorMapCommand m={0};
 GscActorAnimationRequest q={0};
 C1MapClipRead save;
 const unsigned n=9;
 unsigned pass=0,deny=0;
 m.q=&q;m.lease.entity.epoch=4;m.view.instance=3;
 q.animation[0].ordinal=n;q.method=GSC_ACTOR_ANIMATION_FLAGGED_RESTART;
 strcpy(q.notify,"finished");
 strcpy(cod1GenericNames[4].name,"facial");
 cod1GenericDefinitions[n].parent=4;
 row.flag.cursor=-1;
 {
  cod1ActorRecord_t owner={1};
  strcpy(q.notify,"animscript faceanim");
  assert(ActorMapPendingAnimation(&owner,&q));
  owner.current=0;assert(!ActorMapPendingAnimation(&owner,&q));owner.current=1;
  cod1GenericDefinitions[n].parent=2;
  assert(!ActorMapPendingAnimation(&owner,&q));cod1GenericDefinitions[n].parent=4;
  q.notify[0]=0;assert(!ActorMapPendingAnimation(&owner,&q));
  strcpy(q.notify,"finished");
 }
 for(unsigned k=0;k<256;k++){
  clip.frames=(k&1)?59:1;clip.frequencyBits=(k&2)?50:0;clip.flags=(k&4)?1:0;
  clip.notes=2;notes.pending[n]=k&8;notes.pendingTick[n]=k&16;live=!(k&32);
  m.view.instance=(k&64)?2:3;selected=!!(k&128);
  if((k&127)==3){
   assert(ActorMapFacialCurrent(&m,&save,0)&&ActorMapFacialCurrent(&m,&save,1));
   clip.identity++;
   assert(!ActorMapFacialCurrent(&m,&save,1));pass++;
  }else{
   assert(!ActorMapFacialCurrent(&m,&save,0));deny++;
  }
 }
 m.view.instance=3;live=1;notes.pending[n]=notes.pendingTick[n]=0;
 clip.frames=101;clip.frequencyBits=50;clip.flags=0;selected=1;
 name=q.notify;row.flag.token=n+1;row.flag.cursor=1;row.registrationGeneration=notes.generation[n]=7;
 assert(ActorMapFacialCurrent(&m,&save,0));
 cod1GenericDefinitions[n].parent=5;
 strcpy(cod1GenericNames[5].name,"eyes_straight");
 assert(!ActorMapFacialPose(&q));
 cod1GenericDefinitions[5].children=1;
 assert(!ActorMapFacialPose(&q));
 cod1GenericDefinitions[5].parent=4;
 assert(ActorMapFacialCurrent(&m,&save,0)&&ActorMapFacialCurrent(&m,&save,1));
 clip.flags=1;assert(!ActorMapFacialCurrent(&m,&save,1));
 assert(ActorMapFacialCurrent(&m,&save,0)&&ActorMapFacialCurrent(&m,&save,1));
 notes.pendingTick[n]=1;assert(!ActorMapFacialCurrent(&m,&save,0));notes.pendingTick[n]=0;
 q.method=GSC_ACTOR_ANIMATION_SET;q.notify[0]=0;assert(!ActorMapFacialPose(&q));
 q.method=GSC_ACTOR_ANIMATION_FLAGGED_RESTART;strcpy(q.notify,"finished");
 cod1GenericDefinitions[5].parent=C1GA_COUNT;
 assert(!ActorMapFacialPose(&q));cod1GenericDefinitions[5].parent=4;
 strcpy(cod1GenericNames[5].name,"other");assert(!ActorMapFacialPose(&q));
 cod1GenericDefinitions[n].parent=4;assert(!ActorMapFacialCurrent(&m,&save,0));
 clip.flags=0;assert(ActorMapFacialCurrent(&m,&save,0));
 name="other";assert(!ActorMapFacialCurrent(&m,&save,1));name=q.notify;
 row.flag.clientType=1;assert(!ActorMapFacialCurrent(&m,&save,1));row.flag.clientType=0;
 row.flag.descendant=2;assert(!ActorMapFacialCurrent(&m,&save,1));row.flag.descendant=0;
 row.flag.token=n;assert(!ActorMapFacialCurrent(&m,&save,1));row.flag.token=n+1;
 notes.generation[n]=6;assert(!ActorMapFacialCurrent(&m,&save,1));notes.generation[n]=7;
 cod1GenericDefinitions[n].parent=5;assert(!ActorMapFacialPose(&q));cod1GenericDefinitions[n].parent=4;
 cod1GenericDefinitions[n].children=1;assert(!ActorMapFacialPose(&q));cod1GenericDefinitions[n].children=0;
 memset(q.notify,'X',sizeof(q.notify));assert(!ActorMapFacialPose(&q));
 q.notify[64]=0;assert(!ActorMapFacialPose(&q));
 q.notify[63]=0;assert(ActorMapFacialPose(&q));
 q.notify[0]=0;assert(!ActorMapFacialPose(&q));
 q.method=GSC_ACTOR_ANIMATION_SET;assert(!ActorMapFacialCurrent(&m,&save,0));
 selected=0;name="";notes.generation[n]=0;assert(!ActorMapFacialCurrent(&m,&save,0));
 clip=(C1MapClipRead){1,0,0,0,7};assert(ActorMapFacialCurrent(&m,&save,0));
 cod1GenericDefinitions[n].children=1;assert(ActorMapFacialCurrent(&m,&save,0));
 assert(!ActorMapFacialPose(NULL));
 q.animation[0].ordinal=C1GA_COUNT;assert(!ActorMapFacialPose(&q));
 printf("PASS timed clips %u/%u, nested expressions, loop and owner checks, static poses\n",pass,pass+deny);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    step = (ROOT / "src/game/gsc_host/g_cod1_actor_map_route.inc").read_text(encoding="utf-8")
    a = step.index("static int ActorMapFacialPose(")
    b = step.index("static int ActorMapBlendCommand(", a)
    placed = (ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_placed_init.inc").read_text(encoding="utf-8")
    first = placed.index("static int ActorMapPendingAnimation(")
    pending = placed[first:placed.index("\n}", first) + 2] + "\n"
    code = FIXTURE.replace("/* facial validation */", step[a:b] + pending)
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "face.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/I" + str(ROOT / "tools/source-revisions/campaign/src/game"),
                        "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"), *flags, "face.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "face.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
