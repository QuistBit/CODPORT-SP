"""Exercise inventory throws and pickup/rethrow on the same actor observation."""
import argparse
from pathlib import Path
import subprocess
import tempfile

GAME = Path(__file__).resolve().parents[2] / "src/game"

FIXTURE = r"""
#include <assert.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

typedef float vec3_t[3];
typedef int qboolean;
enum {qfalse,qtrue,ET_MISSILE,TR_STATIONARY,TR_GRAVITY,COD1_ACTOR_LEASE_ACTOR};
#define MAX_QPATH 64
#define MAX_GENTITIES 8
#define VectorCopy(a,b) memcpy(b,a,sizeof(vec3_t))
#define VectorClear(a) memset(a,0,sizeof(vec3_t))
#define VectorCompare(a,b) (!memcmp(a,b,sizeof(vec3_t)))
#define Q_strncpyz(a,b,n) strcpy_s(a,n,b)
#define Cod1PrecacheName(a,b) (*(a)!=0)
#define G_Cod1EntityStorageProtected(a,b) 0
#define ActorOverlap(a,b,c,d) ((void*)(a)==(void*)(c))
#define NativeGrenadeVector(v) (isfinite((v)[0])&&isfinite((v)[1])&&isfinite((v)[2]))
#define C1AG_FiniteVector NativeGrenadeVector
typedef struct {unsigned slot,generation;uint64_t epoch;} GscEntityRef;
typedef struct {GscEntityRef entity;int kind,actorIndex,sentientIndex;unsigned serial;} cod1ActorLease_t;
typedef struct {int trType,trTime;vec3_t trBase,trDelta;} trajectory_t;
typedef struct gentity_s {
 struct {int eType;trajectory_t pos;}s;
 struct {vec3_t currentOrigin;int ownerNum;}r;
 int health,nextthink;
 struct gentity_s*parent;
}gentity_t;
static gentity_t g_entities[MAX_GENTITIES];
static struct {int time,previousTime,framenum,spawning,restarted;} level={3050,3000,61};
static struct {float value;} g_gravity={800};
static int cod1EntityReady=1;
static uint64_t cod1ActorEngineSceneBusyEpoch,cod1ActorWeaponFieldsEpoch=8;
static struct {unsigned receipt;} cod1ActorWeaponFields={31};
typedef struct {unsigned hash;} cwDef_t;
static const cwDef_t def={47};
static const cwDef_t*CW_Get(int i){return i==9?&def:NULL;}
#define CW_RegistryRevision() 31u
#define CW_String(d,k) "grenade"
typedef struct {
 int nativeDataInitialized;
 uint32_t nativeInteraction1170;
 struct {int grenadeAmmo;unsigned grenadeWeaponIndex;} trainingFields;
 struct {struct {int cell0120;}allocation;}defaults;
 @PREP@
}cod1ActorRecord_t;
typedef struct {int enemyKnown;GscEntityRef enemy;struct {unsigned team;}defaults;} cod1SentientRecord_t;

@TYPES@
static const GscEntityRef actor={1,5,8},launcher={2,12,8},missile={3,17,8},fresh={4,9,8};
static cod1ActorRecord_t cod1Actors[1];
static cod1SentientRecord_t cod1Sentients[1];
static int stale,links,created,edits,denyModel,denyCreate,arc,changed;
@FORECAST@
#define ActorRefEqual NativeGrenadeRefEqual
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 return ActorRefEqual(r,&actor)||ActorRefEqual(r,&launcher)||(!stale&&ActorRefEqual(r,&missile));
}
@MATCH@
static int ActorGrenadeSentient(const GscEntityRef*r,cod1ActorLease_t*l){
 if(!ActorRefEqual(r,&actor))return 0;
 *l=(cod1ActorLease_t){*r,COD1_ACTOR_LEASE_ACTOR,0,0,81};return 1;
}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 return l&&l->serial==81&&ActorRefEqual(&l->entity,&actor);
}
static int ActorGrenadeTargetPoint(const cod1ActorLease_t*l,vec3_t p){return 0;}
static int current(void*x){
 if(changed){changed=0;cod1Actors->grenadePreparation.inventoryPrepared^=1;}
 return 1;
}
static int G_Cod1ActorGrenadeEditHeldModel(const GscEntityRef*r,const char*name,int pickup,
 vec3_t hand,int(*check)(void*),void*ctx){
 assert(ActorRefEqual(r,&actor)&&check(ctx)&&name[0]);
 if(denyModel)return 0;
 ++edits;
 if(!pickup){assert(hand);VectorClear(hand);hand[2]=31;}
 return 1;
}
static void trap_LinkEntity(gentity_t*g){assert(g==g_entities+3);++links;}
#include "g_cod1_native_grenade_held.inc"
static int G_Cod1NativeGrenadeCreate(const cod1NativeGrenadeRequest_t*q,GscEntityRef*out,
 int(*check)(void*),void*ctx){
 assert(check(ctx)&&ActorRefEqual(&q->owner,&actor)&&q->revision==31&&q->resourceHash==47);
 assert(q->definition==9&&q->fuseMsec==5000&&q->origin[2]==60&&q->velocity[0]==140);
 if(denyCreate)return 0;
 ++created;*out=fresh;return 1;
}
static int ActorGrenadeWeapon(cod1ActorGrenadeCall_t*c){
 c->weaponRevision=CW_RegistryRevision();return 9;
}
static cod1ActorGrenadeResult_t ActorGrenadeCalculate(cod1ActorGrenadeCall_t*c,
 const vec3_t pos,const vec3_t offset,cod1ActorArcMode_t mode,cod1ActorGrenadeSolution_t*s){
 s->launch[2]=60;s->velocity[0]=140;s->hasVelocity=s->hasLaunch=1;
 return arc;
}
@GAME@

static void reset(void){
 cod1ActorRecord_t*a=cod1Actors;
 memset(a,0,sizeof(*a));memset(g_entities,0,sizeof(g_entities));
 links=created=edits=stale=denyModel=denyCreate=changed=0;
 arc=COD1_ACTOR_GRENADE_READY;
 a->nativeDataInitialized=1;a->trainingFields.grenadeAmmo=2;a->trainingFields.grenadeWeaponIndex=9;
 cod1Sentients->enemyKnown=1;cod1Sentients->enemy=launcher;cod1Sentients->defaults.team=1;
 g_entities[actor.slot].health=80;
 NativeGrenadeRegister(&missile);
 NativeGrenadeRecordLauncher(&missile,&launcher);
 C1GrenadeForecastOwner*r=NativeGrenadeForecastOwner(&missile);
 r->definition=9;r->weaponHash=47;r->weaponRevision=31;r->forecastPublished=1;
 gentity_t*m=g_entities+missile.slot;
 m->nextthink=6400;m->parent=g_entities+launcher.slot;m->r.ownerNum=launcher.slot;
 m->s.eType=ET_MISSILE;m->s.pos.trType=TR_GRAVITY;m->s.pos.trDelta[0]=29;
}
static void prepare(void){
 vec3_t offset={0,0,60},velocity={0};
 assert(ActorGrenadeCheck(&actor,offset,COD1_ARC_MIN_TIME,velocity,current,NULL)==COD1_ACTOR_GRENADE_READY);
 assert(velocity[0]==140&&cod1Actors->nativeInteraction1170&&cod1Actors->grenadePreparation.inventoryPrepared);
 assert(!cod1Actors->grenadePreparation.busy);
}
static void inventory(void){
 for(int i=0;i<4;i++){
  reset();prepare();
  if(i&1)cod1Actors->grenade1164=missile;
  if(i&2)arc=COD1_ACTOR_GRENADE_UNDEFINED;
  GscEntityRef out={0};
  gentity_t old=g_entities[3];C1GrenadeForecastOwner saved=nativeGrenadeForecasts[3];
  assert(G_Cod1ActorGrenadeThrow(&actor,&out,current,NULL)==COD1_ACTOR_GRENADE_READY);
  assert(ActorRefEqual(&out,&fresh)&&created==1&&!edits&&!links);
  assert(!memcmp(&g_entities[3],&old,sizeof(old))&&!memcmp(&saved,&nativeGrenadeForecasts[3],sizeof(saved)));
  assert(cod1Actors->trainingFields.grenadeAmmo==1&&!cod1Actors->nativeInteraction1170);
  assert(!cod1Actors->grenadePreparation.inventoryPrepared&&!cod1Actors->grenadePreparation.busy);
  if(i&1)assert(ActorRefEqual(&cod1Actors->grenade1164,&missile));
  assert(G_Cod1ActorGrenadeThrow(&actor,&out,current,NULL)!=COD1_ACTOR_GRENADE_READY);
  assert(created==1&&!edits&&!links);
 }
 puts("PASS new throw before and after a sighting, with recalculated or retained arc");
}
static void rethrow(void){
 reset();prepare();cod1Actors->grenade1164=missile;
 GscEntityRef out={0};
 C1GrenadeForecastOwner*r=nativeGrenadeForecasts+3;
 gentity_t*m=g_entities+3;
 denyModel=1;
 assert(G_Cod1ActorGrenadePickup(&actor,current,NULL)==COD1_ACTOR_GRENADE_UNAVAILABLE);
 assert(!r->held&&!r->holding&&cod1Actors->grenadePreparation.inventoryPrepared);
 denyModel=0;
 assert(G_Cod1ActorGrenadePickup(&actor,current,NULL)==COD1_ACTOR_GRENADE_READY);
 assert(r->held&&ActorRefEqual(&r->launcher,&actor)&&!cod1Actors->grenadePreparation.inventoryPrepared);
 assert(r->traceOwner==launcher.slot&&r->forecastPublished&&m->nextthink==6400&&m->s.pos.trType==TR_STATIONARY);
 assert(G_Cod1ActorGrenadeThrowNew(&actor,&out)==COD1_ACTOR_GRENADE_UNAVAILABLE&&!out.epoch);
 assert(!G_Cod1NativeGrenadeRelease(&missile,&launcher,m->r.currentOrigin,m->s.pos.trDelta,current,NULL));
 denyModel=1;
 assert(G_Cod1ActorGrenadeThrow(&actor,&out,current,NULL)==COD1_ACTOR_GRENADE_UNAVAILABLE);
 assert(!created&&!links&&r->held&&!r->holding&&edits==1);
 denyModel=0;
 assert(G_Cod1ActorGrenadeThrow(&actor,&out,current,NULL)==COD1_ACTOR_GRENADE_READY);
 assert(ActorRefEqual(&out,&missile)&&!created&&links==1&&edits==2);
 assert(!r->held&&!r->holding&&!r->forecastPublished&&r->traceOwner==actor.slot);
 assert(m->nextthink==6400&&m->s.pos.trType==TR_GRAVITY&&m->s.pos.trDelta[0]==140);
 assert(cod1Actors->trainingFields.grenadeAmmo==2&&!cod1Actors->nativeInteraction1170);
 assert(G_Cod1ActorGrenadeThrow(&actor,&out,current,NULL)!=COD1_ACTOR_GRENADE_READY);
 assert(!created&&links==1&&edits==2);
 puts("PASS pickup and return retain the missile and fuse, no ammo spent, no double throw");
}
static void reject(void){
 GscEntityRef out={0};
 reset();cod1Actors->grenade1164=missile;
 assert(G_Cod1ActorGrenadeThrow(&actor,&out,current,NULL)==COD1_ACTOR_GRENADE_UNAVAILABLE);
 assert(!created&&!edits&&!links&&!out.epoch);
 reset();prepare();cod1Actors->grenade1164=missile;stale=1;
 assert(G_Cod1ActorGrenadeThrow(&actor,&out,current,NULL)==COD1_ACTOR_GRENADE_UNAVAILABLE);
 assert(!created&&!edits&&!links&&!out.epoch);
 stale=0;denyCreate=1;
 assert(G_Cod1ActorGrenadeThrow(&actor,&out,current,NULL)==COD1_ACTOR_GRENADE_UNAVAILABLE);
 assert(cod1Actors->grenadePreparation.inventoryPrepared&&cod1Actors->trainingFields.grenadeAmmo==2);
 denyCreate=0;changed=1;
 assert(G_Cod1ActorGrenadeThrow(&actor,&out,current,NULL)==COD1_ACTOR_GRENADE_UNAVAILABLE);
 assert(!created&&!edits&&!links&&!out.epoch&&!cod1Actors->grenadePreparation.busy);
 reset();prepare();g_entities[actor.slot].health=0;
 assert(G_Cod1ActorGrenadeThrow(&actor,&out,current,NULL)==COD1_ACTOR_GRENADE_UNDEFINED);
 assert(!created&&!out.epoch&&!cod1Actors->nativeInteraction1170&&!cod1Actors->grenadePreparation.inventoryPrepared);
 puts("PASS observed only, stale missile, creation failure, preparation mutation and death");
}
int main(void){inventory();rethrow();reject();return 0;}
"""


