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
 int alive;
 uint64_t goalGraphReceipt;
 struct {int active,attempt,nextPath,coverRoot;uint64_t receipt;GscEntityRef enemy;} combat;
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
/* No retired records in this fixture. Real release and reuse are
 * exercised together by run_campaign_observation_history_test.py. */
static int ActorObservationReused(const cod1ActorRecord_t*a,const cod1ActorLease_t*t){
 (void)a;(void)t;return 0;
}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 return s->activation>=0&&s->serial&&l->serial==s->serial&&ActorRefEqual(&l->entity,&s->owner);
}
static unsigned registry=1;
static unsigned CW_RegistryRevision(void){return registry;}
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
static int queries,answer;
static int ActorMapThreatNodeSight(const C1MapPerception*update,const cod1ActorLease_t*l,
 const cod1ActorLease_t*t,int*visible,C1ThreatIssue*d){
 assert(l->sentientIndex==7&&t->sentientIndex==2&&ActorLeaseValid(l)&&ActorLeaseValid(t));
 ++queries;
 if(answer<0||!update||!*update)return ActorThreatReject(d,t,"blocked probe");
 *visible=answer;return 1;
}
static int ActorThreatMapOwner(const cod1ActorLease_t*l){return scope;}
static int ActorMapThreatSelect(const C1MapPerception*p,const cod1ActorLease_t*l,unsigned t,unsigned o,C1ThreatIssue*d){
 ++regular;return ActorThreatReject(d,NULL,"controller before ranking");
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
static void memory(void){
 static const int age[8]={0,50,4999,5000,9999,10000,10001,30000};
 static const float d[8]={0,.01f,-63,63.99999f,64,64.00001f,-64,-75};
 static const int pair[8][2]={{0,0},{0,1},{3,0},{2,2},{1,3},{3,2},{4,6},{8,9}};
 cod1ActorLease_t l,t;
 cod1SentientRecord_t*s=cod1Sentients+7;
 C1MapPerception update=1;
 c1per14Row_t*row;
 int i;
 memset(cod1Actors,0,sizeof(cod1Actors));memset(cod1Sentients,0,sizeof(cod1Sentients));
 for(i=0;i<36;i++)cod1Sentients[i].activation=-1;
 for(i=0;i<32;i++)cod1Actors[i].activation=-1;
 level.time=50000;
 l=spawn(7,11,2);t=spawn(2,20,1);
 s->enemy=t.entity;cod1Sentients[2].nativeAttackers3c=1;
 g_entities[11].r.currentOrigin[0]=-3050;
 see(&l,&t,0);
 row=&cod1Actors[7].observations.row[2];
 for(i=0;i<4096;i++){
  const int*ends=pair[i%8];
  int team=i<2048?2:1,seen=(i>>10)&1,elapsed=age[(i>>7)%8];
  float moved=d[(i>>4)%8];
  int ask=team==2&&!seen&&fabsf(moved)<64;
  int link=ends[0]&&ends[1]&&(ends[0]==ends[1]||((i>>3)&1));
  int direct=seen||(ask&&link)||(team==1&&elapsed<5000);
  int extended=team==2&&!direct&&elapsed<10000;
  int want=(seen?1000:direct?700:extended?400:0)+(team==2&&direct?1000:extended?500:100);
  C1ThreatScore score;
  C1ThreatNodes nodes={0};
  s->defaults.team=team;cod1Sentients[2].defaults.team=3-team;
  row->word[0]=seen;row->word[6]=level.time-elapsed;
  g_entities[20].r.currentOrigin[0]=moved;
  assert(ActorThreatScore(&l,&t,row,&nodes,&score)&&score.needNodes==ask);
  if(ask){
   nodes.known=1;nodes.visible=link;
   assert(ActorThreatScore(&l,&t,row,&nodes,&score)&&!score.needNodes);
  }
  assert(score.value==want&&!score.difference&&score.compared==!!(direct||extended));
  C1ThreatIssue issue={0};
  answer=link;queries=0;remember();
  assert(ActorThreatUpdate(&l,team,3-team,&update,&issue)&&queries==ask&&!issue.reason);same();
  if(ask){
   answer=-1;queries=0;
   assert(!ActorThreatUpdate(&l,team,3-team,&update,&issue)&&queries==1);same();
   assert(issue.slot==20&&issue.generation==37&&!strcmp(issue.reason,"blocked probe"));
   assert(!ActorThreatReject(&issue,&l,"secondary")&&!strcmp(issue.reason,"blocked probe"));
   char shortText[9]="";
   assert(!ActorThreatReport(&issue,&l,shortText,sizeof(shortText),"UPDATE"));
   assert(!strcmp(shortText,"UPDATE 6"));
   assert(!ActorThreatReport(&issue,&l,shortText,sizeof(shortText),"INIT")&&!strcmp(shortText,"UPDATE 6"));
   cod1Actors[7].nativeData.actor.pacifist=1;queries=0;
   assert(ActorThreatScore(&l,&t,row,&nodes,&score)&&score.value==INT32_MIN);
   assert(!queries&&!score.needNodes);
   cod1Actors[7].nativeData.actor.pacifist=0;
  }
 }
 puts("PASS 4096 threat scores, direct and remembered sight, both time limits, node acquisition and refusal");
}
static void retarget(void){
 int i,n;
 for(n=0;n<2048;n++){
  unsigned team=1+(n&1);
  cod1ActorLease_t l,t,v;
  C1MapPerception update=1;
  cod1SentientRecord_t*s=cod1Sentients+7;
  cod1ActorRecord_t*a=cod1Actors+7;
  memset(cod1Sentients,0,sizeof(cod1Sentients));memset(cod1Actors,0,sizeof(cod1Actors));
  memset(g_entities,0,sizeof(g_entities));level.time=11250+n*50;
  for(i=0;i<36;i++)cod1Sentients[i].activation=-1;
  for(i=0;i<32;i++)cod1Actors[i].activation=-1;
  l=spawn(7,11,team);t=spawn(2,20,3-team);v=spawn(1,21,3-team);
  see(&l,&t,1700+n%512);see(&l,&v,100+n%128);
  s->enemy=t.entity;s->nativeEnemyDeadline38=level.time+150;
  cod1Sentients[2].nativeAttackers3c=1+(n%6);
  cod1Sentients[1].nativeAttackers3c=n%3;
  a->nativeThreatCount7c8=5;a->favoriteEnemy10f8=v.entity;
  a->combat.active=a->alive=1;a->combat.receipt=a->goalGraphReceipt=99+n;
  a->combat.enemy=t.entity;a->combat.attempt=307;a->combat.nextPath=2000;a->combat.coverRoot=14;
  C1ThreatIssue issue={0};
  for(i=0;i<5;i++){
   issue=(C1ThreatIssue){0};
   switch(i){
    case 0:a->combat.enemy.generation++;break;
    case 1:a->combat.receipt++;break;
    case 2:a->combat.receipt=a->goalGraphReceipt=0;break;
    case 3:a->alive=0;break;
    default:cod1Sentients[1].nativeAttackers3c=COD1_SENTIENT_CAPACITY;break;
   }
   remember();assert(!ActorThreatUpdate(&l,team,3-team,&update,&issue));same();
   assert(issue.reason&&!strcmp(issue.reason,i<4?"combat enemy binding":"next attacker count"));
   assert(issue.slot==(i<4?t:v).entity.slot);
   a->combat.enemy=t.entity;a->combat.receipt=a->goalGraphReceipt=99+n;
   a->alive=1;cod1Sentients[1].nativeAttackers3c=n%3;
  }
  issue=(C1ThreatIssue){0};
  assert(ActorThreatUpdate(&l,team,3-team,&update,&issue)&&!issue.reason);
  assert(ActorRefEqual(&s->enemy,&v.entity)&&ActorRefEqual(&a->combat.enemy,&v.entity));
  assert(!a->nativeThreatCount7c8&&a->combat.attempt==307&&a->combat.nextPath==2000&&a->combat.coverRoot==14);
  assert(a->combat.receipt==99+n&&a->goalGraphReceipt==99+n);
  assert(cod1Sentients[2].nativeAttackers3c==n%6&&cod1Sentients[1].nativeAttackers3c==n%3+1);
  assert(s->nativeEnemyDeadline38==level.time+1000&&a->scriptedController.revision==team);
  remember();assert(ActorThreatUpdate(&l,team,3-team,&update,&issue)&&!issue.reason);same();

  /* Lose all eligible targets before this dispatch. An inconsistent
   * combat owner must refuse before firing event 4 or touching timers. */
  cod1Sentients[1].ignoreMe30=cod1Sentients[2].ignoreMe30=1;
  if(n&2)level.time+=50;
  ++a->combat.enemy.generation;
  remember();assert(!ActorThreatUpdate(&l,team,3-team,&update,&issue));same();
  assert(issue.reason&&!strcmp(issue.reason,"combat enemy binding"));
  --a->combat.enemy.generation;issue=(C1ThreatIssue){0};
  assert(ActorThreatUpdate(&l,team,3-team,&update,&issue)&&!issue.reason);
  assert(!s->enemy.epoch&&!s->nativeEnemyDeadline38&&!a->combat.enemy.epoch&&
         !a->combat.enemy.slot&&!a->combat.enemy.generation&&a->combat.active);
  assert(cod1Sentients[1].nativeAttackers3c==n%3&&a->combat.receipt==99+n);
  remember();assert(ActorThreatUpdate(&l,team,3-team,&update,&issue)&&!issue.reason);same();

  /* Still in the same combat state. Bind the newly visible actor once. */
  if(n&2)level.time+=50;
  cod1Sentients[2].ignoreMe30=0;
  a->combat.enemy=t.entity;
  remember();assert(!ActorThreatUpdate(&l,team,3-team,&update,&issue));same();
  assert(issue.reason&&!strcmp(issue.reason,"fresh combat enemy binding"));
  a->combat.enemy=s->enemy;issue=(C1ThreatIssue){0};
  assert(ActorThreatUpdate(&l,team,3-team,&update,&issue)&&!issue.reason);
  assert(ActorRefEqual(&s->enemy,&t.entity)&&ActorRefEqual(&a->combat.enemy,&t.entity));
  assert(cod1Sentients[2].nativeAttackers3c==n%6+1&&cod1Sentients[1].nativeAttackers3c==n%3);
  assert(a->combat.attempt==307&&a->combat.nextPath==2000&&a->combat.coverRoot==14);
  /* A second change in the same frame keeps the 500 ms minimum. */
  assert(s->nativeEnemyDeadline38==level.time+1000&&
         a->scriptedController.revision==team+((n&2)&&team==2?2:0));
  if(team==2)assert(a->scriptedController.timer34==level.time+500);
 }
 puts("PASS 2048 combat losses and reacquisitions, 4096 stale prior or absent bindings");
 puts("PASS 2048 combat target changes, 10240 stale or invalid owners, counters and repeat scans");
}
static void unarmed(void){
 cod1ActorLease_t guard=spawn(7,11,1),target=spawn(2,12,2);
 cod1ActorRecord_t*g=cod1Actors+guard.actorIndex;
 cod1ActorScriptStrings_t*s=&g->scriptStrings;
 C1ThreatNodes nodes={0};
 C1ThreatScore scored;
 double value;
 level.time=279250;
 strcpy(s->weapon,"none");
 for(int i=0;i<4;i++){
  int range=i==0?0:i==1?160:i==2?320:2000;
  assert(ActorThreatCurve(&guard,(float)range,&value)&&value==0);
  see(&guard,&target,range);
  assert(ActorThreatScore(&guard,&target,g->observations.row+2,&nodes,&scored));
  assert(scored.compared&&scored.difference<=0);
  if(i==1)assert(scored.difference==-1);
 }
 g_entities[target.entity.slot].r.currentOrigin[0]=0;
 see(&target,&guard,160);
 assert(ActorThreatScore(&target,&guard,cod1Actors[target.actorIndex].observations.row+7,&nodes,&scored));
 assert(scored.compared&&scored.difference==1);
 registry=0;assert(!ActorThreatCurve(&guard,200,&value));registry=1;
 s->weaponPresent=0;assert(!ActorThreatCurve(&guard,200,&value));s->weaponPresent=1;
 strcpy(s->weapon,"none2");assert(!ActorThreatCurve(&guard,200,&value));
 strcpy(s->weapon,"none");cod1Sentients[7].defaults.scariness=NAN;
 assert(!ActorThreatCurve(&guard,200,&value));
 memset(g_entities,0,sizeof(g_entities));
 puts("PASS unarmed guard and target ranking, missing weapon and registry checks");
}
int main(void){
 int n,i;
 unarmed();memory();retarget();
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
  error[0]=0;
  assert(!ActorThreatProcess(&l,error,sizeof(error),&update)&&regular==n+1);same();
  assert(!strcmp(error,"UPDATE 6BA60 actor 11/28: controller before ranking"));
  s->enemy.generation++;remember();
  assert(!ActorSpawnNative6BA60(&l,error,sizeof(error)));same();
  s->enemy.generation--;
  error[0]=0;cod1Sentients[2].nativeAttackers3c=0;remember();
  assert(!ActorSpawnNative6BA60(&l,error,sizeof(error)));same();
  assert(strstr(error,"INIT 6BA60 actor 11/28 target ")&&strstr(error,": prior attacker count"));
  cod1Sentients[2].nativeAttackers3c=1;
  see(&l,&v,100);a->favoriteEnemy10f8=v.entity;
  error[0]=0;cod1Sentients[1].nativeAttackers3c=36;remember();
  assert(!ActorSpawnNative6BA60(&l,error,sizeof(error)));same();
  assert(!strcmp(error,"INIT 6BA60 actor 11/28 target 21/38: next attacker count"));
  cod1Actors[f.actorIndex].observationTargets[2].serial=t.serial+1;error[0]=0;remember();
  assert(!ActorSpawnNative6BA60(&l,error,sizeof(error)));same();
  assert(strstr(error,": event 4 audience"));
  cod1Actors[f.actorIndex].observationTargets[2].serial=0;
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
        ("TIMER", reg, "static int32_t ActorThreatSigned(", "static void ActorHistoryRecord("),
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
