"""Two threat selections on the same GAME tick with real physical row order."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <math.h>
#include "src/qcommon/cod1_actor_perception14.h"

#define COD1_SENTIENT_CAPACITY 36
enum {COD1_ACTOR_CAPACITY=32,COD1_ACTOR_LEASE_PLAYER=2,
      COD1_ACTOR_LEASE_ACTOR=1,FL_NOTARGET=32};
typedef struct {unsigned epoch,slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity;uint64_t serial;unsigned sentientIndex,actorIndex,kind;} cod1ActorLease_t;
typedef struct {GscEntityRef owner;uint64_t serial;} Cod1ObservationTarget;
typedef struct {int timer34;uint64_t revision;} cod1ActorScriptedController_t;
typedef struct {
 int activation,enemyKnown,ignoreMe30,nativeEnemyDeadline38;
 uint64_t serial;
 unsigned actorIndex,kind,nativeAttackers3c;
 struct {unsigned team,threatbias;float scariness;} defaults;
 GscEntityRef owner,enemy;
} cod1SentientRecord_t;
typedef struct {int weaponPresent;char weapon[32];} cod1ActorScriptStrings_t;
typedef struct {
 int activation,nativeDataInitialized,targetAttempted,dynamicTargetApplied,placedTargetApplied;
 unsigned sentientIndex,nativeThreatCount7c8;
 uint64_t serial;
 struct {struct {int pacifist;} actor;struct {unsigned nativeEntityFlags;} entity;} nativeData;
 struct {struct {int pacifistwait;} allocation;} defaults;
 cod1ActorScriptedController_t scriptedController;
 cod1ActorScriptStrings_t scriptStrings;
 GscEntityRef favoriteEnemy10f8;
 c1per14Memory_t observations;
 Cod1ObservationTarget observationTargets[C1PER14_SLOTS];
} cod1ActorRecord_t;
typedef struct {float value;int integer;} vmCvar_t;
typedef int cwDef_t;
typedef int C1MapPerception;
static vmCvar_t g_cod1PlayerNearAccuracy={0.2f},g_cod1PlayerNearRange={200},
 g_cod1PlayerFarAccuracy={0.0f},g_cod1PlayerFarRange={1600},g_cod1AIDebugThreat;
static struct {int time,spawning,restarted;} level;
static struct {int flags;struct {float currentOrigin[3];}r;} g_entities[64];
static cod1SentientRecord_t cod1Sentients[COD1_SENTIENT_CAPACITY],savedPeople[COD1_SENTIENT_CAPACITY];
static cod1ActorRecord_t cod1Actors[COD1_ACTOR_CAPACITY],savedActors[COD1_ACTOR_CAPACITY];
static int cod1EntityReady=1,scope,regular;
static int ActorMapAvailable(void){return 1;}
static float ActorFloatFromBits(uint32_t x){float v;memcpy(&v,&x,4);return v;}
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 return s->activation>=0&&s->serial&&l->serial==s->serial&&ActorRefEqual(&l->entity,&s->owner);
}
static unsigned CW_RegistryRevision(void){return 1;}
static int CW_Find(const char*s){return !strcmp(s,"fixture")?1:-1;}
static const cwDef_t*CW_Get(int n){static int one=1;return n==1?&one:NULL;}
static const char*CW_String(const cwDef_t*w,const char*k){return *w?"1":"";}
static double CW_Number(const cwDef_t*w,const char*k){return !strcmp(k,"aiEffectiveRange")?200:1600;}
static void EntityError(char*p,size_t n,const char*s){if(p&&n)snprintf(p,n,"%s",s);}
@POOL@
static int SentientLeaseForEntity(const GscEntityRef*q,cod1ActorLease_t*l){
 int i;
 for(i=0;i<36;i++)if(ActorRefEqual(&cod1Sentients[i].owner,q))
  return ActorPerceptionMemberLease(cod1Sentients+i,l);
 return 0;
}
@TEAM@
@BINDING@
@TIMER@
@SCORE@
#include "src/game/gsc_host/g_cod1_actor_threat_update.inc"
static int ActorThreatMapOwner(const cod1ActorLease_t*l){return scope;}
static int ActorMapThreatSelect(const C1MapPerception*p,const cod1ActorLease_t*l,unsigned t,unsigned o){
 ++regular;return 0;
}
@PROCESS@
static cod1ActorLease_t spawn(unsigned index,unsigned slot,unsigned team){
 cod1ActorLease_t l={0};
 cod1SentientRecord_t*s=cod1Sentients+index;
 s->owner=(GscEntityRef){37,slot,17+slot};s->activation=1;s->serial=900+slot;
 s->kind=slot?COD1_ACTOR_LEASE_ACTOR:COD1_ACTOR_LEASE_PLAYER;
 s->defaults.team=team;s->enemyKnown=1;s->defaults.scariness=1;
 if(slot){
  cod1ActorRecord_t*a=cod1Actors+index;
  a->activation=1;a->nativeDataInitialized=1;a->serial=s->serial;
  a->sentientIndex=index;s->actorIndex=index;a->scriptedController.revision=1;
  a->scriptStrings.weaponPresent=1;memcpy(a->scriptStrings.weapon,"fixture",sizeof("fixture"));
 }
 assert(ActorPerceptionMemberLease(s,&l));
 return l;
}
static void see(const cod1ActorLease_t*l,const cod1ActorLease_t*t,int d){
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 uint32_t*w=a->observations.row[t->sentientIndex].word;
 Cod1ObservationTarget*b=a->observationTargets+t->sentientIndex;
 float x=(float)d;
 b->serial=t->serial;b->owner=t->entity;
 w[0]=1;w[6]=w[5]=level.time;memcpy(w+8,&x,4);
 g_entities[t->entity.slot].r.currentOrigin[0]=x;
}
static void remember(void){
 memcpy(savedActors,cod1Actors,sizeof(savedActors));
 memcpy(savedPeople,cod1Sentients,sizeof(savedPeople));
}
static void same(void){
 assert(!memcmp(savedActors,cod1Actors,sizeof(savedActors)));
 assert(!memcmp(savedPeople,cod1Sentients,sizeof(savedPeople)));
}
int main(void){
 int n,i;
 for(n=0;n<2048;n++){
  unsigned team=1+(n&1);
  cod1ActorLease_t l,t,v,f;
  cod1SentientRecord_t*s=cod1Sentients+7;
  cod1ActorRecord_t*a=cod1Actors+7;
  char error[192]={0};
  C1MapPerception update=1;
  memset(cod1Sentients,0,sizeof(cod1Sentients));memset(cod1Actors,0,sizeof(cod1Actors));
  memset(g_entities,0,sizeof(g_entities));level.time=11250+n*50;
  for(i=0;i<36;i++)cod1Sentients[i].activation=-1;
  for(i=0;i<32;i++)cod1Actors[i].activation=-1;
  l=spawn(7,11,team);t=spawn(2,(n&2)?0:20,3-team);
  v=spawn(1,21,3-team);f=spawn(5,14,team);
  scope=1;
  assert(ActorSpawnNative6BA60(&l,error,sizeof(error))&&!s->enemy.epoch);
  see(&l,&t,100+n%1700);
  /* A team-1 node observer can retain current information from
   * the spawn tick even when its own direct ray is blocked. */
  if(team==1&&(n&4)){
   a->observations.row[2].word[0]=0;
   a->observations.row[2].word[5]=0;
  }
  assert(ActorSpawnNative6BA60(&l,error,sizeof(error)));
  assert(ActorRefEqual(&s->enemy,&t.entity)&&cod1Sentients[2].nativeAttackers3c==1);
  assert(s->nativeEnemyDeadline38==level.time+1000&&a->scriptedController.revision==team);
  remember();
  assert(!ActorSpawnNative6BA60(&l,error,sizeof(error)));same();
  scope=0;assert(!ActorSpawnNative6BA60(&l,error,sizeof(error)));same();
  scope=2;
  assert(!ActorSpawnNative6BA60(&l,error,sizeof(error)));same();
  a->targetAttempted=1;a->dynamicTargetApplied=1;
  a->placedTargetApplied=1;remember();
  assert(!ActorSpawnNative6BA60(&l,error,sizeof(error)));same();
  a->placedTargetApplied=0;
  s->nativeEnemyDeadline38--;remember();
  assert(!ActorSpawnNative6BA60(&l,error,sizeof(error)));same();
  s->nativeEnemyDeadline38++;remember();
  assert(ActorSpawnNative6BA60(&l,error,sizeof(error)));same();
  assert(!ActorThreatProcess(&l,error,sizeof(error),&update)&&regular==n+1);same();
  s->enemy.generation++;remember();
  assert(!ActorSpawnNative6BA60(&l,error,sizeof(error)));same();
  s->enemy.generation--;
  cod1Sentients[2].nativeAttackers3c=0;remember();
  assert(!ActorSpawnNative6BA60(&l,error,sizeof(error)));same();
  cod1Sentients[2].nativeAttackers3c=1;
  see(&l,&v,100);a->favoriteEnemy10f8=v.entity;
  cod1Sentients[1].nativeAttackers3c=36;remember();
  assert(!ActorSpawnNative6BA60(&l,error,sizeof(error)));same();
  cod1Sentients[1].nativeAttackers3c=0;
  assert(ActorSpawnNative6BA60(&l,error,sizeof(error)));
  assert(ActorRefEqual(&s->enemy,&v.entity)&&!cod1Sentients[2].nativeAttackers3c&&
         cod1Sentients[1].nativeAttackers3c==1&&s->nativeEnemyDeadline38==level.time+1000);
  assert(cod1Actors[f.actorIndex].observationTargets[2].serial==t.serial);
  assert(cod1Actors[f.actorIndex].observations.row[2].word[6]==(unsigned)level.time);
  assert(!cod1Actors[f.actorIndex].observations.row[2].word[5]);
  cod1Sentients[1].ignoreMe30=cod1Sentients[2].ignoreMe30=1;
  assert(ActorSpawnNative6BA60(&l,error,sizeof(error))&&!s->enemy.epoch&&
         !s->nativeEnemyDeadline38&&!cod1Sentients[1].nativeAttackers3c);
 }
 puts("PASS 2048 same-tick target sequences, both teams, player and Actor, replacement, relay and stale owner");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    obs = (HOST / "g_cod1_actor_observation.inc").read_text(encoding="utf-8")
    reg = (HOST / "g_cod1_actor_registry.inc").read_text(encoding="utf-8")
    code = FIXTURE
    for name, source, first, last in (
        ("POOL", obs, "static int ActorPerceptionMemberLease(", "static int ActorPerceptionNextBody("),
        ("TEAM", obs, "static int ActorPerceptionTailTeam(", "\n}"),
        ("BINDING", obs, "static int ActorVisibilityBinding(", "\n}"),
        ("TIMER", reg, "static int32_t ActorThreatSigned(", "/* Actor retirement and expiry"),
        ("SCORE", obs, "static int ActorThreatDistance(", '#include "g_cod1_actor_threat_update.inc"'),
        ("PROCESS", obs, "static int ActorThreatProcess(", "\n}\n"),
    ):
        begin = source.index(first)
        if name == "PROCESS":
            part = source[begin:source.index("\n}", source.index("static int ActorSpawnNative6BA60(", begin))+2]
        else:
            part = source[begin:source.index(last, begin)+(2 if last == "\n}" else 0)]
        code = code.replace("@" + name + "@", part)
    with tempfile.TemporaryDirectory() as output:
        path = Path(output)
        (path / "rank.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise", *flags,
                        "/I", ROOT, "rank.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "rank.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
