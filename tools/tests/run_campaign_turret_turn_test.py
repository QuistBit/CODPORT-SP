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
#include "cod1_model_resource.h"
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
typedef struct { int scriptEventIndex; } Status;
typedef struct { int inuse;const char *classname;
 struct {int eType,loopSound,cod1TurretTick,modelindex;float cod1TurretAngles[3];} s;
 struct {float currentOrigin[3],currentAngles[3];int linked,contents;}r;
 Status scriptStatusCurrent,scriptStatus; } gentity_t;
typedef struct {unsigned version,bytes,contentsMask;int passEntity[2];float start[3],end[3],mins[3],maxs[3];}cod1SpatialTraceQuery_t;
typedef struct { float fraction; } trace_t;
static struct { int previousTime,time,framenum,spawning,restarted; }level;
static uint64_t cod1EntityEpoch,cod1TurretResourceEpoch,cod1GenericMapPeer,cod1TurretFrameBusyEpoch;
typedef struct {uint64_t program,id,epoch,early;}cod1ActorBankOwner_t;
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
static uint64_t cod1TurretAnimationReceipt;
static int TurretMapGunSelected(void){
 return selected&&cod1GenericMapPeer&&cod1GenericMapPeer==cod1TurretAnimationReceipt;
}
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
static int cod1EntityActive=1,cod1TurretAnimatedSkeleton=1,actorPresent;
static int G_Cod1ActorPresenceRead(const GscEntityRef*e,uint64_t*s,char*b,size_t n){
 *s=actorPresent;return TurretFind(e)!=NULL;
}
#define C1T_CAPACITY 1
@MASK@
static int TurretPrepare(C1TRecord*r,int now){
 assert(r==&TEST_GUN&&now==level.time&&cod1TurretFrameBusyEpoch==41);
 assert(r->handler==12&&r->due==now+50);
 ++prepared;
 if(mode==16)return 0;
 r->poseTick=ent.s.cod1TurretTick=now;
 memcpy(ent.s.cod1TurretAngles,r->controls,12);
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
static GscEntityRef pointOwner,otherOwner,gunnerOwner;
static int G_Cod1EntitySameAllocation(const GscEntityRef*e){
 if(!e->slot&&e->generation==9&&e->epoch==41)return 1;
 return !memcmp(e,&gunnerOwner,sizeof(*e))||!memcmp(e,&pointOwner,sizeof(*e))||!memcmp(e,&otherOwner,sizeof(*e))||!memcmp(e,&owner,sizeof(*e));
}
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
static cod1ActorLease_t opponent,other,gunner;
enum { COD1_ACTOR_CAPACITY=3,COD1_SENTIENT_CAPACITY=36,GSC_TURRET_RESULT_OWNER_RELEASED=7,
 COD1_ACTOR_LEASE_ACTOR=1,GSC_SPATIAL_GET_EYE=2,GSC_SPATIAL_RESULT_VECTOR=3,GSC_MAP_DEATH=16 };
typedef struct {GscEntityRef receiver,other;int kind,now_ms;} GscSpatialNativeRequest;
typedef struct {int kind;float vector[3];} GscSpatialNativeResult;
static int ActorEyeInvoke(void*,const GscSpatialNativeRequest*,GscSpatialNativeResult*,char*,size_t,int(*)(void*),void*);
static uint64_t cod1ActorEngineSceneBusyEpoch;
static int heads,converted;
static uint64_t bodyModel;
static int BodyAllocationHeld(const GscEntityRef*e){return converted&&e->slot==1;}
uint64_t G_Cod1MapBodyPhysical(const GscEntityRef*e){
 return converted&&ActorRefEqual(e,&pointOwner)?bodyModel:0;
}
typedef struct {
 int ignoreMe30,enemyKnown,activation,actorIndex,serial;
 struct {unsigned team;}defaults;
 GscEntityRef enemy,owner;
} cod1SentientRecord_t;
static cod1SentientRecord_t cod1Sentients[C1PER14_SLOTS];
typedef struct {
 int sentientIndex,serial;
 GscEntityRef owner;
 c1per14Memory_t observations;
 Cod1ObservationTarget observationTargets[C1PER14_SLOTS];
 int alive,pending,death;
 struct {int linked;}spatial;
 struct {int frame;}mapPath;
 struct {GscEntityRef occupiedGun;int currentStack[1];}turretMount;
 struct {int base_entered_ms,timer28,currentSource,lastSelectionFrame,selectionSerial,entered,invalid;}scriptedController;
 struct {struct {float maxsightdistsqrd,fovcosine;}allocation;}defaults;
 uint32_t nativeVisibilityQueriesF0;
}cod1ActorRecord_t;
static cod1ActorRecord_t cod1Actors[COD1_ACTOR_CAPACITY];
typedef struct {int releasedSerial,observerSerial;uint64_t epoch;uint32_t tail[15];}Cod1ObservationHistory;
static Cod1ObservationHistory cod1History[1][36];
typedef struct {int initialized,lastTime,serial;GscEntityRef gun;struct {float positionOffset[3];}smooth;}C1TMFRecord;
static C1TMFRecord cod1TurretFits[1];
static int cod1TurretFitBusyEpoch,stops,released,headChecks;
typedef struct {float forward[3],origin[3];int direction;}C1ActorEyeCache;
static C1ActorEyeCache cod1ActorEyes[1];
typedef struct {float squared;}cod1DirectFogVisibility_t;
typedef struct {int kind;GscEntityRef entity;}GscTurretReply;
static float fogSquared;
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
static int ActorLeaseValid(const cod1ActorLease_t*l){return G_Cod1EntitySameAllocation(&l->entity)&&(!memcmp(l,&gunner,sizeof(*l))||!memcmp(l,&opponent,sizeof(*l))||!memcmp(l,&other,sizeof(*l)));}
static int SentientLeaseForEntity(const GscEntityRef*e,cod1ActorLease_t*l){
 if(ActorRefEqual(e,&other.entity)){*l=other;return 1;}
 if(!ActorRefEqual(e,&opponent.entity))return 0;
 *l=opponent;return 1;
}
/* Isolate the clock and face providers. The actual death sight admission
 * below must still distinguish pending SET 6, attached 400 and detach. */
static int ActorClockLease(const GscEntityRef*e,cod1ActorLease_t*l){
 return SentientLeaseForEntity(e,l)&&ActorLeaseValid(l)&&l->kind==COD1_ACTOR_LEASE_ACTOR&&
  (unsigned)l->actorIndex<COD1_ACTOR_CAPACITY&&mode!=80;
}
static int ActorMapFaceBound(unsigned i){return i<COD1_ACTOR_CAPACITY&&mode!=81;}
static int ActorMapPendingCommand(const cod1ActorRecord_t*a,void*p){return a->pending==1;}
static int ActorMapGunnerDeath(const cod1ActorRecord_t*a){return a->pending==2;}
static int ActorMapDeathSource(const cod1ActorRecord_t*a){return a->death&&!a->alive;}
static int ActorMapInitDeath(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){return 0;}
static int ActorMapScriptedDeathPose(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){return 0;}
static int ActorMapCustomDeathPose(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){return 0;}
@DEATH_SIGHT@
static int ActorMapMountedPhysical(const cod1ActorLease_t*l){
 return ActorLeaseValid(l)&&l->serial==gunner.serial&&cod1Actors->serial==l->serial&&
  ActorRefEqual(&TEST_GUN.actor,&l->entity)&&ActorRefEqual(&TEST_GUN.owner,&cod1Actors->turretMount.occupiedGun);
}
static int TurretMountOccupantLease(const GscEntityRef*e,cod1ActorLease_t*l){
 if(!ActorRefEqual(e,&gunner.entity))return 0;
 *l=gunner;return ActorMapMountedPhysical(l);
}
static int ActorPerceptionTailTeam(const cod1ActorLease_t*l,unsigned*team){
 assert(ActorMapMountedPhysical(l));*team=1;return 1;
}
@GUNNER_CALLS@
static int G_Cod1DirectFogVisibility(cod1DirectFogVisibility_t*fog){
 ++headChecks;fog->squared=fogSquared;return mode!=50;
}
static int TurretActorStop(const cod1ActorLease_t*l,int n,GscTurretReply*reply){
 assert(n==level.time&&ActorMapMountedPhysical(l)&&!stops);
 ++stops;reply->kind=GSC_TURRET_RESULT_OWNER_RELEASED;reply->entity=TEST_GUN.owner;
 TEST_GUN.actor=cod1Actors->turretMount.occupiedGun=(GscEntityRef){0};TEST_GUN.tracking.flags&=~0x200;
 return mode!=66;
}
static int TurretTargetEye(const cod1ActorLease_t*l,int n,int(*fn)(void*),void*c,float*eye){
 if(l->kind==COD1_ACTOR_LEASE_ACTOR&&!cod1Actors[l->actorIndex].alive)return 0;
 assert(n==level.time&&ActorLeaseValid(l));
 if(!fn(c)){assert(!TEST_GUN.used);return 0;}
 memcpy(eye,g_entities[l->entity.slot].r.currentOrigin,12);eye[2]+=45;
 if(l->entity.slot==4){
  memcpy(cod1ActorEyes->origin,eye,12);cod1ActorEyes->direction=1;cod1ActorEyes->forward[0]=1;
 }
 if(mode==23)opponent.serial++;
 if(mode==24)g_entities[l->entity.slot].r.currentOrigin[1]++;
 return mode!=25;
}
static int TurretTargetEyeCurrent(const cod1ActorLease_t*l,int n,const float*eye){
 assert(n==level.time&&ActorLeaseValid(l));
 return mode!=26&&eye[2]==g_entities[l->entity.slot].r.currentOrigin[2]+45;
}
static int G_Cod1GscPlacedGunEvent(const cod1ActorBankOwner_t*b,const GscEntityRef*gun,int now,int release){
 assert(b==&cod1GenericMapOwner&&b->program==271&&level.time==now&&release==stops);
 assert(!memcmp(gun,&owner,sizeof(*gun))&&cod1TurretFrameBusyEpoch==(TEST_GUN.used?41:0));
 if(release){++released;assert(!TEST_GUN.actor.epoch);}else ++notes;
 if(mode==21)++owner.generation;
 return mode!=22;
}
static int trap_Cod1SpatialPointSight(cod1SpatialTraceQuery_t*q,int seed,int*out){
 int slot=q->passEntity[1];
 if(q->passEntity[0]==4){
  assert(TEST_GUN.actor.slot==4&&!seed&&q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
  if(slot==ENTITYNUM_NONE){
   assert(q->contentsMask==0x280d003&&!memcmp(q->end,g_entities[1].r.currentOrigin,12));
   assert(cod1Actors->nativeVisibilityQueriesF0&&
       (!memcmp(q->start,TEST_GUN.flash.position,12)||!memcmp(q->start,cod1ActorEyes->origin,12)));
  }else{
   assert(q->contentsMask==0x801003&&(slot==1||slot==3));
   assert(!memcmp(q->start,cod1ActorEyes->origin,12)&&!memcmp(q->end,g_entities[slot].r.currentOrigin,8));
   assert(q->end[2]==g_entities[slot].r.currentOrigin[2]+45);
  }
  ++sightings;*out=obstruction;
  if(mode==51)++cod1TurretFits->lastTime;
  if(mode==52)++cod1Actors->observations.row[6].word[1];
  if(mode==53)++cod1Actors->observationTargets[6].serial;
  if(mode==54)++cod1Sentients[6].ignoreMe30;
  if(mode==55)++gunnerOwner.generation;
  if(mode==56)++cod1Sentients[7].enemy.generation;
  if(mode==57)++opponent.serial;
  if(mode==58)++q->start[2];
  if(mode==59)++g_entities[4].r.currentOrigin[0];
  if(mode==60)++g_entities[1].r.currentOrigin[0];
  if(mode==61)++cod1Actors->nativeVisibilityQueriesF0;
  if(mode==62)++TEST_GUN.controls[0];
  if(mode==63)*out=-2;
  if(mode==64)++fogSquared;
  if(mode==65)++cod1ActorEyes->forward[0];
  return mode==49?0:COD1_SPATIAL_OK;
 }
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
 if(mode==101)++opponent.serial;
 if(mode==102)++pointOwner.generation;
 if(mode==103)cod1Actors[1].scriptedController.timer28=400;
 if(mode==104)cod1Sentients[6].defaults.team=2;
 if(mode==105)++bodyModel;
 return mode==41?0:COD1_SPATIAL_OK;
}
/* Shared by the unoccupied and placed turn test. The VFS and registry
 * serve the actual PK3 blobs. The scheduler, bridge, pose and tracking
 * are the production implementations included below. */
#define MAX_QPATH 64
#define Q_stricmpn _strnicmp
#define COD1_PRECACHE_H
@PRECACHE_TYPES@
#include "gsc_host/g_cod1_turret_scripted.h"
typedef struct FakeSession GscSession;
typedef struct {int unused;} trajectory_t;
@FACTORY_ROW@
static int gscFactoryTurretBusy,gscFactoryTurretCancelled;
static int gscTestBusy,gscTestCompleted,gscTestStopRequested;
static uint64_t gscSoundEpoch=41;
static const unsigned char*blob[2];
static int sizes[2],opened,closed,fault,validated,partsRead;
static const c1mrResource_t*liveModel;
static cwDef_t definition;
typedef int fileHandle_t;
enum {FS_READ=1};
static uint64_t G_Cod1EntityMapEpoch(void){return cod1EntityEpoch;}
static GscTurretFactoryRow*GscTurretFactoryFind(const GscEntityRef*ref){
 return gscFactoryTurrets->present&&!memcmp(ref,&gscFactoryTurrets->owner,sizeof(*ref))?gscFactoryTurrets:NULL;
}
static int GscTurretFactoryThreadCurrent(const GscEntityRef*ref,uint64_t serial){
 return serial==9&&GscTurretFactoryFind(ref)&&G_Cod1EntitySameAllocation(ref);
}
static int G_Cod1TurretFactoryOwns(const GscEntityRef*ref){return GscTurretFactoryFind(ref)!=NULL;}
static int G_Cod1TurretPlacedOwner(const GscEntityRef*ref){return TurretFind(ref)!=NULL;}
static int G_Cod1TurretPlacedSlotBusy(unsigned i){return i!=0||TEST_GUN.used;}
double CW_Number(const cwDef_t*d,const char*key){
 if(!strcmp(key,"projectileSpeed"))return 10000;
 if(!strcmp(key,"fireTime"))return 500;
 if(!strcmp(key,"playerPositionDist"))return 46;
 if(!strcmp(key,"projImpactExplode"))return 1;
 assert(d==&definition&&(!strcmp(key,"vertTurnSpeed")||!strcmp(key,"horTurnSpeed")));
 return 40;
}
const char *CW_String(const cwDef_t*d,const char*key){
 assert(d==&definition);
 if(!strcmp(key,"stance"))return "prone";
 if(!strcmp(key,"weaponClass"))return "turret";
 if(!strcmp(key,"weaponType"))return "projectile";
 abort();
}
static int trap_FS_FOpenFile(const char*name,int*h,int mode){
 int i=strncmp(name,"xmodel/",7)!=0;
 assert(mode==FS_READ&&opened==closed);
 if(i)assert(!strncmp(name,"xmodelparts/",12)&&!strcmp(name+12,liveModel->partsName));
 else assert(!strcmp(name,"xmodel/gun"));
 *h=i+1;opened++;
 return fault==2&&i?-1:sizes[i];
}
static void trap_FS_Read(void*out,int len,int h){
 assert(h>=1&&h<=2&&len==sizes[h-1]);
 memcpy(out,blob[h-1],len);
 if(fault==3)((unsigned char*)out)[0]=99;
}
static void trap_FS_FCloseFile(int h){assert(h&&opened==closed+1);closed++;}
static int trap_Cod1ModelResourceReference(const cod1ModelResourceReference_t*in,cod1ModelResourceReference_t*out){
 assert(in->operation==COD1_MODEL_RESOURCE_VALIDATE&&in->scene==81);
 validated++;*out=*in;
 if(fault==1)out->scene++;
 if(fault==7&&validated==3)level.restarted=1;
 return 1;
}
static int trap_Cod1ModelPartName(const cod1ModelResourceReference_t*in,int i,cod1ModelPartNameResult_t*out){
 assert(in->scene==81&&i>=0&&(unsigned)i<liveModel->skeleton.boneCount);
 out->count=liveModel->skeleton.boneCount;partsRead++;
 strcpy(out->name,liveModel->skeleton.boneName[i]);
 if(fault==4)out->count++;
 if(fault==5)out->name[0]='?';
 if(fault==6)gscFactoryTurretCancelled=1;
 return 1;
}
@MODEL_STORAGE@
static struct { int ready; } cod1MapTrees;
static struct { cod1ActorBankOwner_t bank;struct {uint64_t runtime,program;}key; } gscMapClockBinding;
typedef struct {uint64_t receipt;int(*current)(uint64_t);} GscMapExecutionCertificate;
static int GscCampaignProgramCurrent(uint64_t e){return e==cod1EntityEpoch;}
static int gscTestEntityMode=43,gscTestPreparingEarly,gscVehicleFramesSelected=1,gscTestSession=1;
static uint64_t gscTestId=81;
static struct {int prepared,consumed,cancelled;uint64_t epoch,id,receipt;}gscTestEarlyProgram={1,1,0,41,81,75};
@SCRIPT_SCOPE@
#include "gsc_host/g_cod1_turret_map_think.inc"
#include "gsc_host/g_cod1_turret_scripted.inc"
static unsigned factoryStops,factorySamples;
int G_Cod1ScriptedTurretStop(const GscEntityRef*r,uint32_t serial,int(*current)(void*),void*c){
 assert(serial&&current(c));++factoryStops;return 1;
}
void G_Cod1ScriptedTurretSample(const cod1TurretStep_t*step){
 assert(step->owner.epoch==41);++factorySamples;
}
@PTRS_MODEL@
@FACTORY_TURN@
static void rifleDefinition(void){
 GscTurretFactoryRow r={0};cod1TurretStep_t step={0};
 r.resource=&definition;r.serial=74;r.record.stance=2;
 r.definition=36;r.spawn.weaponId=37;
 strcpy(r.model,COD1_TURRET_PTRS_MODEL);
 assert(GscTurretRifleStep(&r,&step)&&!step.playerSerial);
 strcpy(definition.name,"PTRS41_Antitank_Rifle");
 r.record.stance=0;
 assert(GscTurretRifleStep(&r,&step)&&!step.playerSerial);
 r.record.stance=2;r.model[0]='?';
 assert(GscTurretRifleStep(&r,&step)&&!step.playerSerial);
 r.model[0]='x';r.spawn.weaponId=36;
 assert(!GscTurretRifleStep(&r,&step)&&!step.playerSerial);
 r.spawn.weaponId=37;
 assert(GscTurretRifleStep(&r,&step)&&step.playerSerial==74&&step.playerItem==37&&
        step.playerFireMs==500&&step.playerSpeed==10000&&step.playerReach==46);
 memset(&definition,0,sizeof(definition));
}
/* Use the installed gun and the real turn. Supply controlled HEAD data
 * only when its typed request, callback, context and live lease agree. */
static int ActorEyeInvoke(void*u,const GscSpatialNativeRequest*q,GscSpatialNativeResult*r,
 char*error,size_t cap,int(*current)(void*),void*ctx){
 C1TTargetRead*v=ctx,alias;
 cod1ActorLease_t owner;
 GscSpatialNativeRequest copy=*q;
 assert(!u&&!cap&&!error&&q->kind==GSC_SPATIAL_GET_EYE&&q->now_ms==level.time);
 assert(TurretTurnEyeReceiver(q,level.time,current,ctx,&owner));
 assert(!memcmp(&owner,&opponent,sizeof(owner))&&current(ctx)==1);
 assert(!TurretTurnEyeReceiver(&copy,level.time,current,ctx,&owner));
 assert(!TurretTurnEyeReceiver(q,level.time+1,current,ctx,&owner));
 assert(!TurretTurnEyeReceiver(q,level.time,TurretTurnCurrent,ctx,&owner));
 assert(!TurretTurnEyeReceiver(q,level.time,current,NULL,&owner));
 alias=*v;
 assert(!TurretTurnEyeReceiver(q,level.time,current,&alias,&owner));
 alias.lease.serial++;
 assert(!TurretTurnEyeReceiver(&alias.eye,level.time,current,&alias,&owner));
 alias=*v;alias.lease.entity.generation++;
 assert(!TurretTurnEyeReceiver(&alias.eye,level.time,current,&alias,&owner));
 alias=*v;alias.eye.kind=0;
 assert(!TurretTurnEyeReceiver(&alias.eye,level.time,current,&alias,&owner));
 ++heads;
 memcpy(r->vector,g_entities[1].r.currentOrigin,12);r->vector[2]+=45;
 r->kind=GSC_SPATIAL_RESULT_VECTOR;
 switch(mode){
  case 82:return 0;
  case 83:r->kind=0;break;
  case 84:++opponent.serial;break;
  case 85:++pointOwner.generation;break;
  case 86:++g_entities[1].r.currentOrigin[0];break;
  case 87:cod1Sentients[6].defaults.team=4;break;
  case 88:cod1Actors[1].scriptedController.timer28=401;break;
  case 89:cod1Actors[1].alive=1;break;
  case 90:++level.time;break;
  case 91:++TEST_GUN.due;break;
 }
 return 1;
}
static void init(int stop,int test,float pitch,float yaw){
 heads=converted=0;bodyModel=0;cod1ActorEngineSceneBusyEpoch=0;
 for(unsigned i=0;i<COD1_ACTOR_CAPACITY;i++)cod1Actors[i].alive=1;
 mode=test;blocked=stop;draws=prepared=0;
 memset(cod1TurretMasks,0,sizeof(cod1TurretMasks));
 cod1TurretModel=loaded;
 cod1GenericMapOwner=(cod1ActorBankOwner_t){271,81,41,75};
 cod1GenericMapPeer=cod1TurretAnimationReceipt=4;
 gscMapClockBinding.bank=cod1GenericMapOwner;
 gscMapClockBinding.key.runtime=124;gscMapClockBinding.key.program=271;
 cod1MapTrees.ready=1;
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
  opponent=(cod1ActorLease_t){pointOwner,5,1,kind};cod1SentientByEntity[1]=1;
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
 opponent=(cod1ActorLease_t){pointOwner,51,1,kind,6};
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
static c1per14Row_t*mount(int flags,int opponentKnown){
 autoSetup(1,1);
 C1TRecord*r=&TEST_GUN;
 memset(cod1Actors,0,sizeof(cod1Actors));memset(cod1History,0,sizeof(cod1History));
 for(unsigned i=0;i<COD1_ACTOR_CAPACITY;i++)cod1Actors[i].alive=1;
 memset(cod1TurretFits,0,sizeof(cod1TurretFits));memset(cod1ActorEyes,0,sizeof(cod1ActorEyes));
 r->actor=gunnerOwner=(GscEntityRef){41,4,8};r->tracking.flags=flags;
 gunner=(cod1ActorLease_t){gunnerOwner,66,0,1,7};
 memcpy(g_entities[4].r.currentOrigin,ent.r.currentOrigin,12);
 cod1Actors->owner=cod1Sentients[7].owner=gunnerOwner;
 cod1Actors->serial=cod1Sentients[7].serial=gunner.serial;
 cod1Actors->sentientIndex=7;cod1Actors->turretMount.occupiedGun=r->owner;
 cod1Sentients[7].enemyKnown=1;
 if(opponentKnown)cod1Sentients[7].enemy=pointOwner;
 cod1Actors->scriptedController.base_entered_ms=150;
 cod1TurretFits->initialized=1;cod1TurretFits->serial=gunner.serial;
 cod1TurretFits->gun=r->owner;cod1TurretFits->lastTime=level.time;
 cod1ActorLease_t members[2]={opponent,other};
 for(int k=0;k<2;k++){
  cod1ActorLease_t*l=members+k;
  cod1Actors->observationTargets[l->sentientIndex]=(Cod1ObservationTarget){l->serial,l->entity};
  uint32_t*row=cod1Actors->observations.row[l->sentientIndex].word;
  row[0]=1;row[6]=1000;row[7]=1800;memcpy(row+8,g_entities[l->entity.slot].r.currentOrigin,12);
 }
 released=stops=headChecks=0;fogSquared=1000000;return cod1Actors->observations.row+6;
}
static void attacker(cod1ActorLease_t*l){
 TEST_GUN.attacker58=(Cod1ObservationTarget){l->serial,l->entity};
}
static void mountedTests(void){
 C1TRecord*r=&TEST_GUN;
 c1per14Row_t*v;
 for(int f=0;f<=3;++f)for(int axis=-1;axis<3;++axis)for(int fire=0;fire<2;fire++){
  v=mount(f|(axis<0?0:32)|(fire?4:0),1);
  if(axis>=0)cod1TurretFits->smooth.positionOffset[axis]=(float)(axis-1.5);
  r->target=pointOwner;
  assert(G_Cod1TurretPlacedTurn(&ent)&&!stops);
  if(f!=2)assert(r->tracking.pitch==-10&&!r->tracking.hasTarget&&!notes&&v->word[7]==1800);
  else assert(r->tracking.hasTarget&&notes==1);
 }
 for(int f=0;f<=3;++f)for(int fire=0;fire<2;fire++)for(int x=255;x<=257;++x){
  v=mount(f|32|(fire?4:0),1);
  memcpy(g_entities[1].r.currentOrigin,ent.r.currentOrigin,12);
  g_entities[1].r.currentOrigin[0]+=x;
  r->target=otherOwner;
  assert(G_Cod1TurretPlacedTurn(&ent)&&r->tracking.hasTarget&&!stops);
  if(f<=1&&x>=256){
   assert((uint32_t)r->tracking.targetIdentity==4&&notes==fire&&v->word[7]==3150);
  }else assert((uint32_t)r->tracking.targetIdentity==2&&notes==1&&v->word[7]==(f==2?1800:0));
 }
 for(int flagged=0;flagged<2;flagged++){
  v=mount(35|(flagged?16:0),1);attacker(&other);
  assert(G_Cod1TurretPlacedTurn(&ent)&&notes==1&&!stops&&!(r->tracking.flags&16));
  assert((uint32_t)r->tracking.targetIdentity==(flagged?4u:2u));
  assert(v->word[7]==(flagged?1800:0)&&cod1Actors->observations.row[35].word[7]==(flagged?0:1800));
 }
 /* A confirmed enemy disappearing while firing retains the point's
  * height. The fifth second expires the previous physical position. */
 v=mount(35,1);
 assert(G_Cod1TurretPlacedTurn(&ent)&&notes==1&&r->tracking.hasTarget);
 float saved=r->tracking.trackedPoint[2],changed=g_entities[1].r.currentOrigin[1]+13;
 v->word[0]=0;memcpy(v->word+9,&changed,4);
 cod1Sentients[7].enemy=(GscEntityRef){0};level.time=5999;
 assert(G_Cod1TurretPlacedTurn(&ent)&&r->tracking.hasTarget&&r->tracking.trackedPoint[1]==changed);
 assert(r->tracking.trackedPoint[2]==saved&&!v->word[7]&&!cod1Actors->observations.row[35].word[7]);
 level.time=6049;v->word[6]=1049;
 assert(G_Cod1TurretPlacedTurn(&ent)&&!r->tracking.hasTarget&&!v->word[6]&&notes==2);
 v=mount(35,0);r->target=pointOwner;v->word[0]=0;
 assert(G_Cod1TurretPlacedTurn(&ent)&&!r->tracking.hasTarget&&!v->word[7]);
 v->word[0]=1;level.time+=50;
 assert(G_Cod1TurretPlacedTurn(&ent)&&r->tracking.hasTarget&&notes==1);
 for(int k=0;k<4;k++){
  v=mount(35,0);r->target=pointOwner;cod1SentientByEntity[1]=0;pool[6].activation=-1;
  cod1Actors->defaults.allocation.fovcosine=.01f;
  cod1Actors->defaults.allocation.maxsightdistsqrd=1000000;
  if(k==1)obstruction=-1;
  if(k==2)fogSquared=100;
  if(k==3)g_entities[1].r.currentOrigin[0]-=900;
  assert(G_Cod1TurretPlacedTurn(&ent)&&r->tracking.hasTarget==(k==0)&&notes==(k==0));
  assert(headChecks==1+(k<=1)&&sightings==(k<=1)&&cod1Actors->nativeVisibilityQueriesF0==(k<=1));
 }
 puts("PASS 32 unsettled modes, 24 manual overrides, injury, sight memory, fallback, fog and FOV");
}
static c1per14Row_t*lost(int direction,int flag){
 c1per14Row_t*v=mount(35|(flag?16:0),1);
 memcpy(g_entities[1].r.currentOrigin,ent.r.currentOrigin,12);
 g_entities[1].r.currentOrigin[0]+=direction;
 v->word[0]=0;memcpy(v->word+8,g_entities[1].r.currentOrigin,12);
 return v;
}
static cod1ActorRecord_t*falling(int pending){
 cod1ActorRecord_t*a=cod1Actors+opponent.actorIndex;
 a->alive=0;a->pending=pending;a->death=!pending;a->spatial.linked=1;
 a->turretMount.currentStack[0]=pending==2?3:pending?2:6;
 a->scriptedController.currentSource=GSC_MAP_DEATH;
 a->scriptedController.timer28=400;a->scriptedController.invalid=0;
 a->scriptedController.entered=1;a->scriptedController.selectionSerial=21;
 a->scriptedController.lastSelectionFrame=a->mapPath.frame=9;
 cod1Sentients[opponent.sentientIndex].defaults.team=2;
 return a;
}
static void attachedTurns(void){
 C1TRecord*r=&TEST_GUN;
 for(int k=0;k<3;k++){
  autoSetup(1,1);falling(k);
  assert(G_Cod1TurretPlacedTurn(&ent)&&r->tracking.hasTarget&&heads==2&&sightings==1&&notes==1);
  assert((uint32_t)r->tracking.targetIdentity==2&&r->scan78==6);
  level.time+=50;
  assert(G_Cod1TurretPlacedTurn(&ent)&&heads==3&&sightings==1&&notes==1);
  autoSetup(1,1);r->target=pointOwner;r->tracking.flags=4;falling(k);
  assert(G_Cod1TurretPlacedTurn(&ent)&&heads==1&&notes==1&&!sightings);
  mount(35,1);falling(k);
  assert(G_Cod1TurretPlacedTurn(&ent)&&heads==1&&r->tracking.hasTarget&&!sightings);
  lost(-200,0);falling(k);
  assert(G_Cod1TurretPlacedTurn(&ent)&&heads==1&&sightings==1&&r->attacker58.serial==opponent.serial);
 }
 for(int k=0;k<22;k++){
  autoSetup(1,1);
  cod1ActorRecord_t*a=falling(0);
  switch(k){
   case 0:a->death=0;break;
   case 1:a->scriptedController.lastSelectionFrame++;break;
   case 2:a->scriptedController.currentSource=0;break;
   case 3:a->scriptedController.invalid=1;break;
   case 4:a->scriptedController.selectionSerial=0;break;
   case 5:a->spatial.linked=0;break;
   case 6:cod1Sentients[6].defaults.team=4;break;
   case 7:a->scriptedController.timer28=401;break;
   case 8:cod1ActorEngineSceneBusyEpoch=cod1EntityEpoch;break;
   case 9:a->scriptedController.entered=0;break;
   default:mode=k+70;break;
  }
  assert(!G_Cod1TurretPlacedTurn(&ent)&&!notes&&!r->tracking.hasTarget&&
      !cod1TurretFrameBusyEpoch&&!cod1TurretShotBusyEpoch);
  assert(heads==(k>=12));
 }
 puts("PASS 15 placed, held, manual and mounted attached target turns, 22 invalid target or provider states");
}
static void detachedTarget(int body){
 cod1ActorRecord_t*a=falling(0);
 a->scriptedController.timer28=401;
 cod1Sentients[6].defaults.team=pool[6].team=4;
 cod1Sentients[7].enemy=(GscEntityRef){0};
 cod1Actors->observations.row[6].word[0]=0;
 if(body){
  pool[6].activation=-1;cod1SentientByEntity[1]=0;
  converted=1;bodyModel=119;
 }
}
static void lostFire(C1TRecord*r,int notesBefore){
 assert(!r->tracking.hasTarget&&!r->tracking.targetIdentity&&!(r->tracking.flags&0x48)&&
   !C1TT_IsFiring(&r->tracking)&&notes==notesBefore+1&&!stops&&!released);
 assert(ActorRefEqual(&r->target,&pointOwner)&&!cod1TurretShots->serial);
}
static void detachedTurns(void){
 C1TRecord*r=&TEST_GUN;
 for(int body=0;body<=1;body++){
  autoSetup(1,1);pool[35].activation=-1;r->target=pointOwner;
  stops=released=0;
  assert(G_Cod1TurretPlacedTurn(&ent)&&notes==1&&sightings==1);
  level.time+=50;falling(0);
  assert(G_Cod1TurretPlacedTurn(&ent)&&heads==1&&notes==1);
  level.time+=700;
  assert(G_Cod1TurretPlacedTurn(&ent)&&heads==2&&notes==1);
  level.time+=50;detachedTarget(body);
  assert(G_Cod1TurretPlacedTurn(&ent)&&heads==2&&sightings==1&&r->scan78==-1);
  lostFire(r,1);
  level.time+=50;
  assert(G_Cod1TurretPlacedTurn(&ent)&&heads==2&&!C1TT_IsFiring(&r->tracking)&&notes==2);
  level.time+=50;pool[35].activation=1;
  assert(G_Cod1TurretPlacedTurn(&ent)&&heads==2&&sightings==2&&r->scan78==35);
  assert((uint32_t)r->tracking.targetIdentity==4&&r->tracking.targetChangedMs==level.time&&notes==3);

  /* A fresh target 39 degrees off-axis must not inherit firing. The
   * original gate is tested before each 50 ms angular step. */
  autoSetup(1,1);
  assert(G_Cod1TurretPlacedTurn(&ent)&&notes==1&&C1TT_IsFiring(&r->tracking));
  detachedTarget(body);g_entities[3].r.currentOrigin[1]+=260;
  int acquired=level.time+50;
  for(int j=0;j<=5;j++){
   level.time+=50;
   assert(G_Cod1TurretPlacedTurn(&ent)&&r->tracking.targetChangedMs==acquired);
   assert((uint32_t)r->tracking.targetIdentity==4&&r->scan78==35);
   assert(C1TT_IsFiring(&r->tracking)==(j==5)&&notes==2+(j==5)&&!cod1TurretShots->serial);
  }
  autoSetup(1,1);r->tracking.flags=4;r->target=pointOwner;
  assert(G_Cod1TurretPlacedTurn(&ent)&&notes==1);
  detachedTarget(body);level.time+=50;
  assert(G_Cod1TurretPlacedTurn(&ent)&&!heads&&(r->tracking.flags&4u));
  lostFire(r,1);

  for(int flag=0;flag<=1;flag++){
   c1per14Row_t*row=mount(35,1);
   r->target=pointOwner;
   assert(G_Cod1TurretPlacedTurn(&ent)&&notes==1&&C1TT_IsFiring(&r->tracking));
   attacker(&opponent);if(flag)r->tracking.flags|=16;
   detachedTarget(body);row->word[7]=level.time+2000;
   c1per14Row_t before=*row;
   level.time+=50;
   assert(G_Cod1TurretPlacedTurn(&ent)&&!heads&&!sightings&&!r->attacker58.serial);
   assert(!!(r->tracking.flags&16)==flag&&!memcmp(&before,row,sizeof(before)));
   lostFire(r,1);
   level.time+=50;cod1Sentients[7].enemy=otherOwner;
   assert(G_Cod1TurretPlacedTurn(&ent)&&notes==3&&!r->attacker58.serial);
   assert(!(r->tracking.flags&16)&&(uint32_t)r->tracking.targetIdentity==4);
   assert(ActorRefEqual(&r->target,&pointOwner)&&!cod1TurretShots->serial);

   mount(35,1);
   assert(G_Cod1TurretPlacedTurn(&ent)&&notes==1&&C1TT_IsFiring(&r->tracking));
   attacker(&opponent);if(flag)r->tracking.flags|=16;
   detachedTarget(body);level.time+=50;cod1Sentients[7].enemy=otherOwner;
   assert(G_Cod1TurretPlacedTurn(&ent)&&notes==1&&!r->attacker58.serial&&!stops);
   assert((uint32_t)r->tracking.targetIdentity==4&&C1TT_IsFiring(&r->tracking)&&!cod1TurretShots->serial);
  }
 }
 for(int k=0;k<11;k++){
  autoSetup(1,1);r->target=pointOwner;
  assert(G_Cod1TurretPlacedTurn(&ent)&&notes==1&&sightings==1);
  c1ttState_t before=r->tracking;
  level.time+=50;detachedTarget(k>=8);
  switch(k){
   case 0:cod1Actors[1].scriptedController.timer28=400;break;
   case 1:cod1Actors[1].spatial.linked=0;break;
   case 2:cod1Actors[1].death=0;break;
   case 3:mode=80;break;
   case 4:mode=101;break;
   case 5:mode=102;break;
   case 6:mode=103;break;
   case 7:mode=104;break;
   case 8:bodyModel=0;break;
   case 9:cod1SentientByEntity[1]=7;break;
   case 10:mode=105;break;
  }
  assert(!G_Cod1TurretPlacedTurn(&ent)&&notes==1&&!cod1TurretFrameBusyEpoch&&!cod1TurretShotBusyEpoch);
  assert(!memcmp(&before,&r->tracking,sizeof(before))&&r->scan78==6&&!cod1TurretShots->serial);
 }
 puts("PASS action 401, converted body, 4000 ms hold, 5000 ms memory, +58, new target and 11 stale turns");
}
static void leaveTests(void){
 C1TRecord*r=&TEST_GUN;
 c1per14Row_t*v;
 for(int k=0;k<4;k++){
  v=lost(-200,0);
  if(k==0)++cod1Actors->scriptedController.base_entered_ms;
  if(k==1)obstruction=1;
  if(k==2)g_entities[1].r.currentOrigin[1]+=64;
  if(k==3)g_entities[1].r.currentOrigin[1]+=63;
  assert(G_Cod1TurretPlacedTurn(&ent)&&!stops&&!released&&sightings==(k==1||k==3));
  assert(!!r->attacker58.serial==(k==3)&&v->word[7]==(k==3?0:3150));
  if(k==3){
   level.time+=50;v->word[6]=1150;
   assert(G_Cod1TurretPlacedTurn(&ent)&&stops==1&&released==1&&!notes&&!r->actor.epoch);
   assert(v->word[7]==0&&sightings==2);
   assert(G_Cod1TurretPlacedTurn(&ent)&&released==1);
  }
 }
 for(int z=0;z<2;z++){
  v=lost(255+z,0);attacker(&opponent);r->controls[1]=r->tracking.yaw=12;
  assert(G_Cod1TurretPlacedTurn(&ent)&&!stops&&r->tracking.yaw==6&&sightings==1);
  assert(v->word[7]==(z?3150:0));
  level.time+=50;
  assert(G_Cod1TurretPlacedTurn(&ent)&&stops==1&&released==1&&r->tracking.yaw==0&&!v->word[7]);
 }
 v=lost(200,1);attacker(&opponent);r->controls[1]=r->tracking.yaw=34;
 assert(G_Cod1TurretPlacedTurn(&ent)&&stops==1&&released==1&&r->tracking.yaw==34);
 v=lost(200,1);attacker(&opponent);r->attacker58.serial--;
 assert(G_Cod1TurretPlacedTurn(&ent)&&!stops&&!r->attacker58.serial&&!sightings);
 v=lost(200,1);attacker(&opponent);obstruction=1;
 assert(G_Cod1TurretPlacedTurn(&ent)&&!stops&&!r->attacker58.serial&&sightings==1);
 v=mount(33,1);v->word[0]=0;
 Cod1ObservationHistory*h=cod1History[0]+6;
 h->epoch=41;h->observerSerial=66;h->releasedSerial=50;memcpy(h->tail,v->word+1,60);
 cod1Actors->observationTargets[6]=(Cod1ObservationTarget){0};
 assert(G_Cod1TurretPlacedTurn(&ent)&&v->word[7]==3150&&h->tail[6]==3150);
 assert(!cod1Actors->observationTargets[6].serial&&ActorObservationReused(cod1Actors,&opponent));
 cod1Sentients[7].enemy=(GscEntityRef){0};level.time+=50;
 assert(G_Cod1TurretPlacedTurn(&ent)&&!v->word[7]&&!h->tail[6]&&ActorObservationReused(cod1Actors,&opponent));
 v=mount(33,1);memset(v,0,sizeof(*v));cod1Actors->observationTargets[6]=(Cod1ObservationTarget){0};
 assert(G_Cod1TurretPlacedTurn(&ent)&&v->word[7]==3150&&!v->word[0]&&ActorVisibilityBinding(cod1Actors,&opponent));
 for(int k=49;k<=65;k++){
  if(k==50||k>=64){
   v=mount(35,0);r->target=pointOwner;cod1SentientByEntity[1]=0;pool[6].activation=-1;
   cod1Actors->defaults.allocation.maxsightdistsqrd=1000000;
  }else v=lost(-200,0);
  mode=k;
  assert(!G_Cod1TurretPlacedTurn(&ent)&&!cod1TurretFrameBusyEpoch&&!stops&&!notes&&!r->attacker58.serial);
  assert(v->word[7]==1800&&v->word[6]==1000);
 }
 for(int k=0;k<5;k++){
  v=mount(35,1);
  if(k==0)++cod1TurretFits->gun.generation;
  if(k==1)++cod1TurretFits->serial;
  if(k==2)++cod1TurretFits->lastTime;
  if(k==3)++cod1Actors->observationTargets[6].serial;
  if(k==4)cod1Sentients[7].enemyKnown=0;
  assert(!G_Cod1TurretPlacedTurn(&ent)&&!cod1TurretFrameBusyEpoch&&!stops&&!notes&&v->word[7]==1800);
 }
 puts("PASS 999/1000 ms, 63/64 units, centering, release, inherited deadlines and 22 changed inputs");
}
typedef struct {
 int kind,present,birth;
 GscEntityRef entity;
 unsigned flags,nativeContents;
} C1PathEntityRecord;
static C1PathEntityRecord cod1PathEntities[ENTITYNUM_WORLD];
@PATH_MASK@
static void placement(int hit){
 C1TRecord*r=&TEST_GUN;
 init(hit,0,0,0);
 r->tracking.flags=0x1003;r->tracking.lastTickMs=950;r->tracking.yaw=r->controls[1];
 r->config=(c1ttConfig_t){-45,45,-45,45,120,120};
 r->scan78=-1;r->team=3;r->nativeContents=0x200004;
 r->poseTick=ent.s.cod1TurretTick=1000;
 memcpy(ent.s.cod1TurretAngles,r->controls,12);
 assert(C1TP_StaticResource(&loaded,r->controls,&r->pose));
 assert(C1TP_WorldFlash(&r->pose,ent.r.currentOrigin,ent.r.currentAngles,&r->flash));
 ent.r.linked=1;ent.r.contents=0;ent.s.loopSound=0;
 ent.scriptStatus.scriptEventIndex=-1;ent.scriptStatusCurrent.scriptEventIndex=0;
 memset(cod1TurretShots,0,sizeof(cod1TurretShots));
 cod1TurretShots->used=1;cod1TurretShots->owner=r->owner;cod1TurretShots->lastFrame=950;
 cod1TurretMasks->owner=*r;cod1TurretMasks->body=ent;cod1TurretMasks->valid=1;
 cod1PathEntities[2]=(C1PathEntityRecord){10,1,3,owner,0,0x200004};
 assert(Cod1PathEntityTurretCurrent(&owner));
}
static void idleRejected(void){
 for(int i=1;i<=14;i++){
  placement(-1);mode=i;
  assert(!G_Cod1TurretPlacedTurn(&ent)&&!cod1TurretMasks->valid);
  assert(!Cod1PathEntityTurretCurrent(&owner));
 }
 for(int i=0;i<17;i++){
  placement(0);
  switch(i){
   case 0:ent.s.loopSound++;break;
   case 1:ent.r.currentOrigin[0]++;break;
   case 2:ent.r.linked=0;break;
   case 3:ent.r.contents++;break;
   case 4:ent.scriptStatus.scriptEventIndex++;break;
   case 5:TEST_GUN.due-=50;break;
   case 6:TEST_GUN.tracking.pitch++;break;
   case 7:TEST_GUN.controls[1]++;break;
   case 8:TEST_GUN.phases[0]++;break;
   case 9:TEST_GUN.actor=owner;break;
   case 10:TEST_GUN.target=owner;break;
   case 11:TEST_GUN.team--;break;
   case 12:cod1TurretMasks->valid=0;break;
   case 13:actorPresent=1;break;
   case 14:ent.s.cod1TurretAngles[1]++;break;
   case 15:cod1TurretMasks->owner.owner.generation++;break;
   case 16:TEST_GUN.pose.p[0][1]++;break;
  }
  assert(!Cod1PathEntityTurretCurrent(&owner));
  if(i==1||i==7)mode=16; /* different basis from the prepared ray plan */
  assert(G_Cod1TurretPlacedTurn(&ent)==(mode!=16));
  actorPresent=0;
  assert(!cod1TurretMasks->valid&&!Cod1PathEntityTurretCurrent(&owner));
  ent=cod1TurretMasks->body;TEST_GUN=cod1TurretMasks->owner;
  assert(!Cod1PathEntityTurretCurrent(&owner));
 }
}
static void prePlayer(void){
 for(int hit=-1;hit<=30;hit++){
  placement(hit);
  for(int j=0;j<12;j++){
   level.previousTime=level.time-50;level.framenum++;
   assert(G_Cod1TurretPlacedTurn(&ent)&&TEST_GUN.handler==12&&TEST_GUN.due==level.time+50);
   ent.scriptStatusCurrent=ent.scriptStatus;
   assert(Cod1PathEntityTurretCurrent(&owner));
   assert(cod1TurretMasks->valid&&TEST_GUN.poseTick==level.time);
   level.time+=50;
  }
  assert(TEST_GUN.controls[1]==0&&TEST_GUN.controls[0]==TEST_GUN.restPitch);
 }
}
static void scriptedTicks(const c1mrResource_t*model,const unsigned char*a,const unsigned char*b,const unsigned lengths[2]){
 GscTurretFactoryRow*r=gscFactoryTurrets;
 liveModel=model;blob[0]=a;blob[1]=b;sizes[0]=lengths[0];sizes[1]=lengths[1];
 for(int peer=0;peer<2;peer++)for(fault=7;fault>=0;--fault){
  memset(cod1ScriptedModels,0,sizeof(cod1ScriptedModels));
  memset(r,0,sizeof(*r));opened=closed=validated=partsRead=0;
  init(8,0,0,15);TEST_GUN.used=0;TEST_GUN.due=1150;TEST_GUN.handler=12;
  cod1TurretResourceEpoch=0;
  if(!peer)cod1GenericMapPeer=cod1TurretAnimationReceipt=0;
  assert(TurretMapGunSelected()==peer&&TurretScriptedMapSelected());
  r->owner=owner;r->present=r->committed=1;r->serial=9;r->resource=&definition;
  r->modelIndex=ent.s.modelindex=5;
  r->due=1100;r->handler=13;r->tracking.yaw=15;r->tracking.lastTickMs=950;
  r->modelResource=(cod1ModelResourceReference_t){1,sizeof(r->modelResource),COD1_MODEL_RESOURCE_QUERY,2,81,1,0,"xmodel/gun"};
  r->record.inuse=1;r->record.flags=2;r->record.team=1;r->record.private78=-1;
  r->record.restPitch=-90;r->record.convergenceMs=2600;r->record.rangeSquared=1000000;
  r->record.pitchMin=r->record.yawMin=-45;r->record.pitchMax=r->record.yawMax=45;
  level.time=1099;
  assert(G_Cod1TurretPlacedTurn(&ent)&&!validated&&!opened);
  level.time=1100;
  if(!fault){
    for(int k=0;k<8;k++){
     if(k==0)gscTestEarlyProgram.cancelled=1;
     if(k==1)cod1TurretAnimationReceipt++;
     if(k==2)gscMapClockBinding.key.runtime=0;
     if(k==3)gscMapClockBinding.bank.id++;
     if(k==4)gscMapClockBinding.key.program++;
     if(k==5)cod1MapTrees.ready=0;
     if(k==6)gscTestEarlyProgram.receipt++;
     if(k==7)gscTestSession=0;
     assert(!G_Cod1TurretPlacedTurn(&ent)&&!validated&&!opened&&r->due==1100&&r->handler==13);
     gscTestEarlyProgram.cancelled=0;gscTestEarlyProgram.receipt=75;gscTestSession=1;
     cod1TurretAnimationReceipt=cod1GenericMapPeer;cod1MapTrees.ready=1;
     gscMapClockBinding.key.runtime=124;gscMapClockBinding.key.program=271;gscMapClockBinding.bank.id=81;
    }
  }
  assert(G_Cod1TurretPlacedTurn(&ent)==!fault);
  assert(!gscFactoryTurretBusy&&!cod1TurretFrameBusyEpoch&&opened==closed);
  if(fault){
   assert(r->due==1100&&r->handler==13&&r->record.restPitch==-90);
   continue;
  }
  assert(r->due==1150&&r->handler==12&&opened==2&&partsRead==model->skeleton.boneCount);
  assert(r->record.restPitch==(model==&loaded?expected.pitch[8]:-90));
  assert(G_Cod1TurretPlacedTurn(&ent)&&validated==3);
  autoSetup(1,1);TEST_GUN.used=0;pool[35].activation=-2;
  if(!peer)cod1GenericMapPeer=cod1TurretAnimationReceipt=0;
  c1tpStaticPose_t idle;
  assert(C1TP_BuildPose(model,(float[]){0,15,0},0,&idle));
  assert(C1TP_WorldMuzzle(&idle,ent.r.currentOrigin,ent.r.currentAngles,&TEST_GUN.flash));
  assert(G_Cod1TurretPlacedTurn(&ent)&&r->due==1200&&r->record.private78==6);
  assert(r->tracking.hasTarget&&r->record.state==r->tracking.trackingState&&notes==!!r->record.state);
  factoryStops=factorySamples=0;r->shotSerial=7;r->record.soundMsec=150;
  /* A turn that has not closed the 5-degree cone gets up to 250 ms.
   * The transition must wake the script exactly once, including a late tick. */
  for(int j=0;j<5;j++){
   level.time+=50;
   assert(G_Cod1TurretPlacedTurn(&ent)&&r->tracking.hasTarget);
   assert(factorySamples==j+1&&factoryStops==(j>=2));
   assert(r->record.soundMsec==(j<2?100-50*j:0));
   assert(G_Cod1TurretPlacedTurn(&ent)&&factorySamples==j+1&&factoryStops==(j>=2));
   assert(r->record.state==r->tracking.trackingState&&notes==!!r->record.state);
  }
  assert(G_Cod1TurretPlacedTurn(&ent)&&notes==1&&opened==2&&partsRead==model->skeleton.boneCount);
  level.time+=253;r->record.flags&=~3;
  assert(G_Cod1TurretPlacedTurn(&ent)&&r->due==level.time+50&&!r->tracking.hasTarget&&notes==2);
  assert(opened==2&&closed==2);
 }
 r->present=0;fault=0;memset(cod1SentientByEntity,0,sizeof(cod1SentientByEntity));
 printf("PASS %u-bone factory with/without mounted bank, real pose, live scan, transitions and 15 refusals\n",model->skeleton.boneCount);
}
static int scriptChecks,failAt;
static int scriptedCurrent(void*ctx){
 return ctx==&owner&&++scriptChecks!=failAt;
}
static void scriptedTurns(const c1mrResource_t*model){
 C1TRecord gun,original;
 c1tpStaticPose_t idle;
 int total=0;
 init(8,0,0,15);
 gun=TEST_GUN;TEST_GUN.used=0;
 TEST_GUN.due=level.time+50;TEST_GUN.handler=12;
 cod1TurretResourceEpoch=0;
 assert(TurretScriptedDue(&gun,model,1,scriptedCurrent,&owner));
 assert(!cod1TurretFrameBusyEpoch&&gun.pose.bones==model->skeleton.boneCount);
 if(model==&loaded)assert(draws==9&&gun.restPitch==expected.pitch[8]);
 else assert(!draws&&gun.restPitch==-90&&gun.pose.bones==3);
 for(int fault=0;fault<=total;fault++){
  autoSetup(1,1);pool[35].activation=-2;
  TEST_GUN.placed.convergenceMs=2600;
  assert(C1TP_BuildPose(model,TEST_GUN.controls,0,&idle));
  assert(C1TP_WorldMuzzle(&idle,ent.r.currentOrigin,ent.r.currentAngles,&TEST_GUN.flash));
  gun=original=TEST_GUN;TEST_GUN.used=0;
  cod1TurretResourceEpoch=0;scriptChecks=0;failAt=fault;
  int ok=TurretScriptedDue(&gun,model,0,scriptedCurrent,&owner);
  assert(!cod1TurretFrameBusyEpoch&&!notes&&!links);
  if(!fault){
   assert(ok&&gun.scan78==6&&reads==1&&sightings==1&&gun.tracking.hasTarget&&
          gun.tracking.lastTickMs==level.time&&gun.poseTick==level.time);
   total=scriptChecks;
  }else assert(!ok&&!memcmp(&gun,&original,sizeof(gun)));
 }
 failAt=0;
 autoSetup(1,1);gun=TEST_GUN;
 assert(!TurretScriptedDue(&gun,model,0,scriptedCurrent,&owner));
 TEST_GUN.used=0;obstruction=1;pool[35].activation=-2;
 assert(C1TP_WorldMuzzle(&idle,ent.r.currentOrigin,ent.r.currentAngles,&TEST_GUN.flash));
 assert(TurretScriptedDue(&gun,model,0,scriptedCurrent,&owner));
 assert(gun.scan78==6&&!gun.tracking.hasTarget&&sightings==1);
 printf("PASS %u-bone scripted gun first/automatic turns and %d owner changes\n",idle.bones,total);
}
int main(void){
 unsigned char model[4096],parts[8192];
 uint32_t lengths[2];
 _setmode(_fileno(stdin),_O_BINARY);
 rifleDefinition();
 assert(fread(lengths,4,2,stdin)==2&&lengths[0]<=sizeof(model)&&lengths[1]<=sizeof(parts));
 assert(fread(model,1,lengths[0],stdin)==lengths[0]&&fread(parts,1,lengths[1],stdin)==lengths[1]);
 assert(C1MR_DecodeResource("mg42_bipod",model,lengths[0],"MG42_bipod1",parts,lengths[1],&loaded));
 scriptedTurns(&loaded);scriptedTicks(&loaded,model,parts,lengths);
 for(int j=0;j<2;j++){
  c1mrResource_t gun;
  char lod[128]={0};
  assert(fread(lengths,4,2,stdin)==2&&lengths[0]<=sizeof(model)&&lengths[1]<=sizeof(parts));
  assert(fread(model,1,lengths[0],stdin)==lengths[0]&&fread(parts,1,lengths[1],stdin)==lengths[1]);
  assert(lengths[0]>30&&memchr(model+30,0,lengths[0]-30)&&strlen((char*)model+30)<sizeof(lod));
  strcpy(lod,(char*)model+30);
  assert(C1MR_DecodeResource("gun",model,lengths[0],lod,parts,lengths[1],&gun));
  scriptedTurns(&gun);scriptedTicks(&gun,model,parts,lengths);
 }
 memset(cod1SentientByEntity,0,sizeof(cod1SentientByEntity));
 memset(cod1Sentients,0,sizeof(cod1Sentients));
 int count=0;
 prePlayer();
 idleRejected();
 pointTests();sentientTests();automaticTests();driveTests();mountedTests();leaveTests();attachedTurns();detachedTurns();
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
    parser.add_argument("archive", type=Path, help="Local pak0.pk3 with the bipod and vehicle guns")
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with zipfile.ZipFile(args.archive) as z:
        names = {name.lower(): name for name in z.namelist()}
        data = bytearray()
        for key in ("mg42_bipod", "vehicle_tank_panzeriv_machinegun", "vehicle_plane_stuka_gun"):
            model = z.read(names["xmodel/" + key])
            lod = model[30:].split(b"\0", 1)[0].decode("ascii").lower()
            parts = z.read(names["xmodelparts/" + lod])
            print(sha256(model).hexdigest(), sha256(parts).hexdigest())
            data.extend(struct.pack("<II", len(model), len(parts)) + model + parts)
    host = (OVERLAY / "gsc_host/g_cod1_turret_host.inc").read_text(encoding="utf-8")
    end = host.index("} C1TRecord;") + len("} C1TRecord;")
    record = host[host.rindex("typedef struct {", 0, end):end]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        shots = (OVERLAY / "gsc_host/g_cod1_turret_shot_host.inc").read_text(encoding="utf-8")
        types = shots[shots.index("typedef struct {int used,damage"):shots.index("static c1tsRandom_t")]
        code = CHECK.replace("@RECORD@", record).replace("@SHOT_TYPES@", types)
        game = (OVERLAY / "gsc_host/g_cod1_gsc_test.c").read_text(encoding="utf-8")
        generic = (OVERLAY / "gsc_host/g_cod1_actor_generic_host.inc").read_text(encoding="utf-8")
        scope = []
        for source, key in [(generic, "static int ActorGenericMapMatches("),
                            (game, "static int GscMapReceiverScope("),
                            (game, "int G_Cod1GscScriptedGunCurrent(")]:
            pos = source.index(key)
            scope.append(source[pos:source.index("\n}", pos) + 2])
        code = code.replace("@SCRIPT_SCOPE@", "\n".join(scope))
        masks = host[host.index("typedef struct {int valid;C1TRecord owner;"):host.index("static c1mrResource_t cod1TurretModel;")]
        start = host.index("int G_Cod1TurretInitialMaskCurrent(")
        masks += host[start:host.index("\n}", start) + 2]
        code = code.replace("@MASK@", masks)
        start = (OVERLAY / "g_cod1_path_entity_registry.inc").read_text(encoding="utf-8")
        pos = start.index("static int Cod1PathEntityTurretCurrent(")
        code = code.replace("@PATH_MASK@", "static int G_Cod1BspTurretMaskCurrent(const GscEntityRef*r){(void)r;return 0;}\n" +
                            start[pos:start.index("\n}", pos) + 2])
        code = code.replace("@SHOT_TURNS@", shots[shots.index("static int TurretShotTurns("):])
        calls = []
        for source, names in [
            ("observation", ("ActorHistoryRead", "ActorObservationReused", "ActorVisibilityBinding")),
            ("map_turret", ("ActorMapTurretOrders", "ActorMapTurretResetOrders")),
            ("spawn_sight", ("ActorSightRequired",)),
        ]:
            relative = "gsc_host/g_cod1_actor_" + source + ".inc"
            unit = next((base / relative) for base in (OVERLAY, GAME) if (base / relative).is_file())
            text = unit.read_text(encoding="utf-8")
            for name in names:
                pos = text.index(" " + name + "(")
                begin, end = text.rindex("static ", 0, pos), text.index("\n}", pos)
                calls.append(text[begin:end + 2])
        code = code.replace("@GUNNER_CALLS@", "\n".join(calls))
        ready = (GAME / "gsc_host/g_cod1_actor_map_ready.inc").read_text(encoding="utf-8")
        pos = ready.index("static int ActorMapDeathSightLease(")
        code = code.replace("@DEATH_SIGHT@", ready[ready.index("static int ActorMapFallingLease("):ready.index("\n}", pos) + 2])
        bank = (GAME / "cod1_precache.h").read_text(encoding="utf-8")
        code = code.replace("@PRECACHE_TYPES@", bank[bank.index("#define COD1_PRECACHE_VERSION"):bank.rindex("#endif")])
        factory = (OVERLAY / "gsc_host/g_cod1_turret_factory.inc").read_text(encoding="utf-8")
        wire = (GAME / "bg_cod1_turret_wire.h").read_text(encoding="utf-8")
        code = code.replace("@PTRS_MODEL@", next(line for line in wire.splitlines()
                            if line.startswith("#define COD1_TURRET_PTRS_MODEL ")))
        code = code.replace("@FACTORY_ROW@", factory[factory.index("typedef struct {"):factory.index("static GscTurretFactoryRow gscFactoryTurretBefore")])
        code = code.replace("@MODEL_STORAGE@", host[host.index("typedef struct {cod1ModelResourceReference_t reference;"):host.index("static C1TRPlaced cod1TurretDefs")])
        code = code.replace("@FACTORY_TURN@", factory[factory.index("typedef struct {", factory.index("static int GscTurretFactoryFrames(")):])
        (path / "turn.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/I" + str(OVERLAY), "/I" + str(GAME), "/I" + str(OVERLAY.parent / "qcommon"),
                        "/I" + str(ROOT / "src/qcommon"), "turn.c", "/link",
                        "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "turn.exe"], input=data, cwd=path, check=True)


if __name__ == "__main__":
    main()
