/* Real native-CoD allocation and authoritative current pose. No donor spawn,
 * no renderer pose readback. Firing admission is a separate guarded contract. */
#include "../bg_cod1_turret_pose.h"
#include "g_cod1_turret_scripted.h"
#include "../bg_cod1_turret_wire.h"
#include "../../qcommon/cod1_turret_animated_pose14.h"
#include "../bg_cod1_turret_target.h"
#include "../g_cod1_turret.h"
#include "g_cod1_turret_animation_bank.inc"
#include "../bg_cod1_turret_bipod.h"
#include "../bg_cod1_turret_constructor14.h"
#define C1T_CAPACITY C1TS14_CAPACITY
typedef struct {
 GscEntityRef owner,actor,target;
 int used,modelIndex,poseTick,pendingStateNotify;
 uint64_t playerSerial;
 int playerItem,playerSpeed,playerAim;
 float playerReach;
 uint32_t playerShots;
 int turretClass;C1TRPlaced placed;
 float controls[3],arc[4];
 int animated;float phases[3],weights[3];
 c1ttConfig_t config;c1ttState_t tracking;
 /* Private +58 records the Sentient which caused bit 0x10. The
  * historical pair alone never establishes a current target. */
 Cod1ObservationTarget attacker58;
 int due,handler,scan78;
 float restPitch;
 c1tpStaticPose_t pose;c1tpWorldFlash_t flash;unsigned nativeContents;int team;
} C1TRecord;
/* A queued key is a request. Only the next placed-gun turn may publish
 * an occupant or wake scripts. A respawn can reuse the player allocation. */
typedef struct {
 GscEntityRef gun,player;
 uint64_t life;
 int frame,tick,leave,heldWeapon;
 float origin[3],base[3],angles[3];
} C1TPlayerKey;
static struct {
 C1TPlayerKey pending,seat;
 int nextShot,busy;
 float distance[C1TR_BIPOD_COUNT];
} cod1TurretPlayer;
static int TurretPlayerOwnerCurrent(C1TRecord*,int,GscEntityRef*);
static int TurretAnimationGunSamples(const C1TRecord *,int,float[3],float[3]);
static C1TRecord cod1Turrets[C1T_CAPACITY];
/* Initial idle mask proof only. A control handoff consumes this snapshot;
 * returning to the old mode/body never enrolls the allocation again. */
typedef struct {int valid;C1TRecord owner;gentity_t body;} C1TMaskRecord;
static C1TMaskRecord cod1TurretMasks[C1T_CAPACITY];
static c1mrResource_t cod1TurretModel;
typedef struct {cod1ModelResourceReference_t reference;
 c1mrResource_t resource;
 C1TRecord rifle;
} C1TScriptedModel;
static C1TScriptedModel cod1ScriptedModels[C1T_CAPACITY];
static C1TRPlaced cod1TurretDefs[C1TR_BIPOD_COUNT];
static c1aw14Skeleton_t *cod1TurretAnimatedSkeleton;
static uint64_t cod1TurretResourceEpoch;
static int cod1TurretBusy;
static uint64_t cod1TurretFrameBusyEpoch;
static int TurretStoragePrivate(const void *p,size_t n) {
 if(ActorOverlap(p,n,&cod1TurretPlayer,sizeof(cod1TurretPlayer)))return 1;
 return ActorOverlap(p,n,cod1ScriptedModels,sizeof(cod1ScriptedModels))||
  ActorOverlap(p,n,cod1TurretMasks,sizeof(cod1TurretMasks))||ActorUnmountedTagPrivate(p,n)||ActorImmediatePrivate(p,n)||ActorGenericPrivate(p,n)||ActorLookPrivate(p,n)||TurretActorTagPrivate(p,n)||TurretShotPrivate(p,n)||TurretActorPublisherPrivate(p,n)||TurretMountedPrivate(p,n)||TurretFitPrivate(p,n)||TurretAnimationPrivate(p,n)||TurretMountPrivate(p,n)||ActorOverlap(p,n,&cod1TurretAnimatedSkeleton,sizeof(cod1TurretAnimatedSkeleton))||ActorOverlap(p,n,cod1TurretAnimatedSkeleton,sizeof(c1aw14Skeleton_t))||TurretBankPrivate(p,n)||ActorOverlap(p,n,cod1Turrets,sizeof(cod1Turrets))||ActorOverlap(p,n,&cod1TurretModel,sizeof(cod1TurretModel))||
  ActorOverlap(p,n,cod1TurretDefs,sizeof(cod1TurretDefs))||ActorOverlap(p,n,&cod1TurretResourceEpoch,sizeof(cod1TurretResourceEpoch))||
  ActorOverlap(p,n,&cod1TurretBusy,sizeof(cod1TurretBusy))||
  ActorOverlap(p,n,&cod1TurretFrameBusyEpoch,sizeof(cod1TurretFrameBusyEpoch))||
  ActorOverlap(p,n,G_Cod1TurretControlHost(),sizeof(GscTurretHost));
}
static void TurretReset(void) {
 memset(&cod1TurretPlayer,0,sizeof(cod1TurretPlayer));
 memset(cod1ScriptedModels,0,sizeof(cod1ScriptedModels));
 memset(cod1TurretMasks,0,sizeof(cod1TurretMasks));
 ActorUnmountedTagReset();ActorImmediateReset();ActorLookReset();ActorGenericReset();TurretActorTagReset();TurretShotReset();TurretActorPublisherReset();TurretMountedReset();TurretFitReset();TurretAnimationReset();TurretMountReset();TurretBankReset();C1AW14_Free(cod1TurretAnimatedSkeleton);cod1TurretAnimatedSkeleton=NULL;
 memset(cod1Turrets,0,sizeof(cod1Turrets));memset(&cod1TurretModel,0,sizeof(cod1TurretModel));
 memset(cod1TurretDefs,0,sizeof(cod1TurretDefs));cod1TurretResourceEpoch=0;cod1TurretBusy=0;cod1TurretFrameBusyEpoch=0;
}
static C1TRecord *TurretFind(const GscEntityRef *ref) {
 int i;if(!ref||!G_Cod1EntitySameAllocation(ref))return NULL;
 for(i=0;i<C1T_CAPACITY;i++)if(cod1Turrets[i].used&&
    !memcmp(&cod1Turrets[i].owner,ref,sizeof(*ref)))return &cod1Turrets[i];
 return NULL;
}
int G_Cod1TurretInitialMaskCurrent(const GscEntityRef *ref) {
 C1TRecord *r,copy;C1TMaskRecord*m;gentity_t body;uint64_t presence;char error[128];
 if(!ref||!cod1EntityActive||!cod1EntityReady||level.spawning||level.restarted||
    cod1TurretBusy||cod1TurretFrameBusyEpoch||!(r=TurretFind(ref))||
    cod1TurretResourceEpoch!=ref->epoch||!cod1TurretAnimatedSkeleton||
    !G_Cod1ActorPresenceRead(ref,&presence,error,sizeof(error))||presence)return 0;
 m=cod1TurretMasks+(r-cod1Turrets);if(!m->valid)return 0;
 copy=*r;body=g_entities[ref->slot];
 if(r->poseTick<m->owner.poseTick||r->poseTick>level.time||
    body.s.cod1TurretTick!=r->poseTick)return 0;
 copy.poseTick=m->owner.poseTick;body.s.cod1TurretTick=m->body.s.cod1TurretTick;
 /* G_RunThink copies inactive RTCW script status, no script is admitted. */
 if(!memcmp(&body.scriptStatusCurrent,&body.scriptStatus,sizeof(body.scriptStatus)))
  body.scriptStatusCurrent=m->body.scriptStatusCurrent;
 return !memcmp(&copy,&m->owner,sizeof(copy))&&!memcmp(&body,&m->body,sizeof(body));
}
static int TurretBodyClass(const C1TRecord *,const char *);
#include "g_cod1_turret_navigation_mask.inc"
static int TurretBlob(const char *path,void *data,int capacity) {
 fileHandle_t file=0;int bytes=trap_FS_FOpenFile(path,&file,FS_READ);
 if(bytes<=0||bytes>capacity||!file){if(file)trap_FS_FCloseFile(file);return 0;}
 memset(data,0,capacity);trap_FS_Read(data,bytes,file);trap_FS_FCloseFile(file);return bytes;
}
static int TurretResources(void) {
 unsigned char model[4096],parts[8192];
 int a,b;c1mrResource_t resource;c1tpStaticPose_t pose;float zero[3]={0,0,0};
 c1aw14Skeleton_t *animated=NULL;uint64_t epoch=cod1EntityEpoch;
 if(cod1TurretResourceEpoch==epoch)return epoch!=0;
 if(!epoch||!cod1EntityActive||!level.spawning||cod1TurretBusy)return 0;
 cod1TurretBusy=1;
 a=TurretBlob("xmodel/mg42_bipod",model,sizeof(model));
 b=TurretBlob("xmodelparts/MG42_bipod1",parts,sizeof(parts));
 if(epoch!=cod1EntityEpoch||!cod1EntityActive||!level.spawning)goto fail;
 if(!a||!b||
    !C1MR_DecodeResource("mg42_bipod",model,a,"MG42_bipod1",parts,b,&resource)||
    resource.skeleton.boneCount!=13||!C1TP_StaticResource(&resource,zero,&pose)||!C1AW14_Decode(parts,b,&animated))goto fail;
 cod1TurretModel=resource;cod1TurretAnimatedSkeleton=animated;animated=NULL;cod1TurretResourceEpoch=epoch;cod1TurretBusy=0;return 1;
fail:C1AW14_Free(animated);cod1TurretBusy=0;return 0;
}
static int TurretBodyClass(const C1TRecord *r,const char *name){
 return r&&name&&!Q_stricmp(name,r->turretClass?"misc_turret":"misc_mg42");
}
/* Placed entities are built before any factory invocation. Both owners
 * allocate from the same 32 indices in first-free order (GAME 233D0). */
int G_Cod1TurretPlacedSlotBusy(unsigned i){
 return i>=C1T_CAPACITY||(cod1Turrets[i].used&&G_Cod1EntitySameAllocation(&cod1Turrets[i].owner));
}
static int TurretDefinition(int index){
 char path[MAX_QPATH],weapon[CW_TEXT_SIZE];cwDef_t def;C1TRPlaced value;
 const char *name;int bytes,ok=0;uint64_t epoch=cod1EntityEpoch;
 if(index<0||index>=C1TR_BIPOD_COUNT||!epoch||cod1TurretResourceEpoch!=epoch||
    !cod1EntityActive||!level.spawning||cod1TurretBusy)return 0;
 if(cod1TurretDefs[index].rifle)return 1;
 cod1TurretBusy=1;name=c1trBipod[index].name;
 if(strlen(name)+sizeof("weapons/sp/")>sizeof(path))goto done;
 strcpy(path,"weapons/sp/");strcat(path,name);
 bytes=TurretBlob(path,weapon,sizeof(weapon));
 if(bytes<=0||epoch!=cod1EntityEpoch||!cod1EntityActive||!level.spawning||
    cod1TurretResourceEpoch!=epoch||!cod1TurretBusy||CW_Parse(&def,name,weapon,bytes)<0||
    !C1TR_BipodDefinition(&def,index,&value)||
    !C1TR_Number(&def,"playerPositionDist",0,1000000,&cod1TurretPlayer.distance[index]))goto done;
 cod1TurretDefs[index]=value;ok=1;
done:if(epoch==cod1EntityEpoch)cod1TurretBusy=0;return ok;
}
static int TurretRecordModule(const C1TRecord *r,char *out,size_t cap){
 int index;const char *name;size_t n;
 if(!r||!r->used||!out||(index=r->placed.index)<0||index>=C1TR_BIPOD_COUNT||
    !r->placed.rifle||r->placed.stance!=c1trBipod[index].stanceId)return 0;
 name=c1trBipod[index].script;
 if(!*name||!memchr(r->placed.weapon.script,0,sizeof(r->placed.weapon.script))||
    strcmp(r->placed.weapon.script,name))return 0;
 n=strlen(name)+sizeof("animscripts/");if(n>cap)return 0;
 strcpy(out,"animscripts/");strcat(out,name);return 1;
}
/* The single-script Training profile requires an unambiguous module.
 * Mixed BSP programs bind the selected gun when its actor mounts. */
