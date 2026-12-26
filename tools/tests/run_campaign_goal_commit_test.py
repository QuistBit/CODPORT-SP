"""Exercise GAME setgoalnode from the Session request through the Sentient commit."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include <string.h>
#include "cod1_gsc/gsc_fixture.h"
#include "g_cod1_actor_postinit_target.h"
typedef struct {GscEntityRef entity;unsigned actorIndex,sentientIndex;uint64_t serial;} cod1ActorLease_t;
typedef struct {int assigned;GscNodeRef node;float position[3];uint64_t assignment;int changed;} cod1ActorGoalSnapshot_t;
typedef struct {float position[3],yaw;int status;} cod1PlacedGoal_t;
typedef struct {uint64_t receipt;int status;float position[3],yaw;} cod1NodeGoalSource_t;
typedef struct {struct {float origin[3];} entity;} cod1ActorNativeData_t;
typedef struct {float cell0020,goalradius;} cod1SentientDefaults_t;
typedef struct {int active,model,busy,arrived;uint64_t assignment,notified;} cod1ActorMotion_t;
typedef struct {
 cod1ActorNativeData_t nativeData;
 struct {int active;} combat;
 struct {int currentStack[4],mounted;} turretMount;
 struct {struct {uint64_t serial;} contact;} mapPath;
 cod1ActorGoalSnapshot_t goal;
 cod1ActorMotion_t motion;
 struct {uint32_t pathWords[246],cell0774;} defaults;
 uint32_t rawGoalCell07e4;unsigned char rawGoalCell078f;
 uint64_t goalGraphReceipt,initialGoalAssignment,pathGraphReceipt;
 int stationaryGoal,stationaryGoalTick,towerGoalTick;
 struct {int linked;} spatial;
} cod1ActorRecord_t;
typedef struct {
 int enemyKnown;GscEntityRef enemy;
 unsigned followPending;
 struct {GscEntityRef entityGoal;unsigned node004c,node0040;float position[3];} rawGoal;
 cod1SentientDefaults_t defaults;
} cod1SentientRecord_t;
typedef struct {uint64_t tree,revision;} C1MapGoalOwner;
static cod1ActorRecord_t cod1Actors[1];
static cod1SentientRecord_t cod1Sentients[1];
typedef struct {struct {float currentOrigin[3];int linked;} r;char*targetname;} gentity_t;
static gentity_t g_entities[32];
static struct {int integer;} g_debugMove;
static struct {int time,spawning,restarted;} level;
static int cod1ActorGoalBusy,cod1ActorGoalCancelled,cod1EntityReady=1;
static int fault,mode,cover,currentCalls,readCount,nodeCount;
static GscActorGoalRequest request;
static cod1ActorLease_t lease={{71,21,3},0,0,45};
static int ActorCoverBinding(const cod1ActorRecord_t*a){return 0;}
static int ActorMapContactHeld(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){return 0;}
static int SentientLeaseForEntity(const GscEntityRef*r,cod1ActorLease_t*l){return 0;}
static int ActorGoalBuffers(const void*p,size_t n,void*out,size_t bytes,char*error,size_t size){return p==&request&&n==sizeof(request);}
static int ActorMapAvailable(void){return 1;}
static int ActorGoalLease(const GscEntityRef*r,cod1ActorLease_t*l){
 if(memcmp(&lease.entity,r,sizeof(*r)))return 0;
 *l=lease;
 if(cod1ActorGoalBusy&&fault==5)++l->serial;
 return 1;
}
static cod1PlacedGoal_t G_Cod1TrainingPlacedGoal(const GscEntityRef*r,uint64_t serial,const GscNodeRef*n){
 cod1PlacedGoal_t p={0};
 if(cod1ActorGoalBusy&&fault==6)p.status=1;
 return p;
}
static int ActorMapGoalCapture(const cod1ActorLease_t*l,C1MapGoalOwner*o){
 memset(o,0,sizeof(*o));o->tree=1;o->revision=26;
 if(cod1ActorGoalBusy&&fault==7)++o->tree;
 if(cod1ActorGoalBusy&&fault==8)return -1;
 return mode;
}
static cod1NodeGoalSource_t source;
static cod1NodeGoalSource_t read_node(const GscNodeRef*n,int initial){
 cod1NodeGoalSource_t v=source;
 assert(initial==(mode==3));
 ++nodeCount;
 if(cover&&!initial)v.status=0;
 if(cod1ActorGoalBusy&&fault==9)v.receipt++;
 if(cod1ActorGoalBusy&&fault==10)v.yaw++;
 return v;
}
static cod1NodeGoalSource_t G_Cod1NodeSpawnGoalSource(const GscNodeRef*n){return read_node(n,1);}
static cod1NodeGoalSource_t G_Cod1NodePathGoalSource(const GscNodeRef*n){return read_node(n,0);}
static int validate(void*u,const GscNodeRef*n,int now,int*alive,char*e,size_t size,int(*current)(void*),void*c){
 assert(cod1ActorGoalBusy&&now==level.time&&n->index==731);
 if(fault==1&&e&&size)snprintf(e,size,"retired node");
 *alive=fault!=2;
 return fault!=1&&current(c);
}
static int read_origin(void*u,const GscNodeRef*n,const char*field,int now,GscNodeFieldValue*v,char*e,size_t size,int(*current)(void*),void*c){
 assert(cod1ActorGoalBusy&&now==level.time&&!strcmp(field,"origin"));
 ++readCount;
 v->kind=fault==11?0:GSC_NODE_VALUE_VECTOR;
 memcpy(v->vector,source.position,12);
 if(fault==3)v->vector[2]++;
 if(fault==4)cod1ActorGoalCancelled=1;
 if(fault==12)v->vector[1]=NAN;
 if(fault==13)request.entity.generation++;
 if(fault==14)cod1Sentients->rawGoal.position[1]++;
 if(fault==15)cod1Actors->defaults.cell0774++;
 if(fault==16)cod1Sentients->defaults.cell0020++;
 if(fault==17)cod1Actors->nativeData.entity.origin[2]++;
 if(fault==20)cod1Actors->stationaryGoalTick++;
 if(fault==21)cod1Actors->stationaryGoal=0;
 return fault!=18&&current(c);
}
static const GscNodeQueryHost *G_Cod1NodeQueryHost(void){
 static const GscNodeQueryHost nodes={NULL,NULL,validate,read_origin};return &nodes;
}
static int current(void*u){return ++currentCalls&&!(fault==19&&currentCalls==4);}
#define G_Printf(...) ((void)0)
#define ActorSetEntityGoal(...) 0
#define G_Cod1RunnerStep(...) 0
#define TrainingJumperExitNode(...) 0
#define ActorMotionAdoptGoal(...) assert(0)
@METHODS@
static void reset(int n){
 memset(cod1Actors,0,sizeof(cod1Actors));memset(cod1Sentients,0,sizeof(cod1Sentients));
 memset(&request,0,sizeof(request));
 source=(cod1NodeGoalSource_t){UINT64_C(0x100000055),1,{51,23,2},127};
 source.position[1]+=n;
 cod1Actors->defaults.cell0774=49;cod1Actors->rawGoalCell07e4=98;
 cod1Sentients->enemyKnown=1;cod1Sentients->defaults.goalradius=12;
 cod1Sentients->defaults.cell0020=-1.0f;
 request.entity=lease.entity;request.node=(GscNodeRef){770,731,6};
 request.now_ms=level.time=3700+n*50;currentCalls=readCount=nodeCount=fault=0;
}
static int invoke(void){
 char why[120]={0};
 int ok=ActorGoalInvoke(NULL,&request,why,sizeof(why),current,NULL);
 assert(!cod1ActorGoalBusy&&!cod1ActorGoalCancelled);
 if(ok)assert(!why[0]);
 else if(fault==1)assert(!strcmp(why,"retired node"));
 else{
  assert(strstr(why,"actor 21/3 node 731: ")==why);
  if(fault==5||fault==13||fault==19)assert(strstr(why,"actor or request changed"));
  if(fault==7||fault==8)assert(strstr(why,"animation owner changed"));
  if(fault==9||fault==10)assert(strstr(why,"path node changed"));
 }
 return ok;
}
int main(void){
 int count=0,rejected=0;
 {
  char tiny[4]={0,0,0,42};
  reset(0);
  assert(!ActorGoalFailure(&request,NULL,123,"test")&&!ActorGoalFailure(&request,tiny,0,"test"));
  assert(!tiny[0]&&!ActorGoalFailure(&request,tiny,3,"test")&&!strcmp(tiny,"ac")&&tiny[3]==42);
 }
 for(int n=0;n<64;n++)for(mode=1;mode<=3;mode++)for(cover=0;cover<=(mode==3);cover++){
  reset(n);
  assert(invoke()&&nodeCount==2&&readCount==1&&currentCalls==4);
  assert(cod1Actors->goal.assigned&&cod1Actors->goal.assignment==1&&cod1Actors->goal.changed);
  assert(!memcmp(&request.node,&cod1Actors->goal.node,sizeof(request.node)));
  assert(!memcmp(source.position,cod1Actors->goal.position,12)&&!memcmp(source.position,cod1Sentients->rawGoal.position,12));
  assert(cod1Actors->initialGoalAssignment==(mode==3?1:0)&&cod1Actors->goalGraphReceipt==source.receipt);
  assert(cod1Sentients->defaults.cell0020==127&&!cod1Sentients->rawGoal.node0040);
  assert(!cod1Actors->defaults.cell0774&&!cod1Actors->rawGoalCell07e4);
  source.yaw=-96;cod1Actors->defaults.cell0774=65;currentCalls=0;
  assert(invoke()&&cod1Actors->goal.assignment==2&&!cod1Actors->goal.changed);
  assert(cod1Sentients->defaults.cell0020==-96&&cod1Actors->defaults.cell0774==65);
  assert(cod1Actors->initialGoalAssignment==(mode==3?2:0));
  source.receipt++;assert(!invoke()&&cod1Actors->goal.assignment==2);count+=2;
  if(mode==3){
   cod1Actors->spatial.linked=g_entities[lease.entity.slot].r.linked=1;
   request.positional=1;
   assert(invoke()&&cod1Actors->stationaryGoal&&cod1Actors->stationaryGoalTick==level.time);
   assert(cod1Actors->goal.assignment==3&&!cod1Actors->goal.assigned&&!cod1Actors->initialGoalAssignment);
   assert(!cod1Actors->goalGraphReceipt&&!memcmp(request.position,cod1Sentients->rawGoal.position,12));
   request.positional=0;request.now_ms=level.time+=50;
   assert(invoke()&&!cod1Actors->stationaryGoal&&cod1Actors->initialGoalAssignment==4);
   assert(cod1Actors->goal.assignment==4&&cod1Actors->goalGraphReceipt==source.receipt);
   assert(!memcmp(source.position,cod1Sentients->rawGoal.position,12));
  }
  for(int bad=1;bad<=21;bad++){
   reset(n);fault=bad;
   if(bad==21)cod1Actors->stationaryGoal=1;
   assert(!invoke()&&!cod1Actors->goal.assigned&&!cod1Actors->goal.assignment);
   assert(!cod1Actors->initialGoalAssignment&&!cod1Actors->goalGraphReceipt);
   assert(cod1Sentients->rawGoal.position[0]==0&&cod1Actors->rawGoalCell07e4==98);
   rejected++;
  }
 }
 printf("PASS 128 setgoalnode to stationary position and back, retaining assignment order\n");
 printf("PASS %d GAME node commits and repeat positions, %d failed or changed callbacks rejected\n",count,rejected);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    base = ROOT / "src/game"
    overlay = ROOT / "tools/source-revisions/campaign/src/game"
    rel = "gsc_host/g_cod1_actor_goal.inc"
    source = ((overlay / rel) if (overlay / rel).is_file() else (base / rel)).read_text(encoding="utf-8")
    def get(name):
        start = source.index("static int " + name + "(")
        return source[start:source.index("\n}", start) + 2]
    methods = "\n".join(get(name) for name in (
        "ActorGoalReadPosition", "ActorGoalPositionBound", "ActorGoalPosition", "ActorGoalSetStationary", "ActorGoalFailure", "ActorGoalInvoke"))
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        (Path(work) / "goal.c").write_text(FIXTURE.replace("@METHODS@", methods), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise", *flags,
                        "/I" + str(overlay), "/I" + str(base), "/I" + str(base / "cod1_gsc"), "goal.c", "/Fe:goal.exe"], cwd=work, check=True)
        subprocess.run([str(Path(work) / "goal.exe")], cwd=work, check=True)


if __name__ == "__main__":
    main()
