"""Check the placed turret's due turn with the installed bipod skeleton and a controlled world."""
import argparse
from hashlib import sha256
from pathlib import Path
import struct
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "src/game"
OVERLAY = ROOT / "tools/source-revisions/campaign/src/game"

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <limits.h>
#include <fcntl.h>
#include <io.h>
#include "bg_cod1_turret_bipod.h"
#include "bg_cod1_turret_pose.h"
#include "bg_cod1_turret_target.h"
#include "bg_cod1_turret_initial_pose14.h"
#include "../qcommon/cod1_actor_perception14.h"
#define Q_stricmp _stricmp
enum { ET_GENERAL=1, ENTITYNUM_WORLD=6, COD1_ACTOR_LEASE_PLAYER=2, COD1_SPATIAL_VERSION=4, COD1_SPATIAL_OK=7, ENTITYNUM_NONE=1023 };
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {uint64_t serial;GscEntityRef owner;} Cod1ObservationTarget;
@RECORD@
typedef struct { int gunActive,gunTick; } C1TARecord;
typedef struct { int inuse;const char *classname;struct {int eType,loopSound;} s;
 struct {float currentOrigin[3],currentAngles[3];}r; } gentity_t;
typedef struct {unsigned version,bytes,contentsMask;int passEntity[2];float start[3],end[3],mins[3],maxs[3];}cod1SpatialTraceQuery_t;
typedef struct { float fraction; } trace_t;
static struct { int previousTime,time,framenum,spawning,restarted; }level;
static uint64_t cod1EntityEpoch,cod1TurretResourceEpoch,cod1GenericMapPeer,cod1TurretFrameBusyEpoch;
typedef struct {uint64_t program;}cod1ActorBankOwner_t;
static cod1ActorBankOwner_t cod1GenericMapOwner;
static struct {int busy;}cod1TurretAnimationOperation;
static int cod1EntityReady,cod1TurretBusy,selected,draws,blocked,mode,prepared;
static GscEntityRef owner;
static C1TRecord cod1Turrets[1];
static C1TARecord cod1TurretAnimations[1];
static c1mrResource_t cod1TurretModel,loaded;
static gentity_t g_entities[ENTITYNUM_WORLD];
#define TEST_GUN (*cod1Turrets)
#define ent (g_entities[2])
static C1TI14Plan expected;
static int TurretMapGunSelected(void){return selected;}
static C1TRecord*TurretFind(const GscEntityRef*ref){
 return TEST_GUN.used&&!memcmp(&owner,ref,sizeof(owner))&&!memcmp(&TEST_GUN.owner,ref,sizeof(owner))?&TEST_GUN:NULL;
}
static int G_Cod1EntityCapture(gentity_t*g,GscEntityRef*e){
 assert(g==&ent);*e=owner;return g->inuse;
}
static int G_Cod1TurretNavigationMask(const GscEntityRef*r,unsigned*m){
 assert(!cod1TurretFrameBusyEpoch);
 *m=0x200004;return mode!=15&&TurretFind(r)!=NULL;
}
static int TurretPrepare(C1TRecord*r,int now){
 assert(r==&TEST_GUN&&now==level.time&&cod1TurretFrameBusyEpoch==41);
 assert(r->handler==12&&r->due==now+50);
 ++prepared;
 if(mode==16)return 0;
 r->poseTick=now;
 if(!C1TP_StaticResource(&cod1TurretModel,r->controls,&r->pose))return 0;
 if(!C1TP_WorldFlash(&r->pose,ent.r.currentOrigin,ent.r.currentAngles,&r->flash))return 0;
 if(mode==17||mode==18||mode==19){
  for(int j=0;j<13;j++){
   char*n=cod1TurretModel.skeleton.boneName[j];
   if(mode==17&&!strcmp(n,"tag_aim"))*n=0;
   if(mode==18&&!strcmp(n,"tag_butt"))*n=0;
   if(mode==19&&!strcmp(n,"tag_pivot"))strcpy(n,"tag_butt");
  }
 }
 return 1;
}
static int trap_Cod1SpatialPointTrace(cod1SpatialTraceQuery_t*q,trace_t*out){
 int i=draws++;
 float nil[3]={0};
 assert(cod1TurretFrameBusyEpoch==41&&i<=30&&TEST_GUN.due==level.time+50&&TEST_GUN.handler==12);
 assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q)&&q->contentsMask==0x11);
 assert(q->passEntity[0]==2&&q->passEntity[1]==ENTITYNUM_NONE&&!memcmp(q->mins,nil,12)&&!memcmp(q->maxs,nil,12));
 assert(!memcmp(q->start,expected.start,12)&&!memcmp(q->end,expected.end[i],12));
 out->fraction=i==blocked?0.999f:1;
 if(i==3)switch(mode){
  case 1:return -1;
  case 2:out->fraction=-1;break;
  case 3:out->fraction=2;break;
  case 4:memset(out,0xff,sizeof(*out));break;
  case 5:q->contentsMask=0;break;
  case 6:owner.generation++;break;
  case 7:cod1GenericMapPeer++;break;
  case 8:cod1GenericMapOwner.program++;break;
  case 9:cod1TurretAnimations->gunTick++;break;
  case 10:level.framenum++;break;
  case 11:level.restarted=1;break;
  case 12:TEST_GUN.pose.p[0][2]++;break;
  case 13:ent.r.currentOrigin[1]++;break;
  case 14:cod1EntityEpoch++;break;
 }
 return COD1_SPATIAL_OK;
}
static unsigned cod1SentientByEntity[ENTITYNUM_WORLD];
static int notes,sound;
static GscEntityRef pointOwner,otherOwner;
static int G_Cod1EntitySameAllocation(const GscEntityRef*e){
 if(!e->slot&&e->generation==9&&e->epoch==41)return 1;
 return !memcmp(e,&pointOwner,sizeof(*e))||!memcmp(e,&otherOwner,sizeof(*e))||!memcmp(e,&owner,sizeof(*e));
}
#define C1T_CAPACITY 1
#define VectorCopy(a,b) memcpy(b,a,12)
enum {C1TS_EVENT_STOP=2};
@SHOT_TYPES@
static uint64_t cod1TurretShotEpoch=41,cod1TurretShotBusyEpoch;
static const GscEntityRef effect={41,0,9};
static int links;
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static gentity_t*TurretShotAllocate(const float*start,GscEntityRef*out){
 assert(!memcmp(start,ent.r.currentOrigin,12));*out=effect;return g_entities;
}
static void TurretShotPacket(gentity_t*e,const C1TSRecord*s,int now,unsigned kind,const float*p,const float*f,const float*u){
 assert(!s->loopRemaining&&kind==C1TS_EVENT_STOP&&now==level.time&&e==g_entities);
 ++sound;
}
static void TurretShotDrop(const GscEntityRef*e){assert(0);}
static void trap_LinkEntity(gentity_t*e){assert(e==g_entities&&sound==1);++links;}
@SHOT_TURNS@
typedef struct {GscEntityRef entity;int serial,actorIndex,kind,sentientIndex;}cod1ActorLease_t;
static cod1ActorLease_t opponent,other;
static struct {int ignoreMe30;} cod1Sentients[C1PER14_SLOTS];
static c1per14ScanCell_t pool[C1PER14_SLOTS];
static int sightings,coverage,obstruction,reads;
static int ActorPerceptionPoolRead(c1per14ScanCell_t*out){
 ++reads;memcpy(out,pool,sizeof(pool));return mode!=31;
}
static int ActorPerceptionMemberLease(const void*p,cod1ActorLease_t*out){
 if(p==cod1Sentients+opponent.sentientIndex)*out=opponent;
 else if(p==cod1Sentients+other.sentientIndex)*out=other;
 else abort();
 return mode!=32&&G_Cod1EntitySameAllocation(&out->entity);
}
static int G_Cod1VehicleDriverCovered(const GscEntityRef*e){
 assert(ActorRefEqual(e,&opponent.entity)&&opponent.kind==2);
 return coverage;
}
static int ActorLeaseValid(const cod1ActorLease_t*l){return G_Cod1EntitySameAllocation(&l->entity)&&(!memcmp(l,&opponent,sizeof(*l))||!memcmp(l,&other,sizeof(*l)));}
static int SentientLeaseForEntity(const GscEntityRef*e,cod1ActorLease_t*l){
 if(ActorRefEqual(e,&other.entity)){*l=other;return 1;}
 if(!ActorRefEqual(e,&opponent.entity))return 0;
 *l=opponent;return 1;
}
static int TurretTargetEye(const cod1ActorLease_t*l,int n,int(*fn)(void*),void*c,float*eye){
 assert(n==level.time&&ActorLeaseValid(l)&&fn(c));
 memcpy(eye,g_entities[l->entity.slot].r.currentOrigin,12);eye[2]+=45;
 if(mode==23)opponent.serial++;
 if(mode==24)g_entities[l->entity.slot].r.currentOrigin[1]++;
 return mode!=25;
}
static int TurretTargetEyeCurrent(const cod1ActorLease_t*l,int n,const float*eye){
 assert(n==level.time&&ActorLeaseValid(l));
 return mode!=26&&eye[2]==g_entities[l->entity.slot].r.currentOrigin[2]+45;
}
static int G_Cod1GscPlacedGunEvent(const cod1ActorBankOwner_t*b,const GscEntityRef*gun,int now,int release){
 assert(b==&cod1GenericMapOwner&&b->program==271&&level.time==now&&!release);
 assert(!memcmp(gun,&owner,sizeof(*gun))&&cod1TurretFrameBusyEpoch==41);
 ++notes;
 if(mode==21)++owner.generation;
 return mode!=22;
}
static int trap_Cod1SpatialPointSight(cod1SpatialTraceQuery_t*q,int seed,int*out){
 int slot=q->passEntity[1];
 assert((slot==1||slot==3)&&q->passEntity[0]==2&&!seed);
 assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q)&&q->contentsMask==0x801003);
 assert(!memcmp(q->start,TEST_GUN.flash.position,12)&&!memcmp(q->end,g_entities[slot].r.currentOrigin,8));
 assert(q->end[2]==g_entities[slot].r.currentOrigin[2]+(cod1SentientByEntity[slot]?45:0));
 ++sightings;*out=obstruction;
 if(mode==33)++pointOwner.generation;
 if(mode==34)++opponent.serial;
 if(mode==35)++TEST_GUN.team;
 if(mode==36)++q->passEntity[0];
 if(mode==37)++g_entities[slot].r.currentOrigin[2];
 if(mode==38)++coverage;
 if(mode==39)*out=-2;
 if(mode==40)cod1SentientByEntity[slot]=0;
 return mode==41?0:COD1_SPATIAL_OK;
}
#include "gsc_host/g_cod1_turret_map_think.inc"
static void init(int stop,int test,float pitch,float yaw){
 mode=test;blocked=stop;draws=prepared=0;
 cod1TurretModel=loaded;
 cod1GenericMapOwner.program=271;cod1GenericMapPeer=4;
 cod1EntityEpoch=cod1TurretResourceEpoch=41;selected=cod1EntityReady=1;
 level.time=1100;level.previousTime=1050;level.framenum=7;level.restarted=0;
 ent.inuse=1;ent.classname="misc_mg42";ent.s.eType=ET_GENERAL;
 ent.r.currentOrigin[0]=121;ent.r.currentOrigin[1]=-150;ent.r.currentOrigin[2]=6;
 ent.r.currentAngles[0]=-10;ent.r.currentAngles[1]=yaw;
 memset(&TEST_GUN,0,sizeof(TEST_GUN));TEST_GUN.owner=owner=(GscEntityRef){41,2,7};TEST_GUN.used=1;
 TEST_GUN.handler=13;TEST_GUN.due=1100;TEST_GUN.restPitch=-90;
 TEST_GUN.controls[0]=pitch;TEST_GUN.controls[1]=15;
 c1tpStaticPose_t pose;
 int a=-1,b=-1;
 assert(C1TP_StaticResource(&loaded,TEST_GUN.controls,&pose)&&pose.bones==13);
 for(int i=0;i<13;i++){
  if(!strcmp(loaded.skeleton.boneName[i],"tag_aim"))a=i;
  if(!strcmp(loaded.skeleton.boneName[i],"tag_butt"))b=i;
 }
 assert(a>=0&&b>=0&&C1TI14_Prepare(ent.r.currentOrigin,ent.r.currentAngles,pose.p[a],pose.p[b],&expected));
 assert(memcmp(expected.end[0],expected.end[30],12));
}
static void regular(unsigned flags){
 C1TRecord*r=&TEST_GUN;
 init(-1,0,0,0);
 level.time=1150;level.previousTime=1100;
 r->handler=12;r->due=1150;r->scan78=-1;r->tracking.flags=flags;
 r->tracking.lastTickMs=1000;
 r->tracking.yaw=r->controls[1]=0;
 r->config=(c1ttConfig_t){-45,45,-45,45,120,120};
 r->placed.rangeSquared=1000000;
 ent.r.currentAngles[0]=0;
 pointOwner=(GscEntityRef){41,1,7};
 notes=sound=links=ent.s.loopSound=0;
 memset(cod1TurretShots,0,sizeof(cod1TurretShots));
 cod1TurretShots->used=1;cod1TurretShots->lastFrame=level.time;
 cod1TurretShots->owner=r->owner;cod1TurretShots->loopRemaining=150;
}
static void target(float x,float y,float z){
 C1TRecord*r=&TEST_GUN;
 c1tpStaticPose_t pose;
 c1tpWorldFlash_t flash;
 assert(C1TP_StaticResource(&loaded,r->controls,&pose));
 assert(C1TP_WorldFlash(&pose,ent.r.currentOrigin,ent.r.currentAngles,&flash));
 r->target=pointOwner;
 g_entities[1].r.currentOrigin[0]=flash.position[0]+x;
 g_entities[1].r.currentOrigin[1]=flash.position[1]+y;
 g_entities[1].r.currentOrigin[2]=flash.position[2]+z;
}
static void pointTests(void){
 C1TRecord*r=&TEST_GUN;
 regular(4);
 target(300,0,0);
 assert(G_Cod1TurretPlacedTurn(&ent)&&notes==1&&!sound&&ent.s.loopSound&&r->tracking.trackingState==1);
 assert(r->tracking.targetChangedMs==1150&&(r->tracking.flags&0x40)&&r->tracking.hasTarget);
 assert(!memcmp(g_entities[1].r.currentOrigin,r->tracking.trackedPoint,12));
 assert(G_Cod1TurretPlacedTurn(&ent)&&notes==1&&cod1TurretShots->loopRemaining==100);
 level.time+=50;r->tracking.flags&=~4u;
 assert(G_Cod1TurretPlacedTurn(&ent)&&notes==2&&!r->tracking.trackingState&&r->tracking.hasTarget);
 assert(r->tracking.targetChangedMs==1150&&r->tracking.lastTickMs==level.time);
 level.time+=50;r->tracking.flags|=4;
 ++pointOwner.generation;target(300,0,0);
 assert(G_Cod1TurretPlacedTurn(&ent)&&notes==3&&r->tracking.trackingState==1);
 assert(r->tracking.targetChangedMs==level.time&&(r->tracking.targetIdentity>>32)==8);
 assert(!cod1TurretShots->loopRemaining&&!ent.s.loopSound&&sound==1&&links==1);
 level.time+=50;target(-300,0,0);
 assert(G_Cod1TurretPlacedTurn(&ent)&&notes==3&&r->tracking.trackingState==1);
 assert(!(r->tracking.flags&0x40)&&r->tracking.hasTarget&&r->tracking.targetChangedMs==1250);
 level.time+=50;++pointOwner.generation;
 assert(G_Cod1TurretPlacedTurn(&ent)&&notes==4&&!r->tracking.trackingState&&!r->tracking.hasTarget);
 assert(!r->tracking.targetIdentity&&r->target.generation==8);
 regular(4);target(300,251,0);
 for(int j=0;j<=7;++j){
  assert(G_Cod1TurretPlacedTurn(&ent)&&notes==(j>=5)&&sound==(j>=2)&&links==sound);
  assert(r->tracking.trackingState==(j>=5));
  if(j<5)assert(r->controls[1]==6*(j+1));
  level.time+=50;
 }
 regular(4);target(300,0,0);
 memcpy(g_entities[1].r.currentOrigin,ent.r.currentOrigin,12);g_entities[1].r.currentOrigin[0]+=1000;
 assert(G_Cod1TurretPlacedTurn(&ent)&&!notes&&!r->tracking.hasTarget);
 for(int k=20;k<=22;k++){
  regular(4);target(300,0,0);mode=k;
  if(k==20)cod1TurretShots->owner.generation++;
  assert(!G_Cod1TurretPlacedTurn(&ent)&&!cod1TurretFrameBusyEpoch&&notes==(k!=20));
 }
 for(int bits=0;bits<16;bits++)for(int x=0;x<25;++x)for(int y=0;y<4;++y){
  C1TS14Record old={0},current;
  C1TU14Projection p;
  regular(((bits&7)<<8)|((bits&8)?3:1));
  float a=(float)(x*6-70);
  r->tracking.pitch=r->controls[0]=a;
  r->tracking.yaw=r->controls[1]=(float)(y*13-22);
  r->tracking.pitchCorrection=r->controls[2]=(float)(x%10-4);
  r->tracking.pitchLimit=-12;
  r->restPitch=(float)(-3*x);
  old.inuse=1;old.flags=r->tracking.flags;old.restPitch=r->restPitch;old.pitchLimit=-12;
  assert(C1TU14_Update(&old,r->controls,level.time,&current,&p));
  assert(G_Cod1TurretPlacedTurn(&ent)&&!notes&&!sound&&cod1TurretShots->loopRemaining==100);
  assert(!memcmp(p.controls,r->controls,12)&&r->tracking.flags==(unsigned)current.flags);
 }
 puts("PASS 1600 rest and pitch-limit cases, target switching, angle and range rejection, start/stop edges, late and stale turns");
}
static void sentientTests(void){
 C1TRecord*r=&TEST_GUN;
 c1ttConfig_t cfg={-70,70,-70,70,120,120};
 float muzzle[3]={0},base[3]={400,0,0},eye[3]={400,0,45},axis[3]={0,1,0};
 for(int side=-1;side<=1;side+=2)for(int window=0;window<=4;window++){
  c1ttState_t s={0};
  axis[1]=(float)side;
  for(int j=0;j<=5;j++){
   int elapsed=j*50;
   base[0]=eye[0]=400.f+10*j;
   assert(C1TT_TrackSentient(&cfg,&s,101,300+elapsed,1,50*window,muzzle,base,eye,muzzle,
                              !j?muzzle:NULL,!j?axis:NULL)==1);
   assert(s.targetChangedMs==300&&s.lastTickMs==300+elapsed&&s.targetIdentity==101);
   if(j<window){
    assert((s.flags&8)&&s.trackedPoint[0]==400&&s.trackedPoint[1]==32*side&&!s.trackedPoint[2]);
    assert(!memcmp(s.trackedPoint,s.convergencePoint,12));
   }else{
    assert(s.trackedPoint[0]==base[0]&&s.trackedPoint[1]==0);
    assert(s.trackedPoint[2]==(j?45:2));
   }
  }
  assert(C1TT_TrackSentient(&cfg,&s,102,600,0,250,muzzle,base,eye,muzzle,muzzle,axis)==1);
  assert(!s.trackingState&&s.targetChangedMs==600&&s.trackedPoint[0]==450);
  c1ttState_t saved=s;
  assert(C1TT_TrackSentient(&cfg,&s,103,649,1,250,muzzle,base,eye,muzzle,muzzle,axis)==-1);
  assert(!memcmp(&s,&saved,sizeof(s)));
  assert(C1TT_TrackSentient(&cfg,&s,103,650,1,250,muzzle,base,eye,muzzle,NULL,axis)==-1);
  assert(!memcmp(&s,&saved,sizeof(s)));
 }
 c1ttState_t s={0};
 cfg.minYaw=-1;cfg.maxYaw=1;
 assert(C1TT_TrackSentient(&cfg,&s,101,300,0,150,muzzle,base,eye,muzzle,muzzle,axis)==1);
 assert(s.trackedPoint[1]==0&&s.trackedPoint[2]==2&&(s.flags&8));
 assert(s.yaw>1&&s.yaw<6&&!memcmp(s.trackedPoint,s.convergencePoint,12));
 s.pitch=-2;s.pitchCorrection=6;assert(C1TT_Correct(&s,muzzle,base,eye)&&!s.pitchCorrection);
 s.pitch=-9;s.pitchCorrection=6;assert(C1TT_Correct(&s,muzzle,base,eye)&&s.pitchCorrection>3&&s.pitchCorrection<4);
 s.pitch=5;s.pitchCorrection=-8;assert(C1TT_Correct(&s,muzzle,base,eye)&&s.pitchCorrection< -5&&s.pitchCorrection> -6);
 for(int kind=1;kind<=2;kind++)for(int k=22;k<=26;k++){
  regular(4);target(400,0,0);mode=k>22?k:0;
  opponent=(cod1ActorLease_t){pointOwner,5,0,kind};cod1SentientByEntity[1]=1;
  r->placed.convergenceMs=1500;
  assert(G_Cod1TurretPlacedTurn(&ent)==(k==22)&&notes==(k==22));
  if(k==22){
   assert(r->tracking.trackingState==1&&!(r->tracking.flags&8));
   assert(r->tracking.trackedPoint[2]==g_entities[1].r.currentOrigin[2]+2);
   level.time+=50;
   assert(G_Cod1TurretPlacedTurn(&ent)&&notes==1&&r->tracking.trackedPoint[2]==g_entities[1].r.currentOrigin[2]+45);
   level.time+=50;target(-400,0,0);
   assert(G_Cod1TurretPlacedTurn(&ent)&&notes==2&&!r->tracking.hasTarget&&!r->tracking.trackingState);
  }else assert(!r->tracking.hasTarget);
 }
 cod1SentientByEntity[1]=0;
 puts("PASS 60 convergence ticks, sign, expiry, pitch correction, manual Sentients and changed eye leases");
}
static void autoSetup(int team,int kind){
 regular(2);target(400,0,0);
 TEST_GUN.team=team;TEST_GUN.target=(GscEntityRef){0};
 otherOwner=(GscEntityRef){41,3,5};
 opponent=(cod1ActorLease_t){pointOwner,51,0,kind,6};
 other=(cod1ActorLease_t){otherOwner,72,2,1,35};
 cod1SentientByEntity[1]=7;cod1SentientByEntity[3]=36;
 memcpy(g_entities[3].r.currentOrigin,g_entities[1].r.currentOrigin,12);
 g_entities[3].r.currentOrigin[0]-=80;
 memset(pool,255,sizeof(pool));memset(cod1Sentients,0,sizeof(cod1Sentients));
 pool[6]=(c1per14ScanCell_t){1,2};pool[35]=(c1per14ScanCell_t){0,2};
 sightings=reads=obstruction=coverage=0;
}
static void automaticTests(void){
 C1TRecord*r=&TEST_GUN;
 for(int team=0;team<5;++team)for(int peer=0;peer<5;++peer)for(int kind=1;kind<=2;++kind){
  int match=(team==1?2:team==2?1:0)==peer;
  autoSetup(team,kind);pool[6].team=peer;pool[35].activation=-2;
  assert(G_Cod1TurretPlacedTurn(&ent)&&reads==1&&sightings==match&&notes==match);
  assert(r->scan78==(match?6:-1)&&r->tracking.hasTarget==match);
 }
 for(int closer=-1;closer<=1;++closer){
  autoSetup(1,1);
  assert(G_Cod1TurretPlacedTurn(&ent)&&r->scan78==6&&sightings==1&&notes==1);
  assert((uint32_t)r->tracking.targetIdentity==2);
  level.time+=4000;cod1Sentients[6].ignoreMe30=1;r->placed.rangeSquared=0;obstruction=-1;
  assert(G_Cod1TurretPlacedTurn(&ent)&&r->scan78==6&&sightings==1&&reads==1&&notes==1);
  level.time+=50;cod1Sentients[6].ignoreMe30=0;r->placed.rangeSquared=1000000;obstruction=0;
  /* Exact equality keeps the old member. */
  memcpy(g_entities[1].r.currentOrigin,ent.r.currentOrigin,12);
  g_entities[1].r.currentOrigin[0]+=400;
  memcpy(g_entities[3].r.currentOrigin,g_entities[1].r.currentOrigin,12);
  g_entities[3].r.currentOrigin[0]-=closer;
  assert(G_Cod1TurretPlacedTurn(&ent)&&r->scan78==35&&sightings==3&&reads==2);
  assert((uint32_t)r->tracking.targetIdentity==(closer>0?4u:2u));
  level.time+=4050;
  assert(G_Cod1TurretPlacedTurn(&ent)&&r->scan78==-1&&sightings==4&&reads==3);
 }
 for(int cause=0;cause<7;++cause){
  autoSetup(1,2);
  if(cause==0)cod1Sentients[6].ignoreMe30=1;
  if(cause==1)coverage=1;
  if(cause==2)r->placed.rangeSquared=0;
  if(cause==3)g_entities[1].r.currentOrigin[0]-=900;
  if(cause==4)obstruction=-1;
  if(cause==5)obstruction=37;
  if(cause==6){
   memcpy(g_entities[1].r.currentOrigin,ent.r.currentOrigin,12);
   g_entities[1].r.currentOrigin[0]+=1000;
  }
  assert(G_Cod1TurretPlacedTurn(&ent)&&r->scan78==6&&!notes&&!r->tracking.hasTarget);
  assert(sightings==(cause==4||cause==5));
  level.time+=50;obstruction=0;r->placed.rangeSquared=1000000;pool[6].activation=-1;
  assert(G_Cod1TurretPlacedTurn(&ent)&&r->scan78==35&&notes==1);
 }
 for(int sentient=0;sentient<2;++sentient){
  autoSetup(1,1);pool[35].activation=-1;r->target=pointOwner;
  if(!sentient){pool[6].activation=-2;cod1SentientByEntity[1]=0;}
  else cod1Sentients[6].ignoreMe30=1;
  r->placed.convergenceMs=500;
  assert(G_Cod1TurretPlacedTurn(&ent)&&sightings==1&&r->tracking.hasTarget&&notes==1);
  assert(!!(r->tracking.flags&8)==sentient);
  level.time+=50;++pointOwner.generation;
  assert(G_Cod1TurretPlacedTurn(&ent)&&sightings==1&&!r->tracking.hasTarget&&notes==2);
  assert(r->target.generation==7);
 }
 for(int k=30;k<=43;++k){
  autoSetup(1,2);mode=k;
  if(k==30)coverage=-1;
  if(k==42)r->team=5;
  if(k==43)r->scan78=36;
  assert(!G_Cod1TurretPlacedTurn(&ent)&&!notes&&!r->tracking.hasTarget&&!cod1TurretFrameBusyEpoch);
  assert(r->scan78==(k==43?36:-1));
 }
 memset(cod1SentientByEntity,0,sizeof(cod1SentientByEntity));
 puts("PASS 50 team choices, 4000 ms hold, one-member scans, seats, sight, fallback and 14 stale inputs");
}
static void driveTests(void){
 unsigned count=0;
 uint32_t flags=0;
 float p[3],delta[3]={0,100,0},a[3]={0},last[2]={0,36};
 for(int x=-8;x<=8;++x)for(int y=-8;y<=8;++y)for(int z=-8;z<=8;++z){
  p[0]=(float)x;p[1]=(float)y;p[2]=(float)(z-x);
  int arrived=abs(x)<=6&&abs(y)<=6&&abs(z)<=6;
  assert(C1TU14_Drive(p,&flags,0,0,0,120,120)==arrived);
  if(arrived)assert(!p[0]&&!p[1]&&!p[2]);
  ++count;
 }
 flags=0x200;memset(p,0,sizeof(p));
 assert(!C1TU14_Drive(p,&flags,-7,0,0,120,120)&&p[0]==-6&&p[2]==6);
 assert(C1TU14_Drive(p,&flags,-7,0,0,120,120)==1&&p[0]==-7&&p[2]==7);
 flags=0x300;p[0]=18;p[2]=0;
 assert(C1TU14_Drive(p,&flags,0,0,0,120,120)==1&&!p[0]&&flags==0x200);
 p[1]=354;
 assert(C1TU14_Drive(p,&flags,0,0,0,120,120)==1&&p[1]==360);
 assert(C1TU14_Drive(p,&flags,0,0,0,-1,120)==-1&&p[1]==360);
 assert(!C1TT_MemoryNear(delta,last)&&C1TT_Facing(a,delta)==1);
 last[1]+=1;delta[2]=100000;assert(C1TT_MemoryNear(delta,last)==1);
 a[0]=30;assert(!C1TT_Facing(a,delta));a[0]=-30;assert(C1TT_Facing(a,delta)==1);
 delta[0]=FLT_MAX;assert(C1TT_Facing(a,delta)==-1&&C1TT_MemoryNear(delta,last)==-1);
 printf("PASS %u gunner turn completions, correction-only step, signed boundary, wrapped yaw and memory\n",count);
}
int main(void){
 unsigned char model[4096],parts[8192];
 uint32_t lengths[2];
 _setmode(_fileno(stdin),_O_BINARY);
 assert(fread(lengths,4,2,stdin)==2&&lengths[0]<=sizeof(model)&&lengths[1]<=sizeof(parts));
 assert(fread(model,1,lengths[0],stdin)==lengths[0]&&fread(parts,1,lengths[1],stdin)==lengths[1]);
 assert(C1MR_DecodeResource("mg42_bipod",model,lengths[0],"MG42_bipod1",parts,lengths[1],&loaded));
 int count=0;
 pointTests();sentientTests();automaticTests();driveTests();
 for(int k=-1;k<=30;k++)for(int t=0;t<3;t++)for(int late=0;late<=1;late++){
  init(k,0,t*12.f-20.f,t*123.f);
  ent.classname=t?"misc_mg42":"misc_turret";
  level.time=1099;
  assert(G_Cod1TurretPlacedTurn(&ent)&&!prepared&&!draws&&TEST_GUN.handler==13&&TEST_GUN.due==1100);
  level.time=1100+late*137;
  assert(G_Cod1TurretPlacedTurn(&ent)&&prepared==1&&draws==(k<0?31:k+1)&&!cod1TurretFrameBusyEpoch);
  assert(TEST_GUN.due==level.time+50&&TEST_GUN.handler==12&&TEST_GUN.poseTick==level.time);
  if(k<0)assert(TEST_GUN.restPitch==-90);
  else assert(!memcmp(&TEST_GUN.restPitch,expected.pitch+k,4));
  int before=draws;
  assert(G_Cod1TurretPlacedTurn(&ent)&&prepared==1&&before==draws);
  ++count;
 }
 for(int i=1;i<=19;i++){
  init(3,i,0,180);
  assert(G_Cod1TurretPlacedTurn(&ent)==(i==17||i==18)&&!cod1TurretFrameBusyEpoch);
  assert(TEST_GUN.restPitch==-90&&draws==(i<=14?4:0)&&TEST_GUN.handler==(i==15?13:12)&&TEST_GUN.due==(i==15?1100:1150));
 }
 init(0,0,0,0);
 selected=0;assert(G_Cod1TurretPlacedTurn(&ent)&&!prepared);selected=1;
 TEST_GUN.used=0;assert(G_Cod1TurretPlacedTurn(&ent)&&!prepared);TEST_GUN.used=1;
 TEST_GUN.handler=14;assert(!G_Cod1TurretPlacedTurn(&ent)&&!prepared);
 printf("PASS %d placed MG42 first turns, installed aim/butt, 31 ray stops, missing tags, schedule and 17 refusals\n",count);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Local PK3 with the MG42 bipod model and parts")
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with zipfile.ZipFile(args.archive) as z:
        assets = [z.read(name) for name in ("xmodel/MG42_bipod", "xmodelparts/MG42_bipod1")]
    for item in assets:
        print(sha256(item).hexdigest())
    data = struct.pack("<II", *map(len, assets)) + b"".join(assets)
    host = (OVERLAY / "gsc_host/g_cod1_turret_host.inc").read_text(encoding="utf-8")
    end = host.index("} C1TRecord;") + len("} C1TRecord;")
    record = host[host.rindex("typedef struct {", 0, end):end]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        shots = (OVERLAY / "gsc_host/g_cod1_turret_shot_host.inc").read_text(encoding="utf-8")
        types = shots[shots.index("typedef struct {int used,damage"):shots.index("static c1tsRandom_t")]
        code = CHECK.replace("@RECORD@", record).replace("@SHOT_TYPES@", types)
        code = code.replace("@SHOT_TURNS@", shots[shots.index("static int TurretShotTurns("):])
        (path / "turn.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/I" + str(OVERLAY), "/I" + str(GAME), "turn.c", "/link",
                        "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "turn.exe"], input=data, cwd=path, check=True)


if __name__ == "__main__":
    main()
