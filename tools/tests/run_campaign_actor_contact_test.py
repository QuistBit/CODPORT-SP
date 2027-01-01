"""Verify hit ownership and player contacts in combat and death movement."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "gsc_fixture.h"
#include "g_cod1_gsc_combat.h"

level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
#include "cod1_actor_perception14.h"
typedef struct {int kind,serial,actorIndex;unsigned sentientIndex;GscEntityRef entity;} cod1ActorLease_t;
typedef struct {int used;uint64_t runtime;cod1ActorLease_t lease;} C1GARecord;
typedef struct {GscEntityRef ref;uint64_t actorSerial;} C1ContactOwner;
typedef struct {
 int alive,modelBusy,modelMethodBusy,nativeDataInitialized;
 unsigned sentientIndex;
 GscEntityRef owner;
 struct {int active;GscEntityRef enemy;} combat;
 struct {struct {int health;}entity;} nativeData;
 struct {int currentStack[2],currentTop;} turretMount;
 struct {int linked,busy;} spatial;
 struct {int busy,present;struct {unsigned topologySerial,modelCount,boneCount;} summary;} dobj;
} cod1ActorRecord_t;
enum { COD1_ACTOR_LEASE_ACTOR=1, COD1_ACTOR_LEASE_PLAYER=2 };
static cod1ActorRecord_t cod1Actors[2];
static struct {struct {unsigned team;} defaults;} cod1Sentients[C1PER14_SLOTS];
static C1GARecord cod1GenericActors[1];
static cod1ActorLease_t actor,player,shooter;
static cod1SpatialActorKey_t key;
static int fault,pending,pendingReads,deathReads;
static int ActorRefEqual(const GscEntityRef*x,const GscEntityRef*y){return !memcmp(x,y,sizeof(*x));}
static int ActorContactCurrent(unsigned hit,const C1ContactOwner*c){
 return !hit&&fault!=1&&ActorRefEqual(&c->ref,&player.entity);
}
static int SentientLeaseForEntity(const GscEntityRef*r,cod1ActorLease_t*l){
 *l=player;if(fault==2)++l->entity.generation;if(fault==3)l->serial=0;
 if(fault==4)l->kind=COD1_ACTOR_LEASE_ACTOR;return fault!=5;
}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 return fault!=6&&(!memcmp(l,&actor,sizeof(actor))||!memcmp(l,&player,sizeof(player))||
  (shooter.serial&&!memcmp(l,&shooter,sizeof(shooter))));
}
static int G_Cod1PlayerLifetimeOwnsSentient(const GscEntityRef*r,uint64_t serial){
 return fault!=7&&ActorRefEqual(r,&player.entity)&&serial==player.serial;
}
static int ActorMapDeathHitLease(const GscEntityRef*r,cod1ActorLease_t*l){
 ++deathReads;
 *l=actor;if(fault==8)++l->serial;return fault!=9&&ActorRefEqual(r,&actor.entity);
}
static int pendingShot;
static int ActorMapPendingCommand(const cod1ActorRecord_t*a,const void*q){
 return pendingShot&&!q&&a==cod1Actors+1&&a->turretMount.currentStack[0]==2;
}
static int ActorMapPendingTagLease(const GscEntityRef*r,cod1ActorLease_t*l){
 if(pendingShot&&ActorRefEqual(r,&shooter.entity)){
  *l=shooter;
  if(pendingShot==2)++l->serial;
  if(pendingShot==3)++l->entity.generation;
  if(pendingShot==5)l->actorIndex=actor.actorIndex;
  if(pendingShot==6)l->sentientIndex=actor.sentientIndex;
  if(pendingShot==7)l->kind=COD1_ACTOR_LEASE_PLAYER;
  return pendingShot!=4;
 }
 ++pendingReads;
 *l=actor;
 if(fault==13)++l->serial;
 if(fault==14)++l->entity.generation;
 return pending&&fault!=15&&ActorRefEqual(r,&actor.entity);
}
static int G_Cod1ActorShotActive(void){return fault!=10;}
static int DamageSourceWorldCurrent(uint64_t e){return e==actor.entity.epoch&&fault!=21;}
static int G_Cod1DamageTableCurrent(uint64_t e){return e==actor.entity.epoch&&fault!=11;}
static cod1ActorRecord_t*ActorDamageRecord(GscEntityRef r,uint64_t serial){
 return fault!=12&&ActorRefEqual(&r,&actor.entity)&&serial==actor.serial?cod1Actors:NULL;
}
static cod1SpatialActorKey_t ActorSpatialKey(const cod1ActorLease_t*l){return key;}
@PLAYER@
@PLANE@
@FOE@
static int G_Cod1GscBlastActorCurrent(const GscCombatEventTicket*t,uint64_t serial,uint64_t r,int now){return 0;}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){return r&&r->slot==51&&r->generation==9;}
@SHOT@
int main(void){
 int n,health;
 cod1LocationPart_t hit={0};
 cod1ActorRecord_t*a=cod1Actors;
 C1GARecord*g=cod1GenericActors;
 C1ContactOwner first={0};
 level.time=600;
 player.entity.epoch=5;player.entity.generation=3;player.serial=7;player.kind=COD1_ACTOR_LEASE_PLAYER;
 actor.entity.epoch=5;actor.entity.generation=1;actor.entity.slot=81;actor.serial=13;
 actor.kind=COD1_ACTOR_LEASE_ACTOR;
 a->combat.active=a->alive=1;a->combat.enemy=first.ref=player.entity;
 assert(ActorMapEnemyPlane(a,0,&first));
 for(fault=1;fault<=7;fault++)assert(!ActorMapEnemyPlane(a,0,&first));
 fault=0;first.actorSerial=3;assert(!ActorMapEnemyPlane(a,0,&first));first.actorSerial=0;
 a->combat.active=0;assert(!ActorMapEnemyPlane(a,0,&first));a->combat.active=1;
 a->combat.enemy.generation++;assert(!ActorMapEnemyPlane(a,0,&first));a->combat.enemy=first.ref;
 for(n=1;n<2048;n++)assert(!ActorMapEnemyPlane(a,n,&first));
 a->alive=0;assert(!ActorMapEnemyPlane(a,0,&first));
 memset(&a->combat,0,sizeof(a->combat));
 assert(!ActorMapEnemyPlane(a,0,&first)&&ActorMapPlayerPlane(0,&first));
 for(fault=1;fault<=7;fault++)assert(!ActorMapPlayerPlane(0,&first));
 fault=0;assert(!ActorMapPlayerPlane(0,NULL));
 first.actorSerial=3;assert(!ActorMapPlayerPlane(0,&first));first.actorSerial=0;
 first.ref.generation++;assert(!ActorMapPlayerPlane(0,&first));first.ref=player.entity;
 for(n=1;n<2048;n++)assert(!ActorMapPlayerPlane(n,&first));
 g->used=1;g->runtime=4;g->lease=actor;
 key.slot=81;key.epoch=5;key.generation=1;key.lease=13;
 hit.actor=key;hit.topology=a->dobj.summary.topologySerial=7;
 a->dobj.summary.modelCount=2;a->dobj.summary.boneCount=97;
 hit.model=1;hit.bone=91;a->dobj.present=1;a->spatial.linked=1;
#define SHOT() ActorShotOwner(&player,&actor,&hit,4,600,NULL,NULL)
 for(n=1;n<=11;n++)for(health=-999;health<=1;health+=5){
  a->turretMount.currentStack[0]=n;
  a->nativeData.entity.health=g_entities[81].health=health;
  assert(!!SHOT()==(n==6&&health<=0));
 }
 a->turretMount.currentStack[0]=6;
 a->nativeData.entity.health=g_entities[81].health=-75;
 for(health=0;health<=1;health++){
  a->nativeData.entity.health=g_entities[81].health=health;
  assert(!!SHOT()==(health==0));
 }
 a->nativeData.entity.health=g_entities[81].health=-75;
 assert(ActorShotOwner(NULL,&actor,&hit,4,600,NULL,NULL)==a&&!ActorShotOwner(NULL,&actor,NULL,4,600,NULL,NULL));
 fault=21;assert(!ActorShotOwner(NULL,&actor,&hit,4,600,NULL,NULL));fault=0;
 assert(SHOT()==a);g_entities[81].health++;assert(!SHOT());g_entities[81].health--;
 for(fault=6;fault<=12;fault++)assert(!SHOT());
 fault=0;hit.actor.lease++;assert(!SHOT());hit.actor=key;
 hit.topology++;assert(!SHOT());hit.topology--;
 hit.bone=97;assert(!SHOT());hit.bone=91;
 g->lease.entity.generation++;assert(!SHOT());g->lease=actor;
 a->modelBusy=1;assert(!SHOT());a->modelBusy=0;
 assert(SHOT()==a);
 /* Multiple hits before the next update must use the outgoing pose.
  * Once SET 6 takes effect the pending pose cannot replace a stale death pose. */
 pendingReads=deathReads=0;pending=1;
 a->turretMount.currentStack[0]=2;
 assert(SHOT()==a&&pendingReads==1&&!deathReads);
 assert(ActorShotOwner(&player,&actor,NULL,4,600,NULL,NULL)==a&&pendingReads==2&&!deathReads);
 for(fault=13;fault<=15;fault++)assert(!SHOT()&&!deathReads);
 pending=0;fault=0;assert(!SHOT()&&!deathReads);
 pending=1;pendingReads=0;
 a->turretMount.currentStack[0]=6;
 fault=9;assert(!SHOT()&&!pendingReads&&deathReads==1);
 fault=0;assert(SHOT()==a&&!pendingReads&&deathReads==2);
 a->owner=actor.entity;shooter=actor;shooter.entity.slot=82;shooter.serial++;
 shooter.actorIndex=1;shooter.sentientIndex=35;
 cod1Actors[1].alive=cod1Actors[1].nativeDataInitialized=1;
 /* Physical Actor contacts, rows = shooter and columns = victim.
  * A detached Sentient has no active team. Teammates go to retrace. */
 static const int allowed[5][5]={
  {0,0,0,0,0},{0,0,1,1,0},{0,1,0,1,0},{0,1,1,0,0},{0,0,0,0,0}
 };
 cod1Actors[1].turretMount.currentStack[0]=2;
 for(pendingShot=0;pendingShot<=1;pendingShot++)
 for(unsigned from=0;from<=4;from++)for(unsigned to=0;to<=4;to++){
  cod1Actors[1].alive=!pendingShot;
  cod1Actors[1].nativeData.entity.health=g_entities[82].health=pendingShot?-36:100;
  cod1Sentients[0].defaults.team=to;cod1Sentients[35].defaults.team=from;
  assert(!!ActorShotOwner(&shooter,&actor,&hit,4,600,NULL,NULL)==allowed[from][to]);
  assert(!ActorShotOwner(&shooter,&actor,NULL,4,600,NULL,NULL));
 }
 cod1Sentients[0].defaults.team=1;cod1Sentients[35].defaults.team=2;
 pendingShot=0;assert(!ActorShotOwner(&shooter,&actor,&hit,4,600,NULL,NULL));
 cod1Actors[1].nativeData.entity.health=g_entities[82].health=0;
 pendingShot=1;assert(ActorShotOwner(&shooter,&actor,&hit,4,600,NULL,NULL)==a);
 cod1Actors[1].turretMount.currentStack[0]=6;
 assert(!ActorShotOwner(&shooter,&actor,&hit,4,600,NULL,NULL));
 cod1Actors[1].turretMount.currentStack[0]=2;
 for(pendingShot=2;pendingShot<=7;pendingShot++)assert(!ActorShotOwner(&shooter,&actor,&hit,4,600,NULL,NULL));
 pendingShot=1;g_entities[82].health++;
 assert(!ActorShotOwner(&shooter,&actor,&hit,4,600,NULL,NULL));
 cod1Actors[1].nativeData.entity.health=g_entities[82].health=1;
 assert(!ActorShotOwner(&shooter,&actor,&hit,4,600,NULL,NULL));
 pendingShot=0;
 cod1Actors[1].alive=1;cod1Actors[1].nativeDataInitialized=0;
 assert(!ActorShotOwner(&shooter,&actor,&hit,4,600,NULL,NULL));
 puts("PASS 25 team pairs for live and pending shooters, stale pose owners and missing location hits");
 puts("PASS pending combat and selected death poses, reported hit and blast, stale serial and generation");
 puts("PASS 2048 plane slots and 2211 actor health/state pairs, stale poses and owner changes");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    code = CHECK
    for tag, unit, start in [
        ("@PLAYER@", "path_step", "static int ActorMapPlayerPlane("),
        ("@PLANE@", "path_step", "static int ActorMapEnemyPlane("),
        ("@FOE@", "damage_finish", "static int ActorDamageFoe("),
        ("@SHOT@", "bullet", "static cod1ActorRecord_t *ActorShotOwner("),
    ]:
        source = (ROOT / "src/game/gsc_host" / f"g_cod1_actor_{unit}.inc").read_text(encoding="utf-8")
        i = source.index(start)
        code = code.replace(tag, source[i:source.index("\n}", i) + 2])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME / "cod1_gsc"), "/I" + str(GAME),
                        "/I" + str(ROOT / "src/game/cod1_gsc"), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