int G_Cod1TurretScriptModule(char *out,size_t cap) {
 char name[128],staged[128]={0};size_t n;int i;
 if(!out||!cap||TurretStoragePrivate(out,cap)||!cod1EntityActive||
    !cod1TurretResourceEpoch||cod1TurretResourceEpoch!=G_Cod1EntityMapEpoch()||
    level.spawning||level.restarted||cod1TurretBusy)return 0;
 for(i=0;i<C1T_CAPACITY;i++)if(G_Cod1TurretPlacedSlotBusy(i)){
  if(!TurretRecordModule(cod1Turrets+i,name,sizeof(name))||
     (*staged&&strcmp(name,staged)))return 0;
  strcpy(staged,name);
 }
 n=strlen(staged)+1;if(n==1||n>cap)return 0;
 memcpy(out,staged,n);return 1;
}
static int TurretPrepare(C1TRecord*,int);
static int TurretGunPose(const float*controls,int animated,const float*phases,const float*weights,c1tpStaticPose_t*out){
 c1aw14Pose_t animatedPose;C1TRModel tags;int i;
 c1tpStaticPose_t pose;
 if(animated){
  const c1ab14Clip_t*tracks[3]={cod1TurretGunBodies[0],cod1TurretGunBodies[1],cod1TurretRecoverBody};
  if(!cod1TurretAnimatedSkeleton||!C1TR_Model(&cod1TurretModel,&tags)||
     !C1TAP14_SampleTracks(cod1TurretAnimatedSkeleton,tracks,phases,weights,controls,&animatedPose,3))return 0;
  memset(&pose,0,sizeof(pose));pose.bones=animatedPose.bones;pose.flash=tags.flash;
  for(i=0;i<13;i++){memcpy(pose.q[i],animatedPose.q[i],16);memcpy(pose.p[i],animatedPose.matrix[i]+12,12);}
 }else if(!C1TP_StaticResource(&cod1TurretModel,controls,&pose))return 0;
 *out=pose;return 1;
}
static int TurretPrepare(C1TRecord *r,int now) {
 gentity_t *e;c1tpStaticPose_t pose;c1tpWorldFlash_t flash;
 float phases[3]={0},weights[3]={0};int animated;
 if(!r||!r->used||now!=level.time||now<0||!G_Cod1EntitySameAllocation(&r->owner)||
    cod1TurretResourceEpoch!=r->owner.epoch)return 0;
 e=&g_entities[r->owner.slot];
 if(!TurretBodyClass(r,e->classname)||e->s.modelindex!=r->modelIndex||e->s.cod1TurretActorVersion)return 0;
 animated=TurretAnimationGunSamples(r,now,phases,weights);if(animated<0)return 0;
 if(!TurretGunPose(r->controls,animated,phases,weights,&pose))return 0;
 if(!C1TP_WorldFlash(&pose,e->r.currentOrigin,e->r.currentAngles,&flash))return 0;
 r->pose=pose;r->flash=flash;r->poseTick=now;r->animated=animated;
 memcpy(r->phases,phases,sizeof(phases));memcpy(r->weights,weights,sizeof(weights));
 e->s.cod1TurretVersion=COD1_TURRET_WIRE_VERSION;e->s.cod1TurretEpochLo=(int)(uint32_t)r->owner.epoch;
 e->s.cod1TurretEpochHi=(int)(uint32_t)(r->owner.epoch>>32);e->s.cod1TurretGeneration=(int)r->owner.generation;
 e->s.cod1TurretTick=now;VectorCopy(r->controls,e->s.cod1TurretAngles);
 e->s.cod1TurretAnimated=animated;
 memcpy(e->s.cod1TurretPhases,phases,sizeof(e->s.cod1TurretPhases));
 memcpy(e->s.cod1TurretWeights,weights,sizeof(e->s.cod1TurretWeights));
 e->s.cod1TurretRecovery.phase=phases[2];e->s.cod1TurretRecovery.weight=weights[2];return 1;
}
#include "g_cod1_turret_mount_host.inc"
#include "g_cod1_turret_mount_fit.inc"
#include "g_cod1_turret_animation_host.inc"
#include "g_cod1_actor_generic_host.inc"
#include "g_cod1_turret_mounted_frame.inc"
#include "g_cod1_turret_actor_publisher.inc"
#include "g_cod1_actor_unmounted_publisher.inc"
#include "g_cod1_actor_face_host.inc"
#include "g_cod1_actor_scripted_resources.inc"
#include "g_cod1_actor_face_frame.inc"
static int ActorMapPendingTagLease(const GscEntityRef*,cod1ActorLease_t*);
#define C1_ACTOR_MAP_MUZZLE
#include "g_cod1_actor_pose_read.inc"
#undef C1_ACTOR_MAP_MUZZLE
#include "g_cod1_actor_face_tags.inc"
#include "g_cod1_actor_current_root.inc"
#include "g_cod1_actor_locomotion_resources.inc"
#include "g_cod1_actor_phase_command.inc"
#include "g_cod1_actor_general_root_interval.inc"
#include "g_cod1_actor_scripted_frame.inc"
#include "g_cod1_actor_scripted_prefix.inc"
#include "g_cod1_actor_scripted_record.inc"
#include "g_cod1_actor_scripted_controller.inc"
#include "g_cod1_actor_controller_animation.inc"
#include "g_cod1_turret_actor_tags.inc"
#include "g_cod1_shared_mg.inc"
#include "g_cod1_shared_mg_body.inc"
#include "g_cod1_shared_dobj.inc"
#include "g_cod1_actor_unmounted_tags.inc"
#include "g_cod1_actor_physical_dobj_pose.inc"
#include "g_cod1_turret_shot_host.inc"
#include "g_cod1_turret_player.inc"
#include "g_cod1_turret_player_projectile.inc"
int G_Cod1TurretSpawn(gentity_t *ent) {
 GscEntityRef ref;C1TRecord record;gentity_t original;char *value;int i,j,model,index,turretClass;
 const char *fields[C1TR_OVERRIDE_COUNT]={0};const float *arcs;
 if(!ent||!level.spawning||!G_Cod1MapEntities()||!ent->classname||
    !G_Cod1EntityCapture(ent,&ref)||TurretFind(&ref))return 0;
 turretClass=!Q_stricmp(ent->classname,"misc_turret");
 if(!turretClass&&Q_stricmp(ent->classname,"misc_mg42"))return 0;
 if(!G_SpawnString("weaponinfo","",&value)||(index=C1TR_BipodIndex(value))<0||
    !G_SpawnString("model","",&value)||Q_stricmp(value,"xmodel/mg42_bipod"))return 0;
 for(i=0;i<C1T_CAPACITY;i++)if(!G_Cod1TurretPlacedSlotBusy(i))break;
 if(i==C1T_CAPACITY||!TurretResources()||!TurretDefinition(index)||
    !TurretBankLoad()||!TurretAnimationLoad()||!TurretActorPublisherBegin()||
    !G_Cod1EntitySameAllocation(&ref)||!level.spawning)return 0;
 if(G_Cod1GscFeature47(C1CP47_F_TURRET)==1&&
    (!ActorGenericLookLoad()||!G_Cod1EntitySameAllocation(&ref)||!level.spawning))return 0;
 for(j=0;j<C1TR_OVERRIDE_COUNT;j++)if(G_SpawnString(c1trOverride[j],"",&value))fields[j]=value;
 memset(&record,0,sizeof(record));record.turretClass=turretClass;
 if(!C1TR_Placement(cod1TurretDefs+index,fields,&record.placed)||
    !TurretBodyClass(&record,ent->classname))return 0;
 arcs=record.placed.weapon.arc;
 for(j=0;j<3;j++)if(!C1TP_Finite(ent->s.origin[j],1000000)||!C1TP_Finite(ent->s.angles[j],3600))return 0;
 model=G_ModelIndex(COD1_TURRET_MODEL_ALIAS);
 if(model<=0||model>=MAX_MODELS||!G_Cod1EntitySameAllocation(&ref)||!level.spawning||
    cod1TurretResourceEpoch!=ref.epoch||G_Cod1TurretPlacedSlotBusy(i)||!TurretBodyClass(&record,ent->classname))return 0;
 record.owner=ref;record.used=1;record.modelIndex=model;record.tracking.flags=0x1003u;record.team=3;record.nativeContents=0x200004;
 memcpy(record.arc,arcs,sizeof(record.arc));
 record.config.minPitch=-arcs[2];record.config.maxPitch=arcs[3];
 record.config.minYaw=-arcs[1];record.config.maxYaw=arcs[0];
 record.config.pitchRate=record.placed.weapon.turnSpeed[1];record.config.yawRate=record.placed.weapon.turnSpeed[0];
 if(!C1TT_Config(&record.config))return 0;
 if(level.time<0||level.time>INT_MAX-100)return 0;
 record.scan78=-1;record.handler=13;record.due=level.time+100;record.restPitch=-90;
 record.tracking.lastTickMs=level.time-50;
 original=*ent;
 ent->s.eType=ET_GENERAL;ent->s.modelindex=model;ent->s.groundEntityNum=ENTITYNUM_NONE;
 ent->s.pos.trType=ent->s.apos.trType=TR_STATIONARY;
 G_SetOrigin(ent,ent->s.origin);G_SetAngle(ent,ent->s.angles);
 ent->r.contents=0;ent->r.svFlags|=SVF_USE_CURRENT_ORIGIN;ent->r.svFlags&=~SVF_NOCLIENT;
 ent->flags&=~FL_NODRAW;ent->s.eFlags&=~EF_NODRAW;ent->takedamage=qfalse;
 cod1Turrets[i]=record;
 if(!TurretShotSpawn(&cod1Turrets[i])||!TurretPrepare(&cod1Turrets[i],level.time)){
  if(ActorRefEqual(&cod1Turrets[i].owner,&ref)){
   /* Neither the initial shot record nor the first pose links a body. */
   if(G_Cod1EntitySameAllocation(&ref))*ent=original;
   memset(cod1TurretShots+i,0,sizeof(*cod1TurretShots));memset(&cod1Turrets[i],0,sizeof(record));
  }
  return 0;
 }
 trap_LinkEntity(ent);
 if(!G_Cod1EntitySameAllocation(&ref)||!TurretFind(&ref))return 0;
 memset(cod1TurretMasks+i,0,sizeof(cod1TurretMasks[i]));
 if(!ent->client&&!ent->think&&!ent->touch&&!ent->use&&!ent->die&&!ent->nextthink&&
    !ent->scriptEvents&&!ent->numScriptEvents&&ent->scriptStatus.scriptEventIndex==-1&&
    !ent->r.bmodel&&ent->r.linked&&!ent->r.contents){
  cod1TurretMasks[i].owner=cod1Turrets[i];cod1TurretMasks[i].body=*ent;cod1TurretMasks[i].valid=1;
 }
 return 1;
}
int G_Cod1TurretReadFlash(const GscEntityRef *ref,int now,float point[3],float forward[3]) {
 C1TRecord *r=TurretFind(ref);
 if(!point||!forward||!ActorGoalBuffers(ref,ref?sizeof(*ref):0,point,3*sizeof(float),NULL,0)||
    !ActorGoalBuffers(ref,sizeof(*ref),forward,3*sizeof(float),NULL,0)||ActorOverlap(point,12,forward,12)||
    !cod1EntityReady||!r||!TurretPrepare(r,now))return 0;
 VectorCopy(r->flash.position,point);VectorCopy(r->flash.forward,forward);return 1;
}
/* Preserve the complete caller request across MountRequest's borrowed fence.
 * Native UseTurret only records a request; GetTurret needs committed ownership. */
