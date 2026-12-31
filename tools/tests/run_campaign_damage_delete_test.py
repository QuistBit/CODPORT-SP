"""Generation-owned spawners, damage and multiple triggers through script delete and the unlink fence."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"

CHECK = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
enum {MAX_CLIENTS=1,MAX_GENTITIES=32,ENTITYNUM_MAX_NORMAL=30,MAX_INLINE_MODELS=4096,
      CONTENTS_TRIGGER=8,ET_INVISIBLE=5,SVF_NOCLIENT=1,qtrue=1,qfalse=0};
typedef struct { uint64_t epoch; unsigned slot,generation; } GscEntityRef;
enum {ET_ITEM=2,IT_HEALTH=1};
typedef struct {int giType;const char*classname;} gitem_t;
static const gitem_t bg_itemlist[2]={{0},{IT_HEALTH,"item_health"}};
static int bg_numItems=2;
typedef struct entity_s {
 const char *classname,*model,*target;
 const gitem_t*item;
 int client,touch,use,spawnflags,takedamage,nextthink;
 float wait,random;
 void (*think)(struct entity_s*);
 struct {int number,eType,modelindex;} s;
 struct {int linked,bmodel,contents,svFlags;float mins[3],maxs[3];} r;
} gentity_t;
typedef struct {int selected,actor,threadModel;} cod1NativeDamageTrigger_t;
static gentity_t g_entities[MAX_GENTITIES];
static cod1NativeDamageTrigger_t nativeDamageTriggers[MAX_GENTITIES];
static int cod1DamageTriggerOwned[MAX_GENTITIES],allowed,live;
static GscEntityRef cod1DamageTriggerRefs[MAX_GENTITIES];
static struct { int trigger,stage,checking,active,hostTime,scriptHealth,placedWeapon;GscEntityRef entity;uint64_t spawnerIntake,factoryGun;gentity_t runtimeBody; } cod1DeleteFreeFence;
#define G_Cod1TurretFactoryDeleteStage(...) (assert(0),0)
#define G_Cod1ScriptHealthUnlinked(r,b) (assert(0),0)
#define G_Cod1PathWeaponPickupCurrent(r) 0
#define G_Cod1PathWeaponUnlinked(r,b) (assert(0),0)
enum {ET_GENERAL=0};
typedef struct {struct {GscEntityRef entity;int team;} snapshot;uint64_t intakeIdentity;} cod1SpawnerRecord_t;
static cod1SpawnerRecord_t cod1Spawners[MAX_GENTITIES];
static struct {int first,end;} cod1SpawnerStorage={9,10};
typedef struct {int phase,busy;struct {GscEntityRef spawner;} request;} C1ActorFactory;
static C1ActorFactory cod1ActorFactory;
static unsigned generation=3;
static int registry=1,item,multi;
static unsigned allocations[MAX_GENTITIES];
static uint64_t epoch=17;
enum { GT_SINGLE_PLAYER=2 };
static struct { int integer; } g_gametype={GT_SINGLE_PLAYER};
static struct { int time,spawning,restarted,num_entities; } level={100,0,0,20};
static int cod1EntityDeleteBusy,cod1EntityDeleteCancelled;
typedef struct { GscEntityRef entity;int attempted,notified,retired; } Cod1DeleteAttempt;
static Cod1DeleteAttempt cod1DeleteAttempts[MAX_GENTITIES];
static uint64_t G_Cod1EntityMapEpoch(void){return epoch;}
static int G_Cod1MapEntities(void){return registry;}
static int G_Cod1EntityCollectionReady(uint64_t e,int n){return epoch==e&&n==20;}
static int G_Cod1EntityDeleteRetiredIdentity(const GscEntityRef*ref,const void*unused){
 return ref->epoch==epoch&&ref->generation==generation&&!allocations[ref->slot];
}
static int G_Cod1SpawnerCapture(const gentity_t*e,GscEntityRef*r){
 *r=cod1Spawners[e-g_entities].snapshot.entity;return 1;
}
static void G_Printf(const char*fmt,...){}
static int current(void *unused){return 1;}
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){
 return a->epoch==b->epoch&&a->generation==b->generation&&a->slot==b->slot;
}
static int Cod1SpawnerMapCurrent(void){return registry;}
static int Cod1SpawnerError(char*e,size_t size,const char*why){return 0;}
static void G_Cod1NativeDamageTriggerThink(gentity_t*e){assert(0);}
static void foreign(gentity_t*e){assert(0);}
static int G_Cod1EntitySameAllocation(const GscEntityRef*ref){
 if(multi)return ref&&ref->epoch==epoch&&ref->generation&&ref->generation==allocations[ref->slot];
 return live&&ref&&ref->epoch==17&&ref->generation==generation&&ref->slot==9;
}
static int EntityDeleteOwnerAllowed(const GscEntityRef*ref){
 return allowed&&G_Cod1EntitySameAllocation(ref);
}
static int EntityTriggerOriginEligible(const gentity_t*e){return 0;}
static int G_Cod1SoundBlendCurrent(const GscEntityRef*r){return 0;}
static int EntityVisibilityEligible(const gentity_t*e){return 0;}
static int G_Cod1ItemLifecycleOwns(const GscEntityRef*r){return item;}
/* This fixture has no script-created health owner. */
#define G_Cod1ScriptHealthOwner(r) 0
#define G_Cod1ScriptHealthBody(r) (assert(0),0)
#define G_Cod1ScriptHealthPose(...) (assert(0),0)
static int ScriptItemBody(const GscEntityRef*r){assert(0);return 0;}
#define G_Cod1TriggerMultipleTouch 41
typedef struct {
 GscEntityRef entity;
 unsigned flags,nativeContents;int present,birth,kind,projected,model,spawnflags;
 int once,implicitModel;
 float multipleWait,multipleRandom;
 struct {float mins[3],maxs[3];} shape;
 const char*modelName;
} C1PathEntityRecord;
static C1PathEntityRecord cod1PathEntities[MAX_GENTITIES];
static void multi_wait(gentity_t*e){assert(0);}
static void G_FreeEntity(gentity_t*e){assert(0);}
@BRIDGE@
static void multiple(void){
 int i,f,passed=0;
 for(f=0;f<=31;f++)for(i=0;i<49;i++){
  GscEntityRef ref={17,9,3};
  gentity_t*e=g_entities+9;
  C1PathEntityRecord*r=cod1PathEntities+9;
  int ok=i<4||i==34||i==38;
  live=allowed=1;
  memset(e,0,sizeof(*e));memset(r,0,sizeof(*r));
  e->s.number=9;e->s.eType=ET_INVISIBLE;e->r.linked=e->r.bmodel=1;e->r.svFlags=SVF_NOCLIENT;
  e->classname="trigger_multiple";e->model=r->modelName="*45";e->s.modelindex=r->model=45;
  r->birth=3;r->present=1;r->entity=ref;r->kind=2;
  r->spawnflags=e->spawnflags=f;r->nativeContents=G_Cod1TriggerMultipleContents(f);
  e->r.contents=(int)r->nativeContents;e->touch=(f&8)?0:G_Cod1TriggerMultipleTouch;
  e->wait=r->multipleWait=.5f;
  e->think=multi_wait;e->nextthink=12300;
  if(i>=38){
   r->kind=14;e->classname="trigger_friendlychain";e->target="next";
   e->wait=r->multipleWait=0;e->think=NULL;e->nextthink=0;
  }
  switch(i){
   case 0:break;
   case 1:e->nextthink=0;break;
   case 2:e->think=NULL;e->nextthink=0;break;
   case 3:e->think=G_FreeEntity;e->wait=r->multipleWait=0;e->touch=0;break;
   case 4:e->think=foreign;break;
   case 5:e->think=NULL;break;
   case 6:e->nextthink=-3;break;
   case 7:e->think=G_FreeEntity;break;
   case 8:e->wait=r->multipleWait=0;break;
   case 9:r->entity.epoch++;break;
   case 10:r->entity.slot++;break;
   case 11:r->entity.generation++;break;
   case 12:r->flags=1;break;
   case 13:r->birth--;break;
   case 14:r->kind=14;break;
   case 15:r->projected=1;break;
   case 16:r->present=0;break;
   case 17:r->model++;break;
   case 18:r->nativeContents^=1;break;
   case 19:r->multipleWait+=1;break;
   case 20:r->spawnflags^=4;break;
   case 21:e->r.linked=0;break;
   case 22:e->touch=73;break;
   case 23:e->s.number++;break;
   case 24:e->model=r->modelName="*46";break;
   case 25:e->client=1;break;
   case 26:e->item=bg_itemlist+1;break;
   case 27:e->takedamage=1;break;
   case 28:e->r.contents=0x2000000;break;
   case 29:live=0;break;
   case 30:allowed=0;break;
   case 31:r->shape.mins[0]++;break;
   case 32:e->think=G_FreeEntity;e->touch=0;e->wait=r->multipleWait=0;e->nextthink=0;break;
   case 33:e->use=1;break;
   case 34:r->once=1;e->classname="trigger_once";e->wait=r->multipleWait=-1;e->touch=0;e->think=G_FreeEntity;break;
   case 35:r->once=1;e->classname="trigger_once";break;
   case 36:r->once=1;break;
   case 37:e->classname="trigger_once";break;
   case 38:break;
   case 39:e->target=NULL;break;
   case 40:e->target="";break;
   case 41:e->think=multi_wait;e->wait=r->multipleWait=.5f;break;
   case 42:e->think=G_FreeEntity;e->nextthink=12300;e->touch=0;break;
   case 43:e->nextthink=12300;break;
   case 44:r->once=1;break;
   case 45:r->kind=2;break;
   case 46:r->entity.generation++;break;
   case 47:r->projected=1;break;
   case 48:e->s.modelindex++;break;
  }
  assert(EntityDeleteEligible(&ref)==ok);
  if(!ok)continue;
  passed++;
  cod1DeleteFreeFence.trigger=1;cod1DeleteFreeFence.runtimeBody=*e;
  assert(!DeleteTransactionOrdinaryCurrent(&ref));
  e->r.linked=0;assert(!EntityDeleteEligible(&ref)&&DeleteTransactionOrdinaryCurrent(&ref));
  e->nextthink++;assert(!DeleteTransactionOrdinaryCurrent(&ref));e->nextthink--;
  e->touch++;assert(!DeleteTransactionOrdinaryCurrent(&ref));e->touch--;
  r->entity.generation++;assert(!DeleteTransactionOrdinaryCurrent(&ref));r->entity.generation--;
  r->nativeContents^=4;assert(!DeleteTransactionOrdinaryCurrent(&ref));r->nativeContents^=4;
  assert(DeleteTransactionOrdinaryCurrent(&ref));
 }
 assert(passed==192);
 printf("PASS %d multiple/once/friendly chain cases, %d verified unlink transitions and retained timer callbacks\n",f*i,passed);
}
static void spawners(void){
 const GscEntityRef ref={17,9,3};
 GscEntityRef out;
 size_t count;
 gentity_t*e=g_entities+ref.slot;
 cod1SpawnerRecord_t*s=cod1Spawners+ref.slot;
 for(int i=0;i<24;i++){
  memset(e,0,sizeof(*e));
  memset(&cod1DeleteFreeFence,0,sizeof(cod1DeleteFreeFence));
  memset(&cod1ActorFactory,0,sizeof(cod1ActorFactory));
  e->s.number=9;e->s.eType=ET_GENERAL;e->spawnflags=3;e->r.svFlags=SVF_NOCLIENT;
  e->classname="actor_spawner";live=allowed=registry=1;item=0;
  generation=3;s->snapshot.entity=ref;s->intakeIdentity=81;
  Cod1AiDomainBegin();level.spawning=1;Cod1AiDomainObserve(e,1);level.spawning=0;Cod1AiDomainFinish();
  cod1DeleteFreeFence.runtimeBody=*e;cod1DeleteFreeFence.spawnerIntake=81;
  cod1ActorFactory.request.spawner=ref;
  assert(DeleteSpawnerCurrent(&ref,81)&&!DeleteSpawnerCurrent(&ref,0));
  assert(G_Cod1SpawnerCollectAll(&out,1,&count,NULL,0)&&count==1&&ActorRefEqual(&out,&ref));
  switch(i){
   case 0:break;
   case 1:cod1ActorFactory.phase=1;cod1ActorFactory.request.spawner.slot++;break;
   case 2:cod1DeleteFreeFence.stage=1;break;
   case 3:allowed=0;break;
   case 4:live=0;break;
   case 5:registry=0;break;
   case 6:s->intakeIdentity++;break;
   case 7:s->snapshot.entity.epoch++;break;
   case 8:generation++;break;
   case 9:s->snapshot.entity.generation++;break;
   case 10:e->r.svFlags=0;break;
   case 11:e->r.contents=4;break;
   case 12:e->r.linked=1;break;
   case 13:e->client=1;break;
   case 14:e->takedamage=1;break;
   case 15:e->think=foreign;break;
   case 16:e->use=1;break;
   case 17:cod1ActorFactory.phase=2;break;
   case 18:cod1ActorFactory.busy=1;break;
   case 19:cod1ActorFactory.phase=4;break;
   case 20:item=1;break;
   case 21:s->intakeIdentity=0;break;
   case 22:cod1DeleteFreeFence.stage=2;break;
   case 23:cod1DeleteFreeFence.runtimeBody.spawnflags++;break;
  }
  assert(DeleteSpawnerCurrent(&ref,81)==(i<3||i>=22));
  assert(DeleteTransactionOrdinaryCurrent(&ref)==(i<3));
 }
 live=0;
 assert(!G_Cod1SpawnerIntakeIdentity(&ref)&&G_Cod1SpawnerCollectAll(&out,1,&count,NULL,0)&&!count);
 live=1;generation++;
 assert(!G_Cod1SpawnerIntakeIdentity(&ref)&&G_Cod1SpawnerCollectAll(&out,1,&count,NULL,0)&&!count);
 GscEntityRef reused=ref;reused.generation++;
 assert(!G_Cod1SpawnerIntakeIdentity(&reused)&&!DeleteSpawnerCurrent(&reused,81));
 generation=3;memset(&cod1DeleteFreeFence,0,sizeof(cod1DeleteFreeFence));
 puts("PASS 24 typed spawner delete guards, pending and foreign spawn tickets, array removal and slot reuse");
}
/* Constructor order is intentionally different from entity slot order.
 * Delete four rows on one tick. Keep the fifth live through slot reuse. */
static void census(void){
 const int order[]={12,9,13,10,11};
 cod1AiDomainSnapshot_t before,after;
 int i,t;
 multi=registry=1;epoch=17;generation=3;cod1SpawnerStorage.end=14;
 Cod1AiDomainBegin();level.spawning=1;
 for(i=0;i<5;i++){
  int slot=order[i];
  gentity_t*e=g_entities+slot;
  cod1SpawnerRecord_t*s=cod1Spawners+slot;
  memset(e,0,sizeof(*e));e->classname="actor_spawner";e->spawnflags=1;
  e->s.number=slot;e->r.svFlags=SVF_NOCLIENT;
  allocations[slot]=generation;
  s->snapshot.entity=(GscEntityRef){epoch,slot,generation};s->intakeIdentity=80+slot;
  Cod1AiDomainObserve(e,1);
 }
 level.spawning=0;Cod1AiDomainFinish();
 assert(!G_Cod1AiDomainRead((cod1AiDomainSnapshot_t*)cod1AiLiveSpawnerRows,NULL,0));
 for(i=0;i<4;i++){
  int slot=order[i];
  GscEntityRef ref=cod1Spawners[slot].snapshot.entity;
  uint64_t intake=cod1Spawners[slot].intakeIdentity;
  Cod1DeleteAttempt*a=cod1DeleteAttempts+slot;
  assert(G_Cod1AiDomainRead(&before,NULL,0));
  assert(before.complete&&before.retiredSpawnerRows==i);
  assert(G_Cod1AiDomainFenceRead(&before,100,current,NULL));
  assert(G_Cod1AiDomainCanDeleteSpawner(&ref,intake));
  assert(!G_Cod1AiDomainCanDeleteSpawner(&ref,intake+1));
  assert(!G_Cod1AiDomainCommitSpawnerDelete(&ref,intake));
  for(t=0;t<=18;t++){
   memset(&cod1DeleteFreeFence,0,sizeof(cod1DeleteFreeFence));
   cod1DeleteFreeFence.hostTime=100;cod1DeleteFreeFence.active=1;
   cod1DeleteFreeFence.stage=2;cod1DeleteFreeFence.spawnerIntake=intake;
   cod1DeleteFreeFence.entity=ref;cod1EntityDeleteBusy=1;
   *a=(Cod1DeleteAttempt){ref,1,1,0};
   assert(!G_Cod1AiDomainCommitSpawnerDelete(&ref,intake));
   allocations[slot]=0;
   assert(!G_Cod1AiDomainFenceRead(&before,100,current,NULL));
   switch(t){
    case 0:cod1DeleteFreeFence.stage=1;break;
    case 1:cod1DeleteFreeFence.active=0;break;
    case 2:cod1DeleteFreeFence.checking=1;break;
    case 3:cod1DeleteFreeFence.hostTime--;break;
    case 4:cod1DeleteFreeFence.entity.generation++;break;
    case 5:cod1DeleteFreeFence.spawnerIntake++;break;
    case 6:cod1EntityDeleteBusy=0;break;
    case 7:cod1EntityDeleteCancelled=1;break;
    case 8:a->attempted=0;break;
    case 9:a->notified=0;break;
    case 10:a->retired=1;break;
    case 11:a->entity.slot++;break;
    case 12:epoch++;break;
    case 13:level.restarted=1;break;
    case 14:level.spawning=1;break;
    case 15:cod1AiArrayBusy=1;break;
    case 16:generation++;break;
    case 17:registry=0;break;
   }
   assert(G_Cod1AiDomainCommitSpawnerDelete(&ref,intake)==(t==18));
   if(t<18)allocations[slot]=3;
   cod1EntityDeleteCancelled=cod1AiArrayBusy=level.spawning=level.restarted=0;
   generation=3;epoch=17;registry=1;
  }
  assert(!G_Cod1AiDomainCommitSpawnerDelete(&ref,intake));
  assert(!G_Cod1AiDomainFenceRead(&before,100,current,NULL));
  assert(G_Cod1AiDomainRead(&after,NULL,0));
  assert(after.constructorRows==5&&after.spawnerRows==5&&after.retiredSpawnerRows==i+1);
  assert(G_Cod1AiDomainFenceRead(&after,100,current,NULL));
  allocations[slot]=4;
  assert(G_Cod1AiDomainFenceRead(&after,100,current,NULL));
  cod1Spawners[slot].snapshot.entity.generation++;
  assert(!G_Cod1AiDomainFenceRead(&after,100,current,NULL));
  cod1Spawners[slot].snapshot.entity.generation--;
 }
 cod1Spawners[11].intakeIdentity++;
 assert(!G_Cod1AiDomainFenceRead(&after,100,current,NULL));
 allocations[11]=0;allocations[9]=3;
 assert(!G_Cod1AiDomainFenceRead(&after,100,current,NULL));
 Cod1AiDomainBegin();assert(!cod1AiDomain.retiredSpawnerRows&&!cod1AiLiveSpawnerRows[11]);
 assert(!G_Cod1AiDomainFenceRead(&after,100,current,NULL));
 multi=cod1EntityDeleteBusy=0;cod1SpawnerStorage.end=10;
 memset(&cod1DeleteFreeFence,0,sizeof(cod1DeleteFreeFence));
 puts("PASS AI census: four same-tick deletes, 18 denial cases each, stale snapshots, reuse, substitution and reset");
}
int main(void){
 int i;
 spawners();
 census();
 for(i=0;i<27;i++){
  GscEntityRef ref={17,9,3};
  gentity_t*e=g_entities+9;
  cod1NativeDamageTrigger_t*s=nativeDamageTriggers+9;
  memset(e,0,sizeof(*e));e->classname="trigger_damage";e->model="*29";
  e->s.number=9;e->s.modelindex=29;e->s.eType=ET_INVISIBLE;
  e->r.linked=e->r.bmodel=1;e->r.contents=CONTENTS_TRIGGER;e->r.svFlags=SVF_NOCLIENT;
  cod1DamageTriggerOwned[9]=live=allowed=1;cod1DamageTriggerRefs[9]=ref;
  s->actor=1;s->selected=0;s->threadModel=29;
  switch(i){
   case 0:break;
   case 1:e->think=G_Cod1NativeDamageTriggerThink;e->nextthink=12100;break;
   case 2:e->think=G_Cod1NativeDamageTriggerThink;e->spawnflags=3;e->takedamage=1;break;
   case 3:ref.epoch++;break;
   case 4:ref.generation++;break;
   case 5:ref.slot=10;break;
   case 6:s->actor=0;break;
   case 7:s->selected=1;break;
   case 8:s->threadModel++;break;
   case 9:e->model="*30";break;
   case 10:e->s.number++;break;
   case 11:e->r.bmodel=0;break;
   case 12:e->s.eType++;break;
   case 13:e->r.svFlags=0;break;
   case 14:e->r.contents=0;break;
   case 15:e->r.linked=0;break;
   case 16:e->touch=1;break;
   case 17:e->use=1;break;
   case 18:e->client=1;break;
   case 19:e->item=bg_itemlist+1;break;
   case 20:e->think=foreign;break;
   case 21:e->classname="trigger_multiple";break;
   case 22:cod1DamageTriggerOwned[9]=0;break;
   case 23:cod1DamageTriggerRefs[9].generation++;break;
   case 24:live=0;break;
   case 25:allowed=0;break;
   case 26:e->model="*29x";break;
  }
  assert(EntityDeleteEligible(&ref)==(i<3));
  if(i>=3)continue;
  cod1DeleteFreeFence.trigger=1;cod1DeleteFreeFence.runtimeBody=*e;
  assert(!DeleteTransactionOrdinaryCurrent(&ref));
  e->r.linked=qfalse;assert(!EntityDeleteEligible(&ref)&&DeleteTransactionOrdinaryCurrent(&ref));
  e->nextthink++;assert(!DeleteTransactionOrdinaryCurrent(&ref));e->nextthink--;
  allowed=0;assert(!DeleteTransactionOrdinaryCurrent(&ref));allowed=1;
  s->threadModel++;assert(!DeleteTransactionOrdinaryCurrent(&ref));s->threadModel--;
  cod1DamageTriggerRefs[9].generation++;assert(!DeleteTransactionOrdinaryCurrent(&ref));
 }
 multiple();
 puts("PASS 27 damage-trigger ownership cases and exact unlink for three timer states");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    pieces = []
    for path, names in [
        ("g_trigger.c", ["uint32_t G_Cod1TriggerMultipleContents"]),
        ("g_cod1_path_entity_registry.inc", ["static int Cod1MultipleBound",
                                             "static const C1PathEntityRecord*Cod1MultipleRecord",
                                             "int G_Cod1MultipleTriggerDeleteBody"]),
        ("g_cod1_trigger_damage.inc", ["static int Cod1DamageTriggerBody", "int G_Cod1DamageTriggerDeleteBody"]),
        ("gsc_host/g_cod1_entity_host.c", ["static int EntityControlInlineModel"]),
        ("gsc_host/g_cod1_entity_delete.inc", ["static int EntityDeleteTriggerEligible", "static int EntityDeleteEligible"]),
        ("g_cod1_spawner_registry.inc", ["static int Cod1SpawnerOverlap",
            "static const cod1SpawnerRecord_t *Cod1SpawnerFind", "uint64_t G_Cod1SpawnerIntakeIdentity",
            "static int Cod1SpawnerCollect", "int G_Cod1SpawnerCollectAll"]),
        ("gsc_host/g_cod1_actor_spawn_factory.inc", ["static int ActorFactoryBorrowsSpawner"]),
        ("gsc_host/g_cod1_entity_delete_transaction.inc", ["static int DeleteSpawnerCurrent",
            "static int DeleteTransactionOrdinaryCurrent"]),
    ]:
        unit = GAME / path
        if not unit.is_file():
            unit = ROOT / "src/game" / path
        source = unit.read_text(encoding="utf-8")
        for name in names:
            start = source.index("\n" + name + "(") + 1
            pieces.append(source[start:source.index("\n}", start) + 2])
    host = GAME / "gsc_host"
    header = (GAME / "g_cod1_entity_host.h").read_text(encoding="utf-8")
    end = header.index("} cod1AiDomainSnapshot_t;") + len("} cod1AiDomainSnapshot_t;")
    snapshot = header[header.rindex("typedef struct {", 0, end):end]
    array = (host / "g_cod1_ai_array_host.inc").read_text(encoding="utf-8")
    census = array[array.index("typedef struct {"):array.index("static int Cod1AiCollect(")]
    tx = (host / "g_cod1_entity_delete_transaction.inc").read_text(encoding="utf-8")
    begin = tx.index("int G_Cod1EntitySpawnerDeleteCommitting(")
    witness = tx[begin:tx.index("\n}", begin) + 2]
    pieces[-2:-2] = [snapshot, witness, census]
    code = CHECK.replace("@BRIDGE@", "\n".join(pieces))
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "cases.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "cases.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "cases.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
