"""Exercise the GAME lifetime of an actor animated relative to another entity."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
CHECK = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
enum {MAX_GENTITIES=32,FRESH_LINK_ATTACHED=2,FRESH_LINK_UNATTACHED=1,FRESH_PREFIX_UNUSED=0,
      FRESH_AUX_OWNED=2,FRESH_AUX_EMPTY=1};
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity;unsigned actorIndex;uint64_t serial;} cod1ActorLease_t;
typedef struct {
 uint64_t epoch,receipt,transaction;unsigned row;GscEntityRef entity;cod1ActorLease_t lease;
} cod1ActorDeleteReceipt_t;
typedef struct {
 int (*candidate)(const GscEntityRef*,cod1ActorLease_t*);
 int (*admit)(const GscEntityRef*,const cod1ActorLease_t*,cod1ActorDeleteReceipt_t*);
 int (*notified)(const cod1ActorDeleteReceipt_t*);
 int (*current)(const cod1ActorDeleteReceipt_t*);
 int (*commit)(const cod1ActorDeleteReceipt_t*);
 void (*fail)(const cod1ActorDeleteReceipt_t*);
} cod1ActorDeleteOwnerHooks_t;
typedef struct {GscEntityRef owner,parent;uint32_t next;int named;uint64_t actorSerial;float local[12];} C1EntityLink;
typedef struct {int model;} C1LinkTag;
typedef struct {uint64_t actorSerial,revision;int prefix,record,link;} cod1ActorScriptedAux_t;
typedef struct {uint64_t runtime,catalog;int used,nodes,notify;} C1GARecord;
typedef struct {
 int present;cod1ActorLease_t lease;GscEntityRef parent;
 uint64_t revision,runtime,catalog,resources,mapSelection,mapIdentity;
} C1NormalRecord;
typedef struct {
 int alive,pathPlanning;
 struct {int linked;} spatial;
 struct {int present;} dobj;
 struct {int active,busy;} motion;
 struct {uint64_t operation,program;} spawnCompletion;
 struct {int mounted;GscEntityRef requestedGun,occupiedGun;} turretMount;
 struct {int invalid,currentSource;uint64_t actorSerial,selectionSerial,runtime,catalog;} scriptedController;
 cod1ActorScriptedAux_t scriptedAux;
} cod1ActorRecord_t;
typedef struct {struct {int linked;float currentOrigin[3],currentAngles[3];}r;} gentity_t;
static cod1ActorLease_t live;
static GscEntityRef parent={1,4,43},child={1,8,90};
static int cod1EntityDeleteBusy=1,cod1EntityLinkBusy,cod1FaceFrameOperation,retired,poses;
static uint64_t cod1EntityEpoch=1;
static struct {int busy;} cod1NormalOperation,cod1NormalUpdate,actorStop,cod1ControllerOperation,cod1ControllerAnimation;
static struct {int poseBusy,moving,closing;struct {int used;}deferred[2];} cod1MapTrees;
static struct {uint64_t program;}cod1GenericMapOwner={33};
static struct {uint64_t revision;}cod1ScriptedResources={11};
static struct {uint64_t identity;}cod1ActorXAnim[2];
static gentity_t g_entities[MAX_GENTITIES];
static uint32_t cod1EntityLinkHeads[MAX_GENTITIES];
static GscEntityRef cod1EntityLinkParents[MAX_GENTITIES];
static C1EntityLink cod1EntityLinks[MAX_GENTITIES];
static C1LinkTag cod1LinkTags[MAX_GENTITIES];
static C1GARecord cod1GenericActors[2];
static C1NormalRecord*cod1NormalRecords[2];
static cod1ActorRecord_t cod1Actors[2];
@EQUAL@
static int G_Cod1EntitySameAllocation(const GscEntityRef *r){return !retired&&EntityLinkSame(r,&child);}
static int ActorGoalLease(const GscEntityRef*r,cod1ActorLease_t*l){*l=live;return G_Cod1EntitySameAllocation(r);}
static int DeleteTransactionTopology(const GscEntityRef*r,const cod1ActorLease_t*l){
 return G_Cod1EntitySameAllocation(r)&&!memcmp(&live,l,sizeof(live));
}
static int RuntimeActorDeleteIdle(void){return 1;}
static int ActorFactoryCompletedTarget(const cod1ActorLease_t*l,uint64_t r,uint64_t c){
 return l->serial==42&&r==81&&c==72&&cod1Actors[1].spawnCompletion.operation==99;
}
static int ActorMapTreeForLease(const cod1ActorLease_t*l){return l->actorIndex==1;}
static cod1ActorScriptedAux_t*EntityLinkActorAux(const GscEntityRef*r,uint64_t serial){
 return G_Cod1EntitySameAllocation(r)&&live.serial==serial?&cod1Actors[1].scriptedAux:NULL;
}
static int EntityLinkScripted(const cod1ActorRecord_t*a){
 return EntityLinkActorAux(&child,cod1EntityLinks[child.slot].actorSerial)==&a->scriptedAux;
}
static int EntityLinkDetachRecord(const GscEntityRef*r,const C1EntityLink*link){
    (void)r;(void)link;assert(!"actor passed to model detach");return 0;
}
static void EntityLinkPose(gentity_t*e,const float*o,const float*a,int i){
 assert(e==g_entities+child.slot&&o==e->r.currentOrigin&&a==e->r.currentAngles&&!i);
 assert(!cod1NormalRecords[1]&&cod1Actors[1].scriptedAux.record==FRESH_AUX_EMPTY);++poses;
}
static int G_Cod1EntityDeleteRetiredIdentity(const GscEntityRef*r,const cod1ActorLease_t*l){
 return retired&&EntityLinkSame(r,&child)&&!memcmp(l,&live,sizeof(live));
}
@OWNERS@
static int current(void *context){return FactoryRetireCurrent(context);}
static int changed(void *context){++cod1NormalRecords[1]->revision;return current(context);}
static void start(unsigned index,int named){
 cod1ActorRecord_t*a=cod1Actors+1;
 C1NormalRecord*n=calloc(1,sizeof(*n));assert(n);cod1NormalRecords[1]=n;
 memset(a,0,sizeof(*a));retired=poses=0;
 live=(cod1ActorLease_t){child,1,42};
 a->alive=a->spatial.linked=a->dobj.present=g_entities[child.slot].r.linked=1;
 a->spawnCompletion.operation=99;a->spawnCompletion.program=33;
 a->scriptedController.actorSerial=42;a->scriptedController.currentSource=4;
 a->scriptedController.selectionSerial=n->mapSelection=5;
 a->scriptedController.runtime=n->runtime=81;a->scriptedController.catalog=n->catalog=72;
 a->scriptedAux=(cod1ActorScriptedAux_t){42,13,0,2,2};
 n->lease=live;n->revision=17;n->parent=parent;n->present=1;n->resources=11;
 n->mapIdentity=cod1ActorXAnim[1].identity=28;
 cod1GenericActors[1]=(C1GARecord){81,72,1,1,1};
 cod1EntityLinkParents[parent.slot]=parent;
 cod1EntityLinkHeads[parent.slot]=7;
 for(unsigned i=6;i<=10;i++){
  C1EntityLink*e=cod1EntityLinks+i;
  e->owner=(GscEntityRef){1,i,12};e->parent=parent;e->next=i==10?0:i+2;
  if(i==index){e->owner=child;e->actorSerial=42;e->named=named;cod1LinkTags[i].model=named;}
 }
}
int main(void){
 const cod1ActorDeleteOwnerHooks_t*h=&factoryRetireHooks;
 for(unsigned index=6;index<=10;index++)for(int named=0;named<=1;named++){
  cod1ActorLease_t l;cod1ActorDeleteReceipt_t r;
  child.slot=index;
  start(index,named);
  cod1ActorRecord_t*a=cod1Actors+1;
  C1NormalRecord*n=cod1NormalRecords[1];C1EntityLink*e=cod1EntityLinks+index;
  assert(h->candidate(&child,&l)&&h->admit(&child,&l,&r)&&h->notified(&r));
  assert(h->current(&r)&&!h->commit(&r));
#define STALE(field) do{++(field);assert(!h->current(&r));--(field);assert(h->current(&r));}while(0)
  STALE(r.lease.serial);STALE(r.lease.entity.generation);STALE(r.epoch);STALE(r.receipt);STALE(r.transaction);STALE(r.row);
  STALE(n->parent.generation);STALE(n->mapSelection);STALE(n->mapIdentity);STALE(n->resources);
  STALE(a->spawnCompletion.program);STALE(a->spawnCompletion.operation);STALE(a->scriptedAux.link);STALE(a->scriptedAux.record);
  STALE(a->motion.active);STALE(a->turretMount.mounted);STALE(cod1NormalUpdate.busy);STALE(cod1EntityLinkBusy);
  STALE(e->owner.generation);STALE(e->actorSerial);STALE(e->parent.generation);STALE(cod1EntityLinkParents[parent.slot].generation);
  STALE(cod1EntityLinkHeads[child.slot]);
  unsigned tail=cod1EntityLinks[10].next;
  cod1EntityLinks[10].next=7;assert(!h->current(&r));
  cod1EntityLinks[10].next=MAX_GENTITIES+1;assert(!h->current(&r));
  cod1EntityLinks[10].next=tail;
  assert(!EntityLinkDetach(&child,1));
  assert(!FactoryRetireQuiesce(&child,&l,changed,&r)&&cod1NormalRecords[1]==n&&EntityLinkOwner(&child)&&!poses);
  --n->revision;
  assert(FactoryRetireQuiesce(&child,&l,current,&r)&&!h->current(&r));
  assert(!EntityLinkOwner(&child)&&!cod1NormalRecords[1]&&!cod1LinkTags[index].model);
  assert(poses==1&&a->scriptedAux.revision==15&&!FactoryRetireQuiesce(&child,&l,current,&r));
  unsigned cursor=cod1EntityLinkHeads[parent.slot];
  for(unsigned i=6;i<=10;i++)if(i!=index){
   assert(cursor==i+1&&EntityLinkSame(&cod1EntityLinks[i].parent,&parent));
   cursor=cod1EntityLinks[i].next;
  }
  assert(!cursor&&!h->commit(&r));
  retired=1;assert(!h->commit(&r));cod1GenericActors[1].used=0;
  assert(!h->commit(&r));cod1ActorXAnim[1].identity=0;assert(h->commit(&r));
 }
 puts("PASS 10 linked Actor retirements, stale records, parent lists and real release before detach");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    links = (HOST / "g_cod1_entity_links.inc").read_text(encoding="utf-8")
    records = (HOST / "g_cod1_actor_scripted_record.inc").read_text(encoding="utf-8")
    owner = (HOST / "g_cod1_entity_delete_factory_actor.inc").read_text(encoding="utf-8")

    def routine(source, name):
        start = source.index("\nstatic " + name + "(") + 1
        return source[start:source.index("\n}", start) + 2]

    eq = links[links.index("static int EntityLinkSame("):links.index("static int ScriptMotionParent(")]
    code = CHECK.replace("@EQUAL@", eq).replace("@OWNERS@", "\n".join([
        routine(links, "int EntityLinkDetach"), routine(records, "void ActorNormalReleaseOwned"), owner]))
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "cases.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "cases.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "cases.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