typedef struct {const GscTurretRequest *input;GscTurretRequest saved;GscTurretReply *out;char *error;size_t size;cod1ActorLease_t lease;int(*current)(void*);void *context;} C1TActorCall;
static int TurretActorCallCurrent(void *opaque){
 C1TActorCall*c=opaque;
 if(!c||!ActorLeaseValid(&c->lease)||memcmp(c->input,&c->saved,sizeof(c->saved))||
    !ActorGoalBuffers(c->input,sizeof(*c->input),c->out,sizeof(*c->out),c->error,c->size)||c->current(c->context)!=1)return 0;
 return cod1EntityReady&&!level.spawning&&!level.restarted&&ActorLeaseValid(&c->lease)&&!memcmp(c->input,&c->saved,sizeof(c->saved))&&c->saved.now_ms==level.time&&
  ActorGoalBuffers(c->input,sizeof(*c->input),c->out,sizeof(*c->out),c->error,c->size);
}
/* 68AC0 clears the request even when another actor owns the gun. Only the
 * matching occupant runs 6BE40 and wakes turretownerchange on the gun. */
/* State 3 Think (6CF97), queued operation 1 (4DCDC) and the
 * no-enemy, empty-route state 4 enter (65270). State 3 exit is empty
 * once the original request has been cleared at the script boundary. */
static int ActorDismountThink(cod1ActorRecord_t *actor,int now){
    cod1ActorLease_t lease;
    cod1ActorCriticalState_t queue;
    cod1ActorTurretMount_t *mount=&actor->turretMount;
    GscEntityRef owner=actor->owner;
    if(!TurretMountLease(&owner,&lease) || !TurretMountNoEnemy(&owner) ||
       now>INT_MAX-2000 || mount->occupiedGun.epoch ||
       actor->defaults.pathWords[(0x6f4-0x374)/4] ||
       actor->defaults.pathWords[(0x6f8-0x374)/4]>>16 ||
       actor->scriptedController.revision==UINT64_MAX)return 0;
    queue=ActorStateQueueKernel(actor);
    if(queue.command_count || queue.top || queue.stack[0]!=3 ||
       !Cod1ActorCriticalAppend(&queue,1,4))return 0;
    queue.stack[0]=4;
    ActorControllerRouteEmptyEnter(actor);
    actor->scriptedController.timer28=500;
    actor->scriptedController.timer2c=now+50;
    actor->scriptedController.timer34=now+2000;
    actor->scriptedController.base_entered_ms=now;
    actor->scriptedController.revision++;
    mount->currentStack[0]=4;
    queue.command_count=0;
    ActorStateQueueCommit(actor,&queue);
    if(g_debugMove.integer)G_Printf("[turret] dismounted actor=%u/%u time=%d state=4\n",
                                   lease.entity.slot,lease.entity.generation,now);
    return 1;
}
static int ActorMapPendingCommand(const cod1ActorRecord_t*,const GscActorAnimationRequest*);
static int TurretActorStop(const cod1ActorLease_t *lease,int now,GscTurretReply *reply){
 cod1ActorTurretMount_t *mount=&cod1Actors[lease->actorIndex].turretMount;
 C1TRecord *gun;
 GscEntityRef occupant;
 if(cod1TurretMountBusyEpoch)return 0;
 reply->kind=GSC_TURRET_RESULT_VOID;
 if(mount->requestedGun.epoch){
    gun=TurretFind(&mount->requestedGun);
    if(!gun)return 0;
    if(ActorRefEqual(&gun->actor,&lease->entity)){
        if(!TurretMountOwnerCurrent(gun,now,&occupant) || !ActorRefEqual(&occupant,&lease->entity))return 0;
        reply->kind=GSC_TURRET_RESULT_OWNER_RELEASED;
        reply->entity=gun->owner;
        if(!ActorDismountTransfer(lease,gun,now))return 0;
        gun->tracking.flags &= ~0x200u;
        memset(&gun->actor,0,sizeof(gun->actor));
        /* Release just the mounted pose/parent. The actor, its VM threads,
         * state stack, allocation serial and claimed-node state stay live. */
        TurretActorPublisherRetire(&lease->entity);
        TurretMountedRetire(&lease->entity);
        TurretFitRetire(&lease->entity);
        TurretAnimationRetire(&lease->entity);
        memset(&mount->occupiedGun,0,sizeof(mount->occupiedGun));
        mount->mounted=0;
        mount->pendingOwnerNotify=mount->pendingStateNotify=mount->pendingStand=0;
    }
 }
 memset(&mount->requestedGun,0,sizeof(mount->requestedGun));
 return 1;
}
/* A server thread may call StopUsingTurret after lethal damage in the
 * last ordinary MAIN. Only an already detached actor can acknowledge
 * this call. It cannot change a gun, release a new owner or mount. */
static int TurretDetachedStopLease(const GscTurretRequest*q,cod1ActorLease_t*l){
 static const GscEntityRef empty={0};
 const cod1ActorRecord_t*a;
 const cod1ActorTurretMount_t*t;
 unsigned i;
 if(q->kind!=GSC_TURRET_STOP_USE||q->now_ms!=level.time||!cod1EntityReady||
    level.spawning||level.restarted||cod1TurretMountBusyEpoch||
    !ActorClockLease(&q->entity,l))return 0;
 a=cod1Actors+l->actorIndex;t=&a->turretMount;
 if(a->alive||a->criticalBusy||!t->initialized||t->serial!=l->serial||
    t->mounted||t->pendingOwnerNotify||t->pendingStateNotify||t->pendingStand||
    !ActorRefEqual(&t->requestedGun,&empty)||!ActorRefEqual(&t->occupiedGun,&empty)||
    !ActorMapPendingCommand(a,NULL))return 0;
 for(i=0;i<C1T_CAPACITY;i++)
  if(cod1Turrets[i].used&&ActorRefEqual(&cod1Turrets[i].actor,&l->entity))return 0;
 return 1;
}
static int TurretActorControl(const GscTurretRequest*input,GscTurretReply*out,char*error,size_t size,int(*current)(void*),void*context){
 C1TActorCall call;GscTurretReply reply;cod1ActorTurretMount_t mount;C1TRecord*r;GscEntityRef owner;int accepted;
 if(!input||!out||!current||!ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),error,size))return 0;
 memset(&call,0,sizeof(call));call.input=input;call.saved=*input;call.out=out;call.error=error;call.size=size;call.current=current;call.context=context;
 memset(&reply,0,sizeof(reply));
 if(!TurretMountLease(&call.saved.entity,&call.lease)){
  cod1ActorLease_t after;
  const cod1ActorScriptedController_t*m;
  uint64_t selection,frame;
  if(!TurretDetachedStopLease(&call.saved,&call.lease))return 0;
  m=&cod1Actors[call.lease.actorIndex].scriptedController;
  selection=m->selectionSerial;frame=m->lastSelectionFrame;
  if(!TurretActorCallCurrent(&call)||!TurretDetachedStopLease(&call.saved,&after)||
     memcmp(&after,&call.lease,sizeof(after))||m->selectionSerial!=selection||m->lastSelectionFrame!=frame)return 0;
  reply.kind=GSC_TURRET_RESULT_VOID;
  *out=reply;return 1;
 }
 if(!TurretActorCallCurrent(&call))return 0;
 if(call.saved.kind==GSC_TURRET_USE){
  if(!G_Cod1TurretMountRequest(&call.saved.entity,&call.saved.argument,call.saved.now_ms,TurretActorCallCurrent,&call,&accepted))return 0;
  reply.kind=GSC_TURRET_RESULT_BOOL;reply.boolean=accepted;
 }else if(call.saved.kind==GSC_TURRET_STOP_USE){
  if(!TurretActorStop(&call.lease,call.saved.now_ms,&reply))return 0;
 }else if(call.saved.kind==GSC_TURRET_GET){
  if(!G_Cod1TurretMountRead(&call.saved.entity,&mount))return 0;
  reply.kind=GSC_TURRET_RESULT_UNDEFINED;
  if(mount.mounted){r=TurretFind(&mount.occupiedGun);if(!r||!TurretMountOwnerCurrent(r,call.saved.now_ms,&owner)||!ActorRefEqual(&owner,&call.saved.entity))return 0;reply.kind=GSC_TURRET_RESULT_ENTITY;reply.entity=r->owner;}
 }else return 0;
 /* There are no callbacks after MountRequest commits. GET's second check is
  * pure ownership/time: querying a callback here could duplicate a USE commit. */
 if(!cod1EntityReady||level.spawning||level.restarted||!ActorLeaseValid(&call.lease)||memcmp(input,&call.saved,sizeof(call.saved))||call.saved.now_ms!=level.time||
    !ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),error,size))return 0;
 *out=reply;return 1;
}
#include "../cod1_gsc/gsc_session.h"
/* 20033290 / 33300 and 33750 / 337C0 mutate the very word that
 * 224DC and 23190 read. The query at 32200 uses the separate state.
 * No update, target acquisition, event or notification is generated here. */
int G_Cod1TurretScriptWord(const GscTurretRequest*q,uint32_t flags,int state,
 uint32_t*next,GscTurretReply*out,char*error,size_t cap){
 unsigned bits;
 GscTurretReply reply={0};
 reply.kind=GSC_TURRET_RESULT_VOID;
 switch(q->kind){
 case GSC_TURRET_SET_MODE:
  if(!memchr(q->mode,0,sizeof(q->mode))||!C1TR_ModeBits(q->mode,&bits))return 0;
  flags=(flags&~3u)|bits;break;
 case GSC_TURRET_SET_ACCURACY:
  /* GAME 33830: a direct GetFloat(0) store at +68, unlike a spawn var. */
  if(q->accuracy.valid!=1||!isfinite(q->accuracy.value)){
   if(error&&cap)snprintf(error,cap,"setTurretAccuracy requires a number");
   return 0;
  }
  memcpy(next,&q->accuracy.value,sizeof(*next));*out=reply;return 1;
 case GSC_TURRET_SET_TEAM:
  /* The selected word is +7C in this case. It never replaces +8 or
   * the occupant's Sentient team. The reader advances +78 separately. */
  if(q->team!=1&&q->team!=2){
   if(error&&cap)snprintf(error,cap,"unknown team, should be 'axis' or 'allies'");
   return 0;
  }
  *next=(uint32_t)q->team;*out=reply;return 1;
 case GSC_TURRET_START_FIRING:flags|=4u;break;
 case GSC_TURRET_STOP_FIRING:flags&=~4u;break;
 case GSC_TURRET_MAKE_UNUSABLE:flags&=~0x1000u;break;
 case GSC_TURRET_MAKE_USABLE:flags|=0x1000u;break;
 case GSC_TURRET_IS_FIRING:
  reply.kind=GSC_TURRET_RESULT_BOOL;reply.boolean=state!=0;break;
 default:return 0;
 }
 *next=flags;*out=reply;return 1;
}
/* GAME 338A0 consults the active +14 identity with bit 0x40. The
 * requested +10 entity may already have changed in the same VM slice. */
