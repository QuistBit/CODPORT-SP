/* GAME's unanimated gun is sampled from the map's actual LOD0. The VFS
 * view is checked against every ordered part in the registered ENGINE
 * resource. A cache entry has no entity, world transform or frame state. */
#include "../bg_cod1_asset_path.h"
static int TurretRegistered(const cod1ModelResourceReference_t*ref,
 int(*current)(void*),void*ctx){
 cod1ModelResourceReference_t q=*ref,expected,result={0};
 q.operation=COD1_MODEL_RESOURCE_VALIDATE;
 expected=q;
 return current(ctx)==1&&trap_Cod1ModelResourceReference(&q,&result)==1&&
   !memcmp(&q,&expected,sizeof(q))&&!memcmp(&q,&result,sizeof(q))&&current(ctx)==1;
}
static void*TurretAsset(const char*path,int*length,int(*current)(void*),void*ctx){
 fileHandle_t file=0;
 int bytes;
 void*data=NULL;
 if(!current(ctx))return NULL;
 bytes=trap_FS_FOpenFile(path,&file,FS_READ);
 if(!file)return NULL;
 if(bytes>0&&bytes<=16*1024*1024&&current(ctx)){
  data=calloc(1,(size_t)bytes);
  if(data)trap_FS_Read(data,bytes,file);
 }
 trap_FS_FCloseFile(file);
 if(!current(ctx)){free(data);return NULL;}
 *length=bytes;
 return data;
}
static const c1mrResource_t*TurretScriptedModel(const cod1TurretStep_t*work,
 int(*current)(void*),void*ctx){
 const cod1ModelResourceReference_t*ref=&work->resource;
 C1TScriptedModel*entry;
 c1mrResource_t candidate={0};
 char path[sizeof("xmodelparts/")+C1MR_NAME_MAX]="xmodelparts/";
 int size,ok;
 void*data;
 if((unsigned)work->pool>=C1T_CAPACITY||ref->operation!=COD1_MODEL_RESOURCE_QUERY||
    !Cod1PrecacheName(ref->name,1)||!TurretRegistered(ref,current,ctx))return NULL;
 entry=cod1ScriptedModels+work->pool;
 if(!memcmp(ref,&entry->reference,sizeof(*ref)))return &entry->resource;
 data=TurretAsset(ref->name,&size,current,ctx);
 if(!data)return NULL;
 ok=C1MR_DecodeModel(data,(size_t)size,&candidate.model);
 free(data);
 if(!ok||!C1AssetPath(candidate.model.lodName[0],C1MR_NAME_MAX,1))return NULL;
 strcpy(path+sizeof("xmodelparts/")-1,candidate.model.lodName[0]);
 data=TurretAsset(path,&size,current,ctx);
 if(!data)return NULL;
 ok=C1MR_CompleteResource(ref->name,candidate.model.lodName[0],data,(size_t)size,&candidate);
 free(data);
 if(!ok||!candidate.skeleton.boneCount||candidate.skeleton.boneCount>=C1MR_BONES_MAX)return NULL;
 for(unsigned i=0;i<candidate.skeleton.boneCount;i++){
  cod1ModelResourceReference_t q=*ref;
  cod1ModelPartNameResult_t part={0};
  if(trap_Cod1ModelPartName(&q,(int)i,&part)!=1||!current(ctx)||memcmp(&q,ref,sizeof(q))||
     part.count!=(int)candidate.skeleton.boneCount||!memchr(part.name,0,sizeof(part.name))||
     strcmp(part.name,candidate.skeleton.boneName[i]))return NULL;
 }
 if(!TurretRegistered(ref,current,ctx))return NULL;
 entry->resource=candidate;entry->reference=*ref;
 return &entry->resource;
}
int G_Cod1ScriptedTurretStep(cod1TurretStep_t*step,int(*current)(void*),void*ctx){
 C1TRecord gun={0};
 c1ttState_t*s=&gun.tracking;
 const c1mrResource_t*model;
 const C1TS14Record*d;
 cod1TurretStep_t work;
 if(!step||!current||!current(ctx)||cod1TurretFrameBusyEpoch||!TurretScriptedMapSelected())return 0;
 work=*step;
 if(work.owner.epoch!=cod1EntityEpoch||!G_Cod1EntitySameAllocation(&work.owner)||
    !work.modelIndex||g_entities[work.owner.slot].s.modelindex!=work.modelIndex||
    TurretFind(&work.owner)||G_Cod1TurretPlacedSlotBusy((unsigned)work.pool))return 0;
 model=TurretScriptedModel(&work,current,ctx);
 if(!model||!current(ctx)||memcmp(step,&work,sizeof(work)))return 0;
 d=&work.record;
 gun.owner=work.owner;gun.used=1;gun.target=work.target;gun.modelIndex=work.modelIndex;
 gun.team=d->team;gun.scan78=d->private78;gun.restPitch=d->restPitch;
 gun.placed.rangeSquared=d->rangeSquared;gun.placed.convergenceMs=d->convergenceMs;
 gun.config.minPitch=d->pitchMin;gun.config.maxPitch=d->pitchMax;
 gun.config.minYaw=d->yawMin;gun.config.maxYaw=d->yawMax;
 gun.config.pitchRate=work.pitchRate;gun.config.yawRate=work.yawRate;
#ifdef COD1_TURRET_WEAPON
 if(work.playerSerial){
  C1TRModel tags;
  const C1TRecord*previous=&cod1ScriptedModels[work.pool].rifle;
  if(!C1TR_Tags(model,&tags)||tags.aim<0||work.playerFireMs<=0||
     work.playerItem<=0||work.playerSpeed<=0||!(work.playerReach>0))return 0;
  gun.playerSerial=work.playerSerial;gun.handler=12;gun.playerAim=tags.aim;
  gun.playerItem=work.playerItem;gun.playerSpeed=work.playerSpeed;
  gun.playerReach=work.playerReach;gun.placed.weapon.fireMs=work.playerFireMs;
  if(previous->playerSerial==work.playerSerial&&ActorRefEqual(&previous->owner,&gun.owner)){
   gun.actor=previous->actor;gun.playerShots=previous->playerShots;
  }
 }
#endif
 *s=work.tracking;
 s->flags=(uint32_t)d->flags;s->trackingState=d->state;s->pitchLimit=d->pitchLimit;
 gun.controls[0]=s->pitch;gun.controls[1]=s->yaw;gun.controls[2]=s->pitchCorrection;
 if(!TurretScriptedDue(&gun,model,work.first,current,ctx)||
    !TurretRegistered(&work.resource,current,ctx)||memcmp(step,&work,sizeof(work)))return 0;
 work.tracking=*s;
 work.record.flags=(int32_t)s->flags;work.record.state=s->trackingState;
 work.record.private78=gun.scan78;work.record.restPitch=gun.restPitch;
 work.record.targetChanged=s->targetChangedMs;
 memcpy(work.record.targetPoint,s->trackedPoint,sizeof(work.record.targetPoint));
#ifdef COD1_TURRET_WEAPON
 if(work.playerSerial)cod1ScriptedModels[work.pool].rifle=gun;
#endif
 *step=work;
 return 1;
}
