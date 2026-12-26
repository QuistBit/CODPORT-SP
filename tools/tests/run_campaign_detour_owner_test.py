"""Exercise the GAME path selector with a client Sentient, including callback changes."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <math.h>
#define ENTITYNUM_WORLD 1022
#include "bg_cod1_actor_detour14.h"
#include "bg_cod1_actor_gait14.h"
#include "bg_cod1_actor_stop14.h"

enum {COD1_ACTOR_LEASE_PLAYER=1,COD1_ACTOR_LEASE_ACTOR=2,COD1_ACTOR_CAPACITY=32,
      COD1_SENTIENT_CAPACITY=36,COD1_SPATIAL_ACTOR_CONTENTS=0x2000000};
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {uint64_t serial;GscEntityRef owner;} Cod1ObservationTarget;
typedef struct {unsigned kind;uint64_t serial;GscEntityRef entity;unsigned sentientIndex,actorIndex;} cod1ActorLease_t;
typedef struct {cod1ActorLease_t lease;unsigned contents;int linked;} cod1ActorPathView_t;
typedef struct {
 int activation,enemyKnown;
 GscEntityRef enemy;
 struct {int team;float goalradius;} defaults;
 struct {float position[3];} rawGoal;
} cod1SentientRecord_t;
typedef struct {
 uint64_t serial,goalGraphReceipt,pathGraphReceipt;
 GscEntityRef owner;
 Cod1ObservationTarget avoidance778,avoidance77c;
 struct {int active;} combat;
 int alive,positionPostinit,rawGoalCell078f;
 unsigned sentientIndex;
 struct {int currentStack[2];} turretMount;
 struct {struct {unsigned nativeServerFlags;}entity;} nativeData;
 struct {int timer28,currentSource,initTask;} scriptedController;
 struct {uint64_t assignment;struct {unsigned index;}node;} goal;
 struct {uint64_t goal,frame;int source,category,kind,timeout,singleWait;cod1ActorLease_t contact;} mapPath;
 struct {
  unsigned char pathWords[C1PF_BYTES];int cell0774,lifeWords[64];
  struct {int cell025c,cell0120;float interval,personalspace,walkdist;} allocation;
 } defaults;
} cod1ActorRecord_t;
typedef struct {float currentOrigin[3],mins[3],maxs[3];int linked;} entityShared_t;
typedef struct {entityShared_t r;struct {struct {float trBase[3];}pos;}s;int *client,inuse;} gentity_t;
typedef struct {
 struct {struct {struct {cod1ActorLease_t lease;}owner;}clock;
  struct {struct {struct {int program;}bank;}binding;}request;}frame;
 cod1ActorRecord_t actor;cod1SentientRecord_t sentient;
 int firstInit,returned,interrupt,cover;
} C1MapPathOperation;
static int client,other,connected,goal,policy,fail,legs,stopped,current;
static struct {int integer;}g_debugMove;
static struct {int *clients,time;} level;
static gentity_t g_entities[82];
static cod1SentientRecord_t cod1Sentients[COD1_SENTIENT_CAPACITY];
static cod1ActorRecord_t cod1Actors[COD1_ACTOR_CAPACITY];
static cod1ActorLease_t owner={2,11,{7,80,2},0,0},player={1,17,{7,0,9},6,~0u};
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){
 return a->slot==b->slot&&a->epoch==b->epoch&&a->generation==b->generation;
}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 return !memcmp(l,l->kind==1?&player:&owner,sizeof(*l));
}
static int G_Cod1PlayerLifetimeOwnsSentient(const GscEntityRef*r,uint64_t serial){
 return connected&&serial==17&&ActorRefEqual(r,&player.entity);
}
static int SentientLeaseForEntity(const GscEntityRef*r,cod1ActorLease_t*l){
 if(!ActorRefEqual(r,&player.entity))return 0;
 *l=player;return 1;
}
static int ActorPerceptionMemberLease(const cod1SentientRecord_t*t,cod1ActorLease_t*l){
 if(t!=cod1Sentients&&t!=cod1Sentients+6)return 0;
 *l=t==cod1Sentients?owner:player;return 1;
}
static int ActorMapPathPlanning(C1MapPathOperation*c){
 return current&&!memcmp(cod1Actors,&c->actor,sizeof(c->actor))&&
        !memcmp(cod1Sentients,&c->sentient,sizeof(c->sentient));
}
static int ActorMapStopScan(const cod1ActorLease_t*l,int now,cod1ActorLease_t*peer){
 assert(!peer&&ActorLeaseValid(l)&&level.time==now);stopped++;return 1;
}
#define ActorMapStopClear(l,n) ActorMapStopScan(l,n,NULL)
#define ActorMapPathOwner(c) (current)
#define ActorMapRouteGoal(l,a) (goal)
#define ActorMapNewController(a,l,p) ((p)==3)
#define ActorMapDeathSource(a) 0
#define ActorMapContactPeer(l,p) 0
#define ActorMapCombatGait(...) 0
#define ActorGoalLease(...) 0
#define ActorBspLinkedOwner(...) 0
#define G_Printf(...) ((void)0)
static int G_Cod1ActorPathRead(const GscEntityRef*r,cod1ActorPathView_t*p){
 assert(0&&"no actor path for a player");return 0;
}
static int ActorMapDetourProbe(void*ctx,const float*a,const float*b,const float*lo,
 const float*hi,int probe,int*hit){
 assert(0&&"a player has no separate actor probe");return 0;
}
@GAME@
static int ActorMapDetourTrace(void*ctx,int cap,const float*a,const float*b,const float*lo,
 const float*hi,int pass,uint32_t mask,c1mmp14Trace_t*t){
 assert(cap==1&&lo[0]==-15&&lo[2]==18&&hi[2]==72);
 assert((pass==80&&mask==0x2824015)||(pass==2047&&mask==0x2820011));
 memset(t,0,sizeof(*t));memcpy(t->end,b,12);t->fraction=1;
 if(a[2]!=b[2]){
  assert(a[2]-b[2]==72);t->fraction=.25f;t->normal[2]=1;t->end[2]=a[2]-18;return 1;
 }
 if(!(policy&(1<<legs))){t->fraction=0;memcpy(t->end,a,12);}
 if(!legs++)switch(fail){
  case 1:connected=0;break;
  case 2:player.entity.generation++;break;
  case 3:g_entities[0].r.currentOrigin[1]++;break;
  case 4:g_entities[0].s.pos.trBase[0]++;break;
  case 5:g_entities[0].r.maxs[2]++;break;
  case 6:g_entities[0].r.linked=0;break;
  case 7:g_entities[0].client=&other;break;
  case 8:g_entities[80].r.currentOrigin[2]++;break;
  case 9:cod1Sentients[6].defaults.team=1;break;
  case 10:level.time++;break;
  case 11:current=0;break;
  case 12:player.serial++;break;
  case 13:cod1Sentients[0].rawGoal.position[1]++;break;
  case 14:return 0;
 }
 return 1;
}
static C1MapPathOperation op;
static void setup(int cat,float x){
 cod1ActorRecord_t*a=cod1Actors;
 unsigned char*p=a->defaults.pathWords;
 float d=4,velocity=80;
 memset(a,0,sizeof(*a));memset(g_entities,0,sizeof(g_entities));memset(&op,0,sizeof(op));
 memset(cod1Sentients,0,sizeof(cod1Sentients));
 for(int i=1;i<COD1_SENTIENT_CAPACITY;i++)cod1Sentients[i].activation=-1;
 cod1Sentients[6].activation=0;cod1Sentients[0].defaults.team=cod1Sentients[6].defaults.team=2;
 cod1Sentients[0].defaults.goalradius=64;cod1Sentients[0].rawGoal.position[0]=320;
 player.entity.generation=9;player.serial=17;
 level.time=37500;level.clients=g_entities[0].client=&client;
 g_entities[0].inuse=g_entities[0].r.linked=1;
 g_entities[0].r.currentOrigin[0]=g_entities[0].s.pos.trBase[0]=x;
 a->serial=owner.serial;a->owner=owner.entity;a->goal.assignment=a->alive=a->positionPostinit=1;
 a->goalGraphReceipt=a->pathGraphReceipt=9;
 a->defaults.allocation.cell025c=cat;a->defaults.allocation.interval=96;
 a->defaults.allocation.personalspace=40;a->defaults.allocation.walkdist=112;
 a->defaults.lifeWords[(0x2d0-0x26c)/4]=0x02820011;
 memcpy(a->defaults.lifeWords+(0x298-0x26c)/4,&d,4);
 memcpy(a->defaults.lifeWords+(0x278-0x26c)/4,&velocity,4);
 a->scriptedController.timer28=500;a->scriptedController.initTask=op.firstInit=1;
 op.frame.clock.owner.lease=owner;op.frame.request.binding.bank.program=3;
 connected=goal=current=1;legs=stopped=fail=0;policy=-1;
 for(int i=0;i<2;++i){
  C1PFSetFloat(p,28*i,(float)(320-160*i));C1PFSetFloat(p,28*i+12,1);C1PFSetFloat(p,28*i+20,160);
 }
 C1PFSetShort(p,0x380,3);C1PFSetShort(p,0x382,3);C1PFSetShort(p,0x388,1);
 C1PFSetShort(p,0x38a,2047);C1PFSetFloat(p,0x38c,320);
 C1PFSetFloat(p,0x398,1);C1PFSetFloat(p,0x3a4,1);C1PFSetFloat(p,0x3ac,140);
 C1PFSetFloat(p,0x3b0,400);C1PFSetFloat(p,0x3b4,20);C1PFSetFloat(p,0x3c4,160);
}
static int choose(void){
 return ActorMapChoosePath(&op,&owner,cod1Actors,level.time,75);
}
int main(void){
 cod1ActorRecord_t*a=cod1Actors,before;
 unsigned char*p=a->defaults.pathWords;
 for(int cat=0;cat<=7;cat=cat?cat+6:1){
  setup(cat,63);
  assert(choose()&&legs>0&&C1PFShort(p,0x38a)==0&&a->defaults.cell0774==38500);
  assert(a->mapPath.frame==75&&a->mapPath.goal==1&&!a->avoidance778.serial);
  assert(stopped==(cat!=1)&&a->mapPath.category==(cat==1?1:7));
  if(cat!=1)assert(ActorMapTravelStop(a,37500));
  for(int i=1;i<=16;i++){
   setup(cat,63);fail=i;
   if(i==15)goal=0;
   if(i==16)a->pathGraphReceipt++;
   before=*a;
   assert(!choose()&&!memcmp(&before,a,sizeof(before))&&!stopped);
   assert((legs>0)==(i<=14));
  }
  setup(cat,34);policy=0;
  assert(choose()&&legs&&stopped==1&&a->avoidance778.serial==11&&a->avoidance77c.serial==17);
  assert(ActorMapTravelStop(a,37500)&&ActorMapTravelStop(a,37999)&&!ActorMapTravelStop(a,38000));
  assert(C1PFShort(p,0x38a)==0&&a->mapPath.timeout==38000);
  a->defaults.allocation.cell025c=7;level.time=37950;
  assert(choose()&&ActorMapYieldState(a)==1&&a->mapPath.timeout==38000);
  g_entities[0].r.currentOrigin[0]=g_entities[0].s.pos.trBase[0]=512;level.time=38000;
  assert(choose()&&!ActorMapYieldState(a)&&C1PFShort(p,0x38a)==2047);
 }
 puts("PASS GAME client detour, first selection, travel, STOP, paired delay, release and 48 failed publications");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    folder = ROOT / "src/game/gsc_host"
    motion, detour, route = [
        (folder / f"g_cod1_actor_{name}.inc").read_text(encoding="utf-8")
        for name in ("path_step", "detour", "map_route")
    ]
    start = motion.index("static int ActorMapPlayerObstacle(")
    game = (
        motion[start:motion.index("static int ActorMapMovementState(", start)]
        + detour[detour.index("typedef struct {"):detour.index("static int ActorMapDetourProbe(")]
        + detour[detour.index("static int ActorMapDetourTrace("):]
        + route[route.index("static int ActorMapChoosePath("):route.index("extern uint64_t G_Cod1PositionGoalGraph(")]
    )
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "owner.c").write_text(FIXTURE.replace("@GAME@", game), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        *flags, "owner.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "owner.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
