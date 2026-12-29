"""Verify the placed Actor look bank and real mayMoveToPoint query under MSVC x86."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
OVERLAY = ROOT / "tools/source-revisions/campaign/src"


def read(name):
    key = Path("game/gsc_host") / ("g_cod1_" + name + ".inc")
    path = OVERLAY / key
    return (path if path.exists() else ROOT / "src" / key).read_text(encoding="utf-8")


def section(text, start, end):
    begin = text.index(start)
    return text[begin:text.index(end, begin + len(start))]


def fixture():
    look = read("actor_look_host")
    move = read("actor_may_move")
    owner = read("actor_placed_init")
    real = (
        section(read("actor_generic_host"), "static int ActorGenericMapMatches(", "static int ActorGenericMapCurrent(")
        + section(read("turret_animation_host"), "static int TurretAnimationMapCurrent(", "static int TurretAnimationDeclaration(")
        + section(owner, "static int ActorPlacedMapDataBound(", "extern GscActorCatalogView G_Cod1MapReceiverView(")
        + section(look, "static int ActorLookScope(", "/* The readonly unmounted sampler")
        + section(look, "static int ActorLookBeginScope(", "extern int MapSessionLookReceiverMethod(")
        + section(look, "static int ActorLookValidate(", "static int ActorLookBinding(")
    )
    layout = section(look, "typedef struct {GscEntityRef entity;cod1ActorLease_t lease;", "static int ActorMapEyeRead(")
    return (CONTROL.replace("/* layout */", layout).replace("/* owners */", real)
            .replace("/* movement */", section(move, "static double ActorMoveSide(", "static int ActorMayMoveLine(")
                    + section(move, "typedef struct {\n C1ALCall*call;", "static int ActorMayMoveQuery("))
            .replace("/* method */", move[move.index("static int ActorMayMoveToPoint("):]))


CONTROL = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include "game/cod1_gsc/gsc_fixture.h"
#include "qcommon/cod1_actor_may_move14.h"

enum { C1GA_COUNT=2078, MAX_GENTITIES=2, COD1_ACTOR_CAPACITY=1, COD1_SENTIENT_CAPACITY=1 };
typedef struct { uint64_t epoch,early,id,program; } cod1ActorBankOwner_t;
typedef struct { GscEntityRef entity; uint64_t serial; unsigned actorIndex,sentientIndex; } cod1ActorLease_t;
typedef struct { int unused; } C1MapEyeRead,C1ActorPoseRead,C1ActorMapCommand;
/* layout */
static struct { int time,spawning,restarted; } level={1100};
static struct { int busy,cancelled; uint64_t serial; void *stage; size_t bytes; } cod1ActorLookOperation;
static struct { int busy; } cod1GenericOperation;
static struct { unsigned count; } cod1GenericTopology={C1GA_COUNT};
static struct { int ready; } cod1MapTrees;
static struct { uint64_t epoch;int busy; } cod1LocoResources;
static uint64_t cod1EntityEpoch=13,cod1GenericMapPeer,cod1TurretAnimationReceipt,cod1GenericEpoch,cod1GenericReceipt;
static int cod1EntityReady=1,cod1PlacedBankBusy,banksValid,scripted,checks,traces,mutate,cod1ActorByEntity[2];
static cod1ActorBankOwner_t cod1GenericMapOwner;
static cod1ActorLease_t live;
static int ActorLookAllocation(C1ALCall*c,cod1ActorLease_t*l){
 if(memcmp(&live.entity,&c->entity,sizeof(c->entity)))return 0;*l=live;return 1;
}
#define ActorMapAvailable() 1
#define ActorScriptedReady(e) (scripted&&(e)==cod1EntityEpoch)
#define TurretAnimationBanks() (banksValid&&cod1TurretAnimationReceipt)
#define ActorGoalBuffers(...) 1
#define ActorLookPrivate(...) 0
#define ActorGenericPrivate(...) 0
#define ActorMapCommandCurrent(...) 0
#define ActorLookCommandRead(...) (assert(!"movement must not acquire an eye pose"),0)
#define ActorPoseReadAllowed(...) 0
#define MapSessionLookCaller(...) 0
#define MapSessionLookReceiverMethod(...) 0
#define ActorMapTagRead(...) 0
#define ScriptTagReadMap(...) 0
#define ActorMapReceiverValidate(...) 0
typedef struct { int used; uint64_t runtime,catalog; cod1ActorLease_t lease; } C1GARecord;
static C1GARecord cod1GenericActors[1];
/* owners */
typedef struct { struct {struct {float origin[3];} entity;} nativeData;
                 struct {uint32_t lifeWords[32];} defaults; } cod1ActorRecord_t;
typedef struct { struct {float currentOrigin[3];} r; } gentity_t;
typedef struct { int activation,enemyKnown; GscEntityRef owner,enemy;
 struct {int team;float goalradiusSquared;} defaults; struct {float position[3];} rawGoal; } cod1SentientRecord_t;
typedef struct { GscEntityRef entity; } C1MayMoveHit;
static gentity_t g_entities[2];
static cod1ActorRecord_t cod1Actors[1];
static cod1SentientRecord_t cod1Sentients[1];
static struct { int integer; } g_debugMove;
#define G_Printf printf
#define ActorMayMoveLine(...) 0
#define ActorMayMoveHit(...) 0
#define G_Cod1EntitySameAllocation(...) 0
/* movement */
static int ActorMayMoveQuery(void*ctx,int capsule,const float*a,const float*b,const float*lo,
 const float*hi,int pass,uint32_t mask,c1mmp14Trace_t*out){
 C1MayMoveCall*m=ctx;
 assert(pass==1&&capsule==(traces!=0));++traces;
 memset(out,0,sizeof(*out));out->fraction=1;memcpy(out->end,b,12);
 if(mutate==16)++cod1GenericMapOwner.program;
 if(mutate==17)++cod1GenericActors[0].catalog;
 return ActorMayMoveCurrent(m);
}
/* method */
static int current(void*u){
 ++checks;
 if(checks!=1)return 1;
 switch(mutate){
 case 1:++cod1GenericMapOwner.program;break;
 case 2:++cod1GenericMapOwner.id;break;
 case 3:++cod1GenericMapOwner.early;break;
 case 4:++cod1GenericMapOwner.epoch;break;
 case 5:cod1GenericMapPeer=cod1TurretAnimationReceipt=9;break;
 case 6:++cod1TurretAnimationReceipt;break;
 case 7:cod1GenericMapOwner.program=0;cod1TurretAnimationReceipt=9;break;
 case 8:cod1LocoResources.busy=1;break;
 case 9:cod1MapTrees.ready=0;break;
 case 10:cod1GenericOperation.busy=1;break;
 case 11:scripted=0;break;
 case 12:++live.serial;break;
 case 13:++live.entity.generation;break;
 case 14:cod1ActorLookOperation.cancelled=1;break;
 case 15:return 0;
 }
 return 1;
}
static void reset(int map,int peer,int fault){
 assert(!cod1ActorLookOperation.busy&&!cod1ActorLookOperation.stage);
 checks=traces=0;mutate=fault;scripted=banksValid=1;
 cod1GenericOperation.busy=cod1LocoResources.busy=0;
 cod1LocoResources.epoch=13;cod1GenericMapPeer=map?peer:0;cod1TurretAnimationReceipt=peer;
 cod1GenericMapOwner=(cod1ActorBankOwner_t){13,7,23,map?11:0};cod1MapTrees.ready=map;
 live.entity.epoch=13;live.entity.slot=1;live.entity.generation=3;live.serial=5;
 cod1GenericActors[0]=(C1GARecord){1,33,44,live};
 cod1Sentients[0].defaults.goalradiusSquared=256;
}
static int validate(void){
 GscEntityRef borrowed=live.entity;
 return ActorLookValidate(NULL,&borrowed,33,level.time,NULL,0,current,NULL);
}
static int moveTo(float distance){
 C1ALCall c;GscActorLookRequest q={0},copy;GscActorLookReply reply={0};int ok;
 q.entity=live.entity;q.runtime_identity=33;q.catalog_identity=44;q.method=GSC_ACTOR_LOOK_MAY_MOVE;
 q.now_ms=level.time;q.precision_bits=53;memcpy(q.vector_bits,&distance,4);copy=q;
 if(!ActorLookBeginScope(&c,&copy.entity,copy.now_ms,&q,sizeof(q),&copy,current,NULL,NULL,0))return -1;
 ok=ActorMayMoveToPoint(&c,&copy,&reply,NULL,0)&&ActorLookFence(&c);
 cod1ActorLookOperation.busy=0;
 if(!ok){assert(!reply.kind);return -1;}
 assert(reply.kind==GSC_ACTOR_LOOK_RESULT_BOOL);return reply.boolean;
}
int main(void){
 assert(GSC_ACTOR_LOOK_MAY_MOVE==11);
 reset(0,0,0);assert(!validate());
 reset(0,4,0);assert(validate());
 reset(1,4,0);assert(validate()&&moveTo(8)==1&&traces==3);
 reset(1,4,0);banksValid=0;assert(!validate());
 reset(1,0,0);
 assert(validate()&&moveTo(8)==1&&traces==3);
 reset(1,0,0);assert(validate()&&!moveTo(32)&&!traces);
 for(int i=1;i<=15;i++){
  reset(1,0,i);assert(!validate());
  reset(1,0,i);assert(moveTo(8)==-1&&!traces);
 }
 for(int i=16;i<=17;i++){
  reset(1,0,i);assert(validate()&&moveTo(8)==-1&&traces==1);
 }
 reset(1,0,0);assert(validate()&&moveTo(8)==1&&traces==3);
 puts("PASS look bank, optional turret, legacy, bounded movement, 32 changed scopes");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as name:
        work = Path(name)
        (work / "look.c").write_text(fixture(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", *flags,
                        "/I" + str(OVERLAY), "/I" + str(ROOT / "src"),
                        "/I" + str(ROOT / "src/game/cod1_gsc"), "look.c",
                        "/link", "/incremental:no"], cwd=work, check=True)
        subprocess.run([work / "look.exe"], cwd=work, check=True)


if __name__ == "__main__":
    main()
