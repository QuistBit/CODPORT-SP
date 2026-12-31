"""Exercise the GAME corpse selector, native free boundary and deferred animation release."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
FIXTURE = r"""
#include <assert.h>
#include <float.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "cod1_xanim_instance.h"

enum { C1MAP_BODY_COUNT=64, COD1_ACTOR_CAPACITY=6, COD1_ACTOR_LEASE_ACTOR=2,
       MAX_CLIENTS=1, MAX_GENTITIES=68, ENTITYNUM_MAX_NORMAL=67, C1GA_COUNT=4 };
typedef struct { uint64_t epoch;unsigned slot,generation; } GscEntityRef;
typedef struct { GscEntityRef entity;uint64_t serial;unsigned kind,actorIndex; } cod1ActorLease_t;
typedef struct { uint64_t epoch,id; } cod1ActorBankOwner_t;
typedef struct {
 unsigned nameCount;uint64_t serial,ownerIdentity,pending[C1GA_COUNT];int pendingTick[C1GA_COUNT];
} Notify;
typedef struct {
 int used,tick;cod1ActorLease_t lease;uint64_t revision;
 int*nodes,*names;Notify*notify;
} C1GARecord;
typedef struct {
 uint64_t bank,tree;
 struct {uint64_t lease,epoch;unsigned slot,generation;} key;
 struct {uint64_t topologySerial;} model;
 int busy,cancelled;
} C1BodyModel;
typedef struct {unsigned frame;} C1BodyPose;
typedef struct {cod1ActorLease_t lease;uint64_t identity;c1XAnimTree_t tree;} C1ActorXAnim;
typedef struct {
 struct {struct {cod1ActorLease_t lease;} owner;} clock;
 struct {unsigned generation;} request;
} C1MapPoseCall;
typedef struct {struct {float currentOrigin[3];} r;int *client;int neverFree,inuse;unsigned generation;} Entity;
static int client;
static struct {int time,spawning,restarted,maxclients;int*clients;} level={100,0,0,1,&client};
static Entity g_entities[MAX_GENTITIES];
static struct {
 unsigned bodyByEntity[MAX_GENTITIES],poseBusy,generation;
 C1BodyModel models[64];C1GARecord body[64],deferred[6];C1BodyPose pose[64];
 cod1ActorLease_t evicted[6];
 c1XAnimTree_t other[65];
 int ready,retained,closing,moving,cancelled,closed[64],detached[64];
} cod1MapTrees;
static int cod1ActorByEntity[MAX_GENTITIES],cod1SentientByEntity[MAX_GENTITIES];
static struct {int busy;} cod1GenericOperation,cod1ActorLookOperation;
static struct {int owner;} cod1ActorReserve;
static struct {int activation;} cod1Actors[6];
static C1ActorXAnim cod1ActorXAnim[6];
static C1GARecord cod1GenericActors[6];
static int cod1MapReview,cod1DisplacedReview,cod1NativeAnimEnabled,cod1NativeDObjEnabled;
static int cod1EntityActive=1,cod1EntityReady=1;
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 return r->epoch==17&&r->slot<MAX_GENTITIES&&g_entities[r->slot].inuse&&
   g_entities[r->slot].generation==r->generation;
}
static int G_Cod1ActorReserveSettled(void){return 1;}
static int G_Cod1ActorPlacedMapDataCurrent(const cod1ActorBankOwner_t*b,unsigned n){
 return b->epoch==17&&b->id==5&&n==C1GA_COUNT-1;
}
static int ActorGenericPrivate(const void*p,size_t n){return !p||!n;}
static int ActorMapSlotMatches(const c1XAnimTree_t*t){return t->count==C1GA_COUNT;}
static int frees,drops,clockOpen,invalid,unpublished,attached,freeFault,isPlaced;
static int ActorMapOutsideClock(void){return !clockOpen;}
static int BodyConversionCurrent(void*ctx){return ctx&&!invalid;}
static int ActorMapPublishCurrent(C1MapPoseCall*c){return BodyConversionCurrent(c);}
static int BodyPoseUnattached(const GscEntityRef*r){return !attached&&G_Cod1EntitySameAllocation(r);}
static int G_Cod1BspBodyOwner(const cod1ActorLease_t*l){return G_Cod1EntitySameAllocation(&l->entity);}
static const int*PlacedFind(const GscEntityRef*r){return isPlaced&&r->slot==2?&isPlaced:NULL;}
static uint64_t G_Cod1MapBodyPhysical(const GscEntityRef*r){
 assert(!cod1MapTrees.moving);
 unsigned j=cod1MapTrees.bodyByEntity[r->slot]-1;
 return !unpublished&&j<64&&G_Cod1EntitySameAllocation(r)?cod1MapTrees.models[j].key.lease:0;
}
static int G_Cod1EntityDeleteRetiredIdentity(const GscEntityRef*r,const cod1ActorLease_t*l){
 return r->epoch==17&&ActorRefEqual(r,&l->entity)&&r->slot<MAX_GENTITIES&&
    g_entities[r->slot].generation==r->generation&&!g_entities[r->slot].inuse;
}
static void ActorGenericFreeOwned(C1GARecord*d){assert(d==cod1MapTrees.deferred+3);++drops;}
static void G_FreeEntity(Entity*);
/* production */
static void G_FreeEntity(Entity*e){
 unsigned j=cod1MapTrees.bodyByEntity[e-g_entities]-1;
 assert(j<64&&e->inuse);++frees;
 if(freeFault==1)return;
 cod1MapTrees.closed[j]=1;
 cod1MapTrees.models[j].key.lease=0;
 assert(BodyAllocationDetach(&cod1MapTrees.body[j].lease.entity));
 e->inuse=0;
 if(freeFault==2){e->inuse=1;++e->generation;}
 if(freeFault==3)++cod1MapTrees.generation;
 if(freeFault==4)++cod1MapTrees.body[j].revision;
 if(freeFault==5)invalid=1;
}

