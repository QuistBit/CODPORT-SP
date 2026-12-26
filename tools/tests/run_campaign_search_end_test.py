"""Run final target search with an independent entity goal, live sight row and real trace checks."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "src/game/gsc_host"
ACTIVE = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"

CHECK = r"""
#include <assert.h>
#include <limits.h>
#include <math.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "src/qcommon/cod1_actor_perception14.h"
#include "src/game/bg_cod1_actor_gait14.h"
#define COD1_SENTIENT_CAPACITY 4
#define G_Printf printf
enum {COD1_SPATIAL_VERSION=1,COD1_SPATIAL_OK=1,GSC_MAP_REACQUIRE=6};
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity;uint64_t serial;unsigned actorIndex,sentientIndex;} cod1ActorLease_t;
typedef struct {GscEntityRef owner;uint64_t serial;} Cod1ObservationTarget;
typedef struct {int timer28,timer2c,timer34;} cod1ActorScriptedController_t;
typedef struct {float visibilitythreshold,fovcosine,maxsightdistsqrd;} cod1ActorAllocatorDefaults_t;
typedef struct {
 struct {cod1ActorAllocatorDefaults_t allocation;uint32_t lifeWords[8];}defaults;
 struct {cod1ActorLease_t contact;uint64_t frame,goal;int source,category,kind;}mapPath;
 struct {uint64_t assignment;}goal;
 int pathPlanning;
 cod1ActorScriptedController_t scriptedController;
 uint32_t nativeVisibilityQueriesF0,rawGoalCell07e4,goalObservationTail[3];
 c1per14Memory_t observations;
 Cod1ObservationTarget observationTargets[COD1_SENTIENT_CAPACITY];
}cod1ActorRecord_t;
typedef struct {
 GscEntityRef enemy;
 struct {GscEntityRef entityGoal;float position[3];}rawGoal;
 struct {float goalradiusSquared;}defaults;
 unsigned observation54;unsigned char observation58;
}cod1SentientRecord_t;
typedef struct {struct {struct {uint64_t generation;}request;}frame;
 cod1ActorRecord_t actor;cod1SentientRecord_t sentient;} C1MapPathOperation;
typedef struct {const cod1ActorLease_t*owner;cod1ActorRecord_t*actor;const cod1SentientRecord_t*member;
 int now;C1MapPathOperation*operation;} C1MapEngagement;
typedef struct {float origin[3],forward[3];} C1ActorEyeCache;
typedef struct {float squared;} cod1DirectFogVisibility_t;
typedef struct {float eye[3],target[3],origin[3],enemy[3],goal[3],radiusSquared,maxSquared;} C1RAView;
typedef struct {unsigned version,bytes,contentsMask;float start[3],end[3];int passEntity[2];} cod1SpatialTraceQuery_t;
static struct {struct {float currentOrigin[3];}r;}g_entities[600];
static struct {int integer;}g_debugMove;
static C1ActorEyeCache cod1ActorEyes[2];
static cod1SentientRecord_t cod1Sentients[COD1_SENTIENT_CAPACITY];
static cod1ActorRecord_t actor;
static cod1ActorRecord_t*const cod1Actors=&actor;
static C1MapPathOperation op;
static const cod1ActorLease_t shooter={{7,596,2},22,0,1},opponent={{7,557,3},33,1,2};
static const GscEntityRef player={7,0,9},ally={7,577,4};
static const float point[3]={-1342,8328,214};
static int calls,fail,hit,borrow,attached;
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 return attached&&(ActorRefEqual(r,&player)||ActorRefEqual(r,&ally));
}
static int ActorLeaseValid(const cod1ActorLease_t*t){return t==&shooter||(t==&opponent&&fail!=1);}
static int ActorMapPathOwner(C1MapPathOperation*p){return p==&op&&fail!=2;}
static int ActorMapPathPlanning(C1MapPathOperation*p){
 return ActorMapPathOwner(p)&&!memcmp(&actor,&p->actor,sizeof(actor))&&
        !memcmp(cod1Sentients+1,&p->sentient,sizeof(p->sentient));
}
static const cod1ActorLease_t neighbour={{7,576,2},99,3,3};
static int contact,scans;
static float speed[2];
static int ActorMapStopScan(const cod1ActorLease_t*l,int n,cod1ActorLease_t*peer){
 assert(peer&&l==&shooter&&n==207050);
 ++scans;
 if(fail==3||(scans>1&&fail==12))return 0;
 if(contact)*peer=contact==1?neighbour:actor.mapPath.contact;
 if(scans>1&&fail==13)++peer->serial;
 if(scans>1&&fail==14)peer->entity.generation++;
 return 1;
}
static int ActorMapReacquireEye(const cod1ActorLease_t*t,float*v){
 assert(!memcmp(t,&opponent,sizeof(*t)));memcpy(v,point,12);return 1;
}
static int ActorMapSearchEye(void*p,const cod1ActorLease_t*t,float*v){
 assert(p==&op.frame);++borrow;return fail!=4&&ActorMapReacquireEye(t,v);
}
static int G_Cod1DirectFogVisibility(cod1DirectFogVisibility_t*f){f->squared=1e9f;return 1;}
static int trap_Cod1SpatialPointSight(cod1SpatialTraceQuery_t*q,int old,int*out){
 assert(q->version==1&&q->bytes==sizeof(*q)&&q->contentsMask==0x0280d003);
 assert(q->passEntity[0]==596&&q->passEntity[1]==557&&old==114);
 assert(!memcmp(q->start,cod1ActorEyes[0].origin,12)&&!memcmp(q->end,point,12));
 ++calls;*out=hit;
 if(fail==6)q->contentsMask=0;
 if(fail==7)attached=0;
 if(fail==11)cod1ActorEyes[0].origin[0]++;
 if(fail==8)cod1Sentients[1].rawGoal.entityGoal.generation++;
 return fail==5?-1:COD1_SPATIAL_OK;
}
@SIDE@
static int ActorMapSideHead(C1MapSide*v){
 v->head=cod1ActorEyes[0];memcpy(v->view.eye,v->head.origin,12);return 1;
}
@PRODUCTION@

