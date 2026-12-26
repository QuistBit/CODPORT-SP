"""Run state 7 on the actual controller queue with a counted animation and sight service."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
HOST = ROOT / "src/game/gsc_host"
CHECK = r"""
#include <assert.h>
#include <limits.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "bg_cod1_actor_stop14.h"
#include "g_cod1_actor_critical_core.h"
#include "g_cod1_actor_state_consumer_core.h"
#include "cod1_gsc/gsc_map_ordinary_source.h"
enum { COD1_ACTOR_CAPACITY=1 };
typedef struct { unsigned slot; uint64_t epoch; } GscEntityRef;
typedef struct { unsigned actorIndex,sentientIndex; uint64_t serial; GscEntityRef entity; } cod1ActorLease_t;
typedef struct {
 int timer28,timer2c,timer34,base_entered_ms,painEnteredMs,criticalEnteredMs;
 int requestedCategory260,requestedClass269,force250,currentSource;
 uint64_t selectionSerial,revision,lastSelectionFrame;
} cod1ActorScriptedController_t;
typedef struct {
 struct {int currentTop,currentStack[COD1_CRITICAL_STACK_CAPACITY],claimedNode40;}turretMount;
 cod1ActorCriticalState_t critical;
 struct {struct {int defaultsightlatency,cell0120;}allocation;unsigned char pathWords[C1PF_BYTES];int cell0774;}defaults;
 struct {int active,coverRoot,attempt;uint64_t receipt;GscEntityRef enemy;}combat;
 struct {struct {uint64_t serial;}contact;uint64_t frame,goal;int kind,category,source,timeout,singleWait;}mapPath;
 struct {int assigned,changed;uint64_t assignment;}goal;
 int pathPlanning,alive,pair;
 struct {struct {float origin[3];} entity;} nativeData;
 uint64_t pathGraphReceipt,goalGraphReceipt,positionAssignment,damageWorldEpoch,damageReportedEpoch;
 struct {uint64_t serial;GscEntityRef owner;}damageAttacker,avoidance77c;
 cod1ActorScriptedController_t scriptedController;
}cod1ActorRecord_t;
typedef struct {int enemyKnown;GscEntityRef enemy;struct {unsigned node0040;}rawGoal;uint64_t claimGraph;}cod1SentientRecord_t;
typedef struct {int now;uint64_t generation;} C1MCRequest;
typedef struct {cod1ActorLease_t lease;} C1MCPrepared;
typedef struct {struct {C1MCPrepared owner;const C1MCRequest*q;}clock;C1MCRequest request;C1MCPrepared*borrowed;} C1MapPoseCall;
typedef struct {C1MapPoseCall frame;cod1ActorRecord_t actor;cod1SentientRecord_t sentient;} C1MapPathOperation;
typedef struct {int state;}GscSession;
typedef struct {int ok;char error[80];}GscLocomotionMainResult;
typedef struct {GscEntityRef owner;uint64_t serial;void(*current)(void);}GscEntityExecutionCertificate;
typedef struct {int kind;}C1AC14Node;
typedef struct {unsigned count;}C1ImpactNotice;
static cod1ActorRecord_t cod1Actors[1];
static cod1SentientRecord_t cod1Sentients[1];
static struct {struct {float currentOrigin[3];}r;}g_entities[1];
static struct {int time;}level;
static struct {int integer;}g_debugMove;
static GscSession scene;
static C1MapPathOperation operation;
static int query,notice,pain,sight,claim,attempt,live,fail,visible;
#define G_Printf printf
#define Q_strncpyz(a,b,n) snprintf(a,n,"%s",b)
static void ActorInheritedCertificate(void){}
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return a->epoch==b->epoch&&a->slot==b->slot;}
static int ActorLeaseValid(const cod1ActorLease_t*l){return l&&l->serial==43&&!l->actorIndex;}
static int ActorMapPathOwner(C1MapPathOperation*p){return p==&operation&&p->frame.request.now==level.time;}
static int ActorCoverBinding(const cod1ActorRecord_t*a){return a->turretMount.claimedNode40&&cod1Sentients->rawGoal.node0040!=0;}
static int ActorImpactAudience(const cod1ActorLease_t*l,int n,int value,C1ImpactNotice*p){
 assert(ActorLeaseValid(l)&&value==1&&n==level.time);
 p->count=1;return fail!=2;
}
static void ActorImpactRelay(const C1ImpactNotice*p){assert(p->count==1);++notice;}
static int ActorClaimRead(const cod1ActorLease_t*l,int n,C1AC14Node*out){
 assert(ActorLeaseValid(l)&&cod1Sentients->rawGoal.node0040==142&&n==level.time);return 1;
}
static int ActorClaimChange(const cod1ActorLease_t*l,int n,const C1AC14Node*node){
 assert(node==NULL&&cod1Sentients->rawGoal.node0040==142);
 if(fail==4)return 0;
 ++claim;cod1Sentients->rawGoal.node0040=0;cod1Sentients->claimGraph=0;
 cod1Actors->turretMount.claimedNode40=0;return 1;
}
static int ActorMapOrdinaryStack(const cod1ActorRecord_t*);
static int dispatches,stale;
static int ActorMapContactDispatch(const cod1ActorLease_t*l,cod1ActorRecord_t*a,int now){
 assert(ActorLeaseValid(l)&&a==cod1Actors&&now==level.time);
 assert(a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==7&&!a->critical.command_count);
 ++dispatches;return !stale;
}
static int ActorMapPathObserve(C1MapPathOperation*p,char*err,size_t cap){
 assert(ActorMapPathOwner(p)&&ActorMapOrdinaryStack(cod1Actors));++sight;return fail!=3;
}
static cod1ActorCriticalState_t ActorStateQueueKernel(const cod1ActorRecord_t*a){return a->critical;}
static void ActorStateQueueCommit(cod1ActorRecord_t*a,const cod1ActorCriticalState_t*q){a->critical=*q;}
@ENGAGEMENT@
static int SentientLeaseForEntity(const GscEntityRef*ref,cod1ActorLease_t*l){
 assert(ref->epoch==5&&ref->slot==1);l->sentientIndex=1;l->entity=*ref;return 1;
}
static int ActorMapCoverAttempt(C1MapEngagement*c,const cod1ActorLease_t*l,int search){
 assert(search&&l->sentientIndex==1);++attempt;return 1;
}
static int ActorMapCombatTarget(C1MapEngagement*c,int latency,cod1ActorLease_t*l,float*f){
 const cod1ActorRecord_t*a=c->actor;
 assert(latency==125&&c->operation==&operation&&c->now==level.time);
 assert(!memcmp(a,&operation.actor,sizeof(*a))&&!memcmp(c->member,&operation.sentient,sizeof(*c->member)));
 assert(!a->turretMount.currentTop&&a->turretMount.currentStack[0]==2&&a->critical.stack[0]==2);
 assert(!a->critical.command_count&&!a->critical.top&&!a->turretMount.claimedNode40);
 *f=(float)visible;return SentientLeaseForEntity(&c->member->enemy,l);
}
static int ActorMapCoverEnter(void*c,int p,int s,int r,int*out){assert(0);return 0;}
static int ActorMapTakeCover(C1MapEngagement*c,int change){assert(0);return 0;}
static int coverResult;
static int ActorMapCoverReplace(void*c,int p,int s,int r,int*out){
 assert(p==COD1_ACTOR_STATE_ENTER&&r==1);
 if(s==4||s==2){assert(s==coverResult&&attempt==1);*out=0;return 1;}
 assert(s==1);++attempt;
 if(coverResult){*out=coverResult;return 1;}
 *out=0;cod1Actors->turretMount.claimedNode40=1;cod1Sentients->rawGoal.node0040=190;
 cod1Sentients->claimGraph=50;
 return 1;
}
int G_Cod1GscMapActorPain(const C1MCRequest*q,const C1MCPrepared*row){
 assert(q==&operation.frame.request&&row==&operation.frame.clock.owner);++pain;return fail!=1;
}
GscLocomotionMainResult gsc_session_owned_pain_status(GscSession*s,uint64_t id,GscEntityExecutionCertificate cert,uint64_t sel){
 GscLocomotionMainResult v={0};
 assert(s==&scene&&id==3&&sel==42&&cert.owner.epoch==5&&cert.serial==43&&cert.current==ActorInheritedCertificate);
 ++query;v.ok=live;return v;
}
/* Pain tests do not provide a retained travel wait. */
static int ActorMapYieldState(const cod1ActorRecord_t*a){return a->pair;}
static int ActorMapTravelStop(const cod1ActorRecord_t*a,int now){(void)a;(void)now;return 0;}
static int ActorMapControllerStack(const cod1ActorRecord_t*a){return ActorMapOrdinaryStack(a);}
@CODE@
static int ActorMapTurretPain(C1MapPain*p,int phase,int state,int related,int*out){assert(0);return 0;}
static int ActorMapTurretResume(C1MapPain*p){assert(0);return 0;}
static void setup(int base,int push){
 cod1ActorRecord_t*a=cod1Actors;
 const GscEntityRef player={1,5};
 cod1SentientRecord_t*t=cod1Sentients;
 memset(a,0,sizeof(*a));memset(t,0,sizeof(*t));memset(&operation,0,sizeof(operation));
 operation.frame.clock.q=&operation.frame.request;
 operation.frame.borrowed=&operation.frame.clock.owner;
 operation.frame.borrowed->lease.entity.epoch=5;operation.frame.borrowed->lease.serial=43;
 a->alive=1;a->goalGraphReceipt=50;a->mapPath.goal=a->goal.assignment=1;a->mapPath.frame=20;
 a->turretMount.currentStack[0]=a->critical.stack[0]=base;a->critical.native_cell02a4=1;
 a->scriptedController.criticalEnteredMs=880;a->scriptedController.base_entered_ms=420;
 a->scriptedController.selectionSerial=41;a->scriptedController.timer28=200;
 a->defaults.allocation.defaultsightlatency=125;
 a->damageAttacker.serial=76;
 t->enemyKnown=1;
 if(base==4){
  a->mapPath.source=1;a->mapPath.category=7;
 }else{
  a->combat.active=1;a->combat.receipt=50;a->combat.enemy=t->enemy=player;
  a->mapPath.source=GSC_MAP_COMBAT;a->mapPath.category=4;a->defaults.allocation.cell0120=3;
  if(base==1){
   t->claimGraph=50;t->rawGoal.node0040=142;a->turretMount.claimedNode40=1;
   a->combat.coverRoot=3;a->mapPath.source=GscMapCoverSource(3);a->mapPath.kind=1;
   a->scriptedController.timer28=101;a->defaults.allocation.cell0120=1;
  }
 }
 a->scriptedController.currentSource=a->mapPath.source;
 assert(ActorMapOrdinaryStack(a));
 if(push)assert(Cod1ActorPlanPush(&a->critical,7)==1&&ActorMapOrdinaryStack(a));
 live=GSC_MAP_MAIN_RUNNING;query=notice=pain=sight=claim=attempt=fail=visible=0;
}
static void start(int base){setup(base,1);}
static void lost(int base,int fault){
 cod1ActorRecord_t*a=cod1Actors;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 cod1SentientRecord_t*t=cod1Sentients;
 setup(base,0);
 const int now=196550;
 operation.frame.request.now=level.time=now;
 C1MapEngagement c={&operation.frame.clock.owner.lease,a,t,now,&operation,&scene,3};
 m->revision=84;
 a->defaults.cell0774=112;
 a->mapPath.timeout=now+50;a->mapPath.singleWait=1;
 a->goal.changed=a->goal.assigned=1;
 a->combat.enemy=t->enemy=(GscEntityRef){0};
 switch(fault){
 case 1:t->enemy.epoch=5;break;
 case 2:a->combat.enemy.slot=1;break;
 case 3:t->enemyKnown=0;break;
 case 4:++a->combat.receipt;break;
 case 5:++a->critical.top;break;
 case 6:++a->turretMount.currentTop;break;
 case 7:a->critical.command_count=1;break;
 case 8:m->revision=UINT64_MAX;break;
 case 9:a->alive=0;break;
 case 10:++operation.frame.borrowed->lease.serial;break;
 case 11:++operation.frame.request.now;break;
 case 12:a->critical.stack[0]=4;break;
 case 13:if(base==1)fail=4;else t->claimGraph=71;break;
 case 14:c.now=level.time=operation.frame.request.now=INT_MAX-1999;break;
 case 15:m->revision=0;break;
 }
 cod1ActorRecord_t before=*a;
 cod1SentientRecord_t member=*t;
 assert(ActorMapEndCombat(&c)==!fault);
 if(fault){
  assert(!claim&&!memcmp(&before,a,sizeof(before))&&!memcmp(&member,t,sizeof(member)));
  return;
 }
 assert(claim==(base==1)&&!t->rawGoal.node0040&&!t->claimGraph&&!a->turretMount.claimedNode40);
 assert(!a->combat.active&&!a->combat.receipt&&!a->combat.enemy.epoch&&!a->pathGraphReceipt&&!a->defaults.cell0774);
 assert(a->turretMount.currentStack[0]==4&&a->critical.stack[0]==4&&!a->critical.command_count);
 assert(m->timer28==500&&m->timer2c==now+50&&m->timer34==now+2000&&m->revision==85);
 assert(!memcmp(&before.goal,&a->goal,sizeof(a->goal))&&!memcmp(&before.mapPath,&a->mapPath,sizeof(a->mapPath)));
 assert(a->goalGraphReceipt==50&&m->selectionSerial==41&&m->base_entered_ms==now);
 assert(!ActorMapEndCombat(&c)&&claim==(base==1)&&m->revision==85);
}
static int step(int now){
 int selected=-1;
 operation.frame.request.now=level.time=now;
 operation.frame.request.generation=21+(unsigned)(now-17000)/50;
 if(!ActorMapPainStep(&scene,3,&operation,&selected,NULL,0))return -1;
 if(selected){
  cod1ActorScriptedController_t*m=&cod1Actors->scriptedController;
  assert(ActorMapPainSource(cod1Actors)&&cod1Actors->mapPath.goal==1);
  m->currentSource=GSC_MAP_PAIN;m->selectionSerial=42;m->force250=0;
 }
 return selected;
}
int main(void){
 cod1ActorRecord_t*a=cod1Actors;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 for(int base=1;base<=2;base++)for(int fault=0;fault<=15;fault++)lost(base,fault);
 puts("PASS loss of target from cover or combat, 30 refused transitions, retained goal and timers");
 start(2);stale=1;assert(step(17000)==-1&&dispatches==1&&!pain&&!sight);
 stale=dispatches=0;
 start(2);assert(step(17000)==1&&m->painEnteredMs==17000&&m->criticalEnteredMs==880);
 assert(step(17000)==1&&!query&&pain==2&&sight==2);
 assert(step(17050)==1&&step(17450)==1&&!notice&&query==2);
 assert(step(17500)==1&&notice==1&&!a->damageAttacker.serial&&a->damageReportedEpoch==5);
 assert(step(17550)==1&&notice==1&&query==4&&pain==6&&sight==6);
 live=GSC_MAP_PAIN_ENDED;
 assert(step(17600)==0&&notice==1&&query==5&&pain==6&&attempt==1&&dispatches==6);
 assert(!a->turretMount.currentTop&&m->timer28==202&&m->base_entered_ms==420&&!a->critical.command_count);
 start(2);assert(step(17000)==1);visible=1;live=GSC_MAP_PAIN_ENDED;
 assert(step(17050)==0&&notice==1&&m->timer28==200&&attempt==1);
 start(2);assert(step(17000)==1);memset(&cod1Sentients->enemy,0,sizeof(GscEntityRef));
 live=GSC_MAP_PAIN_ENDED;assert(step(17050)==0&&notice==1&&sight==2);
 assert(!a->combat.active&&!a->combat.receipt&&a->turretMount.currentStack[0]==4&&m->timer28==500&&m->timer34==19050);
 start(4);assert(step(17000)==1);live=GSC_MAP_PAIN_ENDED;
 assert(step(17050)==0&&notice==1&&sight==1&&m->base_entered_ms==420);
 start(1);assert(step(17000)==1&&claim==1&&!a->turretMount.claimedNode40);
 live=GSC_MAP_PAIN_ENDED;assert(step(17050)==0&&notice==1&&attempt==1&&a->turretMount.claimedNode40);
 start(1);assert(step(17000)==1&&claim==1);coverResult=4;
 live=GSC_MAP_PAIN_ENDED;
 assert(step(17050)==0&&notice==1&&attempt==1&&claim==1);
 assert(!a->combat.active&&a->turretMount.currentStack[0]==4&&a->critical.stack[0]==4);
 assert(!a->critical.command_count&&a->goal.assignment==1&&cod1Sentients->enemy.slot==1);
 assert(m->timer28==500&&m->timer2c==17100&&m->timer34==19050);
 puts("PASS exhausted cover on pain POP, retained opponent and script goal");
 for(int i=0;i<64;i++){
  const int now=17050+50*i;
  start(1);assert(step(17000)==1&&claim==1);coverResult=2;visible=i&1;
  live=GSC_MAP_PAIN_ENDED;
  assert(step(now)==0&&notice==1&&attempt==1&&claim==1);
  assert(a->combat.active&&a->turretMount.currentStack[0]==2&&a->critical.stack[0]==2);
  assert(!a->critical.command_count&&a->goal.assignment==1&&a->combat.enemy.slot==1);
  assert(m->timer28==(visible?200:202)&&m->timer2c==now+50&&m->timer34==now+550);
  assert(a->combat.attempt==now&&m->base_entered_ms==now);
 }
 puts("PASS 64 pain returns from cover to open combat with a committed sight owner");
 coverResult=0;
 start(2);assert(step(17000)==1&&Cod1ActorPlanPush(&a->critical,7)==1);
 assert(step(17050)==1&&notice==1&&m->painEnteredMs==17050&&!query);
 start(2);fail=1;assert(step(17000)==-1&&!sight&&!notice);
 start(2);assert(step(17000)==1);live=0;assert(step(17050)==-1&&query==1&&pain==1);
 start(2);assert(step(17000)==1);fail=2;assert(step(17500)==-1&&!notice&&a->damageAttacker.serial);
 start(2);fail=3;assert(step(17000)==-1&&pain==1&&sight==1);
 puts("PASS state 7, timed notice, actual queue, replacement, early return, cover, combat and base 4");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    controller = (GAME / "gsc_host/g_cod1_actor_scripted_controller.inc").read_text(encoding="utf-8")
    selector = (GAME / "gsc_host/g_cod1_actor_locomotion_select.inc").read_text(encoding="utf-8")
    combat = (GAME / "gsc_host/g_cod1_actor_map_combat.inc").read_text(encoding="utf-8")
    death = (HOST / "g_cod1_actor_map_death.inc").read_text(encoding="utf-8")
    pain = (HOST / "g_cod1_actor_map_pain.inc").read_text(encoding="utf-8")
    def function(text, name):
        import re
        start = re.search(r"^static (?:void|int) " + name + r"\([^;\n]*\)\s*\{", text, re.M).start()
        return text[start:text.index("\n}", start)+2]
    actual = "\n".join((function(controller, "ActorControllerActualRead"),
                       function(controller, "ActorControllerActualCommit"),
                       function(combat, "ActorMapCombatTimer"), function(combat, "ActorMapOpenCombat"),
                       function(death, "ActorPainRelay"),
                       selector[selector.index("static int ActorMapStopShape("):selector.index("static int ActorMapSelectedPath(const cod1ActorRecord_t*a){")],
                       pain))
    code = CHECK.replace("@CODE@", actual).replace("@ENGAGEMENT@", combat[combat.index("typedef struct {"):combat.index("} C1MapEngagement;")+len("} C1MapEngagement;")])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "pain.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/I" + str(GAME / "cod1_gsc"), "/I" + str(ROOT / "src/game/cod1_gsc"),
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "pain.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "pain.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
