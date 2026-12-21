"""Pin a position retained after scripted movement without creating a node goal."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef struct {uint64_t epoch;unsigned index,generation;} GscNodeRef;
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity;unsigned actorIndex,sentientIndex;uint64_t serial;} cod1ActorLease_t;
typedef struct {int assigned;GscNodeRef node;float position[3];uint64_t assignment;int changed;} cod1ActorGoalSnapshot_t;
typedef struct {int entered,resumed4,invalid,force250,currentSource;uint64_t selectionSerial,actorSerial,lastSelectionFrame;} cod1ActorScriptedController_t;
typedef struct {
 struct {GscEntityRef entityGoal;unsigned node004c;float position[3];} rawGoal;
 struct {float cell0020,goalradius;} defaults;
} cod1SentientRecord_t;
typedef struct {
 int positionPostinit,targetAttempted,placedTargetApplied,dynamicTargetApplied,stationaryGoal,alive,pathPlanning;
 uint64_t goalGraphReceipt,pathGraphReceipt;
 cod1ActorScriptedController_t scriptedController;
 cod1ActorGoalSnapshot_t goal;
 struct {int busy,model;} motion;
 struct {int active;} combat;
 struct {uint64_t releasedFrame,releasedSelection,releasedLeaf,releasedSerial,releasedSlot,releasedTree,frame,goal;} mapPath;
} cod1ActorRecord_t;
typedef struct {uint64_t selection_serial;} GscActorControllerPrefixRun;
typedef struct {uint64_t receipt;int status;float position[3],yaw;} cod1NodeGoalSource_t;
static int valid=1,bound=1,unrouted=1,ordinary=1,cod1ActorGoalBusy,cod1NormalRecords[1];
static struct {struct {struct {uint64_t selection;} queued;} projection[1];} cod1MapTrees;
static struct {uint64_t identity;} cod1FaceFrames[1];
static cod1SentientRecord_t cod1Sentients[1];
static int ActorLeaseValid(const cod1ActorLease_t*l){return valid;}
static int ActorMapFaceBound(unsigned i){return bound;}
static int ActorControllerUnrouted(const cod1ActorRecord_t*a){return unrouted;}
static int ActorMapOrdinaryStack(const cod1ActorRecord_t*a){return ordinary;}
static int C1MMP14_Vec(const float*a){return isfinite(a[0])&&isfinite(a[1])&&isfinite(a[2]);}
static int ActorMapRawGoalCurrent(const cod1ActorLease_t*l,const float*goal){
 return valid&&!memcmp(goal,cod1Sentients[l->sentientIndex].rawGoal.position,12);
}
static unsigned nodeReads;
static cod1NodeGoalSource_t G_Cod1NodePathGoalSource(const GscNodeRef*n){
 cod1NodeGoalSource_t v={5,1,{1,2,3},90};nodeReads++;return v;
}
typedef struct {int records;unsigned count;uint64_t registryEpoch;} Graph;
static Graph graph={1,71,91},prepared={1,71,91},*cod1GraphStaged=&graph,*cod1GraphPrepared=&prepared;
static uint64_t cod1NodeEpoch=91,cod1NodeOwnerEpoch=64,cod1GraphReceipt=5,cod1NodePublication=5;
static int cod1NodeCount=71,cod1GraphPublished=1,cod1GraphBusy,cod1GraphCancelled,cod1GraphWorld;
static int cod1ChainRetiring,cod1GraphTopologyRevision=1,available=1,placed=1;
static int Cod1NodeAvailable(void){return available;}
static int Cod1PlacedGraphCurrent(void){return placed;}
@ACTUAL@
int main(void){
 int i,checks=0;
 for(i=0;i<128;i++){
  const uint64_t frame=300+i;
  cod1ActorLease_t lease={{64,18,4},0,0,20+i};
  GscActorControllerPrefixRun run={47+i};
  cod1ActorRecord_t a={0};
  cod1SentientRecord_t *s=cod1Sentients;
  cod1ActorScriptedController_t *m=&a.scriptedController;
  s->rawGoal.position[0]=(float)(-995+i);s->rawGoal.position[1]=4950;s->rawGoal.position[2]=-23.875;
  s->defaults.goalradius=512;s->defaults.cell0020=0;
  a.positionPostinit=a.targetAttempted=a.alive=1;
  a.placedTargetApplied=i%2;a.dynamicTargetApplied=1-i%2;
  m->entered=m->resumed4=1;m->currentSource=4;
  m->actorSerial=lease.serial;m->lastSelectionFrame=frame-1;m->selectionSerial=run.selection_serial;
  a.mapPath.releasedFrame=frame;a.mapPath.releasedSelection=run.selection_serial;
  a.mapPath.releasedLeaf=915;a.mapPath.releasedSerial=170;
  a.mapPath.releasedSlot=115;a.mapPath.releasedTree=cod1FaceFrames[0].identity=46;
#define BAD(field,value) do{unsigned char stash[sizeof(field)];cod1ActorRecord_t before;\
 memcpy(stash,&(field),sizeof(field));field=value;memcpy(&before,&a,sizeof(a));\
 assert(!ActorMapBindPosition(&lease,&a,&run,frame));assert(!memcmp(&before,&a,sizeof(a)));\
 memcpy(&(field),stash,sizeof(field));checks++;}while(0)
  BAD(valid,0);BAD(bound,0);BAD(unrouted,0);BAD(ordinary,0);BAD(a.alive,0);
  BAD(m->resumed4,0);BAD(m->force250,1);BAD(m->currentSource,2);BAD(m->actorSerial,21+i);
  BAD(m->lastSelectionFrame,frame);BAD(run.selection_serial,1);
  BAD(cod1NormalRecords[0],1);BAD(cod1MapTrees.projection[0].queued.selection,1);
  BAD(a.mapPath.releasedFrame,frame-1);BAD(a.mapPath.releasedSelection,2);
  BAD(a.mapPath.releasedLeaf,0);BAD(a.mapPath.releasedSerial,0);
  BAD(a.mapPath.releasedSlot,0);BAD(a.mapPath.releasedTree,45);
  BAD(a.mapPath.frame,1);BAD(a.mapPath.goal,1);BAD(a.pathGraphReceipt,1);BAD(a.pathPlanning,1);
  BAD(a.combat.active,1);BAD(a.goal.assignment,1);BAD(a.goal.assigned,1);BAD(a.goal.changed,1);
  BAD(a.goal.node.index,4);BAD(a.goal.node.epoch,12);BAD(a.goal.node.generation,2);
  BAD(a.targetAttempted,0);BAD(a.positionPostinit,0);BAD(a.stationaryGoal,1);
  BAD(a.placedTargetApplied,a.dynamicTargetApplied);BAD(cod1ActorGoalBusy,1);
  BAD(s->rawGoal.entityGoal.slot,31);BAD(s->rawGoal.entityGoal.epoch,64);
  BAD(s->rawGoal.node004c,1);BAD(s->rawGoal.position[2],NAN);BAD(s->defaults.goalradius,-1);
  BAD(s->defaults.cell0020,NAN);BAD(lease.entity.epoch,63);BAD(cod1NodePublication,4);
  BAD(cod1GraphPublished,0);BAD(cod1GraphBusy,1);BAD(cod1GraphCancelled,1);
  BAD(cod1GraphWorld,1);BAD(cod1ChainRetiring,1);BAD(cod1GraphTopologyRevision,0);
  BAD(cod1GraphStaged,NULL);BAD(graph.records,0);BAD(prepared.count,9);
  BAD(prepared.registryEpoch,7);BAD(available,0);BAD(placed,-1);
  nodeReads=0;assert(ActorMapBindPosition(&lease,&a,&run,frame));
  assert(!a.goal.assigned&&!a.goal.node.epoch&&a.goal.assignment==1&&a.goalGraphReceipt==5);
  assert(ActorMapStoredGoal(&lease,&a)&&!nodeReads);
  assert(!ActorMapBindPosition(&lease,&a,&run,frame));
  s->rawGoal.position[0]+=1;assert(!ActorMapStoredGoal(&lease,&a));
  s->rawGoal.position[0]-=1;cod1NodePublication=7;assert(!ActorMapStoredGoal(&lease,&a));
  cod1NodePublication=5;assert(ActorMapStoredGoal(&lease,&a)&&!nodeReads);
  a.goal.assigned=1;a.goal.assignment++;a.goal.node.epoch=91;a.goal.node.index=2;
  a.goal.node.generation=1;s->defaults.cell0020=90;
  a.goal.position[0]=1;a.goal.position[1]=2;a.goal.position[2]=3;
  memcpy(s->rawGoal.position,a.goal.position,12);
  assert(ActorMapStoredGoal(&lease,&a)&&nodeReads==1);
  s->defaults.cell0020=0;assert(!ActorMapStoredGoal(&lease,&a));
 }
 printf("PASS 128 position to node transitions and %d refused stale inputs\n",checks);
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
        start = re.search(r"^(?:static )?(?:int|uint64_t) " + name + r"\([^;]*\)\s*\{", text, re.M).start()
        return text[start:text.index("\n}", start) + 2]

    route = (ROOT / "src/game/gsc_host/g_cod1_actor_map_route.inc").read_text(encoding="utf-8")
    graph = (ROOT / "tools/source-revisions/campaign/src/game/g_cod1_node_registry.inc").read_text(encoding="utf-8")
    actual = [function(graph, "G_Cod1PositionGoalGraph")]
    actual.extend(function(route, name) for name in (
        "ActorMapPositionFields", "ActorMapPositionBound", "ActorMapBindPosition", "ActorMapStoredGoal"))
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