static C1MapPoseCall frame;
static C1MapBodyMove move;
static C1BodyRelease release;
static Notify notes[65];
static int names[65],nodes[65];
static uint16_t slots[65][C1GA_COUNT];
static c1XAnimRow_t rows[65][2];

static void fill(unsigned j,unsigned n,unsigned slot){
 C1GARecord*r=cod1MapTrees.body+j;
 C1BodyModel*m=cod1MapTrees.models+j;
 c1XAnimTree_t*t=cod1MapTrees.other+1+j;
 r->used=1;r->tick=100;r->revision=200+n;
 r->lease=(cod1ActorLease_t){{17,slot,slot+30},400+n,COD1_ACTOR_LEASE_ACTOR,n==64?3:1};
 r->notify=notes+n;r->names=names+n;r->nodes=nodes+n;
 r->notify->nameCount=1;r->notify->serial=900+n;r->notify->ownerIdentity=700+n;
 m->key.slot=slot;m->key.generation=slot+30;m->key.epoch=17;m->key.lease=1100+n;
 m->bank=19;m->tree=700+n;m->model.topologySerial=2000+n;
 cod1MapTrees.pose[j].frame=15;cod1MapTrees.bodyByEntity[slot]=j+1;
 t->revision=3000+n;t->serial=4;t->capacity=t->live=t->high=1;t->count=C1GA_COUNT;
 t->slots=slots[n];t->rows=rows[n];t->slots[0]=1;t->rows[1].ordinal=0;
 t->rows[1].slot=1;t->rows[1].generation=4;
}

static void reset(void){
 memset(&cod1MapTrees,0,sizeof(cod1MapTrees));memset(g_entities,0,sizeof(g_entities));
 memset(notes,0,sizeof(notes));memset(&move,0,sizeof(move));memset(&release,0,sizeof(release));
 for(unsigned i=0;i<66;i++){g_entities[i].inuse=1;g_entities[i].generation=30+i;}
 g_entities[0].client=&client;cod1MapTrees.ready=1;cod1MapTrees.retained=64;cod1MapTrees.generation=19;
 for(unsigned j=0;j<64;j++)fill(j,j,j+1);
 g_entities[2].r.currentOrigin[0]=80;
 frame.clock.owner.lease=(cod1ActorLease_t){{17,65,95},464,COD1_ACTOR_LEASE_ACTOR,3};
 frame.request.generation=15;
 move.lease=frame.clock.owner.lease;move.generation=19;move.identity=764;
 move.now=100;move.slot=1;move.capacity=64;move.player=(GscEntityRef){17,0,30};
 frees=drops=clockOpen=invalid=unpublished=attached=freeFault=isPlaced=0;
}

