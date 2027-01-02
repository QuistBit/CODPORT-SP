"""Check GAME UseTurret with controlled leases, observations and scene geometry."""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_bipod_test as common

ENV = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include "bg_cod1_turret_bipod.h"
#include "bg_cod1_turret_pose.h"
#include "bg_cod1_turret_target.h"
enum {COD1_SENTIENT_CAPACITY=2,COD1_ACTOR_CAPACITY=2,COD1_ACTOR_LEASE_PLAYER=2,COD1_ACTOR_LEASE_ACTOR,
      GSC_SPATIAL_GET_EYE,GSC_SPATIAL_RESULT_VECTOR,COD1_SPATIAL_VERSION,COD1_SPATIAL_OK};
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity;uint64_t serial;unsigned actorIndex,sentientIndex,kind;} cod1ActorLease_t;
typedef struct {GscEntityRef requestedGun;int mounted;} cod1ActorTurretMount_t;
typedef struct {uint32_t word[16];} c1per14Row_t;
typedef struct {uint64_t serial;} Cod1ObservationTarget;
typedef struct {cod1ActorTurretMount_t turretMount;struct {c1per14Row_t row[2];} observations;
 Cod1ObservationTarget observationTargets[2];int alive;} cod1ActorRecord_t;
typedef struct {int enemyKnown;GscEntityRef enemy;} cod1SentientRecord_t;
typedef struct {int client;const char *classname;struct {int modelindex;} s;
 struct {float currentOrigin[3],currentAngles[3];} r;} gentity_t;
typedef struct {GscEntityRef owner,actor;int modelIndex;c1ttConfig_t config;c1ttState_t tracking;
 C1TRPlaced placed;float controls[3];} C1TRecord;
typedef struct {int valid,tick;cod1ActorLease_t lease;float origin[3];} C1ActorEyeCache;
typedef struct {int kind,now_ms;GscEntityRef receiver;} GscSpatialNativeRequest;
typedef struct {int kind;float vector[3];} GscSpatialNativeResult;
typedef struct {int version,bytes,passEntity[2];uint32_t contentsMask;float start[3],end[3];} cod1SpatialTraceQuery_t;
static c1mrResource_t cod1TurretModel;
static C1ActorEyeCache cod1ActorEyes[2];
static GscEntityRef actor={11,0,9},gun={11,1,7},target={11,2,8},none={0};
static cod1ActorLease_t self,peer;
static cod1ActorRecord_t cod1Actors[2];
static cod1SentientRecord_t cod1Sentients[2];
static gentity_t g_entities[3];
static int cod1SentientByEntity[3]={1,0,2};
static uint64_t cod1EntityEpoch=11,cod1TurretMountBusyEpoch,cod1TurretResourceEpoch=11;
static struct {int time,framenum;} level;
static C1TRecord weapon;
#define cod1Turrets (&weapon)
typedef struct {int used,gunActive,gunTick;uint64_t treeSerial;
 struct {float phase,currentWeight;} gunNode[3];} C1TARecord;