int G_Cod1TurretTrackedEntity(uint64_t epoch,uint32_t flags,int hasTarget,uint64_t active,GscEntityRef*out){
 GscEntityRef value={0};
 if(!epoch||!out)return 0;
 if((flags&0x40u)&&active){
  if(!hasTarget||!(uint32_t)active)return 0;
  value.epoch=epoch;value.slot=(uint32_t)active-1;value.generation=(uint32_t)(active>>32);
  if(!value.generation||!G_Cod1EntitySameAllocation(&value))return 0;
 }
 *out=value;
 return 1;
}
int G_Cod1TurretPlacedOwner(const GscEntityRef*ref){return TurretFind(ref)!=NULL;}
typedef struct {
 const C1TRecord*record;
 GscEntityRef actor,target,answer;
 C1TSRecord shot;
 uint64_t epoch;
 uint32_t flags;
 int state,model,team;
} C1TScriptView;
static int TurretScriptView(const GscTurretRequest*q,C1TScriptView*v){
 C1TRecord*r;
 if(!cod1EntityReady||level.spawning||level.restarted||q->now_ms!=level.time||
    !(r=TurretFind(&q->entity))||G_Cod1TurretFactoryOwns(&q->entity)||
    (q->kind==GSC_TURRET_SET_TARGET_ENTITY&&!G_Cod1EntitySameAllocation(&q->argument)))return 0;
 memset(v,0,sizeof(*v));v->record=r;v->actor=r->actor;v->target=r->target;
 v->state=r->tracking.trackingState;v->flags=r->tracking.flags;v->team=r->team;
 v->epoch=cod1TurretResourceEpoch;v->model=r->modelIndex;
 if(q->kind==GSC_TURRET_GET_OWNER&&r->actor.epoch){
  /* GAME 334C0 returns the occupant. A pending UseTurret has no owner. */
  if(!TurretMountOwnerCurrent(r,q->now_ms,&v->answer)||
     !ActorRefEqual(&v->answer,&r->actor))return 0;
 }else if(q->kind==GSC_TURRET_GET_TARGET){
  if(!G_Cod1TurretTrackedEntity(r->owner.epoch,r->tracking.flags,r->tracking.hasTarget,
      r->tracking.targetIdentity,&v->answer))return 0;
 }else if(q->kind==GSC_TURRET_SET_ACCURACY){
  v->shot=cod1TurretShots[r-cod1Turrets];
  if(!v->shot.used||!ActorRefEqual(&v->shot.owner,&q->entity)||
     cod1TurretShotBusyEpoch||cod1TurretShotEpoch!=v->epoch)return 0;
 }
 return v->epoch==q->entity.epoch;
}
static int TurretScriptSet(const GscTurretRequest*input,GscTurretReply*out,char*error,size_t size,
 int(*current)(void*),void*context){
 GscTurretRequest q=*input;C1TScriptView before,after;C1TRecord*r;
 GscTurretReply reply={0};GscEntityRef cleared={0};uint32_t word=0;
 const int target=q.kind==GSC_TURRET_SET_TARGET_ENTITY||q.kind==GSC_TURRET_CLEAR_TARGET;
 if(!TurretScriptView(&q,&before))return 0;
 const int query=q.kind==GSC_TURRET_GET_OWNER||q.kind==GSC_TURRET_GET_TARGET;
 if(query){
  reply.kind=before.answer.epoch?GSC_TURRET_RESULT_ENTITY:GSC_TURRET_RESULT_UNDEFINED;
  reply.entity=before.answer;
 }else if(target)reply.kind=GSC_TURRET_RESULT_VOID;
 else if(!G_Cod1TurretScriptWord(&q,before.flags,before.state,&word,&reply,error,size))return 0;
 if(current(context)!=1||memcmp(input,&q,sizeof(q))||
    !ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),error,size)||
    !TurretScriptView(&q,&after)||memcmp(&before,&after,sizeof(before))||!(r=TurretFind(&q.entity)))return 0;
 if(query){*out=reply;return 1;}
 if(q.kind==GSC_TURRET_SET_ACCURACY)
  memcpy(&cod1TurretShots[r-cod1Turrets].accuracy,&word,sizeof(word));
 else if(target)r->target=q.kind==GSC_TURRET_SET_TARGET_ENTITY?q.argument:cleared;
 else if(q.kind==GSC_TURRET_SET_TEAM)r->team=(int)word;
 else if(q.kind!=GSC_TURRET_IS_FIRING)r->tracking.flags=word;
 *out=reply;return 1;
}
static int TurretControlInvoke(void *unused,const GscTurretRequest *input,GscTurretReply *out,
 char *error,size_t size,int (*current)(void *),void *context) {
 GscTurretRequest q;C1TRecord*r;(void)unused;
 if(!input||!out||!current||!ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),error,size))return 0;
 q=*input;
 /* The initial idle certificate is consumed even if a mutating call fails. */
 if(q.kind!=GSC_TURRET_GET&&q.kind!=GSC_TURRET_IS_FIRING&&q.kind!=GSC_TURRET_GET_OWNER&&
    q.kind!=GSC_TURRET_GET_TARGET&&(r=TurretFind(&q.entity)))
  cod1TurretMasks[r-cod1Turrets].valid=0;
 if(q.kind==GSC_TURRET_SHOOT)return TurretShotInvoke(input,out,error,size,current,context);
 if(q.kind==GSC_TURRET_USE||q.kind==GSC_TURRET_GET||q.kind==GSC_TURRET_STOP_USE)return TurretActorControl(input,out,error,size,current,context);
 return TurretScriptSet(input,out,error,size,current,context);
}
typedef struct {
 const GscTurretRequest*q;
 uint64_t epoch;
 int frame,previous,now;int(*current)(void*);void*ctx;
} C1TMapCall;
static int TurretMapCallScope(const C1TMapCall*l){
 return l->epoch==cod1EntityEpoch&&l->epoch==l->q->entity.epoch&&l->now==level.time&&l->q->now_ms==l->now&&
  l->previous==level.previousTime&&l->frame==level.framenum&&cod1EntityReady&&!level.spawning&&!level.restarted&&
  G_Cod1EntitySameAllocation(&l->q->entity);
}
static int TurretMapCallCurrent(void*p){
 C1TMapCall*l=p;
 return TurretMapCallScope(l)&&l->current(l->ctx)==1&&TurretMapCallScope(l);
}
int G_Cod1MapTurretCommand(void*u,const GscTurretRequest*q,GscTurretReply*out,char*error,size_t size,
 int(*current)(void*),void*ctx){
 C1TMapCall l={q,cod1EntityEpoch,level.framenum,level.previousTime,level.time,current,ctx};
 int factory=G_Cod1TurretFactoryScript(u,q,out,error,size,current,ctx);
 if(factory>=0)return factory;
 if(!gsc_session_map_turret_take(u,q,out,error,size,current,ctx)||!TurretMapCallScope(&l))return 0;
 switch(q->kind){
 case GSC_TURRET_USE:case GSC_TURRET_GET:case GSC_TURRET_STOP_USE:
 case GSC_TURRET_START_FIRING:case GSC_TURRET_STOP_FIRING:case GSC_TURRET_IS_FIRING:
 case GSC_TURRET_MAKE_UNUSABLE:case GSC_TURRET_MAKE_USABLE:case GSC_TURRET_SET_TEAM:
 case GSC_TURRET_GET_OWNER:case GSC_TURRET_GET_TARGET:case GSC_TURRET_SET_ACCURACY:
 case GSC_TURRET_SET_MODE:case GSC_TURRET_SET_TARGET_ENTITY:case GSC_TURRET_CLEAR_TARGET:
  return TurretControlInvoke(NULL,q,out,error,size,TurretMapCallCurrent,&l);
 default:return 0;
 }
}
/* Host capabilities are separately preflighted before admitting an original
 * function. Method availability alone does not certify stand/common/training. */
const GscTurretHost *G_Cod1TurretControlHost(void) {
 static const GscTurretHost host={NULL,TurretControlInvoke};return &host;
}
static int TurretFrameCore(int now,int (*current)(void *),int (*notify)(void *,const GscEntityRef *,const char *),void *context) {
 int i;uint64_t epoch=cod1EntityEpoch;
 if(!current||!notify||!cod1EntityReady||level.spawning||level.restarted||now!=level.time||current(context)!=1)return 0;
 for(i=0;i<C1T_CAPACITY;i++){
  C1TRecord *r=&cod1Turrets[i],next,before;c1ttTransition_t transition;float desired[2];GscEntityRef owner;
  if(!r->used)continue;
  if(!G_Cod1EntitySameAllocation(&r->owner)){memset(r,0,sizeof(*r));continue;}
  if(!TurretPrepare(r,now))return 0;
  before=next=*r;owner=r->owner;
  if(next.target.epoch&&now-next.tracking.lastTickMs>=50){
   if((next.tracking.flags&3u)!=0)return 0; /* Original auto_ai needs actual actor/enemy driver. */
   /* 335D5 stores only the requested reference. The controller, not the
    * script setter, owns the separate active identity and time (21940).
    * Other classes and modes need their own real controller inputs. */
   int live=G_Cod1EntitySameAllocation(&next.target);
   if(live){
    if(!g_entities[next.target.slot].classname||strcmp(g_entities[next.target.slot].classname,"script_origin"))return 0;
    if(!C1TT_BeginTarget(&next.tracking,((uint64_t)next.target.generation<<32)|((uint64_t)next.target.slot+1),now))return 0;
   }
   if(!live||
      !C1TT_Aim(&next.config,next.flash.position,g_entities[next.target.slot].r.currentOrigin,
               g_entities[owner.slot].r.currentAngles,desired)){
    if(!C1TT_RejectTarget(&next.tracking))return 0;
   }else{
    if(!C1TT_Tick(&next.config,&next.tracking,desired,g_entities[next.target.slot].r.currentOrigin,
                  !!(next.tracking.flags&4u),now,&transition))return 0;
    next.pendingStateNotify|=transition.turretStateChange;
    next.controls[0]=next.tracking.pitch;next.controls[1]=next.tracking.yaw;next.controls[2]=next.tracking.pitchCorrection;
   }
   if(current(context)!=1||cod1EntityEpoch!=epoch||!cod1EntityReady||level.spawning||level.restarted||
      !G_Cod1EntitySameAllocation(&owner)||now!=level.time||memcmp(r,&before,sizeof(before)))return 0;
   *r=next;if(!TurretPrepare(r,now))return 0;
  }
  if(r->pendingStateNotify){
   before=*r;
   if(current(context)!=1||cod1EntityEpoch!=epoch||!cod1EntityReady||level.spawning||level.restarted||
      !G_Cod1EntitySameAllocation(&owner)||now!=level.time||memcmp(r,&before,sizeof(before)))return 0;
   r->pendingStateNotify=0;
   /* Outside Session invoke; continuation may delete/unload. Never touch r
    * after notify without recapturing full current allocation. */
   if(!notify(context,&owner,"turretstatechange"))return 0;
   if(current(context)!=1||cod1EntityEpoch!=epoch||!cod1EntityReady||now!=level.time)return 0;
  }
 }
 return 1;
}
int G_Cod1TurretFrame(int now,int (*current)(void *),int (*notify)(void *,const GscEntityRef *,const char *),void *context) {
 uint64_t epoch=cod1EntityEpoch;int ok;
 if(!epoch||cod1TurretFrameBusyEpoch)return 0;
 cod1TurretFrameBusyEpoch=epoch;ok=TurretFrameCore(now,current,notify,context);
 if(ok)ok=TurretShotFrame(now,current,context);
 if(cod1EntityEpoch!=epoch||!cod1EntityReady||level.spawning||level.restarted||now!=level.time)ok=0;
 if(cod1TurretFrameBusyEpoch==epoch)cod1TurretFrameBusyEpoch=0;
 return ok;
}

/* Optional read-only diagnostic of the committed live frame. Disabled by
 * default; it never advances a clock, selects a pose or produces an event. */