static void selectRows(void){
 C1MapBodyChoice v;
 reset();
 assert(!BodyMapSelect(65,&move.player,&v)&&!BodyMapSelect(0,&move.player,&v));
 for(unsigned j=0;j<64;j++){
  g_entities[1+j].r.currentOrigin[2]=-91;
  assert(BodyMapSelect(64,&move.player,&v)&&v.retained&&v.index==j&&v.previous.slot==j+1);
  g_entities[1+j].r.currentOrigin[2]=0;
 }
 g_entities[1].r.currentOrigin[0]=80;
 assert(BodyMapSelect(64,&move.player,&v)&&v.index==0); /* first at equal distance */
 g_entities[7].r.currentOrigin[1]=FLT_MAX;
 assert(!BodyMapSelect(64,&move.player,&v));
 reset();cod1MapTrees.models[61].busy=1;assert(!BodyMapSelect(64,&move.player,&v));
 reset();cod1MapTrees.models[61].key.lease=0;cod1MapTrees.body[61].used=0;
 assert(BodyMapSelect(64,&move.player,&v)&&!v.retained&&!v.previous.epoch&&v.index==61);
 assert(BodyMakeRoom(&frame,&v,&move,&release)&&!frees);
}

static void replace(void){
 C1MapBodyChoice v;
 for(unsigned fault=0;fault<=18;fault++){
  reset();isPlaced=1;
  assert(BodyMapSelect(64,&move.player,&v)&&v.index==1);
  switch(fault){
   case 1:clockOpen=1;break;
   case 2:cod1MapTrees.poseBusy=1;break;
   case 3:notes[1].pending[2]=3;break;
   case 4:notes[1].pendingTick[3]=100;break;
   case 5:notes[1].ownerIdentity=move.identity;break;
   case 6:notes[1].nameCount=2;break;
   case 7:v.previous.generation++;break;
   case 8:unpublished=1;break;
   case 9:attached=1;break;
   case 10:g_entities[2].neverFree=1;break;
   case 11:cod1MapTrees.pose[1].frame--;break;
   case 12:cod1MapTrees.body[1].tick--;break;
   case 13:cod1MapTrees.evicted[1].serial=47;break;
   default:if(fault>=14)freeFault=fault-13;
  }
  assert(BodyMakeRoom(&frame,&v,&move,&release)==!fault);
  assert(frees==(!fault||fault>=14));
  if(!fault){
   assert(cod1MapTrees.evicted[1].serial==401&&move.displaced.slot==2);
   assert(move.oldRecord==201&&move.oldIdentity==701&&move.oldTree==3001);
   assert(release.oldNames==1&&release.oldRegistration==901);
   assert(BodyMapSelect(64,&move.player,&v)&&v.index==1&&!v.previous.epoch&&v.retained);
   assert(BodyMakeRoom(&frame,&v,&move,&release)&&frees==1);
  }else if(fault!=13&&fault!=18)assert(!cod1MapTrees.evicted[1].serial);
  if(fault==15)assert(g_entities[2].inuse&&g_entities[2].generation==33);
 }
}
static int change(const C1BodyRelease*q,void*ctx){
 assert(BodyReplacementLinked(q,ctx));
 ++cod1MapTrees.models[q->slot].model.topologySerial;
 return 1;
}
static void drain(void){
 C1MapBodyChoice v;
 C1ActorXAnim*o=cod1ActorXAnim+3;
 C1GARecord*d=cod1MapTrees.deferred+3;
 reset();assert(BodyMapSelect(64,&move.player,&v)&&v.index==1);
 assert(BodyMakeRoom(&frame,&v,&move,&release)&&frees==1&&!cod1MapTrees.evicted[1].serial);
 /* The transfer swaps the old and new storage and unbinds the actor.
  * Retain the old names while the new model and its pose are installed. */
 *d=cod1MapTrees.body[1];o->tree=cod1MapTrees.other[2];o->tree.revision=41;
 o->tree.rows=malloc(sizeof(rows[1]));assert(o->tree.rows);memcpy(o->tree.rows,rows[1],sizeof(rows[1]));
 cod1Actors[3].activation=-1;cod1MapTrees.closed[1]=cod1MapTrees.detached[1]=0;
 fill(1,64,65);
 release.bank=(cod1ActorBankOwner_t){17,5};release.survivor=move.lease;release.slot=1;
 release.generation=19;release.oldTree=41;release.identity=764;
 release.graph=264;release.tree=3064;release.model=1164;release.topology=2064;release.now=100;
 assert(BodyReleaseValid(&release));
#define HOLD(field) do{++(field);assert(!BodyReleaseDeferred(&release,BodyReplacementLinked,&frame)); \
 assert(!drops&&d->used&&o->tree.rows);--(field);}while(0)
 HOLD(release.oldNames);HOLD(release.oldRegistration);HOLD(release.oldIdentity);HOLD(release.oldTree);
 HOLD(release.oldGraph);HOLD(release.identity);HOLD(release.tree);HOLD(release.graph);HOLD(release.model);
 HOLD(release.topology);HOLD(release.displaced.entity.generation);HOLD(release.survivor.serial);
 HOLD(notes[1].pendingTick[0]);HOLD(notes[1].pending[3]);HOLD(cod1MapTrees.closed[1]);
 HOLD(cod1MapTrees.models[1].busy);HOLD(cod1MapTrees.pose[1].frame);HOLD(cod1MapTrees.bodyByEntity[2]);
 HOLD(g_entities[2].inuse);HOLD(cod1Actors[3].activation);HOLD(clockOpen);HOLD(invalid);HOLD(unpublished);
