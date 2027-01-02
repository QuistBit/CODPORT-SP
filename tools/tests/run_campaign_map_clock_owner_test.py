"""Differential ownership checks for the live Actor map clock on a local GAME fixture."""
from pathlib import Path
import argparse
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "src/game/gsc_host"
LIVE = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"

# Keep the real lease, allocation, inherited certificate and death-lifetime code.
# Unrelated map services have independent controls so that a protected owner
# cannot authorize a different frame, bank, attachment or sparse tree.
FIXTURE = r"""
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <assert.h>
#include <limits.h>
enum {MAX_CLIENTS=128,MAX_GENTITIES=1024,ENTITYNUM_WORLD=1022,GT_SINGLE_PLAYER=2,
 COD1_ACTOR_CAPACITY=32,COD1_SENTIENT_CAPACITY=36,COD1_ACTOR_LEASE_ACTOR=1,
 COD1_ACTOR_LEASE_PLAYER=2,C1GA_COUNT=12,COD1_CRITICAL_STATE=8};
#define COD1_ACTOR_NO_INDEX UINT32_MAX
typedef struct {uint64_t epoch;uint32_t slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity;uint64_t serial;uint32_t actorIndex,sentientIndex,kind;} cod1ActorLease_t;
typedef struct {uint64_t actorSerial,runtime,catalog,initTask;int initialized,entered,invalid;} cod1ActorScriptedController_t;
typedef struct {
 int activation;uint64_t serial;GscEntityRef owner;uint32_t sentientIndex;
 int alive,initialized,dataInitialized,nativeDataInitialized,modelBusy,modelMethodBusy,criticalBusy;
 struct {int busy;} spatial,dobj;
 struct {int mounted,currentTop,currentStack[2];} turretMount;
 struct {int top,stack[2],command_count;struct {int operation,state;} commands[2];} critical;
 struct {uint32_t lifeWords[32];} defaults;
 struct {struct {int health;} entity;} nativeData;
 int damageStateUnavailable,damageLocation230,damageTaken21c;
 uint64_t damageWorldEpoch;
 struct {uint64_t serial;GscEntityRef owner;}damageAttacker;
 cod1ActorScriptedController_t scriptedController;
 struct {uint64_t operation,program,serial,runtime,catalog;} spawnCompletion;
} cod1ActorRecord_t;
typedef struct {int activation;uint64_t serial;GscEntityRef owner;uint32_t actorIndex,kind;} cod1SentientRecord_t;
typedef struct {int inuse;struct {int number;} s;} gentity_t;
static struct {int num_entities,spawning,restarted,time,previousTime,framenum;} level;
static struct {int integer;} g_gametype;
static int mapActive,vehicleBody;
static int G_Cod1MapEntities(void){return mapActive;}
static int G_Cod1VehicleBodyPublished(const GscEntityRef*r){return vehicleBody;}
static uint64_t cod1EntityEpoch;
static uint32_t cod1ScriptReservation[MAX_GENTITIES],cod1EntityGeneration[MAX_GENTITIES];
static unsigned char cod1EntityRetired[MAX_GENTITIES],cod1ActorByEntity[MAX_GENTITIES],cod1SentientByEntity[MAX_GENTITIES];
static int cod1EntityReady,cod1EntityActive;
static gentity_t g_entities[MAX_GENTITIES];
static cod1ActorRecord_t cod1Actors[COD1_ACTOR_CAPACITY];
static cod1SentientRecord_t cod1Sentients[COD1_SENTIENT_CAPACITY];
@LEASE@
typedef struct {uint64_t bankGeneration,peer,look,loco,face,scripted;} C1MCResources;
typedef struct {
 struct {struct {uint64_t program;} bank;struct {uint64_t program,runtime,catalog;}key;C1MCResources resources;} binding;
 uint64_t generation;int now,previous,gameFrame;
} C1MCRequest;
typedef struct {cod1ActorLease_t lease;uint64_t identity;} Prepared;
typedef struct {C1MCRequest*q;Prepared owner;} C1MCOperation;
typedef struct {uint64_t ownerIdentity;} Notify;
typedef struct {int used,detachedMG,tick;uint64_t runtime,catalog,revision;void*nodes,*names;Notify*notify;cod1ActorLease_t lease;} C1GARecord;
typedef struct {uint64_t revision;} Tree;
typedef struct {Tree tree;uint64_t identity;int importChecked,importedRevision,commandBaseValid,closureBaseValid;} C1ActorXAnim;
typedef struct {int selected,scripted,poisoned,tick;uint64_t runtime,catalog,identity;cod1ActorLease_t lease;} C1FaceFrame;
static C1GARecord cod1GenericActors[32];
static C1ActorXAnim cod1ActorXAnim[32];
static C1FaceFrame cod1FaceFrames[32];
static struct {int closing,poseBusy,moving;struct {int used;}deferred[32];struct {uint64_t tree,record;}projection[32];} cod1MapTrees;
static struct {int busy,cancelled;uint64_t serial;} cod1ActorLookOperation;
static struct {int busy;} cod1ControllerOperation,cod1NormalOperation,cod1NormalUpdate,cod1TurretAnimationOperation,freshOperation;
static int cod1NativeAnimEnabled,cod1NativeDObjEnabled,cod1MapReview,cod1DisplacedReview,cod1ActorCriticalBusy;
static C1MCResources live;
static C1MCResources G_Cod1ActorMapClockResources(void){return live;}
static int bank,order,settled,reserved,mount,model,projection,tree,placed;
#define ActorPlacedMapDataBound(a,b) bank
#define C1AGO14_Matches(a,b,c,d) order
#define G_Cod1ActorReserveSettled() settled
#define ActorMapReservedClock(o) reserved
#define ActorMapMountedPhysical(l) mount
#define ActorMapLookModel(l,a) model
#define ActorReserveProjection(r) projection
#define ActorMapTreeForLease(l) (tree?&cod1ActorXAnim[(l)->actorIndex].tree:NULL)
#define FreshBootstrapTarget(l) placed
@FACTORY@
@BEFORE@
@AFTER@
static C1MCOperation op;
static C1MCRequest request;
static Notify notify;
static void setup(unsigned i,unsigned j,unsigned slot){
 memset(&op,0,sizeof(op));memset(&request,0,sizeof(request));
 memset(cod1Actors,0,sizeof(cod1Actors));memset(cod1Sentients,0,sizeof(cod1Sentients));
 memset(cod1FaceFrames,0,sizeof(cod1FaceFrames));memset(cod1GenericActors,0,sizeof(cod1GenericActors));
 memset(cod1ActorXAnim,0,sizeof(cod1ActorXAnim));memset(&cod1MapTrees,0,sizeof(cod1MapTrees));
 cod1ActorCriticalBusy=0;cod1EntityReady=cod1EntityActive=mapActive=1;g_gametype.integer=GT_SINGLE_PLAYER;
 cod1EntityEpoch=((uint64_t)93<<32)+7;level.num_entities=slot+1;
 level.spawning=level.restarted=0;
 cod1EntityRetired[slot]=0;cod1EntityGeneration[slot]=23;cod1ScriptReservation[slot]=0;
 g_entities[slot].s.number=slot;g_entities[slot].inuse=1;
 cod1ActorByEntity[slot]=i+1;cod1SentientByEntity[slot]=j+1;
 cod1ActorLease_t*l=&op.owner.lease;
 l->entity.epoch=cod1EntityEpoch;l->entity.slot=slot;l->entity.generation=23;
 l->serial=((uint64_t)37<<32)+5;l->actorIndex=i;l->sentientIndex=j;l->kind=COD1_ACTOR_LEASE_ACTOR;
 cod1ActorRecord_t*a=cod1Actors+i;cod1SentientRecord_t*s=cod1Sentients+j;
 a->nativeDataInitialized=a->alive=a->dataInitialized=1;a->sentientIndex=j;
 a->serial=s->serial=l->serial;a->owner=s->owner=l->entity;s->kind=l->kind;s->actorIndex=i;
 op.q=&request;request.generation=15;
 request.now=level.time=950;request.previous=level.previousTime=900;request.gameFrame=level.framenum=44;
 live=(C1MCResources){1,2,3,4,5,6};request.binding.resources=live;
 request.binding.key.program=request.binding.bank.program=18;
 bank=order=settled=mount=model=projection=tree=placed=1;reserved=vehicleBody=0;
 C1GARecord*r=cod1GenericActors+i;C1FaceFrame*f=cod1FaceFrames+i;C1ActorXAnim*x=cod1ActorXAnim+i;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 m->initialized=m->entered=f->selected=f->scripted=r->used=1;m->initTask=9;
 m->actorSerial=l->serial;
 m->runtime=r->runtime=f->runtime=request.binding.key.runtime=21;
 m->catalog=r->catalog=f->catalog=request.binding.key.catalog=25;
 f->identity=op.owner.identity=x->identity=notify.ownerIdentity=31;
 r->nodes=r->names=r;r->notify=&notify;f->lease=r->lease=*l;
 x->tree.revision=cod1MapTrees.projection[i].tree=12;
 r->revision=cod1MapTrees.projection[i].record=7;
 a->spawnCompletion.operation=1;a->spawnCompletion.program=18;
 a->spawnCompletion.serial=l->serial;a->spawnCompletion.runtime=21;a->spawnCompletion.catalog=25;
}
static unsigned checks;
static void expect(int ok){
 int a=ClockBaseline(&op),b=ActorMapClockOwner(&op);
 assert(a==ok&&b==a);++checks;
}
static void exercise(unsigned i,unsigned j,unsigned slot){
 cod1ActorLease_t*l=&op.owner.lease;
 cod1ActorRecord_t*a=cod1Actors+i;cod1SentientRecord_t*s=cod1Sentients+j;
 C1GARecord*r=cod1GenericActors+i;C1FaceFrame*f=cod1FaceFrames+i;C1ActorXAnim*x=cod1ActorXAnim+i;
 setup(i,j,slot);expect(1);
 cod1ActorLookOperation.serial=42;
 assert(!ActorMapClockReadOwner(&op,42));
 cod1ActorLookOperation.busy=1;expect(0);
 assert(ActorMapClockReadOwner(&op,42)&&!ActorMapClockReadOwner(&op,43));
 cod1ActorLookOperation.cancelled=1;assert(!ActorMapClockReadOwner(&op,42));
 cod1ActorLookOperation.cancelled=0;x->tree.revision++;assert(!ActorMapClockReadOwner(&op,42));
 x->tree.revision--;cod1ActorLookOperation.busy=0;expect(1);
 #define CHANGE(op) do{op;expect(0);setup(i,j,slot);}while(0)
 for(unsigned k=0;k<sizeof(*l);k++){
  CHANGE(((unsigned char*)l)[k]^=0x40);
  CHANGE(((unsigned char*)&f->lease)[k]^=0x40);
  CHANGE(((unsigned char*)&r->lease)[k]^=0x40);
 }
 for(unsigned k=0;k<sizeof(live);k++)CHANGE(((unsigned char*)&live)[k]^=1);
 CHANGE(level.time++);CHANGE(level.previousTime++);CHANGE(level.framenum++);CHANGE(request.generation=0);
 CHANGE(cod1EntityReady=0);CHANGE(cod1EntityActive=0);CHANGE(cod1EntityEpoch++);
 CHANGE(level.spawning=1);CHANGE(level.restarted=1);CHANGE(level.num_entities--);
 CHANGE(g_gametype.integer=-1);CHANGE(mapActive=0);CHANGE(g_entities[slot].inuse=0);
 CHANGE(g_entities[slot].s.number--);CHANGE(cod1EntityGeneration[slot]++);CHANGE(cod1EntityRetired[slot]=1);
 CHANGE(cod1ActorByEntity[slot]++);CHANGE(cod1SentientByEntity[slot]++);CHANGE(cod1ScriptReservation[slot]=24);
 CHANGE(cod1ScriptReservation[slot]=23);
 cod1ScriptReservation[slot]=23;vehicleBody=1;expect(1);vehicleBody=0;expect(0);setup(i,j,slot);
 CHANGE(a->criticalBusy=1);CHANGE(a->activation=-1);CHANGE(s->activation=-1);
 CHANGE(s->serial++);CHANGE(a->serial++);CHANGE(a->owner.slot++);CHANGE(s->owner.generation++);
 CHANGE(s->kind++);CHANGE(s->actorIndex++);CHANGE(a->sentientIndex++);CHANGE(a->initialized=1);
 CHANGE(a->modelBusy=1);CHANGE(a->modelMethodBusy=1);CHANGE(a->spatial.busy=1);CHANGE(a->dobj.busy=1);
 CHANGE(a->nativeDataInitialized=0);CHANGE(a->alive=0);
 a->alive=0;a->damageWorldEpoch=cod1EntityEpoch;a->damageLocation230=a->damageTaken21c=1;
 a->turretMount.currentStack[0]=a->critical.stack[0]=6;expect(1);a->damageTaken21c=0;expect(0);setup(i,j,slot);
 CHANGE(cod1ActorCriticalBusy=1);cod1ActorCriticalBusy=0;
 CHANGE(cod1MapTrees.moving=1);CHANGE(cod1MapTrees.poseBusy=1);CHANGE(cod1MapTrees.deferred[i].used=1);
 CHANGE(a->turretMount.mounted=1;mount=0);CHANGE(model=0);CHANGE(projection=0);CHANGE(tree=0);
 CHANGE(r->revision++);CHANGE(x->tree.revision++);CHANGE(notify.ownerIdentity++);
 CHANGE(f->poisoned=1);CHANGE(f->identity++);CHANGE(r->tick++);CHANGE(x->identity++);
 CHANGE(settled=0);settled=0;reserved=1;expect(1);setup(i,j,slot);
 CHANGE(a->spawnCompletion.serial++);CHANGE(a->spawnCompletion.program++);
 a->spawnCompletion.operation=0;expect(1);placed=0;expect(0);
 #undef CHANGE
}
int main(void){
 exercise(0,0,128);exercise(6,19,214);exercise(31,35,1021);
 printf("PASS %u paired Actor clock owner cases\n",checks);
 return 0;
}
"""


