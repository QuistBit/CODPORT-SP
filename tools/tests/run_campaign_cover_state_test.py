"""Drive the live cover ledger, actor lease and queued transition together."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <limits.h>
#include "bg_cod1_actor_cover14.h"
static struct {int time,spawning,restarted;} level;
#include "g_cod1_node_visibility.h"
#include "bg_cod1_path_navigation.h"
typedef struct {unsigned count;unsigned char*records;C1NTree*tree;C1NVisibility*visibility;} C1DPGraphCandidate;
static C1DPGraphCandidate*cod1GraphStaged;
static uint64_t cod1GraphReceipt=42,cod1NodeEpoch=3;
static int calls,stale;
static int Cod1PlacedGraphCurrent(void){return ++calls!=stale;}
#include "g_cod1_actor_cover_graph.inc"
#include "g_cod1_actor_state_consumer_core.h"
#define COD1_SENTIENT_CAPACITY 1
#define COD1_ACTOR_LEASE_ACTOR 1
#define G_Printf printf
static struct {int integer;} g_debugMove;
static struct {struct {float currentOrigin[3];} r;} g_entities[1];
typedef struct {unsigned slot;} GscEntityRef;
typedef struct {int timer28,timer2c,timer34,base_entered_ms;uint64_t revision;} cod1ActorScriptedController_t;
typedef struct {
 GscEntityRef owner,enemy;
 uint64_t serial,claimGraph;
 struct {int team;} defaults;
 struct {unsigned node0040;} rawGoal;
} cod1SentientRecord_t;
typedef struct {
 uint64_t serial,goalGraphReceipt,pathGraphReceipt;
 GscEntityRef owner;
 unsigned sentientIndex,nativeThreatCount7c8;
 cod1ActorScriptedController_t scriptedController;
 struct {int active;uint64_t receipt;GscEntityRef enemy;} combat;
 struct {int claimedNode40Known,claimedNode40,currentStack[6],currentTop;} turretMount;
 cod1ActorCriticalState_t critical;
 struct {unsigned char pathWords[C1PF_BYTES];} defaults;
} cod1ActorRecord_t;
typedef struct {GscEntityRef entity;uint64_t serial;unsigned actorIndex,sentientIndex,kind;} cod1ActorLease_t;
typedef struct {
 const cod1ActorLease_t*owner;
 cod1ActorRecord_t*actor;
 const cod1SentientRecord_t*member;
 int now;
 C1AC14Node choice;
} C1MapEngagement;
static cod1SentientRecord_t cod1Sentients[1];
static cod1ActorRecord_t cod1Actors[1];
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return a->slot==b->slot;}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 return !l->sentientIndex&&!l->actorIndex&&l->serial==cod1Actors->serial&&l->serial==cod1Sentients->serial;
}
static cod1ActorCriticalState_t ActorStateQueueKernel(cod1ActorRecord_t*a){return a->critical;}
static void ActorControllerActualRead(cod1ActorRecord_t*a,cod1ActorActualState_t*dst){
 memset(dst,0,sizeof(*dst));
 dst->top=a->turretMount.currentTop;dst->stack[0]=a->turretMount.currentStack[0];
 dst->base_entered_ms=a->scriptedController.base_entered_ms;
}
static void ActorControllerActualCommit(cod1ActorRecord_t*a,const cod1ActorActualState_t*src){
 a->turretMount.currentTop=src->top;a->turretMount.currentStack[0]=src->stack[0];
 a->scriptedController.base_entered_ms=src->base_entered_ms;
}
static void ActorStateQueueCommit(cod1ActorRecord_t*a,const cod1ActorCriticalState_t*q){a->critical=*q;}
/* transition */
int main(void){
 unsigned char data[2*116]={0};
 float target[3]={100,20,10};
 C1DPGraphCandidate g={2,data,NULL};
 cod1ActorLease_t l={{0},77,0,0,COD1_ACTOR_LEASE_ACTOR};
 cod1ActorRecord_t*a=cod1Actors;
 cod1SentientRecord_t*s=cod1Sentients;
 C1MapEngagement c={&l,a,s,500};
 unsigned char*p=a->defaults.pathWords;
 C1AC14Node read;
 unsigned kind=6,noLink=UINT32_MAX;
 level.time=c.now;cod1GraphStaged=&g;
 memcpy(data+116+0x24,&kind,4);memcpy(data+116+0x38,target,12);memcpy(data+116+0x4c,&noLink,4);
 Cod1CoverRow(data+116,1,&c.choice);
 a->nativeThreatCount7c8=3;
 a->serial=s->serial=l.serial;s->defaults.team=1;
 a->combat.active=1;a->combat.receipt=a->goalGraphReceipt=a->pathGraphReceipt=42;
 a->combat.enemy.slot=s->enemy.slot=1;
 a->turretMount.claimedNode40Known=1;
 a->critical.stack[0]=a->turretMount.currentStack[0]=2;
 C1PFSetShort(p,0x380,4);C1PFSetShort(p,0x382,4);
 assert(!ActorMapTakeCover(&c,1)&&!s->rawGoal.node0040&&!a->critical.command_count);
 memcpy(p+0x38c,target,12);
 calls=0;stale=2;
 assert(!ActorMapTakeCover(&c,1)&&!s->rawGoal.node0040&&!a->critical.command_count);
 assert(a->nativeThreatCount7c8==3);stale=0;
 assert(ActorMapTakeCover(&c,1)&&a->turretMount.currentStack[0]==2);
 assert(ActorMapCoverQueued(a)&&!a->nativeThreatCount7c8&&s->rawGoal.node0040==2&&s->claimGraph==42);
 assert(!ActorMapTakeCover(&c,1));
 l.serial++;assert(!ActorClaimRead(&l,500,&read));l.serial--;
 s->enemy.slot=2;assert(!ActorMapConsumeCover(&l,500)&&ActorMapCoverQueued(a));s->enemy.slot=1;
 assert(ActorMapConsumeCover(&l,500)&&!ActorMapCoverQueued(a));
 assert(a->turretMount.currentStack[0]==1&&a->critical.stack[0]==1&&!a->critical.command_count);
 assert(a->scriptedController.timer28==100&&a->scriptedController.timer2c==550&&
        a->scriptedController.timer34==1050&&a->scriptedController.base_entered_ms==500);
 assert(ActorClaimRead(&l,500,&read)&&read.index==1);
 assert(ActorClaimChange(&l,500,NULL)&&!s->claimGraph&&!s->rawGoal.node0040&&!ActorCoverBinding(a));
 puts("PASS physical claim, delayed state entry, path identity, release and stale owners");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    host = GAME / "gsc_host"
    registry = (host / "g_cod1_actor_registry.inc").read_text(encoding="utf-8")
    combat = (host / "g_cod1_actor_map_combat.inc").read_text(encoding="utf-8")
    select = (host / "g_cod1_actor_locomotion_select.inc").read_text(encoding="utf-8")
    binding = registry[registry.index("static int ActorCoverBinding("):]
    binding = binding[:binding.index("\n}", binding.index("static int ActorClaimChange(")) + 2]
    transition = combat[combat.index("/* 58A40 uses"):combat.index("static int ActorMapEnterCombat(")]
    timer = combat[combat.index("static void ActorMapCombatTimer(cod1ActorScriptedController_t*m,"):]
    queued = select[select.index("static int ActorMapCoverQueued("):]
    code = CHECK.replace("/* transition */", "\n".join((
        binding, queued[:queued.index("\n}") + 2], timer[:timer.index("\n}") + 2], transition
    )))
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "cover_state.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "cover_state.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "cover_state.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