static C1TARecord cod1TurretAnimations[1];
static struct {int busy;uint64_t serial;} cod1TurretAnimationOperation;
#define TurretGunOnly(...) (abort(),0)
#define TurretAnimationAdvance(...) (abort(),0)
#define TurretGunPose(...) (abort(),0)
static int traces,eyes,calls,change,hit,invalid;
static float endPoint[3];
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int ActorGoalBuffers(const void*a,size_t n,void*b,size_t m,void*c,size_t k){return a&&b&&a!=b;}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){return r&&r->epoch==11&&r->slot<3&&r->generation;}
static int TurretMountLease(const GscEntityRef*r,cod1ActorLease_t*out){
 if(!ActorRefEqual(r,&self.entity))return 0;*out=self;return 1;
}
static C1TRecord *TurretFind(const GscEntityRef*r){return ActorRefEqual(r,&weapon.owner)?&weapon:NULL;}
static int TurretBodyClass(const C1TRecord*r,const char*name){return !strcmp(name,"misc_mg42");}
static int TurretMountOwnerCurrent(C1TRecord*r,int t,GscEntityRef*out){
 if(!r||!r->actor.epoch||t!=level.time)return 0;*out=r->actor;return 1;
}
static int ActorPerceptionMemberLease(const cod1SentientRecord_t*r,cod1ActorLease_t*out){
 if(r!=cod1Sentients+1)return 0;*out=peer;return 1;
}
static int ActorVisibilityBinding(const cod1ActorRecord_t*a,const cod1ActorLease_t*t){
 return a->observationTargets[t->sentientIndex].serial==t->serial;
}
static int32_t ActorThreatSigned(uint32_t w){return (int32_t)w;}
static int ActorMapReacquireEye(const cod1ActorLease_t*t,float*out){memcpy(out,endPoint,12);return !invalid;}
static int detached,fallingReads;
static int ActorMapDeathSightLease(const GscEntityRef*e,cod1ActorLease_t*l){
 if(detached||cod1Actors[1].alive||!ActorRefEqual(e,&target))return 0;
 *l=peer;if(change==18)++l->serial;return 1;
}
static int TurretUseEyeReceiver(const GscSpatialNativeRequest*,int,int(*)(void*),void*,cod1ActorLease_t*);
static int ActorEyeInvoke(void*u,const GscSpatialNativeRequest*q,GscSpatialNativeResult*v,
 char*e,size_t n,int(*f)(void*),void*c){
 C1ActorEyeCache *cache=cod1ActorEyes+1;
 assert(q->kind==GSC_SPATIAL_GET_EYE&&q->now_ms==level.time&&ActorRefEqual(&q->receiver,&target)&&f(c));
 if(!cod1Actors[1].alive){
  GscSpatialNativeRequest copy=*q;cod1ActorLease_t checked;
  assert(TurretUseEyeReceiver(q,level.time,f,c,&checked)&&!memcmp(&checked,&peer,sizeof(peer)));
  assert(!TurretUseEyeReceiver(&copy,level.time,f,c,&checked));
  assert(!TurretUseEyeReceiver(q,level.time+1,f,c,&checked));
  assert(!TurretUseEyeReceiver(q,level.time,NULL,c,&checked));
  assert(!TurretUseEyeReceiver(q,level.time,f,NULL,&checked));
  fallingReads++;
  if(change==17)detached=1;
 }else{
  cod1ActorLease_t checked;
  assert(!TurretUseEyeReceiver(q,level.time,f,c,&checked));
 }
 eyes++;if(invalid)return 0;
 v->kind=GSC_SPATIAL_RESULT_VECTOR;memcpy(v->vector,endPoint,12);
 cache->valid=1;cache->tick=level.time;cache->lease=peer;memcpy(cache->origin,endPoint,12);
 return f(c);
}
static int trap_Cod1SpatialPointSight(cod1SpatialTraceQuery_t*q,int previous,int*out){
 assert(!previous&&q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
 assert(q->passEntity[0]==0&&q->passEntity[1]==2&&q->contentsMask==0x801003u);
 assert(q->start[0]==34&&q->start[1]==0&&q->start[2]==16&&!memcmp(q->end,endPoint,12));
 traces++;*out=hit;
 switch(change){
  case 1:q->end[0]++;break;
  case 2:level.framenum++;break;
  case 3:weapon.tracking.flags^=1;break;
  case 4:peer.serial++;break;
  case 5:endPoint[2]++;cod1ActorEyes[1].origin[2]++;break;
  case 6:weapon.modelIndex++;break;
  case 7:g_entities[0].r.currentOrigin[1]++;break;
  case 8:g_entities[1].r.currentAngles[0]++;break;
  case 9:g_entities[2].r.currentOrigin[2]++;break;
  case 10:cod1Actors->observations.row[1].word[6]++;break;
  case 11:return -1;
  case 12:*out=-2;break;
  case 13:weapon.actor=target;break;
  case 14:cod1Sentients->enemy=none;break;
  case 19:detached=1;break;
  case 20:cod1Actors[1].alive=1;break;
 }
 return COD1_SPATIAL_OK;
}
"""

CHECK = r"""
static int current(void*u){
 calls++;
 if(change==15&&calls==1)self.serial++;
 return change!=16;
}
static void setup(int player,float x,int visible){
 uint32_t*w;
 memset(g_entities,0,sizeof(g_entities));memset(cod1Actors,0,sizeof(cod1Actors));
 memset(cod1ActorEyes,0,sizeof(cod1ActorEyes));memset(&weapon,0,sizeof(weapon));
 traces=eyes=calls=change=invalid=hit=0;
 detached=fallingReads=0;cod1Actors[0].alive=cod1Actors[1].alive=1;
 self=(cod1ActorLease_t){actor,19,0,0,COD1_ACTOR_LEASE_ACTOR};
 peer=(cod1ActorLease_t){target,20,1,1,player?COD1_ACTOR_LEASE_PLAYER:COD1_ACTOR_LEASE_ACTOR};
 cod1Sentients[0]=(cod1SentientRecord_t){1,target};cod1Actors->observationTargets[1].serial=20;
 level.time=6000;level.framenum=3;
 g_entities[1].s.modelindex=17;g_entities[1].classname="misc_mg42";
 g_entities[2].r.currentOrigin[0]=x;endPoint[0]=x;endPoint[1]=0;endPoint[2]=30;
 w=cod1Actors->observations.row[1].word;
 w[0]=visible;w[6]=5999;memcpy(w+8,&x,4);
 weapon.owner=gun;weapon.modelIndex=17;weapon.tracking.flags=3;
 weapon.config=(c1ttConfig_t){-45,45,-45,45,20,20};
 weapon.placed.rangeSquared=4096*4096;strcpy(weapon.placed.weapon.script,"mg42/stand");
 cod1Actors->turretMount.requestedGun=target;
}
static void run(int wanted,int expectedTraces){
 int result=92;
 int ok=G_Cod1TurretMountRequest(&actor,&gun,level.time,current,NULL,&result);
 if(ok!=(wanted>=0)||traces!=expectedTraces||result!=(ok?wanted:92)){
  fprintf(stderr,"use %d wanted=%d ok=%d result=%d calls=%d traces=%d expected=%d\n",change,wanted,ok,result,calls,traces,expectedTraces);abort();
 }
 assert(!cod1TurretMountBusyEpoch&&ActorRefEqual(&cod1Actors->turretMount.requestedGun,wanted<0?&target:wanted?&gun:&none));
}
static void aim(void){
 float start[3]={0},eye[3]={100,0,30},base[3]={100,0,-12},goal[3],pitchYaw[2];
 c1ttConfig_t cfg={-45,45,-45,45,60,60};
 for(int s=0;s<3;s++){
  assert(C1TT_SentientAim(&cfg,s,start,base,eye,start,goal,pitchYaw)==1&&goal[2]==(s==1?30:-10));
  assert((pitchYaw[0]<0)==(s==1));
 }
 cfg.minPitch=-1;cfg.maxPitch=1;
 assert(C1TT_SentientAim(&cfg,0,start,base,eye,start,goal,pitchYaw)==1&&!goal[2]&&!pitchYaw[0]);
 base[2]=11;goal[2]=19;
 assert(!C1TT_SentientAim(&cfg,1,start,base,eye,start,goal,pitchYaw)&&goal[2]==19);
 base[2]=-2;
 assert(C1TT_SentientAim(&cfg,1,start,base,eye,start,goal,pitchYaw)==1&&!goal[2]);
 assert(C1TT_UseStart(eye,eye,goal)&&!memcmp(goal,eye,12));
}
int main(void){
 static const char*names[]={"tag_origin","tag_pivot","tag_aim","tag_aim_animated","tag_flash","tag_weapon"};
 cod1TurretModel.skeleton.boneCount=13;cod1TurretModel.skeleton.rootCount=1;
 for(int i=0;i<13;i++){
  cod1TurretModel.skeleton.parent[i]=i?0:-1;
  cod1TurretModel.skeleton.local[i].q[3]=1;
  if(i<6)strcpy(cod1TurretModel.skeleton.boneName[i],names[i]);
  else snprintf(cod1TurretModel.skeleton.boneName[i],sizeof(cod1TurretModel.skeleton.boneName[i]),"joint_%d",i);
 }
 cod1TurretModel.skeleton.local[2].p[2]=16;cod1TurretModel.skeleton.local[5].p[0]=4;
 aim();
 /* A gunner can request the MG again while the soldier hit by its
  * last burst is still falling. Test both direct and obstructed aim. */
 setup(0,90,1);cod1Actors[1].alive=0;run(1,0);assert(fallingReads==1);
 setup(0,-90,1);cod1Actors[1].alive=0;run(0,1);assert(fallingReads==1);
 setup(0,-90,1);cod1Actors[1].alive=0;hit=31;run(1,1);assert(fallingReads==1);
 setup(0,-90,1);cod1Actors[1].alive=0;detached=1;run(-1,0);
 for(int m=1;m<=20;m++){
  setup(0,-90,1);cod1Actors[1].alive=0;change=m;run(-1,m<=14||m>=19);
 }
 for(int p=0;p<2;p++){
  setup(p,90,1);cod1Sentients->enemy=none;run(1,0);assert(!eyes);
  setup(p,90,1);weapon.actor=target;run(0,0);
  setup(p,90,1);weapon.actor=actor;cod1Actors->turretMount.requestedGun=gun;
  cod1Actors->turretMount.mounted=1;run(1,0);
  cod1TurretModel.skeleton.boneName[12][0]=0;
  setup(p,90,1);run(-1,0);assert(!eyes);
  strcpy(cod1TurretModel.skeleton.boneName[12],"joint_12");
  setup(p,90,1);run(1,0);assert(eyes==!p);
  setup(p,90,0);run(1,0);assert(!eyes);
  setup(p,-90,0);run(0,1);assert(eyes==!p);
  setup(p,-90,1);hit=-1;run(1,1);
  setup(p,-90,1);hit=27;run(1,1);
  setup(p,-90,1);invalid=1;run(-1,0);
  setup(p,-256,0);weapon.tracking.flags=1;run(1,0);
  setup(p,-255,0);weapon.tracking.flags=1;run(0,1);
  setup(p,-256,0);run(0,1);
  setup(p,-90,0);cod1Actors->observations.row[1].word[6]=1000;run(1,0);
  setup(p,-90,0);cod1Actors->observations.row[1].word[6]=1001;run(0,1);
  setup(p,-90,0);weapon.placed.rangeSquared=8100;run(1,0);
  setup(p,-90,0);weapon.placed.rangeSquared=8101;run(0,1);
  setup(p,-90,0);g_entities[2].r.currentOrigin[1]=64;run(1,0);
  setup(p,-90,0);g_entities[2].r.currentOrigin[1]=63;run(0,1);
  for(int m=1;m<=16;m++){setup(p,-90,1);change=m;run(-1,m<=14);}
 }
 puts("PASS GAME useTurret, both enemy kinds, pitch priority, range/age/memory, controlled tags, 2 incomplete skeletons and 32 atomic fence refusals");
 return 0;
}
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    path = common.ROOT / "src/game/gsc_host/g_cod1_turret_use.inc"
    with tempfile.TemporaryDirectory() as work:
        program = ENV + path.read_text(encoding="utf-8") + CHECK
        subprocess.run([common.build(Path(work), args.asan, program)], check=True)