#undef HOLD
 assert(!BodyReleaseDeferred(&release,change,&frame)&&!drops&&d->used);
 --cod1MapTrees.models[1].model.topologySerial;
 assert(BodyReleaseDeferred(&release,BodyReplacementLinked,&frame));
 assert(!o->tree.rows&&!o->tree.live&&!d->used&&drops==1&&o->tree.revision==42);
 assert(!BodyReleaseDeferred(&release,BodyReplacementLinked,&frame)&&drops==1);
 assert(cod1MapTrees.other[2].rows==rows[64]&&cod1MapTrees.other[2].live==1&&
    BodyMemberAt(1,&move.lease.entity)&&cod1MapTrees.retained==64&&notes[64].nameCount==1);
}
int main(void){
 selectRows();replace();drain();
 puts("PASS 64 body positions, first vacancy, distance ties, stale frees and deferred animation ownership");
 return 0;
}
"""


def function(text, name):
    start = text.rindex("static " + name + "(")
    return text[start:text.index("\n}", start) + 2]


def record(text, name):
    end = text.index("} " + name + ";") + len("} " + name + ";")
    return text[text.rindex("typedef struct {", 0, end):end]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    game = (HOST / "g_cod1_entity_host.c").read_text(encoding="utf-8")
    generic = (HOST / "g_cod1_actor_generic_host.inc").read_text(encoding="utf-8")
    body = (ROOT / "src/game/gsc_host/g_cod1_actor_map_body.inc").read_text(encoding="utf-8")
    code = [record(game, name) for name in ("C1MapBodyChoice", "C1MapBodyMove", "C1BodyRelease")]
    code.append(function(generic, "void ActorMapDropRows"))
    code.extend(function(game, name) for name in (
        "int C1BodyDistance", "int BodyAllocationHeld", "int BodyMemberAt", "int BodyAllocationDetach",
        "int BodyMapSelect", "int BodyTreeLayout", "int BodyRegistrationsIdle",
        "int BodyReleaseValid", "int BodyReleaseDeferred"))
    code.extend(function(body, name) for name in ("int BodyMakeRoom", "int BodyReplacementLinked"))
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        source = FIXTURE.replace("/* production */", "\n".join(code))
        (path / "recycle.c").write_text(source, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I" + str(ROOT / "src/qcommon"), *flags, "recycle.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "recycle.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
