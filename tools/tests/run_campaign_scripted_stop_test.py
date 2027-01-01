"""Exercise an explicit stop after a spawned actor has left the scripted state."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "src/game/gsc_host"
OVERLAY = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"

CHECK = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "g_cod1_actor_scripted_queue_core.h"
#include "cod1_gsc/gsc_map_ordinary_source.h"
enum { COD1_ACTOR_CAPACITY=1,COD1_ACTOR_LEASE_ACTOR=1,
 FRESH_LINK_UNATTACHED=1,FRESH_AUX_EMPTY=1,FRESH_AUX_OWNED=2,
 FRESH_PREFIX_UNUSED=0,FRESH_PREFIX_QUEUE_COMMITTED=1 };
typedef uint64_t U;
typedef struct {U epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity;unsigned actorIndex;U serial;int kind;} cod1ActorLease_t;
typedef struct {int record,admitted,link,prefix;U actorSerial,revision;} cod1ActorScriptedAux_t;
typedef struct {int entered,invalid,resumed4,currentSource;
 U runtime,catalog,actorSerial,initTask,selectionSerial,lastSelectionFrame;} cod1ActorScriptedController_t;
typedef struct {
 int alive,placedTargetApplied,dynamicTargetApplied;
 U serial;
 struct {U operation,program,serial,runtime,catalog;} spawnCompletion;
 struct {int currentTop,currentStack[6];} turretMount;
 struct {int source;U frame;} mapPath;
 cod1ActorCriticalState_t critical;
 cod1ActorScriptedAux_t scriptedAux;
 cod1ActorScriptedController_t scriptedController;
} cod1ActorRecord_t;
typedef struct {U runtime_identity,catalog_identity;GscEntityRef entity;int argc,now_ms;} GscActorScriptedPrefixRequest;
typedef struct {int used;U runtime,catalog;cod1ActorLease_t lease;} C1GARecord;
typedef struct {int present,created,updated;U revision,runtime,catalog,resources;cod1ActorLease_t lease;
 struct {int mode;unsigned clip;} value;} C1NormalRecord;
typedef struct {int stage,frame;} C1FaceFrameCall;
static struct {int time,spawning,restarted;} level;
static struct {U program,epoch;} cod1GenericMapOwner;
static struct {struct {struct {U selection;} queued;} projection[1];} cod1MapTrees;
static struct {int busy;} cod1NormalOperation,cod1NormalUpdate,cod1GenericOperation;
static struct {U revision;} cod1ScriptedResources;
static int cod1EntityReady=1,face=1,map=1,placed,checks,interfere,denials,commits;
static C1NormalRecord *cod1NormalRecords[1],unexpected;
static cod1ActorRecord_t cod1Actors[1];
static C1GARecord cod1GenericActors[1];
static const cod1ActorLease_t owner={{7,731,22},0,94,1};
static U actorStopHost;
static GscActorScriptedPrefixRequest request={23,31,{7,731,22},0,499000};
static int ActorLeaseValid(const cod1ActorLease_t*l){return !memcmp(l,&owner,sizeof(*l));}
static int ActorGoalLease(const GscEntityRef*e,cod1ActorLease_t*l){
 if(!cod1Actors->alive||memcmp(e,&owner.entity,sizeof(*e)))return 0;
 *l=owner;return 1;
}
static cod1ActorCriticalState_t ActorStateQueueKernel(const cod1ActorRecord_t*a){return a->critical;}
static void ActorStateQueueCommit(cod1ActorRecord_t*a,const cod1ActorCriticalState_t*q){++commits;a->critical=*q;}
#define ActorMapAvailable() 1
#define ActorMapFaceBound(i) (face&&!(i))
#define ActorGenericMapMatches(owner) map
#define FreshBootstrapTarget(l) placed
#define ActorRecordClockState(r) 0
#define ActorControllerAnimationMutationAllowed() 1
#define ActorControllerForeignMutationAllowed() 1
#define ActorGoalBuffers(...) 1
#define FreshExternal(...) 1
#define gsc_session_scripted_start_claim(...) UINT64_C(94)
#define gsc_session_scripted_start_owner(...) UINT64_C(94)
#define ActorFaceFrameEnter(...) (assert(0),(C1FaceFrameCall*)0)
#define ActorStopLeaf(...) 0
#define ActorFaceFrameReadCurrent(...) 0
#define ActorFaceFrameClosure(...) 0
#define ActorFaceFramePublishStage(...) assert(0)
#define ActorNormalReleaseOwned(...) assert(0)
#define ActorFaceFrameLeave(...) assert(0)
@BODY@
static int current(void*ctx){
 assert(ctx==cod1Actors);++checks;
 switch(interfere){
 case 1:return 0;
 case 2:cod1Actors->spawnCompletion.serial++;break;
 case 3:cod1Actors->scriptedAux.revision++;break;
 case 4:cod1MapTrees.projection[0].queued.selection=1;break;
 case 5:cod1NormalRecords[0]=&unexpected;break;
 case 6:assert(Cod1ActorScriptedQueuePush(&cod1Actors->critical)==1);break;
 case 7:face=0;break;
 case 8:cod1GenericActors->lease.entity.generation++;break;
 case 9:cod1Actors->turretMount.currentTop=1;break;
 case 10:assert(!ActorStopCurrent(&actorStop));break;
 }
 return 1;
}
static int stop(void){
 char why[64]={0};
 int ok=ActorExplicitStop(NULL,&request,why,sizeof(why),current,cod1Actors);
 assert(!actorStop.busy&&!actorStop.cancelled&&!actorStop.checking);
 return ok;
}
int main(void){
 cod1ActorRecord_t*a=cod1Actors;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 level.time=request.now_ms;cod1GenericMapOwner.epoch=owner.entity.epoch;
 cod1GenericMapOwner.program=a->spawnCompletion.program=17;
 a->spawnCompletion.operation=95;a->alive=a->dynamicTargetApplied=m->entered=1;
 a->scriptedAux.actorSerial=a->spawnCompletion.serial=a->serial=m->actorSerial=owner.serial;
 a->scriptedAux.link=FRESH_LINK_UNATTACHED;a->scriptedAux.record=FRESH_AUX_EMPTY;
 a->scriptedAux.revision=14;
 cod1GenericActors->runtime=a->spawnCompletion.runtime=m->runtime=request.runtime_identity;
 cod1GenericActors->catalog=a->spawnCompletion.catalog=m->catalog=request.catalog_identity;
 cod1GenericActors->used=1;cod1GenericActors->lease=owner;
 m->initTask=81295;m->selectionSerial=19;m->lastSelectionFrame=a->mapPath.frame=9959;
 a->critical.native_cell02a4=1;
 for(int base=2;base<=4;base+=2)for(int src=-1;src<=30;src++){
  int good=(src>=1&&src<=3)||src==GSC_MAP_COMBAT||src==GSC_MAP_REACQUIRE;
  a->turretMount.currentStack[0]=a->critical.stack[0]=base;
  m->currentSource=a->mapPath.source=src;
  cod1ActorRecord_t before=*a;
  checks=0;assert(stop()==good&&checks==good);
  assert(!memcmp(a,&before,sizeof(*a))&&!commits);
  if(!good)continue;
#define REFUSE(field) do{++(field);assert(!stop());--(field);++denials;}while(0)
  REFUSE(a->serial);REFUSE(a->spawnCompletion.serial);REFUSE(a->spawnCompletion.runtime);
  REFUSE(a->spawnCompletion.catalog);REFUSE(a->spawnCompletion.program);
  REFUSE(a->dynamicTargetApplied);REFUSE(a->placedTargetApplied);
  REFUSE(m->actorSerial);REFUSE(m->runtime);REFUSE(m->catalog);REFUSE(m->resumed4);
  REFUSE(m->invalid);REFUSE(m->lastSelectionFrame);REFUSE(a->mapPath.source);
  REFUSE(a->critical.command_count);REFUSE(a->critical.top);REFUSE(a->turretMount.currentTop);
  REFUSE(a->critical.stack[0]);REFUSE(a->scriptedAux.prefix);REFUSE(a->scriptedAux.record);
  REFUSE(a->scriptedAux.link);REFUSE(cod1MapTrees.projection[0].queued.selection);
  REFUSE(cod1GenericMapOwner.epoch);REFUSE(cod1GenericActors->lease.entity.generation);
  REFUSE(request.entity.generation);REFUSE(request.now_ms);REFUSE(request.argc);
  REFUSE(level.spawning);REFUSE(level.restarted);REFUSE(cod1GenericOperation.busy);
  map=0;assert(!stop());map=1;
  m->selectionSerial=0;assert(!stop());*a=before;
  assert(Cod1ActorScriptedQueuePush(&a->critical)==1);
  a->scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;assert(!stop());
  *a=before;
  for(interfere=1;interfere<=10;interfere++){
   checks=0;assert(!stop()&&checks==1&&!commits);
   if(interfere==6)assert(a->critical.top==1&&a->critical.command_count==1);
   if(interfere==5)assert(cod1NormalRecords[0]==&unexpected);
   *a=before;cod1GenericActors->lease=owner;cod1NormalRecords[0]=NULL;
   cod1MapTrees.projection[0].queued.selection=0;face=1;
  }
  interfere=0;assert(stop()&&!memcmp(a,&before,sizeof(*a))&&!commits);
 }
 /* Placed actors keep the original queued-state reducer. */
 a->spawnCompletion.operation=0;a->dynamicTargetApplied=0;a->placedTargetApplied=1;
 assert(!stop());placed=1;assert(stop()&&!commits);
 assert(Cod1ActorScriptedQueuePush(&a->critical)==1);
 a->scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;a->scriptedAux.admitted=1;
 assert(stop()&&commits==1&&!a->critical.top&&!a->critical.command_count);
 assert(a->scriptedAux.prefix==FRESH_PREFIX_UNUSED&&!a->scriptedAux.admitted&&a->scriptedAux.revision==15);
 printf("PASS spawned stop with no record, 10 owners, %d rejected mutations, 100 callback changes, placed queue\n",denials);
 return 0;
}
"""


def function(text, name):
    start = text.index("static int " + name + "(")
    return text[start:text.index("\n}", start) + 2]


def source():
    record = (OVERLAY / "g_cod1_actor_scripted_record.inc").read_text(encoding="utf-8")
    mapping = (HOST / "g_cod1_actor_map_record.inc").read_text(encoding="utf-8")
    factory = (OVERLAY / "g_cod1_actor_spawn_factory.inc").read_text(encoding="utf-8")
    end = record.index("} C1ActorStop;")
    start = record.rindex("typedef struct {", 0, end)
    state = record[start:record.index("\nstatic int ActorExplicitStop(", end)]
    invoke = record.index("static int ActorExplicitStop(void*u,")
    body = [state, function(factory, "ActorFactoryCompletedTarget"),
            function(mapping, "ActorStopTarget"), function(record, "ActorStopScope"),
            function(record, "ActorStopCurrent"), record[invoke:record.index("\n}", invoke) + 2]]
    return CHECK.replace("@BODY@", "\n".join(body))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "work.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/I" + str(ROOT / "src/game"),
                        *flags, "work.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "work.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