void G_Cod1TurretPoseTrace(const GscEntityRef*gun,int now){
 C1TRecord*r;C1TARecord*a;C1TFitProducer*p;C1TMFRecord*f;cod1ActorTurretMount_t*m;int index;
 if(trap_Cvar_VariableIntegerValue("g_cod1GscPoseTrace")!=1||now!=level.time||!gun||!(r=TurretFind(gun)))return;
 index=(int)(r-cod1Turrets);a=cod1TurretAnimations+index;p=cod1TurretFitProducers+index;
 if(!a->used||a->lease.actorIndex>=COD1_ACTOR_CAPACITY||!ActorLeaseValid(&a->lease)||!p->used||p->sample.tick!=now)return;
 m=&cod1Actors[a->lease.actorIndex].turretMount;f=cod1TurretFits+a->lease.actorIndex;
 G_Printf("[R236 pose] t=%d req=%d state=%d target=%u selected=%d pitch=%.7g yaw=%.7g corr=%.7g limit=%.7g flags=%x endpoint=%d rowZ=%.7g relZ=%.7g parentZ=%.7g modelWZ=%.7g modelAZ=%.7g offZ=%.7g actorZ=%.7g\n",now,!!(r->tracking.flags&4u),r->tracking.trackingState,r->target.slot,a->selected,r->controls[0],r->controls[1],r->controls[2],r->tracking.pitchLimit,r->tracking.flags,p->sample.endpoint,p->sample.endpointRootZ,m->relativeOrigin[2],m->parentOrigin[2],p->sample.tagWeapon[14],p->sample.tagAim[14],f->smooth.positionOffset[2],m->actorOrigin[2]);
 G_Printf("[R236 anim] t=%d gunAim=%.7g gunFire=%.7g gunPhase=%.7g actorAim=%.7g actorFire=%.7g actorPhase=%.7g aimRow0=%.7g aimRow1=%.7g aimRow2=%.7g fireRow0=%.7g fireRow1=%.7g fireRow2=%.7g\n",now,a->gunNode[0].currentWeight,a->gunNode[1].currentWeight,a->gunNode[1].phase,a->actorTree[0].node[0].currentWeight,a->actorTree[1].node[0].currentWeight,a->actorTree[1].node[0].phase,a->actorTree[0].node[1].currentWeight,a->actorTree[0].node[2].currentWeight,a->actorTree[0].node[3].currentWeight,a->actorTree[1].node[1].currentWeight,a->actorTree[1].node[2].currentWeight,a->actorTree[1].node[3].currentWeight);
}

int FoleySessionQueueFrameNote(const cod1ActorFaceNote_t *note);
int FoleyRunNoteBucket(const GscEntityRef*,int,uint64_t,const cod1ActorLease_t*,int*);
#include "g_cod1_course_profile46.h"
static const cod1ActorFaceNote_t *foleyDelivering;
int FoleyFrameNoteCurrent(const cod1ActorFaceNote_t *note){
 C1FaceFrameCall *c=cod1FaceFrameOperation;
 const C1FaceFrame *f;
 if(!note||foleyDelivering!=note||!c||!ActorFaceFrameFence(c))return 0;
 f=&c->frame;
 return f->selected&&f->scripted&&f->open&&!f->poisoned&&f->nextNote<f->count&&
     f->count<=C1ANC14_MAX_NOTES&&note->ordinal<C1GA_COUNT&&note->generation&&
     note->generation==c->saved.notify->generation[note->ordinal]&&
     ActorRefEqual(&note->entity,&c->owner)&&c->now==note->produced_ms&&
     note->frame_generation==f->frame&&note->owner_identity==f->identity&&
     note->catalog==f->catalog&&note->runtime==f->runtime&&
     !memcmp(note,&f->notes[f->nextNote],sizeof(*note));
}
static int FoleyPrivateFrameNote(void *ctx,const cod1ActorFaceNote_t *note){
 int ok;
 if(foleyDelivering)return 0;
 foleyDelivering=note;
 ok=FoleyFrameNoteCurrent(note)&&CourseClockQueue46(note)&&FoleyFrameNoteCurrent(note);
 foleyDelivering=NULL;
 return ok;
}
static int MoodyIdleTree(const C1GARecord *);
/* A yielded clock borrows one prepared row, never an old C stack or tree.
 * Commands may change its revision between partial steps; allocation, frame,
 * resources and the current-provider identity must still be the same. */
typedef struct {
 int active,now,previousTime,gameFrame;uint64_t epoch,frame,runtime,catalog,identity,catalogReceipt,resources[5];
 cod1ActorLease_t lease;int(*current)(void*);void *context;
} C1ActorClockContinuation;
static int ActorClockContinuationCurrent(const C1ActorClockContinuation*c,const GscEntityRef*ref,
 int now,uint64_t frame,int(*current)(void*),void*ctx){
 cod1ActorLease_t lease;const C1GARecord*r;const C1FaceFrame*f;uint64_t resources[5];
 if(!c||!c->active||!ref||!current||c->current!=current||c->context!=ctx||now!=level.time||
    now!=c->now||!frame||frame!=c->frame||level.previousTime!=c->previousTime||level.framenum!=c->gameFrame||
    !cod1EntityReady||level.spawning||level.restarted||!c->runtime||!c->catalog||!c->identity||c->catalogReceipt!=cod1GenericReceipt||
    c->epoch!=cod1EntityEpoch||c->epoch!=cod1GenericEpoch||!ActorRefEqual(ref,&c->lease.entity)||
    !ActorGoalLease(ref,&lease)||memcmp(&lease,&c->lease,sizeof(lease)))return 0;
 r=cod1GenericActors+lease.actorIndex;f=cod1FaceFrames+lease.actorIndex;
 if(!r->used||!r->notify||r->tick!=now||r->runtime!=c->runtime||r->catalog!=c->catalog||
    r->notify->ownerIdentity!=c->identity||memcmp(&r->lease,&lease,sizeof(lease))||
    !f->selected||!f->scripted||!f->open||f->done||f->count||f->nextNote||f->suppressed||f->poisoned||
    f->tick!=now||f->frame!=frame||f->gameFrame!=c->gameFrame||f->runtime!=c->runtime||
    f->catalog!=c->catalog||f->identity!=c->identity||memcmp(&f->lease,&lease,sizeof(lease)))return 0;
 ActorPhaseCommandResources(resources);return !memcmp(resources,c->resources,sizeof(resources));
}
static int ActorClockContinuationSave(C1ActorClockContinuation*c,const GscEntityRef*ref,
 const cod1ActorLease_t*expected,int now,uint64_t frame,int(*current)(void*),void*ctx){
 C1ActorClockContinuation next;cod1ActorLease_t lease;const C1GARecord*r;
 if(!c||!current||current(ctx)!=1||!ActorGoalLease(ref,&lease)||memcmp(&lease,expected,sizeof(lease)))return 0;
 r=cod1GenericActors+lease.actorIndex;if(!r->notify)return 0;memset(&next,0,sizeof(next));
 next.active=1;next.now=now;next.previousTime=level.previousTime;next.gameFrame=level.framenum;next.epoch=cod1EntityEpoch;next.frame=frame;
 next.catalogReceipt=cod1GenericReceipt;
 next.runtime=r->runtime;next.catalog=r->catalog;next.identity=r->notify->ownerIdentity;
 next.lease=lease;next.current=current;next.context=ctx;ActorPhaseCommandResources(next.resources);
 if(!ActorClockContinuationCurrent(&next,ref,now,frame,current,ctx))return 0;
 *c=next;return 1;
}
/* GAME 1F3E7..1F43A rechecks the entity flag on every visit to the
 * prepared index. A successful VM drain can set it before a yield.
 * Retain already committed notes and phases. Close just the outstanding
 * step. Its controller must not claim a completed animation advance. */
static int ActorClockSuppressed(const cod1ActorLease_t *l,int now,uint64_t frame){
 const C1FaceFrame *f=cod1FaceFrames+l->actorIndex;
 const C1GARecord *r=cod1GenericActors+l->actorIndex;
 return frame&&f->suppressed&&f->selected&&f->scripted&&!f->open&&!f->done&&!f->poisoned&&
     !f->count&&!f->nextNote&&f->frame==frame&&f->tick==now&&f->gameFrame==level.framenum&&
     r->used&&r->tick==now&&r->notify&&r->notify->ownerIdentity==f->identity&&
     f->runtime==r->runtime&&f->catalog==r->catalog&&!memcmp(&r->lease,l,sizeof(*l))&&
     !memcmp(&f->lease,l,sizeof(*l));
}
static int ActorClockSuppress(const GscEntityRef *ref,const cod1ActorLease_t *l,int now,
                              uint64_t frame,int(*current)(void*),void *ctx){
 C1FaceFrameCall *c=ActorFaceFrameRead(ref,now,current,ctx);
 C1FaceFrame next;
 int ok=0;
 if(!c)return 0;
 next=c->frame;
 if(next.selected&&next.scripted&&next.open&&!next.done&&!next.poisoned&&!next.suppressed&&
    next.frame==frame&&next.tick==now&&next.gameFrame==level.framenum&&!next.count&&!next.nextNote&&
    c->saved.tick==now&&!memcmp(&c->lease,l,sizeof(*l))&&!memcmp(&next.lease,l,sizeof(*l))&&
    (cod1Actors[l->actorIndex].nativeData.entity.nativeEntityFlags&0x10000u)){
     next.open=0;next.suppressed=1;
     ok=ActorFaceFrameCommitMetadata(c,&next);
 }
 ActorFaceFrameLeave(c);
 return ok&&ActorClockSuppressed(l,now,frame);
}
static int FoleyDispatchFrameSliceCore(const GscEntityRef *ref,int now,uint64_t generation,int (*current)(void*),void *ctx,int beforeVm,const cod1ActorLease_t *prepared,C1ActorClockContinuation *continuation,int(*expired)(void)){
 cod1ActorLease_t lease;
 C1FaceFrame *f;
 cod1ActorScriptedController_t *owner;
 int resume=0;
 if(!current || current(ctx)!=1 || !ActorGoalLease(ref,&lease) || now!=level.time)return 0;
 if(continuation&&continuation->active){
  if(!ActorClockContinuationCurrent(continuation,ref,now,generation,current,ctx)||
     (prepared&&memcmp(prepared,&continuation->lease,sizeof(*prepared))))return 0;
  prepared=&continuation->lease;
 }
 if(!ActorScriptedClockSelected(lease.actorIndex))return G_Cod1ActorGenericFrame(ref,now,current,ctx);
 f=cod1FaceFrames+lease.actorIndex; owner=&cod1Actors[lease.actorIndex].scriptedController;
 if(g_debugMove.integer&&now<=250)G_Printf("[Foley private] scripted frame entry slot=%u tick=%d generic=%d gen=%llu frame=%llu entered=%d entered_ms=%d done=%d open=%d count=%d poisoned=%d\n",ref->slot,f->tick,cod1GenericActors[lease.actorIndex].tick,(unsigned long long)generation,(unsigned long long)f->frame,owner->entered,owner->entered_ms,f->done,f->open,f->count,f->poisoned);
 if(!generation || !owner->entered || owner->invalid || !owner->initTask || owner->actorSerial!=lease.serial ||
    memcmp(&lease,&f->lease,sizeof(lease)) || owner->runtime!=f->runtime || owner->catalog!=f->catalog ||
    f->poisoned || f->count)return 0;
 if(prepared){
    if(!beforeVm||memcmp(prepared,&lease,sizeof(lease))||(!ActorStandingBody(cod1GenericActors+lease.actorIndex)&&!ActorRunnerFaceOwner(cod1GenericActors+lease.actorIndex)&&!ActorOrdinaryClockOwner(cod1GenericActors+lease.actorIndex)&&!TrainingJumperAllocation(ref)&&!MoodyIdleTree(cod1GenericActors+lease.actorIndex))||
       !f->open||f->done||f->frame!=generation||f->tick!=now||cod1GenericActors[lease.actorIndex].tick!=now)return 0;
 }else if(f->open)return 0;
 if(f->suppressed&&f->frame==generation)return !prepared&&ActorClockSuppressed(&lease,now,generation);
 if(f->frame==generation && f->tick==now && f->done && cod1GenericActors[lease.actorIndex].tick==now){
    float weight[98]={0},phase[2][21]={{0}},facial[2][25];
    C1GARecord *record=&cod1GenericActors[lease.actorIndex];
    if(!CourseClockSample46(ref,now,weight,phase,facial,current,ctx))return 0;
    if(g_debugMove.integer&&now<2200)G_Printf("[Foley pose] owner=%u/%u tick=%d body880Goal=%g bodyWeight=%g bodyPhase=%g bodyToken=%u face1647Goal=%g faceWeight=%g facePhase=%g faceToken=%u\n",
        ref->slot,ref->generation,now,record->nodes[880].goalWeight,weight[58],phase[0][7],record->notify->flags[880].token,
        record->nodes[1647].goalWeight,weight[59],phase[0][8],record->notify->flags[1647].token);
    return current(ctx)==1;
 }
 if(!f->frame && f->tick==now && owner->entered_ms==now && cod1GenericActors[lease.actorIndex].tick==now)return 1;
 if(!prepared&&!CourseClockBegin46(ref,now,generation,current,ctx)){G_Printf("[Foley private] frame begin refused slot=%u now=%d\n",ref->slot,now);return 0;}
 do{
   cod1ActorLease_t after;
   if(cod1Actors[lease.actorIndex].nativeData.entity.nativeEntityFlags&0x10000u)
    return ActorClockSuppress(ref,&lease,now,generation,current,ctx);
   if(!CourseClockStep46(ref,now,generation,&resume,current,ctx))return 0;
   if(f->open&&!CourseClockDrain46(ref,now,generation,current,FoleyPrivateFrameNote,ctx))return 0;
   if(resume){
    int retired=0;
    if(!CourseClockBucket46(ref,now,generation,beforeVm?&lease:NULL,&retired)||current(ctx)!=1)return 0;
    if(retired)return 1; /* Only the actor work ended. The VM still owns this frame. */
    if(!ActorGoalLease(ref,&after)||
       memcmp(&after,&lease,sizeof(after))||!owner->entered||owner->invalid||owner->actorSerial!=lease.serial||
       owner->runtime!=f->runtime||owner->catalog!=f->catalog||f->poisoned||!f->open||f->count||
       f->frame!=generation||f->tick!=now||memcmp(&lease,&f->lease,sizeof(lease))||
       f->nextNote||f->done||f->suppressed)return 0;
    /* Original GAME2001F42A yields here with the SAME prepared entity index.
     * Do not interrupt a step, packet delivery or the current VM bucket. */
    if(continuation&&expired){
     C1ActorClockContinuation next;int yielded;
     if(!ActorClockContinuationSave(&next,ref,&lease,now,generation,current,ctx))return 0;
     yielded=expired();
     if(current(ctx)!=1||!ActorClockContinuationCurrent(&next,ref,now,generation,current,ctx))return 0;
     if(yielded){*continuation=next;return 2;}
    }
   }
 }while(resume);
 if(g_debugMove.integer&&(generation<8 || (ref->slot==199 && now<=1500)))G_Printf("[Foley private] selected frame owner=%u now=%d gen=%llu closed=%d\n",ref->slot,now,(unsigned long long)generation,!f->open);
 return f->done && !f->open && !f->count && !f->poisoned && current(ctx)==1;
}

