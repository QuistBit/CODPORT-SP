"""Exercise physical search points from the node list through the release deadline."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <limits.h>
#include "bg_cod1_actor_cover14.h"
#include "g_cod1_node_visibility.h"
#include "bg_cod1_path_navigation.h"
#include "cod1_gsc/gsc_map_ordinary_source.h"

typedef struct {unsigned count;unsigned char*records;C1NTree*tree;C1NVisibility*visibility;} C1DPGraphCandidate;
static C1DPGraphCandidate*cod1GraphStaged;
static uint64_t cod1GraphReceipt=42,cod1NodeEpoch=3;
static struct {int time,spawning,restarted;} level;
static int Cod1PlacedGraphCurrent(void){return 1;}
#include "g_cod1_actor_cover_graph.inc"

#define COD1_SENTIENT_CAPACITY 1
#define COD1_ACTOR_LEASE_ACTOR 1
#define FRESH_LINK_ATTACHED 2
#define G_Printf printf
static struct {int integer;} g_debugMove;
static struct {struct {float currentOrigin[3];}r;} g_entities[2];
typedef struct {unsigned slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity;uint64_t serial;unsigned actorIndex,sentientIndex,kind;} cod1ActorLease_t;
typedef struct {int timer28,timer2c,timer34;} cod1ActorScriptedController_t;
typedef struct {
 GscEntityRef owner,enemy;
 uint64_t serial,claimGraph;
 struct {int team;float goalradius,goalradiusSquared;} defaults;
 struct {unsigned node0040,node004c;float position[3];GscEntityRef entityGoal;} rawGoal;
} cod1SentientRecord_t;
typedef struct {
 GscEntityRef owner;
 uint64_t serial,goalGraphReceipt,pathGraphReceipt;
 unsigned sentientIndex,nativeThreatCount7c8;
 int alive,pathPlanning;
 struct {int link,revision;}scriptedAux;
 struct {int claimedNode40Known,claimedNode40,currentStack[2],currentTop;}turretMount;
 struct {int active,coverRoot;uint64_t receipt;C1AC14Node candidates[C1AC14_MAX];}combat;
 struct {uint64_t assignment;}goal;
 struct {uint64_t frame,goal;int kind,category,source;}mapPath;
 struct {unsigned char pathWords[C1PF_BYTES];int cell0774;struct {int cell0120;}allocation;}defaults;
 cod1ActorScriptedController_t scriptedController;
} cod1ActorRecord_t;
typedef struct {
 struct {struct {uint64_t generation;}request;}frame;
 cod1ActorRecord_t actor;cod1SentientRecord_t sentient;
} C1MapPathOperation;
typedef struct {
 const cod1ActorLease_t*owner;cod1ActorRecord_t*actor;const cod1SentientRecord_t*member;
 int now;C1MapPathOperation*operation;
} C1MapEngagement;
typedef struct {GscEntityRef actor;int time,allowTraverse;unsigned nodeSlot;float goal[3];}cod1ActorRouteRequest_t;
typedef struct {float origin[3],enemy[3],target[3],goal[3],radiusSquared;}C1RAView;
typedef struct {C1MapEngagement*c;cod1ActorLease_t target;C1RAView view;int head;}C1MapSide;
static int cod1ActorEyes[1];
static cod1SentientRecord_t cod1Sentients[1];
static cod1ActorRecord_t cod1Actors[1];
static C1MapPathOperation op;
static const cod1ActorLease_t self={{0,5},77,0,0,1},enemy={{1,7},99,1,1,1};
static int visible,route,fail,queries,paths,points;
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 if(ActorRefEqual(&l->entity,&enemy.entity))return l->serial==99&&!(fail==3&&paths);
 return ActorRefEqual(&l->entity,&self.entity)&&l->serial==77&&l->kind==1;
}
static int ActorMapRouteGoal(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 return ActorLeaseValid(l)&&a==cod1Actors&&a->goal.assignment==26&&!(fail==4&&paths);
}
static int ActorMapPathOwner(C1MapPathOperation*x){return x==&op&&!(fail==5&&paths);}
static int ActorMapReacquireEye(const cod1ActorLease_t*l,float*eye){
 if(!ActorLeaseValid(l)||fail==1)return 0;
 memcpy(eye,g_entities[1].r.currentOrigin,12);eye[2]+=62;return 1;
}
static int ActorMapSideSight(C1MapSide*v,const float*eye,const float*target,int*out){
 assert(v->c->actor==cod1Actors&&v->target.serial==enemy.serial&&target[2]==62);
 assert(!memcmp(&op.actor,cod1Actors,sizeof(op.actor))&&!memcmp(&op.sentient,cod1Sentients,sizeof(op.sentient)));
 assert(eye[2]==64&&eye[1]==0&&eye[0]>=0);
 ++queries;*out=visible;return fail!=2;
}
static int ActorCoverReplacement(C1MapPathOperation*c,cod1ActorRecord_t*a){return 0;}
static int ActorLinkedBaseCurrent(const cod1ActorRecord_t*a){
 return a->scriptedAux.link==FRESH_LINK_ATTACHED&&a->scriptedAux.revision==7;
}
static const C1PNGraph*noBorrow(void*ctx){assert(0);return NULL;}
static int ActorCoverRoute(C1MapEngagement*c,const cod1ActorRouteRequest_t*r,C1PNActorRouteResult*out){
 cod1ActorRecord_t*a=c->actor;
 unsigned char*p=a->defaults.pathWords;
 assert(r->time==level.time&&r->allowTraverse&&r->nodeSlot<=10);
 assert(ActorRefEqual(&r->actor,&self.entity)&&op.actor.pathPlanning);
 ++paths;
 if(fail==6)return 0;
 if(a->scriptedAux.link==FRESH_LINK_ATTACHED){
  C1PNActorRouteRequest input={0};
  C1PNActorPath before={0},after;
  memcpy(before.words,p,sizeof(before.words));before.actor0774=a->defaults.cell0774;
  input.tagLinked=1;input.allowTraverse=r->allowTraverse;input.nodeSlot=r->nodeSlot;
  memcpy(input.goal,r->goal,12);input.team=c->member->defaults.team;input.now=r->time;
  if(!C1PNActorRouteKernel(&after,out,&before,NULL,noBorrow,&input,NULL,NULL,NULL,NULL))return 0;
  assert(out->action==C1PN_ACTOR_ROUTE_LINKED_CLEAR&&!out->startQueries&&!out->goalQueries);
  memcpy(p,after.words,sizeof(after.words));a->pathGraphReceipt=0;a->defaults.cell0774=after.actor0774;
  if(fail==7)++a->scriptedAux.revision;
  if(fail==8)a->pathGraphReceipt=42;
  if(fail==9)a->pathPlanning=1;
  if(fail==10)++cod1Sentients[0].enemy.generation;
  if(fail==11)C1PFSetShort(p,0x382,1);
  if(fail==12)a->defaults.cell0774=1;
  if(fail==13)out->action=C1PN_ACTOR_ROUTE_EMPTY;
  if(fail==14)out->action=C1PN_ACTOR_ROUTE_BUILT;
  if(fail==15)++out->startQueries;
  if(fail==16)++out->goalQueries;
  return 1;
 }
 assert(r->nodeSlot&&!memcmp(r->goal,cod1GraphStaged->records+116*(r->nodeSlot-1)+0x38,12));
 if(route){
  C1PFSetWord(p,0x380,points*65537u);
  memcpy(p+0x38c,r->goal,12);a->pathGraphReceipt=fail==7?41:42;
  if(fail==8)C1PFSetShort(p,0x388,points);
  if(fail==9)a->pathPlanning=1;
  if(fail==10)++cod1Sentients[0].enemy.generation;
  if(fail==11){
   C1AC14Node rival;
   Cod1CoverRow(cod1GraphStaged->records+116*(r->nodeSlot-1),r->nodeSlot-1,&rival);
   assert(G_Cod1CoverChange(42,1,level.time,83,0,&rival));
  }
  out->action=route==1?C1PN_ACTOR_ROUTE_BUILT:C1PN_ACTOR_ROUTE_RETAINED;
 }else out->action=C1PN_ACTOR_ROUTE_EMPTY;
 return 1;
}
/* production */
static C1MapEngagement reset(int team,int fault){
 cod1ActorRecord_t*a=cod1Actors;
 cod1SentientRecord_t*s=cod1Sentients;
 memset(a,0,sizeof(*a));memset(s,0,sizeof(*s));memset(&op,0,sizeof(op));
 ++cod1NodeEpoch;
 level.time=205000;op.frame.request.generation=42;
 queries=paths=0;fail=fault;
 a->alive=1;a->serial=s->serial=self.serial;a->owner=s->owner=self.entity;
 a->turretMount.claimedNode40Known=1;
 a->turretMount.currentStack[0]=2;
 a->combat.active=1;a->combat.receipt=a->goalGraphReceipt=42;
 a->goal.assignment=26;
 a->scriptedController.timer28=205;a->scriptedController.timer2c=level.time;
 s->enemy=enemy.entity;
 s->defaults.team=team;s->defaults.goalradius=256;s->defaults.goalradiusSquared=65536;
 s->rawGoal.position[0]=48;s->rawGoal.node004c=team==2?56:0;
 if(team==2)s->rawGoal.entityGoal=(GscEntityRef){9,14};
 return (C1MapEngagement){&self,a,s,level.time,&op};
}
static int onPoint;
static void passenger(int team){
 for(int cover=0;cover<2;++cover)for(int fault=0;fault<=22;++fault){
  C1MapEngagement c=reset(team,fault);
  cod1ActorRecord_t*a=c.actor;
  cod1SentientRecord_t*s=cod1Sentients;
  C1AC14Node n={0};
  int pass=-1;
  n.kind=cover?3:13;n.position[0]=onPoint?0.f:8.f;
  a->scriptedAux.link=FRESH_LINK_ATTACHED;a->scriptedAux.revision=7;
  a->defaults.cell0774=c.now+350;
  if(cover){a->turretMount.currentStack[0]=4;a->scriptedController.timer28=500;a->combat.active=0;}
  switch(fault){
   case 1:++a->scriptedAux.revision;break;
   case 2:s->rawGoal.node0040=1;break;
   case 17:s->claimGraph=42;break;
   case 18:a->turretMount.claimedNode40=1;break;
   case 19:++a->combat.receipt;break;
   case 20:n.index=2048;break;
   case 21:n.kind=0;break;
   case 22:n.position[1]=NAN;break;
  }
  assert(ActorMapNodeRoute(&c,&enemy,&n,&pass)==!fault);
  assert(paths==(fault==0||(fault>=3&&fault<=16)));
  if(!fault){
   assert(!pass&&!a->pathPlanning&&!a->pathGraphReceipt&&!a->defaults.cell0774);
   assert(!C1PFWord(a->defaults.pathWords,0x380)&&!s->rawGoal.node0040&&!s->claimGraph);
   assert(!a->turretMount.claimedNode40&&!memcmp(s,&op.sentient,sizeof(*s)));
  }
 }
 C1MapEngagement c=reset(team,0);
 c.actor->scriptedAux.link=FRESH_LINK_ATTACHED;c.actor->scriptedAux.revision=7;
 int next=-1;
 visible=1;
 assert(ActorMapReacquireNodes(&c,&enemy,&next)&&next==205&&paths==1);
 assert(c.actor->nativeThreatCount7c8==9&&!c.member->rawGoal.node0040&&!c.member->claimGraph);
}
static void check(int team){
 cod1ActorRecord_t*a=cod1Actors;
 cod1SentientRecord_t*s=cod1Sentients;
 C1MapEngagement c=reset(team,0);
 const cod1SentientRecord_t before=*s;
 int success=visible&&(route||onPoint),next=-1;
 C1AC14Node n;
 int free=-1;
 assert(ActorMapReacquireNodes(&c,&enemy,&next)&&queries==1);
 assert(paths==(visible&&!onPoint)&&next==(success?211:205));
 ActorMapSelectSearch(&c,next);
 assert(a->mapPath.frame==42&&a->mapPath.goal==26&&a->mapPath.category==2&&a->mapPath.source==GSC_MAP_REACQUIRE);
 assert(a->scriptedController.timer28==next&&a->defaults.allocation.cell0120==4);
 assert(s->rawGoal.node004c==before.rawGoal.node004c&&ActorRefEqual(&s->rawGoal.entityGoal,&before.rawGoal.entityGoal));
 assert(!memcmp(s->rawGoal.position,before.rawGoal.position,12)&&a->goal.assignment==26);
 if(!success){
  assert(!memcmp(&before,s,sizeof(before))&&!a->scriptedController.timer2c);
  assert(!a->turretMount.claimedNode40&&a->nativeThreatCount7c8==9);
  for(unsigned remaining=9;remaining;--remaining){
   assert(ActorMapReacquireNodes(&c,&enemy,&next)&&next==205&&a->nativeThreatCount7c8==remaining-1);
  }
  assert(ActorMapReacquireNodes(&c,&enemy,&next)&&next==206&&queries==10);
  return;
 }
 assert(!a->nativeThreatCount7c8&&s->rawGoal.node0040==1&&s->claimGraph==42);
 assert(a->scriptedController.timer2c==205050&&a->scriptedController.timer34==205550);
 assert(a->turretMount.claimedNode40&&!a->combat.coverRoot&&ActorMapSearchClaim(&c));
 assert(ActorClaimRead(&self,level.time,&n)&&n.index==0&&n.kind==13);
 assert(G_Cod1CoverAvailable(42,team,level.time,83,&n,&free)&&!free);
 assert(C1PFShort(a->defaults.pathWords,0x380)==(onPoint?0:points));
 assert(a->pathGraphReceipt==(onPoint?0:42));
 c.now=level.time+=50;
 a->combat.coverRoot=7;assert(!ActorMapLeaveSearchPoint(&c));a->combat.coverRoot=0;
 a->turretMount.currentStack[0]=1;assert(!ActorMapLeaveSearchPoint(&c));a->turretMount.currentStack[0]=2;
 ++s->claimGraph;assert(!ActorMapLeaveSearchPoint(&c));--s->claimGraph;
 assert(ActorMapLeaveSearchPoint(&c)&&!a->turretMount.claimedNode40&&ActorMapSearchClaim(&c));
 assert(!memcmp(s,&before,sizeof(before)));
 assert(!ActorClaimRead(&self,level.time,&n)&&G_Cod1CoverAvailable(42,team,level.time,77,&n,&free)&&free);
 level.time+=5000;assert(G_Cod1CoverAvailable(42,team,level.time,83,&n,&free)&&!free);
 ++level.time;assert(G_Cod1CoverAvailable(42,team,level.time,83,&n,&free)&&free);
}
int main(void){
 unsigned char data[10*116]={0};
 C1DPGraphCandidate g={10,data,NULL,NULL};
 cod1GraphStaged=&g;
 for(onPoint=0;onPoint<2;++onPoint){
  for(int j=0;j<10;j++){
   unsigned char*r=data+116*j;
   C1PFSetWord(r,0x24,13);C1PFSetFloat(r,0x38,(float)(16*j+(onPoint?0:8)));
   C1PFSetWord(r,0x4c,UINT32_MAX);
  }
  g.tree=C1NTreeBuild(data,sizeof(data),10);assert(g.tree);
  for(int team=1;team<=2;++team){
   passenger(team);
   for(points=1;points<=32;++points)for(route=0;route<3;++route)
    for(visible=0;visible<=1;++visible)check(team);
   if(!onPoint){
    points=4;visible=route=1;
    for(int fault=1;fault<=11;++fault){
     C1MapEngagement c=reset(team,fault);
     int next=99;
     assert(!ActorMapReacquireNodes(&c,&enemy,&next)&&next==99);
     assert(!cod1Sentients[0].rawGoal.node0040&&!cod1Sentients[0].claimGraph);
     assert(!cod1Actors[0].turretMount.claimedNode40);
    }
    C1MapEngagement c=reset(team,0);
    int next=-1;
    visible=0;assert(ActorMapReacquireNodes(&c,&enemy,&next)&&next==205);
    C1AC14Node n=cod1Actors[0].combat.candidates[8];
    assert(G_Cod1CoverChange(42,team,c.now,83,0,&n));
    visible=1;assert(ActorMapReacquireNodes(&c,&enemy,&next)&&next==205);
    assert(!paths&&queries==1&&cod1Actors[0].nativeThreatCount7c8==8);
    assert(ActorMapReacquireNodes(&c,&enemy,&next)&&next==211&&paths==1);
    assert(cod1Sentients[0].rawGoal.node0040==3);
    assert(ActorMapLeaveSearchPoint(&c));
   }
  }
  C1NTreeFree(g.tree);
 }
 puts("PASS 768 search decisions, ordered point scans, physical reservations, script goals and 5000 ms release");
 puts("PASS 22 refused sight, route, target or graph changes and two occupied candidates");
 puts("PASS linked cover and search clear without travel or claims, 176 stale or malformed cases");
 return 0;
}
"""


def function(src, name, kind="int"):
    start = src.rindex("static " + kind + " " + name + "(")
    return src[start:src.index("\n}", start) + 2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    base = GAME / "gsc_host"
    registry = (base / "g_cod1_actor_registry.inc").read_text(encoding="utf-8")
    combat = (base / "g_cod1_actor_map_combat.inc").read_text(encoding="utf-8")
    search = (ROOT / "src/game/gsc_host/g_cod1_actor_reacquire.inc").read_text(encoding="utf-8")
    parts = [function(registry, name) for name in ("ActorCoverBinding", "ActorClaimRead", "ActorClaimChange")]
    parts += [function(combat, name) for name in ("ActorMapSearchClaim", "ActorMapLeaveSearchPoint", "ActorMapNodeRoute")]
    parts += [function(combat, name, "void") for name in ("ActorMapCombatTimer", "ActorMapSelectSearch")]
    parts += [function(search, name) for name in ("ActorMapSearchPath", "ActorMapReacquireNodes")]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "point.c").write_text(CHECK.replace("/* production */", "\n".join(parts)), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "point.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "point.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