static void check(int kind,int result,int fault,int action,int reuse){
 C1MapEngagement c={&shooter,&actor,cod1Sentients+1,207050,&op};
 cod1SentientRecord_t*s=cod1Sentients+1;
 cod1ActorRecord_t saved;
 uint32_t*w;
 int seen=reuse||!result;
 int expected=!fault,ok;
 const float fraction=seen?1.f:0.f;
 const GscEntityRef empty={0};
 memset(&actor,0,sizeof(actor));memset(&op,0,sizeof(op));memset(cod1Sentients,0,sizeof(cod1Sentients));
 memset(cod1ActorEyes,0,sizeof(cod1ActorEyes));
 calls=borrow=scans=0;attached=1;fail=fault;hit=result;
 memcpy(actor.defaults.lifeWords+3,speed,8);
 if(contact==2)actor.mapPath.contact=neighbour;
 actor.goal.assignment=12;op.frame.request.generation=400;actor.scriptedController.timer28=action;
 actor.observationTargets[2]=(Cod1ObservationTarget){opponent.entity,opponent.serial};
 w=actor.observations.row[2].word;
 w[2]=reuse?207050:206950;w[3]=206700;w[4]=114;
 if(reuse){w[0]=1;w[3]=w[2];memcpy(w+1,&fraction,4);}
 actor.rawGoalCell07e4=0xdeadbeefu;
 actor.goalObservationTail[0]=33;actor.goalObservationTail[1]=44;actor.goalObservationTail[2]=55;
 actor.defaults.allocation.visibilitythreshold=.5f;
 s->enemy=opponent.entity;
 s->rawGoal.entityGoal=kind==1?player:kind==2?ally:kind==3?opponent.entity:empty;
 if(fault==9)s->rawGoal.entityGoal.generation++;
 if(fault==10)actor.observationTargets[2].serial++;
 cod1ActorEyes[0].origin[0]=-3433.5012f;cod1ActorEyes[0].origin[1]=6863.2637f;
 cod1ActorEyes[0].origin[2]=59.730f;
 saved=actor;
 ok=ActorMapFinishSearch(&c,&opponent);
 assert(ok==expected);
 assert(actor.nativeVisibilityQueriesF0==(unsigned)calls);
 if(!ok){
  assert(calls==(fault==5||fault==6||fault==7||fault==8||fault>=11));
  assert(borrow==(calls||fault==4));
  saved.nativeVisibilityQueriesF0=(unsigned)calls;
  assert(!memcmp(&actor,&saved,sizeof(actor)));
  return;
 }
 assert(calls==!reuse&&borrow==calls);
 assert(scans==(contact&&!reuse?2:1));
 assert(actor.scriptedController.timer28==(!contact&&seen?200:202));
 assert(actor.scriptedController.timer2c==207100&&actor.scriptedController.timer34==207600);
 assert(actor.mapPath.goal==12&&actor.mapPath.frame==400);
 assert(actor.mapPath.source==(contact&&((double)speed[0]*speed[0]+(double)speed[1]*speed[1]>=1.)?3:GSC_MAP_REACQUIRE));
 if(contact)assert(!memcmp(&actor.mapPath.contact,&neighbour,sizeof(neighbour)));
 else assert(!actor.mapPath.contact.serial);
 assert(actor.mapPath.category==7&&!actor.mapPath.kind);
 assert((int)(w[0]&255)==seen&&w[2]==207050&&w[3]==(seen?207050:206700));
 assert(w[4]==(reuse?114:(unsigned)result)&&w[7]==(seen?0:INT_MAX));
 assert(!memcmp(w+1,&fraction,4));
 if(kind==3&&!reuse){
  assert(actor.rawGoalCell07e4==(0xdeadbe00u|seen));
  assert(!memcmp(actor.goalObservationTail,&fraction,4));
  assert(actor.goalObservationTail[1]==207050&&actor.goalObservationTail[2]==(seen?207050:55));
 }else{
  assert(actor.rawGoalCell07e4==saved.rawGoalCell07e4);
  assert(!memcmp(actor.goalObservationTail,saved.goalObservationTail,12));
 }
 assert(ActorRefEqual(&s->rawGoal.entityGoal,kind==1?&player:kind==2?&ally:kind==3?&opponent.entity:&empty));
}
int main(void){
 int a,k,f;
 for(a=210;a<=211;++a){
  for(k=0;k<4;++k){
   check(k,0,0,a,0);check(k,157,0,a,0);check(k,-1,0,a,0);check(k,0,0,a,1);
  }
  for(f=1;f<=11;++f)check(1,0,f,a,0);
 }
 puts("PASS 32 search endings (210/211, player, peer, enemy, no goal), 22 stale or cancelled transactions");
 const float samples[]={0,.25f,-.5f,.75f,-.99999994f,1,-1.00001f,10};
 int n=0,stale=0;
 for(contact=1;contact<=2;++contact)for(a=210;a<=211;++a){
  for(int x=0;x<8;++x)for(int y=0;y<8;++y)for(k=0;k<4;++k){
   speed[0]=samples[x];speed[1]=samples[y];
   check(k,0,0,a,0);check(k,157,0,a,0);check(k,-1,0,a,0);check(k,0,0,a,1);
   n+=4;
  }
  for(f=12;f<=14;++f)for(k=0;k<4;++k){check(k,0,f,a,0);++stale;}
 }
 printf("PASS %d retained or new contacts on search exit, %d changed peers rejected\n",n,stale);
 return 0;
}
"""


def function(src,name,kind="int"):
    start=src.rindex("static "+kind+" "+name+"(")
    return src[start:src.index("\n}",start)+2]


def source():
    search=(HOST/"g_cod1_actor_reacquire.inc").read_text(encoding="utf-8")
    sight=(HOST/"g_cod1_actor_spawn_sight.inc").read_text(encoding="utf-8")
    combat=(ACTIVE/"g_cod1_actor_map_combat.inc").read_text(encoding="utf-8")
    side=search[search.index("typedef struct {"):search.index("/* 5A670 and 5A520")]
    route=(HOST/"g_cod1_actor_map_route.inc").read_text(encoding="utf-8")
    parts=(function(route,"ActorMapRestSource"),function(sight,"ActorSightOwner"),function(sight,"ActorSightRelation"),
           sight[sight.index("static int ActorSightRequired("):sight.index("static int ActorSightReciprocal(")],
           function(combat,"ActorMapSightFraction"),function(search,"ActorMapSideCurrent"),
           function(search,"ActorMapSearchTrace"),function(search,"ActorMapSearchEnd"),
           function(combat,"ActorMapCombatTimer","void"),function(combat,"ActorMapFinishSearch"))
    return CHECK.replace("@SIDE@",side).replace("@PRODUCTION@","\n".join(parts))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--asan",action="store_true")
    flags=["/Od","/Zi","/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path=Path(work)
        (path/"search.c").write_text(source(),encoding="utf-8")
        subprocess.run(["cl","/nologo","/std:c11","/MT","/W3","/fp:precise",
                        "/I",ROOT,*flags,"search.c","/link","/incremental:no"],cwd=path,check=True)
        subprocess.run([path/"search.exe"],cwd=path,check=True)


if __name__=="__main__":
    main()