static int FoleyDispatchFrameSlice(const GscEntityRef *ref,int now,uint64_t generation,int(*current)(void*),void*ctx,
 int beforeVm,const cod1ActorLease_t*prepared,C1ActorClockContinuation*continuation,int(*expired)(void)){
 int result=FoleyDispatchFrameSliceCore(ref,now,generation,current,ctx,beforeVm,prepared,continuation,expired);
 if(continuation&&result!=2)memset(continuation,0,sizeof(*continuation));
 return result;
}
static int FoleyDispatchFrame(const GscEntityRef *ref,int now,uint64_t generation,int(*current)(void*),void*ctx,
 int beforeVm,const cod1ActorLease_t*prepared){
 return FoleyDispatchFrameSlice(ref,now,generation,current,ctx,beforeVm,prepared,NULL,NULL);
}

int FoleyPrivateDispatch(const GscEntityRef *ref,int now,uint64_t generation,int (*current)(void*),void *ctx){
 return FoleyDispatchFrame(ref,now,generation,current,ctx,0,NULL);
}

/* The original run::main now owns body clearing and animation selection.
 * This retains only the existing motion controller's rate receipt, with the
 * same closed-frame lease. It does not mutate the animation tree. */
int TrainingJumperRunRate(const GscEntityRef *ref,int now,float rate,int(*current)(void*),void *ctx){
 C1FaceFrameCall *c;int ok=0;
 if(!(rate>=.8f&&rate<=1.2f)||!TrainingJumperAllocation(ref)||cod1Actors[trainingJumperOwner.actorIndex].courseRunRate)return 0;
 c=ActorFaceFrameRead(ref,now,current,ctx);if(!c)return 0;
 if(c->frame.open||!c->frame.done||c->saved.tick!=now||c->tree->nodes[892].phase<1)goto done;
 if(!ActorFaceFrameReadCurrent(c))goto done;
 cod1Actors[c->lease.actorIndex].courseRunRate=rate;ok=1;
 done:ActorFaceFrameLeave(c);return ok;
}
int TrainingJumperClock(int now,uint64_t generation,int prepare,int(*current)(void*),void *ctx){
 GscEntityRef ref;cod1ActorLease_t l;const C1FaceFrame *f;
 if(!TrainingJumperRead(&ref))return 1;
 if(!ActorGoalLease(&ref,&l)||!ActorScriptedClockSelected(l.actorIndex)||!current(ctx))return 0;
 f=cod1FaceFrames+l.actorIndex;
 if(f->tick==now&&!f->frame&&!f->open)return 1;
 if(prepare)return CourseClockBegin46(&ref,now,generation,current,ctx);
 if(f->tick!=now||f->frame!=generation||!f->open||f->count||!ActorRefEqual(&f->lease.entity,&ref))return 0;
 {int ok=FoleyDispatchFrame(&ref,now,generation,current,ctx,1,&l);
 if(!ok)G_Printf("[Training jump exit] actor clock refused now=%d frame=%llu open=%d done=%d count=%u\n",now,generation,f->open,f->done,f->count);return ok;}
}
int TrainingMoodyFrame(const GscEntityRef *ref,int now,uint64_t generation,int prepare,int(*current)(void*),void *ctx){
 cod1ActorLease_t lease;const C1FaceFrame *f;
 if(!ActorGoalLease(ref,&lease)||now!=level.time||current(ctx)!=1)return 0;
 if(!ActorScriptedClockSelected(lease.actorIndex))return 1;
 if(!MoodyIdleTree(cod1GenericActors+lease.actorIndex)){G_Printf("[382 frame] MoodyIdleTree refused tick=%d prepare=%d\n",now,prepare);return 0;}
 f=cod1FaceFrames+lease.actorIndex;
 if(f->tick==now&&!f->frame&&!f->open)return 1;
 if(prepare)return CourseClockBegin46(ref,now,generation,current,ctx);
 {int ok=FoleyDispatchFrame(ref,now,generation,current,ctx,1,&lease);if(!ok)G_Printf("[382 frame] dispatch refused tick=%d prepare=%d\n",now,prepare);return ok;}
}
/* End consumers receive only a prepared row from their existing selector.
 * Their native stage owns resume; the common slice retains all command,
 * frame and resource checks. Legacy synchronous entries above stay intact. */
int TrainingJumperClockEndSlice(int now,uint64_t generation,int resume,int(*current)(void*),void*ctx,int(*expired)(void)){
 static C1ActorClockContinuation continuation;
 GscEntityRef ref;cod1ActorLease_t lease;const C1FaceFrame*f;int result=0;
 if(!resume)memset(&continuation,0,sizeof(continuation));
 if(!TrainingJumperRead(&ref)){result=!resume;goto done;}
 if((resume&&!continuation.active)||!ActorGoalLease(&ref,&lease)||
    !ActorScriptedClockSelected(lease.actorIndex)||!current||current(ctx)!=1||now!=level.time)goto done;
 f=cod1FaceFrames+lease.actorIndex;
 if(!resume&&f->tick==now&&!f->frame&&!f->open){result=1;goto done;}
 if(f->tick!=now||f->frame!=generation||!f->open||f->count||!ActorRefEqual(&f->lease.entity,&ref))goto done;
 return FoleyDispatchFrameSlice(&ref,now,generation,current,ctx,1,&lease,&continuation,expired);
 done:memset(&continuation,0,sizeof(continuation));return result;
}
int TrainingMoodyEndSlice(const GscEntityRef*ref,int now,uint64_t generation,int resume,
 int(*current)(void*),void*ctx,int(*expired)(void)){
 static C1ActorClockContinuation continuation;
 cod1ActorLease_t lease;const C1FaceFrame*f;int result=0;
 if(!resume)memset(&continuation,0,sizeof(continuation));
 /* NULL is a cancellation from the owning native selector, not a row. */
 if(!ref||(resume&&!continuation.active)||!ActorGoalLease(ref,&lease)||
    !current||current(ctx)!=1||now!=level.time)goto done;
 if(!ActorScriptedClockSelected(lease.actorIndex)){result=!resume;goto done;}
 if(!MoodyIdleTree(cod1GenericActors+lease.actorIndex))goto done;
 f=cod1FaceFrames+lease.actorIndex;
 if(!resume&&f->tick==now&&!f->frame&&!f->open){result=1;goto done;}
 return FoleyDispatchFrameSlice(ref,now,generation,current,ctx,1,&lease,&continuation,expired);
 done:memset(&continuation,0,sizeof(continuation));return result;
}
static int FoleyPrivateSelectedBeforeVm(const GscEntityRef *ref,int now,uint64_t generation,int (*current)(void*),void *ctx,
 cod1ActorLease_t *lease,C1ActorClockContinuation*continuation,int(*expired)(void)){
 if(!ActorGoalLease(ref,lease) || current(ctx)!=1 || now!=level.time)return 0;
 if(!ActorScriptedClockSelected(lease->actorIndex))return !continuation||!continuation->active;
 return FoleyDispatchFrameSlice(ref,now,generation,current,ctx,1,NULL,continuation,expired);
}

int FoleyPrivateQueuedController(const GscEntityRef *ref,int now,uint64_t frame,uint64_t *serial){
 cod1ActorLease_t lease;
 C1FaceFrame *clock;
 if(!serial || !ref || now!=level.time || !ActorGoalLease(ref,&lease))return -1;
 if(!ActorScriptedClockSelected(lease.actorIndex))return 0;
 if(cod1FaceFrames[lease.actorIndex].suppressed)return ActorClockSuppressed(&lease,now,frame)?0:-1;
 if(cod1Actors[lease.actorIndex].scriptedAux.prefix!=FRESH_PREFIX_QUEUE_COMMITTED){
  const cod1ActorRecord_t *a=cod1Actors+lease.actorIndex;
  if(!a->scriptedController.selectionSerial)return 0;
  if(a->scriptedController.currentSource==1||a->scriptedController.currentSource==2)
   return ActorLocomotionControllerCurrent(a,lease.serial)?0:-1;
  if(!a->scriptedController.entered||a->scriptedController.invalid||a->scriptedController.resumed4||
     a->scriptedController.actorSerial!=lease.serial||a->scriptedController.currentSource!=4||
     a->turretMount.currentTop!=1||a->turretMount.currentStack[1]!=9||
     (a->turretMount.currentStack[0]!=4&&
      !ActorMapScriptedClockOwner(&lease,a,cod1NormalRecords[lease.actorIndex])))return -1;
 }
 clock=cod1FaceFrames+lease.actorIndex;
 if(clock->frame!=frame || clock->tick!=now || !clock->done || clock->open || clock->count || clock->poisoned ||
    memcmp(&lease,&clock->lease,sizeof(lease)))return -1;
 *serial=lease.serial;return 1;
}

/* Transfer only the update responsibility. The canonical tree, phase, goal
 * weights, notify owner, runtime, catalog and actor allocation stay in place. */
