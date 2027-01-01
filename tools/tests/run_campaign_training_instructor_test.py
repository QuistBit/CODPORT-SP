"""Verify that an injury between Training gestures keeps the instructor clock live."""
import argparse
from pathlib import Path
import subprocess
import tempfile


GAME = Path(__file__).resolve().parents[2] / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <string.h>
#include <stdio.h>
#include "g_cod1_actor_scripted_queue_core.h"
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity;uint64_t serial;unsigned actorIndex;} cod1ActorLease_t;
typedef struct {
 int entered,invalid,resumed4,currentSource,force250;
 uint64_t actorSerial,selectionSerial,runtime,catalog;
} cod1ActorScriptedController_t;
typedef struct {
 cod1ActorScriptedController_t scriptedController;
 cod1ActorCriticalState_t critical;
 struct {int currentTop,currentStack[2],mounted;} turretMount;
 struct {int prefix,record,link;} scriptedAux;
 struct {unsigned lifeWords[32];} defaults;
 int alive,damageTaken21c,damageStateUnavailable;
} cod1ActorRecord_t;
typedef struct {int tick,used;uint64_t runtime,catalog;cod1ActorLease_t lease;} C1GARecord;
typedef struct {
 int tick,done,open,count,poisoned;
 uint64_t frame,runtime,catalog;
 cod1ActorLease_t lease;
} C1FaceFrame;
enum { FRESH_AUX_EMPTY=0,FRESH_LINK_UNATTACHED=0,FRESH_PREFIX_UNUSED=0,FRESH_PREFIX_QUEUE_COMMITTED=1 };
static struct {int busy;} cod1ControllerOperation;
static struct {int time;} level;
static struct {uint64_t program;} cod1GenericMapOwner;
static cod1ActorRecord_t cod1Actors[1];
static C1GARecord cod1GenericActors[1];
static C1FaceFrame cod1FaceFrames[1];
static int cod1NormalRecords[1],selectedClock=1;
static const cod1ActorLease_t owner={{5,199,228},17,0};
static int ActorScriptedClockSelected(unsigned i){return i==0&&selectedClock;}
static int ActorGoalLease(const GscEntityRef*r,cod1ActorLease_t*l){
 if(memcmp(&owner.entity,r,sizeof(*r)))return 0;
 *l=owner;return 1;
}
@KERNEL@
@SELECTION@
int main(void){
 cod1ActorRecord_t*a=cod1Actors;
 GscEntityRef ref=owner.entity;
 level.time=15300;
 *cod1FaceFrames=(C1FaceFrame){.tick=level.time,.done=1,.frame=293,.runtime=3,.catalog=9,.lease=owner};
 *cod1GenericActors=(C1GARecord){.tick=level.time,.used=1,.runtime=3,.catalog=9,.lease=owner};
 a->scriptedController=(cod1ActorScriptedController_t){
  .entered=1,.resumed4=1,.actorSerial=17,.selectionSerial=2,.currentSource=4,.runtime=3,.catalog=9};
 a->alive=1;a->turretMount.currentStack[0]=a->critical.stack[0]=4;
 a->defaults.lifeWords[(0x2a4-0x26c)/4]=1;
#define POSE FoleyReturned4PoseCurrent(&ref,17,2,15300,293)
#define RELEASED FoleyReturnedBodyReleased(&ref,17,2)
#define REPEAT FoleyReturned4RepeatQueued(&ref,17,2,15300,293)
 assert(POSE&&RELEASED&&!REPEAT);
 a->damageTaken21c=85;
 cod1ActorCriticalState_t q=ActorStateQueueKernel(a);
 assert(Cod1ActorPlanPush(&q,7)==1);
 ActorStateQueueCommit(a,&q);
 const cod1ActorRecord_t held=*a;
 if(!POSE){fputs("FAIL Training pose after grenade hit between gestures\n",stderr);return 1;}
 assert(RELEASED&&!REPEAT&&!memcmp(a,&held,sizeof(*a)));
 assert(!FoleyReturned4PoseCurrent(&ref,17,3,15300,293));
 assert(!FoleyReturned4PoseCurrent(&ref,16,2,15300,293));
 ++ref.generation;assert(!POSE&&!RELEASED);ref=owner.entity;
 cod1FaceFrames->open=1;assert(!POSE);cod1FaceFrames->open=0;
 ++cod1GenericActors->tick;assert(!POSE);--cod1GenericActors->tick;
 cod1GenericMapOwner.program=1;assert(!POSE&&!RELEASED);cod1GenericMapOwner.program=0;
 cod1NormalRecords[0]=1;assert(!POSE&&!RELEASED);cod1NormalRecords[0]=0;
 selectedClock=0;assert(!POSE&&!RELEASED);selectedClock=1;
#define BAD(x) do{x;assert(!POSE&&!RELEASED);*a=held;}while(0)
 BAD(a->alive=0);BAD(a->damageTaken21c=0);BAD(a->damageStateUnavailable=1);
 BAD(a->scriptedController.force250=1);BAD(a->scriptedController.resumed4=0);
 BAD(a->turretMount.currentTop=1);BAD(a->turretMount.mounted=1);BAD(a->scriptedAux.record=1);
 BAD(a->scriptedAux.prefix=1);BAD(a->critical.top=0);BAD(a->critical.stack[0]=3);
 BAD(a->critical.stack[1]=8);BAD(a->critical.command_count=2);
 BAD(a->critical.commands[0].operation=1);BAD(a->critical.commands[0].state=9);
 BAD(a->defaults.lifeWords[(0x2a4-0x26c)/4]=0);
#undef BAD
 /* The ordinary reducer owns both a second injury and the next script request. */
 q=ActorStateQueueKernel(a);assert(Cod1ActorPlanPush(&q,7)==1);
 ActorStateQueueCommit(a,&q);assert(POSE&&RELEASED&&!REPEAT);
 q=ActorStateQueueKernel(a);assert(Cod1ActorScriptedQueuePush(&q)==1);
 ActorStateQueueCommit(a,&q);a->scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;
 assert(!POSE&&!RELEASED&&REPEAT&&a->damageTaken21c==85);
 assert(q.top==1&&q.stack[0]==4&&q.stack[1]==9&&q.command_count==1);
 assert(q.commands[0].operation==2&&q.commands[0].state==9);
 puts("PASS Training hit between gestures, retained damage, current clock and normal gesture replacement");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    host = GAME / "gsc_host"
    registry = (host / "g_cod1_actor_registry.inc").read_text(encoding="utf-8")
    turret = (host / "g_cod1_turret_host.inc").read_text(encoding="utf-8")
    kernel = registry[registry.index("static cod1ActorCriticalState_t ActorStateQueueKernel("):
                      registry.index("\n}", registry.index("static void ActorStateQueueCommit(")) + 2]
    selection = turret[turret.index("/* AI row4 Think"):turret.index("static int ActorHasNormalRecord(")]
    code = CHECK.replace("@KERNEL@", kernel).replace("@SELECTION@", selection)
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "instructor.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, "/I" + str(GAME),
                        "instructor.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "instructor.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