def span(src, start, end):
    a = src.index(start)
    return src[a:src.index(end, a)]


def function(src, start):
    a = src.index(start)
    return src[a:src.index("\n}", a) + 2] + "\n"


def source():
    actor = (GAME / "gsc_host/g_cod1_actor_grenade.inc").read_text(encoding="utf-8")
    forecast = (GAME / "g_cod1_native_grenade_forecast.inc").read_text(encoding="utf-8")
    reg = (GAME.parents[1] / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_registry.inc").read_text(encoding="utf-8")
    types = (GAME / "g_cod1_actor_grenade.h").read_text(encoding="utf-8")
    native = (GAME / "g_cod1_native_grenade.h").read_text(encoding="utf-8")
    return (FIXTURE
            .replace("@PREP@", span(reg, "GscEntityRef grenade1164;", "GscEntityRef favoriteEnemy"))
            .replace("@TYPES@", span(types, "typedef enum", "cod1ActorGrenadeResult_t G_Cod1ActorGrenadeCheck")
                     + span(native, "typedef struct", "/* A successful call")
                     + span(native, "typedef struct {\n    vec3_t origin;\n    int returnTime", "/* The cached predictor")
                     + span(actor, "typedef struct", "static int ActorGrenadeSentient"))
            .replace("@FORECAST@", span(forecast, "typedef struct {\n    GscEntityRef ref,launcher,secondary;", "static C1GrenadeForecastOwner nativeGrenadeForecasts")
                     + "static C1GrenadeForecastOwner nativeGrenadeForecasts[MAX_GENTITIES];\n"
                     + "".join(function(forecast, key) for key in [
                         "static C1GrenadeForecastOwner *NativeGrenadeForecastOwner(",
                         "static int NativeGrenadeRefEqual(", "static void NativeGrenadeRegister(",
                         "static void NativeGrenadeRecordLauncher("]))
            .replace("@MATCH@", function(forecast, "static int NativeGrenadeLauncherMatches("))
            .replace("@GAME@", span(actor, "typedef struct {\n    cod1ActorLease_t lease;", "static int ActorGrenadeTargetPoint(")
                     + span(actor, "static int ActorGrenadeBegin(", "static int ActorGrenadeWeapon(")
                     + span(actor, "static void ActorGrenadeEnd(", "cod1ActorGrenadeResult_t G_Cod1ActorGrenadeCheck(")
                     + span(actor, "static cod1ActorGrenadeResult_t ActorGrenadeThrowOwned(", "static cod1ActorArcMode_t ActorGrenadeMode(")))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "throws.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I" + str(GAME), *flags, "throws.c", "/link", "/incremental:no"],
                       cwd=path, check=True)
        subprocess.run([path / "throws.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