static int ActorTransferClockAtMount(const cod1ActorLease_t *l,int now){
 unsigned i;C1FaceFrame *f;C1GARecord *tree;cod1ActorRecord_t *a;
 if(!l||!ActorLeaseValid(l))return 0;
 f=cod1FaceFrames+l->actorIndex;
 if(!f->selected)return 1;
 a=cod1Actors+l->actorIndex;tree=cod1GenericActors+l->actorIndex;
 if(!f->scripted||!f->done||f->open||f->count||f->poisoned||!f->frame||
    f->gameFrame!=level.framenum||f->tick!=now||tree->tick!=now||!tree->used||!tree->nodes||!tree->notify||
    cod1FaceFrameOperation||cod1GenericOperation.busy||cod1ControllerOperation.busy||
    f->runtime!=tree->runtime||f->catalog!=tree->catalog||f->identity!=tree->notify->ownerIdentity||
    memcmp(l,&tree->lease,sizeof(*l))||memcmp(l,&f->lease,sizeof(*l))||cod1NormalRecords[l->actorIndex]||
    a->scriptedController.actorSerial!=l->serial||!a->scriptedController.entered||a->scriptedController.invalid||
    a->scriptedController.selectionSerial||a->scriptedAux.record!=FRESH_AUX_EMPTY||
    a->scriptedAux.link!=FRESH_LINK_UNATTACHED||a->scriptedAux.prefix!=FRESH_PREFIX_UNUSED||
    a->turretMount.currentTop||a->turretMount.currentStack[0]!=4||a->turretMount.mounted)return 0;
 for(i=0;i<C1GA_COUNT;i++){
  if(tree->notify->flags[i].token||tree->notify->pending[i])return 0;
  if(!cod1GenericDefinitions[i].children && (tree->nodes[i].currentWeight||tree->nodes[i].goalWeight) &&
     ActorGenericShuffleIndex(cod1GenericNames[i].name)<0&&C1AL14_Index(cod1GenericNames[i].name)<0)return 0;
 }
 G_Printf("[Foley course] closed unmounted clock owner=%u/%u tick=%d treeRevision=%llu\n",l->entity.slot,l->entity.generation,now,(unsigned long long)tree->revision);
 memset(f,0,sizeof(*f));return 1;
}

/* AI row4 Think has no qualified provider yet. Only the already selected
 * presentation clock can run independently while this exact row stays put. */
static int FoleyReturned4Pain(const cod1ActorRecord_t*a){
 /* A hit between gestures can leave PUSH 7 pending on the held row.
  * It has not taken the body. Verify that the next real gesture can
  * replace it using the shared reducer, without consuming either here. */
 cod1ActorCriticalState_t q=ActorStateQueueKernel(a);
 if(cod1GenericMapOwner.program||!a->alive||a->damageStateUnavailable||a->damageTaken21c<=0||
    !q.native_cell02a4||q.top!=1||q.stack[0]!=4||q.stack[1]!=7||q.command_count!=1||
    q.commands[0].operation!=2||q.commands[0].state!=7)return 0;
 return Cod1ActorScriptedQueuePush(&q)==1&&q.top==1&&q.stack[0]==4&&q.stack[1]==9&&
        q.command_count==1&&q.commands[0].operation==2&&q.commands[0].state==9;
}
static int FoleyReturned4Selection(const GscEntityRef *ref,uint64_t serial,uint64_t selection,int queued,cod1ActorLease_t *selected){
 cod1ActorLease_t lease;
 const cod1ActorRecord_t *actor;
 const cod1ActorScriptedController_t *ctl;
 if(!selection||!ActorGoalLease(ref,&lease)||lease.serial!=serial)return 0;
 actor=cod1Actors+lease.actorIndex;ctl=&actor->scriptedController;
 *selected=lease;
 return ActorScriptedClockSelected(lease.actorIndex)&&ctl->entered&&!ctl->invalid&&ctl->resumed4&&
    ctl->actorSerial==serial&&ctl->selectionSerial==selection&&ctl->currentSource==4&&!ctl->force250&&
    !actor->turretMount.currentTop&&actor->turretMount.currentStack[0]==4&&!actor->turretMount.mounted&&
    (queued ? (actor->critical.command_count==1&&actor->critical.top==1&&actor->critical.stack[0]==4&&
      actor->critical.stack[1]==9&&actor->critical.commands[0].operation==2&&actor->critical.commands[0].state==9) :
      (!actor->critical.command_count||FoleyReturned4Pain(actor)))&&!cod1NormalRecords[lease.actorIndex]&&
    actor->scriptedAux.record==FRESH_AUX_EMPTY&&actor->scriptedAux.link==FRESH_LINK_UNATTACHED&&
    actor->scriptedAux.prefix==(queued?FRESH_PREFIX_QUEUE_COMMITTED:FRESH_PREFIX_UNUSED)&&!cod1ControllerOperation.busy;
}

int FoleyReturnedBodyReleased(const GscEntityRef *ref,uint64_t serial,uint64_t selection){
 cod1ActorLease_t lease;
 if(!FoleyReturned4Selection(ref,serial,selection,0,&lease))return 0;
 const cod1ActorRecord_t*a=cod1Actors+lease.actorIndex;
 return (a->critical.top==0&&a->critical.stack[0]==4)||FoleyReturned4Pain(a);
}

static int FoleyReturned4Owner(const GscEntityRef *ref,uint64_t serial,uint64_t selection,int now,uint64_t frame,int queued){
 cod1ActorLease_t lease;
 const C1FaceFrame *clock;
 const C1GARecord *tree;
 const cod1ActorScriptedController_t *ctl;
 if(!frame||now!=level.time||!FoleyReturned4Selection(ref,serial,selection,queued,&lease))return 0;
 ctl=&cod1Actors[lease.actorIndex].scriptedController;
 clock=cod1FaceFrames+lease.actorIndex;tree=cod1GenericActors+lease.actorIndex;
 return tree->used&&tree->tick==now&&tree->runtime==ctl->runtime&&tree->catalog==ctl->catalog&&
    !memcmp(&tree->lease,&lease,sizeof(lease))&&!memcmp(&clock->lease,&lease,sizeof(lease))&&
    clock->runtime==tree->runtime&&clock->catalog==tree->catalog&&clock->frame==frame&&clock->tick==now&&
    clock->done&&!clock->open&&!clock->count&&!clock->poisoned;
}
int FoleyReturned4PoseCurrent(const GscEntityRef*ref,uint64_t serial,uint64_t selection,int now,uint64_t frame){
 return FoleyReturned4Owner(ref,serial,selection,now,frame,0);
}
int FoleyReturned4RepeatQueued(const GscEntityRef*ref,uint64_t serial,uint64_t selection,int now,uint64_t frame){
 return FoleyReturned4Owner(ref,serial,selection,now,frame,1);
}

static int ActorHasNormalRecord(unsigned index){return index<COD1_ACTOR_CAPACITY && cod1NormalRecords[index]!=NULL;}

/* Only the unmounted runner's real INIT can install this clock. A GetEye
 * request may then arrive every VM bucket. Tick once before that bucket,
 * under the live level/Session lease, without advancing AI state or notes. */
typedef struct {
 unsigned next,count,stage;
 GscEntityRef instructor;
 cod1ActorLease_t instructorLease,speaking[COD1_ACTOR_CAPACITY];
 C1ActorClockContinuation continuation;
} CourseClockCursor;

static int CourseClockRunner(CourseClockCursor *cursor,unsigned i,int now,uint64_t frame,
                             int (*current)(void*),void *ctx){
  const C1FaceFrame *f=cod1FaceFrames+i;
  cod1ActorLease_t lease;
  const cod1ActorRecord_t *a;
  lease=f->lease;
  if(lease.actorIndex!=i||!ActorLeaseValid(&lease)){G_Printf("[474C course boundary] tick=%d line=%d\n",now,__LINE__);return 0;}
  if(!g_entities[lease.entity.slot].targetname||strcmp(g_entities[lease.entity.slot].targetname,"runner"))return 1;
  a=cod1Actors+i;
  /* Native ordinary MAIN now has an explicit retained selection. Advance
   * its canonical prepared tree before VM just as the initial standing
   * owner, including a genuine critical8 transition. No second clock. */
  if((!ActorOrdinaryClockOwner(cod1GenericActors+i)&&
     (!a->scriptedController.entered||a->scriptedController.invalid||a->scriptedController.selectionSerial||
      a->turretMount.mounted||a->turretMount.currentTop||a->turretMount.currentStack[0]!=4||
      cod1NormalRecords[i]||a->scriptedAux.record!=FRESH_AUX_EMPTY||a->scriptedAux.prefix!=FRESH_PREFIX_UNUSED))||
     !cod1GenericActors[i].notify||f->count||f->open||f->poisoned){G_Printf("[474C course boundary] tick=%d line=%d\n",now,__LINE__);return 0;}
  if(ActorGenericNamedActive(cod1GenericActors+i)){
   if((!ActorStandingBody(cod1GenericActors+i)&&!ActorRunnerFaceOwner(cod1GenericActors+i)&&!ActorOrdinaryClockOwner(cod1GenericActors+i))||
      !ActorFaceFrameClosure(cod1GenericActors+i)){G_Printf("[474C course boundary] tick=%d line=%d\n",now,__LINE__);return 0;}
   cursor->speaking[cursor->count++]=lease;
  }else if(!FoleyPrivateDispatch(&lease.entity,now,frame,current,ctx)||!ActorLeaseValid(&lease)){G_Printf("[474C course boundary] tick=%d line=%d\n",now,__LINE__);return 0;}
 return 1;
}
static int TrainingCourseClockStepsCore(CourseClockCursor *cursor,const GscEntityRef *instructor,
    int now,uint64_t frame,int (*current)(void*),void *ctx,int (*expired)(void)){
 if(!frame||now!=level.time||!current||current(ctx)!=1)return 0;
 if(cursor->stage==0){
  if(instructor)cursor->instructor=*instructor;
  else memset(&cursor->instructor,0,sizeof(cursor->instructor));
  cursor->stage=1;
 }else if(instructor?!ActorRefEqual(instructor,&cursor->instructor):cursor->instructor.epoch!=0)return 0;
 while(cursor->stage==1 && cursor->next<COD1_ACTOR_CAPACITY){
  unsigned i=cursor->next++;
  if(!cod1FaceFrames[i].selected||!cod1FaceFrames[i].scripted)continue;
  if(!CourseClockRunner(cursor,i,now,frame,current,ctx))return 0;
  if(expired && expired())return 2;
 }
 if(cursor->stage==1){cursor->stage=2;cursor->next=0;}
 /* An actual notetrack can wake scripts that read either actor's eye tag.
  * Make Elder's current tick available before Foley can wake a waiter. Then
  * finish Elder's already-open frame after the other actor poses are current. */
 while(cursor->stage==2 && cursor->next<cursor->count){
  const cod1ActorLease_t *l=&cursor->speaking[cursor->next++];
  if(!CourseClockBegin46(&l->entity,now,frame,current,ctx))return 0;
  if(expired && expired())return 2;
 }
 if(cursor->stage==2){cursor->stage=3;cursor->next=0;}
 if(cursor->stage==3){
  if(instructor){
   int result=FoleyPrivateSelectedBeforeVm(instructor,now,frame,current,ctx,&cursor->instructorLease,&cursor->continuation,expired);
   if(!result||current(ctx)!=1){G_Printf("[474C course boundary] tick=%d line=%d\n",now,__LINE__);return 0;}
   if(result==2){if(!ActorClockContinuationCurrent(&cursor->continuation,instructor,now,frame,current,ctx))return 0;return 2;}
  }
  cursor->stage=4;cursor->next=0;
  if(cursor->count && expired && expired())return 2;
 }
 while(cursor->next<cursor->count){
  const cod1ActorLease_t *l=&cursor->speaking[cursor->next];int result;
  if(!ActorLeaseValid(l)){if(cursor->continuation.active||!G_Cod1EntityDeleteRetiredIdentity(&l->entity,l)){G_Printf("[474C course boundary] tick=%d line=%d\n",now,__LINE__);return 0;}++cursor->next;continue;}
  result=FoleyDispatchFrameSlice(&l->entity,now,frame,current,ctx,1,l,&cursor->continuation,expired);
  if(!result||current(ctx)!=1){G_Printf("[474C course boundary] tick=%d line=%d\n",now,__LINE__);return 0;}
  if(result==2){if(!ActorClockContinuationCurrent(&cursor->continuation,&l->entity,now,frame,current,ctx))return 0;return 2;}
  ++cursor->next;
  /* A note can retire the whole course. Once the last actor finishes,
   * return completion before the outer scheduler checks its deadline. */
  if(cursor->next < cursor->count && expired && expired())return 2;
 }
 return 1;
}
static int TrainingCourseClockSteps(CourseClockCursor*cursor,const GscEntityRef*instructor,
 int now,uint64_t frame,int(*current)(void*),void*ctx,int(*expired)(void)){
 int result=TrainingCourseClockStepsCore(cursor,instructor,now,frame,current,ctx,expired);
 if(result!=2)memset(&cursor->continuation,0,sizeof(cursor->continuation));
 return result;
}
int TrainingCourseClocksBeforeVm(const GscEntityRef *instructor,int now,uint64_t frame,
                                 int (*current)(void*),void *ctx){
 CourseClockCursor cursor;
 cursor.stage=cursor.next=cursor.count=0;memset(&cursor.continuation,0,sizeof(cursor.continuation));
 return TrainingCourseClockSteps(&cursor,instructor,now,frame,current,ctx,NULL);
}
int FoleySameBucketRetirement(const GscEntityRef *,const cod1ActorLease_t *);
int TrainingCourseClocksBeforeVmSlice(const GscEntityRef *instructor,int now,uint64_t frame,
    int (*current)(void*),void *ctx,int resume,int (*expired)(void)){
 static CourseClockCursor cursor;
 if(!resume){cursor.stage=cursor.next=cursor.count=0;memset(&cursor.continuation,0,sizeof(cursor.continuation));}
 /* After Foley's step, the remaining runners own their individual leases.
  * A note can commit the original instructor's deletion before we resume. */
 if(instructor&&!G_Cod1EntitySameAllocation(instructor)){
  if(!resume || cursor.stage!=4 || !FoleySameBucketRetirement(instructor,&cursor.instructorLease)){memset(&cursor.continuation,0,sizeof(cursor.continuation));return 0;}
  if(g_debugMove.integer)G_Printf("[Training course] resumed after committed instructor retirement tick=%d remaining=%u\n",
                                  now,cursor.count-cursor.next);
 }
 return TrainingCourseClockSteps(&cursor,instructor,now,frame,current,ctx,expired);
}