def source(clock=None):
    def load(stem):
        p = "g_cod1_" + stem + ".inc"
        return ((LIVE / p) if (LIVE / p).is_file() else (HOST / p)).read_text("utf8")

    def routine(text, signature):
        start = text.index(signature)
        return text[start:text.index("\n}", start) + 2]

    host = (LIVE / "g_cod1_entity_host.c").read_text("utf8")
    registry = load("actor_registry")
    functions = [
        (host, "int G_Cod1EntitySameAllocation("),
        (host, "static int EntityValidate( void *user, const GscEntityRef *ref ) {"),
        (registry, "static int ActorRefEqual("),
        (registry, "static int ActorMapAvailable( void ) {"),
        (registry, "static int ActorLeaseRecordsValid("),
        (registry, "static int ActorLeaseValid( const cod1ActorLease_t *lease ) {"),
        (registry, "static int ActorDeathLifetime("),
        (load("actor_goal"), "static int ActorClockLease("),
        (load("actor_critical"), "static int ActorCriticalReady("),
        (load("actor_inherited_entry"), "static int ActorInheritedCertificate("),
    ]
    lease = "\n".join(routine(s, key) for s, key in functions)
    factory = routine(load("actor_spawn_factory"), "static int ActorFactoryCompletedTarget(")
    text = clock or load("actor_map_clock")
    current = routine(text, "static int ActorMapClockReadOwner(") + "\n" + routine(text, "static int ActorMapClockOwner(")
    i = current.index("!ActorClockLease(")
    j = current.index("    a=cod1Actors+i;", i)
    original = current[:i] + """!ActorClockLease(&l->entity,&current)||memcmp(l,&current,sizeof(current))||
       !ActorCriticalReady(l)||!ActorInheritedCertificate(&l->entity,l->serial))return 0;
""" + current[j:]
    return (FIXTURE.replace("@LEASE@", lease).replace("@FACTORY@", factory)
            .replace("@BEFORE@", original.replace("ActorMapClockOwner(", "ClockBaseline(")
                     .replace("ActorMapClockReadOwner(", "ClockReadBaseline("))
            .replace("@AFTER@", current))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "owner.c").write_text(source(), encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", *flags,
                        "owner.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "owner.exe"], cwd=path, check=True)