/* A real idle face may span a new body request. Before the normal record
 * commits, only its live input tree or its own staged tree has authority. */
/* Named standing animation on the placed, unmounted instructor. The same
 * allocation may enter a normal-record gesture after this selection. */
static int ActorSpeakingFaceLeaf(unsigned source){
 int index=ActorScriptedIndex(source);
 return ActorFaceLeafIndex(source)>=0 || (index>=0 && !C1ASB14_Body(index));
}
static int MoodyIdleTree(const C1GARecord *tree){
 const cod1ActorLease_t *lease=&tree->lease;
 const cod1ActorRecord_t *a;
 const gentity_t *e;
 if(lease->actorIndex>=COD1_ACTOR_CAPACITY || !ActorLeaseValid(lease) || !tree->notify ||
    !ActorScriptedClockSelected(lease->actorIndex))return 0;
 a=cod1Actors+lease->actorIndex;e=g_entities+lease->entity.slot;
 return e->targetname && !strcmp(e->targetname,"moody") && e->classname &&
    !strcmp(e->classname,"actor_ally_airborne_officer_thompson") && e->health>0 &&
    a->scriptedController.entered && !a->scriptedController.invalid && a->scriptedController.actorSerial==lease->serial &&
    a->scriptedController.runtime==tree->runtime && a->scriptedController.catalog==tree->catalog &&
    !a->turretMount.mounted && a->scriptedAux.link==FRESH_LINK_UNATTACHED;
}
static int MoodyStopped(const C1GARecord *tree){
 const cod1ActorRecord_t *a;
 if(!MoodyIdleTree(tree))return 0;a=cod1Actors+tree->lease.actorIndex;
 return !a->turretMount.currentTop && a->turretMount.currentStack[0]==4 &&
    !a->critical.top && !a->critical.command_count && !cod1NormalRecords[tree->lease.actorIndex] &&
    a->scriptedAux.record==FRESH_AUX_EMPTY && a->scriptedAux.prefix==FRESH_PREFIX_UNUSED &&
    (!a->goal.assigned || (a->motion.arrived && !a->motion.moving && !a->motion.blocked &&
       a->motion.notified==a->goal.assignment && a->motion.assignment==a->goal.assignment));
}
static int MoodyNamedIdle(const C1GARecord *tree){
 return MoodyIdleTree(tree) && tree->notify->flags[889].token==890 && tree->notify->generation[889] &&
    !strcmp(ActorGenericName(tree,889),"idleanim");
}
/* The original scripted prefix queues row9 before constructing its body
 * record. The existing idle tree remains owned during that exact queue state.
 * This predicate permits observation/clock closure, never queue consumption. */
static int MoodyQueuedIdle(const C1GARecord *tree){
 const cod1ActorRecord_t *a;
 if(!MoodyNamedIdle(tree))return 0;a=cod1Actors+tree->lease.actorIndex;
 return ActorControllerFreshDomain(a)&&!a->scriptedController.selectionSerial&&
  !a->scriptedController.resumed4&&!a->turretMount.currentTop&&a->turretMount.currentStack[0]==4&&
  !cod1NormalRecords[tree->lease.actorIndex]&&a->critical.command_count==1&&
  a->critical.top==1&&a->critical.stack[0]==4&&a->critical.stack[1]==9&&
  a->critical.commands[0].operation==2&&a->critical.commands[0].state==9&&
  a->scriptedAux.actorSerial==tree->lease.serial&&a->scriptedAux.revision&&
  a->scriptedAux.revision<UINT64_MAX&&a->scriptedAux.admitted==1&&
  a->scriptedAux.record==FRESH_AUX_EMPTY&&a->scriptedAux.prefix==FRESH_PREFIX_QUEUE_COMMITTED;
}
int G_Cod1MoodyIdleNeeded(const GscEntityRef *ref,int *needed){
 cod1ActorLease_t lease;
 const C1GARecord *tree;
 if(!needed || !ActorGoalBuffers(ref,sizeof(*ref),needed,sizeof(*needed),NULL,0) || !ActorGoalLease(ref,&lease))return 0;
 tree=cod1GenericActors+lease.actorIndex;
 if(!MoodyIdleTree(tree) || !ActorRefEqual(ref,&tree->lease.entity))return 0;
 *needed=MoodyStopped(tree) ? (MoodyNamedIdle(tree)?2:1) : 0;
 return 1;
}
static int FoleyConstructingIdleOwner(const C1GARecord *tree){
 const C1NormalOperation *op=&cod1NormalOperation;
 const cod1ActorRecord_t *actor;
 const C1GARecord *live;
 unsigned index=tree->lease.actorIndex;
 unsigned clip,j;
 int staged;
 if(index>=COD1_ACTOR_CAPACITY||op->checking||!ActorNormalScope(op)||
    memcmp(&op->record->lease,&tree->lease,sizeof(tree->lease))||!ActorLeaseValid(&tree->lease))return 0;
 actor=cod1Actors+index;live=cod1GenericActors+index;clip=op->q.animation.ordinal;
 if(!actor->scriptedController.entered||actor->scriptedController.invalid||
    actor->scriptedController.resumed4||actor->scriptedController.currentSource!=4||
    !actor->scriptedController.selectionSerial||actor->turretMount.mounted||
    actor->turretMount.currentTop!=1||actor->turretMount.currentStack[0]!=4||
    actor->turretMount.currentStack[1]!=9||!C1ASB14_Body(ActorScriptedIndex(clip)))return 0;
 staged=op->frame!=NULL;
 if(staged){
  if(op->frame!=cod1FaceFrameOperation||tree!=&op->frame->stage||
     !op->record->present||op->record->revision!=1||op->record->value.clip!=clip||
     !tree->notify||tree->notify->flags[clip].token!=clip+1||
     strcmp(ActorGenericName(tree,clip),op->q.notify))return 0;
 }else if(tree!=live||op->record->present||op->record->revision)return 0;
 for(j=0;j<C1ASB14_COUNT;j++){
  unsigned n=c1asb14Additional[2+j].ordinal;
  if(C1ASB14_Body(j)&&tree->notify->flags[n].token&&(!staged||n!=clip) &&
     !(n==889 && !staged && MoodyNamedIdle(tree)))return 0;
 }
 return 1;
}
static int FoleyNormalIdleOwner(const C1GARecord*r){
 unsigned i=r->lease.actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const C1NormalRecord*normal=cod1NormalRecords[i];
 unsigned j;
 if(!normal)return FoleyConstructingIdleOwner(r);
 if(!normal->present||!normal->revision||normal->runtime!=r->runtime||
    normal->catalog!=r->catalog||normal->resources!=cod1ScriptedResources.revision||
    memcmp(&normal->lease,&r->lease,sizeof(r->lease))||!ActorLeaseValid(&r->lease)||
    a->scriptedAux.record!=FRESH_AUX_OWNED||!a->scriptedController.entered||
    a->scriptedController.invalid||a->scriptedController.resumed4||
    a->turretMount.currentTop!=1||a->turretMount.currentStack[0]!=4||
    a->turretMount.currentStack[1]!=9)return 0;
 if(normal->value.clip)return C1ASB14_Body(ActorScriptedIndex(normal->value.clip));
 for(j=0;j<C1ASB14_COUNT;j++)
  if(C1ASB14_Body(j)&&r->notify->flags[c1asb14Additional[2+j].ordinal].token)return 0;
 return 1;
}

/* The eye reset is outside the start constructor and runs only on a committed scripted body. */
static int ActorOwnedEyeResetBody(const C1GARecord *tree,unsigned *body){
 unsigned i=tree->lease.actorIndex,clip;
 const C1NormalRecord *record;
 if(i>=COD1_ACTOR_CAPACITY||!tree->notify||tree->tick!=level.time||
    !(record=cod1NormalRecords[i])||!FoleyNormalIdleOwner(tree))return 0;
 clip=record->value.clip;
 /* 431B0 cleared the clip and its body token on natural completion.
  * The same leased record still owns this frame until its next update.
  * FoleyNormalIdleOwner already excluded every named body in this case. */
 if(!clip){
  if(!record->value.firstUpdate||record->updated<record->created)return 0;
  *body=0;
  return 1;
 }
 /* 36E38 has removed the old name, but the original record remains
  * owned until the DC40 replacement runs. A disjoint Look subtree can
  * change during this interval, with all named clocks still fenced. */
 if(clip<C1GA_COUNT && !tree->notify->flags[clip].token && !tree->notify->pending[clip]){
  const cod1ActorRecord_t *a=cod1Actors+i;
  const gentity_t *e=g_entities+tree->lease.entity.slot;
  if(e->targetname && !strcmp(e->targetname,"foley") && e->classname &&
     !strcmp(e->classname,"actor_ally_airborne_officer_thompson") &&
     C1ASB14_Body(ActorScriptedIndex(clip)) && a->critical.command_count==1 &&
     a->critical.commands[0].operation==1 && a->critical.commands[0].state==9 &&
     a->scriptedAux.prefix==FRESH_PREFIX_QUEUE_COMMITTED && a->scriptedAux.link==FRESH_LINK_UNATTACHED){
   *body=0;return 1;
  }
 }
 if(clip>=C1GA_COUNT||tree->notify->flags[clip].token!=clip+1||
    !tree->notify->generation[clip]||strcmp(ActorGenericName(tree,clip),"single anim"))return 0;
 *body=clip;
 return 1;
}
