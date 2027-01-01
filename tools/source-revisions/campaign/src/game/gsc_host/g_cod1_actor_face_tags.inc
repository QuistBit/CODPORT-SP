#include "g_cod1_actor_tag_matrix584.h"
#include "../../qcommon/cod1_actor_source_channels14.h"
/* Include after face resource/current-tree owner. Resource bank is borrowed
 * synchronously from ActorFaceSamplerBank and must NEVER be freed here. */
#include "g_cod1_actor_dobj_bones.h"
#include "../g_cod1_actor_face_tags.h"
#include "../g_cod1_actor_scripted_frame.h"
#include "../../qcommon/cod1_actor_tags14.h"

/* Binding a clip's bone names to one model depends only on registered
 * resources. The animation weights, phases and actor transform are per query. */
typedef struct {
 c1ast14Bank_t bank;
 uint64_t lookRevision,faceRevision,scriptedRevision;
 int valid;
} C1FaceTagBinding;
typedef struct C1FActorTagResource {
 struct C1FActorTagResource *next;
 uint64_t epoch;
 cod1ActorModelComposition_t composition;
 c1ad14Resource_t *full;
 /* Covers only this published node and its immutable successor list. */
 TurretClipExtent storage;
 C1FaceTagBinding binding[2];
 uint64_t sourceRevision;c1asc14Cache_t sourceCache;
} C1FActorTagResource;
typedef struct {
 const GscEntityRef *borrowed;
 const char *name;
 char copiedName[128];
 uint64_t serial,faceRevision,scriptedRevision,sourceRevision,jumperRevision;int scripted,sourcePose,jumper;
 GscEntityRef actor;
 cod1ActorLease_t lease;
 cod1ActorRecord_t actorBefore;
 gentity_t entityBefore;
 C1GARecord genericBefore;
 uint64_t treeOwnerIdentity;
 float origin[3],angles[3],weights[98],phases[2][21];
 int now;
 int (*current)(void*);
 void *context;
 const C1ActorPoseRead *poseRead;
 /* All staged allocations remain private across FS callbacks. */
 void *models[8],*parts[8],*readBuffer;
 size_t modelBytes[8],partBytes[8],readBytes;
 c1ad14Resource_t *stageFull;
 C1FActorTagResource *stageResource;
 int buildingComposition;
} C1FActorTagCall;
static uint64_t ActorSourceTagRevision(uint64_t);
static int ActorSightTagOwned(const C1FActorTagCall*,uint64_t*);
static int ActorSightDeathTagLease(C1FActorTagCall*);
#ifdef G_COD1_ACTOR_TAG_FX_H
static int ActorTagFxReadCurrent(void *);
static int ActorTagFxDeathLease(const GscEntityRef *,cod1ActorLease_t *);
static int ActorTagFxOwned(const C1FActorTagCall *,uint64_t *,int);
#endif
static int ActorMapDropCurrent(void*);
static int ActorMapCollisionCurrent(void*);
static int ActorLookFence(void*);
static int ActorMapDeathPoseLease(const GscEntityRef*,cod1ActorLease_t*);
static int ActorMapDeathSightLease(const GscEntityRef*,cod1ActorLease_t*);
static int ActorMapSuppressedDeath(const cod1ActorRecord_t*,const C1FaceFrame*);
static int ActorMapDeathHeadLease(C1FActorTagCall*);
static int ActorMapPendingTagLease(const GscEntityRef*,cod1ActorLease_t*);
/* A round can be traced by GSC before the next Actor visit. In that
 * interval a selected, falling body has the same committed frame as
 * its head. 59693 changes the collision contents on the Actor visit,
 * independently of the 400 -> 401 sight detach. Do not advance either
 * clock here. Require both the pre-Actor read and the physical body. */
static int ActorMapPriorHitLease(const GscEntityRef*ref,cod1ActorLease_t*l,
 const C1ActorPoseRead*read){
 C1ActorPoseRead prior;
 const cod1ActorRecord_t*a;
 const C1FaceFrame*f;
 const int borrowed=read!=NULL;
 unsigned i;
 if(!borrowed){
  if(!ActorPoseReadBeginMode(ref,level.time,&prior,C1_POSE_DEATH_HIT))return 0;
  read=&prior;
 }
 i=read->header.lease.actorIndex;
 if(i>=COD1_ACTOR_CAPACITY||read->pendingMuzzle!=C1_POSE_DEATH_HIT||
    !read->scripted||!read->frame||!ActorRefEqual(ref,&read->header.lease.entity)||
    (borrowed&&!ActorPoseReadAllowed(cod1GenericActors+i,level.time,read)))return 0;
 a=cod1Actors+i;f=cod1FaceFrames+i;
 if(a->alive||a->turretMount.currentStack[0]!=6||a->mapPath.frame!=read->frame||
    a->nativeData.entity.nativeContents!=COD1_SPATIAL_ACTOR_CONTENTS||
    !a->spatial.linked||a->spatial.busy||!f->done||f->suppressed||f->nextNote)return 0;
 *l=read->header.lease;return 1;
}
/* A shot can run between the face pass and the target's Actor
 * visit. In the current VM bucket the tree may still be open. Only
 * the exact waiting owner with no undelivered notes may lend its
 * pose for collision. Do not grant the same phase to setters. */
static int ActorMapCurrentHitLease(const GscEntityRef*ref,cod1ActorLease_t*l){
 const cod1ActorRecord_t*a;
 const C1FaceFrame*f;
 if(!ActorMapFallingLease(ref,l,1))return 0;
 a=cod1Actors+l->actorIndex;f=cod1FaceFrames+l->actorIndex;
 return !a->alive&&a->turretMount.currentStack[0]==6&&a->spatial.linked&&!a->spatial.busy&&
        a->nativeData.entity.nativeContents==COD1_SPATIAL_ACTOR_CONTENTS&&
        f->tick==level.time&&f->gameFrame==level.framenum&&f->frame>a->mapPath.frame&&
        f->frame-a->mapPath.frame==1&&!f->poisoned&&!f->count&&
        !f->nextNote&&!memcmp(&f->lease,l,sizeof(*l))&&
        /* A manually stepped death tree still owns the body until
         * its contents change. It has no open or completed pass. */
        (f->suppressed?ActorMapSuppressedDeath(a,f):
         f->open?(!f->done&&G_Cod1GscMapPathPartial(l,f->identity,f->frame)):f->done);
}
static int ActorMapDeathHitLease(const GscEntityRef*ref,cod1ActorLease_t*l){
 return ActorMapDeathPoseLease(ref,l)||ActorMapCurrentHitLease(ref,l)||ActorMapPriorHitLease(ref,l,NULL);
}
static int ActorMapDropTagOwned(const C1FActorTagCall*,uint64_t*);
static int ActorMapEyeTagOwned(const C1FActorTagCall*,uint64_t*);
static int ActorMapEyeTagStep(C1FActorTagCall*);
static int ActorMapEyeTagInputsHeld(const C1FActorTagCall*);
static int ActorMapLocalPoseOwned(const C1FActorTagCall*);
static const c1ab14Clip_t*ActorSightClip(const C1FActorTagCall*,unsigned);
static int ActorSourceTagSample(C1FActorTagCall*,C1FActorTagResource*,c1ab14Accumulator_t*,unsigned*);
static int ActorPronePosePacket(const cod1ActorRecord_t*,int,float[6]);
static int ActorSourceTagChannels(C1FActorTagCall*,C1FActorTagResource*,const c1DObjBonePlan_t*,
 const float[6],c1ab14Accumulator_t*,unsigned*);

static C1FActorTagResource *cod1FaceTagResources;
static uint64_t cod1FaceTagBusy,cod1FaceTagSerial;
static int cod1FaceTagExhausted;
static C1FActorTagCall *cod1FaceTagOperation;

static int ActorFaceTagResourceRanges(const void *p,size_t n,const c1ad14Resource_t *r,TurretClipExtent *build){
 unsigned j;
 if(!r)return 0;
 if(TurretClipRange(p,n,r,sizeof(*r),build)||TurretClipRange(p,n,r->assembly,sizeof(*r->assembly),build))return 1;
 for(j=0;j<8;j++)if(r->raw[j]&&TurretClipRange(p,n,r->raw[j],sizeof(*r->raw[j]),build))return 1;
 return 0;
}
static int ActorFaceTagResourcePrivate(const void *p,size_t n,const c1ad14Resource_t *r){
 return ActorFaceTagResourceRanges(p,n,r,NULL);
}
/* Publish only after the final provider fence. Binding caches can change
 * inside these objects. The allocation addresses, raw slots and successor
 * links stay fixed until ActorFaceTagReset retires the entire list. */
static void ActorFaceTagPublish(C1FActorTagResource *slot){
 TurretClipExtent *all=&slot->storage;
 slot->next=cod1FaceTagResources;
 if(slot->next){
  *all=slot->next->storage;
  if(!all->lo||all->lo>all->hi){all->lo=0;all->hi=UINTPTR_MAX;}
 }else{all->lo=UINTPTR_MAX;all->hi=0;}
 TurretClipRange(NULL,0,slot,sizeof(*slot),all);
 ActorFaceTagResourceRanges(NULL,0,slot->full,all);
 cod1FaceTagResources=slot;
}
static int ActorFaceTagListMayOverlap(const C1FActorTagResource *head,const void *p,size_t n){
 const uintptr_t a=(uintptr_t)p;
 if(!head)return 0;
 if(!p||!n||n>UINTPTR_MAX-a||!head->storage.lo||head->storage.lo>head->storage.hi)return 1;
 return !(a>head->storage.hi||(a<head->storage.lo&&n<=head->storage.lo-a));
}
static int ActorFaceTagPrivate(const void *p,size_t n){
 C1FActorTagCall *c=cod1FaceTagOperation;C1FActorTagResource*r;unsigned i;
 if(ActorOverlap(p,n,cod1ActorServerBones,sizeof(cod1ActorServerBones))||
 ActorOverlap(p,n,&cod1FaceTagResources,sizeof(cod1FaceTagResources))||
 ActorOverlap(p,n,&cod1FaceTagBusy,sizeof(cod1FaceTagBusy))||
 ActorOverlap(p,n,&cod1FaceTagSerial,sizeof(cod1FaceTagSerial))||
 ActorOverlap(p,n,&cod1FaceTagExhausted,sizeof(cod1FaceTagExhausted))||
 ActorOverlap(p,n,&cod1FaceTagOperation,sizeof(cod1FaceTagOperation)))return 1;
 /* Only the committed list can be excluded. Always revisit the active
  * operation, its staging objects and all borrowed buffers below. */
 if(ActorFaceTagListMayOverlap(cod1FaceTagResources,p,n))
  for(r=cod1FaceTagResources;r;r=r->next)
   if(ActorOverlap(p,n,r,sizeof(*r))||ActorFaceTagResourcePrivate(p,n,r->full))return 1;
 if(!c)return 0;
 if(ActorOverlap(p,n,c,sizeof(*c))||ActorOverlap(p,n,c->stageResource,sizeof(*c->stageResource))||
 ActorOverlap(p,n,c->readBuffer,c->readBytes)||ActorFaceTagResourcePrivate(p,n,c->stageFull))return 1;
 for(i=0;i<8;i++)if(ActorOverlap(p,n,c->models[i],c->modelBytes[i])||ActorOverlap(p,n,c->parts[i],c->partBytes[i]))return 1;
 return 0;
}
static void ActorFaceTagReset(void){
 C1FActorTagResource*r,*next;unsigned i;
 for(i=0;i<COD1_ACTOR_CAPACITY;++i)ActorFaceBonesRetire(i);
 if(cod1FaceTagSerial==UINT64_MAX)cod1FaceTagExhausted=1;
 else cod1FaceTagSerial++;
 for(r=cod1FaceTagResources;r;r=next){next=r->next;C1AD14_Free(r->full);free(r);}cod1FaceTagResources=NULL;
 /* Keep an active caller's busy/private staging until that caller unwinds. */
}
static int ActorFaceTagUninterrupted(void *ctx){(void)ctx;return 1;}
/* GetEye can run inside initialize before SetPoseMovement installs run.
 * Admit the actual current jump/fade tree through its existing closure;
 * the mover's later render selector is deliberately not the query gate. */
static int ActorJumperSourceTagSelected(const C1GARecord*r){
 if(!r||!r->nodes||!TrainingJumperAllocation(&r->lease.entity)||
    memcmp(&r->lease,&trainingJumperOwner,sizeof(r->lease))||!ActorFaceFrameClosure(r))return -1;
 return ActorSourcePoseSelection(r);
}
static int ActorFaceTagJumperCurrent(const C1FActorTagCall*c){
 return c&&c->jumperRevision&&TrainingJumperAllocation(&c->actor)&&
  !memcmp(&c->lease,&trainingJumperOwner,sizeof(c->lease))&&
  ActorJumperReady(c->actor.epoch)&&c->jumperRevision==cod1JumperResources.revision;
}
/* The issued node scan may read a new DObj before its first animation.
 * A missing graph anywhere else is still an error. */
static int ActorFaceInitialSight(const C1FActorTagCall*c){
 return !c->genericBefore.used&&!c->scripted&&!c->poseRead&&!c->treeOwnerIdentity&&
    c->sourcePose==2&&ActorSightTagOwned(c,NULL);
}
static int ActorFaceTagCurrent(const C1FActorTagCall *c){
 const char *end;
 const cod1ActorRecord_t *a;const C1GARecord *g;
 if(!c||cod1FaceTagOperation!=c||cod1FaceTagExhausted||c->serial!=cod1FaceTagSerial||
 (c->sourcePose==3?!ActorMapLocalPoseOwned(c):c->sourcePose==2?!ActorSightTagOwned(c,NULL):c->sourcePose&&(!c->sourceRevision||c->sourceRevision!=ActorSourceTagRevision(c->actor.epoch)))||
 (c->jumper&&!ActorFaceTagJumperCurrent(c))||
 c->faceRevision!=cod1FaceResources.revision||!ActorFaceReady(c->actor.epoch)||c->scriptedRevision!=cod1ScriptedResources.revision||c->scripted!=ActorScriptedClockSelected(c->lease.actorIndex)||(c->scripted&&!ActorScriptedReady(c->actor.epoch))||
 /* These are two read-only inputs. They may overlap one another. */
 !(end=memchr(c->copiedName,0,sizeof(c->copiedName)))||
 !ActorGoalRanges(c->borrowed,sizeof(*c->borrowed),c->name,(size_t)(end-c->copiedName)+1,NULL,0)||
 memcmp(c->borrowed,&c->actor,sizeof(c->actor))||memcmp(c->name,c->copiedName,(size_t)(end-c->copiedName)+1)||
 !ActorLeaseValid(&c->lease)||!cod1EntityReady||level.spawning||level.restarted||c->now!=level.time)return 0;
 a=cod1Actors+c->lease.actorIndex;g=cod1GenericActors+c->lease.actorIndex;
 return (!a->turretMount.mounted||((c->sourcePose==2||c->sourcePose==3)&&
   c->scripted&&ActorMapMountedPhysical(&c->lease)))&&
  a->dobj.present&&!a->dobj.busy&&!a->dobj.summary.skippedCount&&
 a->dobj.summary.modelCount==c->actorBefore.modelComposition.descriptorCount&&
 R242ExactATRBytesEqual(a,&c->actorBefore,sizeof(*a))&&R242ExactATRBytesEqual(g_entities+c->actor.slot,&c->entityBefore,sizeof(c->entityBefore))&&
 ActorGenericReadOwnerCurrent(g,&c->genericBefore,c->treeOwnerIdentity)&&
 (g->used?ActorPoseReadAllowed(g,c->now,c->poseRead):ActorFaceInitialSight(c));
}
static int ActorMapSightEnclosed(const C1FActorTagCall*);
static int ActorFaceTagFence(C1FActorTagCall *c){
 int local;
 if(!ActorFaceTagCurrent(c))return 0;
 if(c->sourcePose==3&&c->current==ActorLookFence)return ActorMapEyeTagStep(c);
 /* Classify before the callback. Only the synchronous path-bound sight
  * reader checks local data without a provider or a watched resource.
  * Every other reader may retire the allocation and needs both checks. */
 local=ActorMapSightEnclosed(c);
 return c->current(c->context)==1&&(local||ActorFaceTagCurrent(c));
}
static void *ActorFaceTagRead(C1FActorTagCall *c,const char *path,size_t *size){
 fileHandle_t f=0;void *p=NULL;int n=trap_FS_FOpenFile(path,&f,FS_READ);
 if(!ActorFaceTagFence(c)||n<1||n>16*1024*1024||!f)goto done;
 p=calloc(1,(size_t)n);if(!p)goto done;c->readBuffer=p;c->readBytes=(size_t)n;
 trap_FS_Read(p,n,f);
 if(!ActorFaceTagFence(c)){free(p);p=NULL;}else *size=(size_t)n;
done:
 if(f)trap_FS_FCloseFile(f);
 if(!ActorFaceTagFence(c)){free(p);p=NULL;}
 c->readBuffer=NULL;c->readBytes=0;return p;
}
/* ActorFaceTagReset retires all accepted registrations with the map. A
 * different tag, order, weapon or head reuses the already registered XModel
 * under its exact full path. The current composition is always rebuilt.
 * The first pass asks only for existence. Never retain a view across FS,
 * owner or map callbacks. In particular a reset during a later read can
 * dispose the entire list including every earlier match. */
static int ActorFaceTagPart(uint64_t epoch,const char *model,c1at14RegisteredPart_t *view){
 const C1FActorTagResource *s;unsigned k;
 for(s=cod1FaceTagResources;s;s=s->next){
  const c1ad14Resource_t *r=s->full;
  if(s->epoch!=epoch||!r||!r->assembly||
     r->assembly->count!=s->composition.descriptorCount)continue;
  for(k=0;k<r->assembly->count;k++){
   if(strcmp(model,s->composition.descriptors[k].model))continue;
   if(view){
    view->model=r->assembly->part+k;
    view->bind=r->assembly->bind+k;
    view->raw=r->raw[k];
   }
   return 1;
  }
 }
 return 0;
}
static int ActorFaceTagAssemble(C1FActorTagCall *c,const c1at14Input_t files[8]){
 c1at14Input_t input[8];
 c1at14RegisteredPart_t parts[8]={0};
 const cod1ActorModelComposition_t *a=&c->actorBefore.modelComposition;
 unsigned i;
 for(i=0;i<a->descriptorCount;i++){
  input[i]=files[i];
  if(c->models[i])continue;
  if(!ActorFaceTagPart(c->actor.epoch,a->descriptors[i].model,parts+i))return 0;
  input[i].partsName=parts[i].model->partsName;
 }
 return C1AD14_CreateRegistered(input,a->descriptorCount,parts,&c->stageFull);
}
static C1FActorTagResource *ActorFaceTagResource(C1FActorTagCall *c){
 C1FActorTagResource *slot=NULL; c1at14Input_t input[8];
 char partNames[8][128],path[256];c1mrModelHeader_t header;unsigned i;
 for(slot=cod1FaceTagResources;slot;slot=slot->next){
  if(slot->epoch==c->actor.epoch&&slot->full&&
  !memcmp(&slot->composition,&c->actorBefore.modelComposition,sizeof(c->actorBefore.modelComposition)))return slot;
 }
 if(!c->actorBefore.modelComposition.descriptorCount||c->actorBefore.modelComposition.descriptorCount>8||c->stageResource)return NULL;
 /* Private until all resource reads and owner fences have completed. The
  * per-composition descriptor limit remains eight; cache entries are not
  * limited by that unrelated number. All entries retire with the map. */
 c->stageResource=calloc(1,sizeof(*c->stageResource));if(!c->stageResource)return NULL;
 c->buildingComposition=1;slot=c->stageResource;
 memset(input,0,sizeof(input));
 for(i=0;i<c->actorBefore.modelComposition.descriptorCount;i++){
  const char *model=c->actorBefore.modelComposition.descriptors[i].model,*tag=c->actorBefore.modelComposition.descriptors[i].tag;
  if(!memchr(model,0,128)||strncmp(model,"xmodel/",7)||!C1DT_String(tag))return NULL;
  input[i].modelName=model+7;input[i].tag=tag;
  if(ActorFaceTagPart(c->actor.epoch,model,NULL))continue;
  c->models[i]=ActorFaceTagRead(c,model,c->modelBytes+i);
  if(!c->models[i]||!C1MR_DecodeModel(c->models[i],c->modelBytes[i],&header)||!C1MR_CopyName(header.lodName[0],partNames[i]))return NULL;
  Com_sprintf(path,sizeof(path),"xmodelparts/%s",partNames[i]);c->parts[i]=ActorFaceTagRead(c,path,c->partBytes+i);
  if(!c->parts[i])return NULL;
  input[i].model=c->models[i];input[i].modelBytes=c->modelBytes[i];input[i].parts=c->parts[i];input[i].partsBytes=c->partBytes[i];
  input[i].partsName=partNames[i];
 }
 if(!ActorFaceTagAssemble(c,input)||!ActorFaceTagFence(c)||slot->full)return NULL;
 slot->epoch=c->actor.epoch;slot->composition=c->actorBefore.modelComposition;slot->full=c->stageFull;c->stageFull=NULL;
 ActorFaceTagPublish(slot);c->stageResource=NULL;return slot;
}
static const c1ast14Bank_t *ActorFaceTagBank(C1FActorTagResource *model,int scripted){
 C1FaceTagBinding *binding=&model->binding[scripted!=0];
 uint64_t epoch=cod1EntityEpoch;
 if(!epoch||model->epoch!=epoch||!model->full)return NULL;
 if(scripted?!ActorScriptedReady(epoch):!ActorFaceReady(epoch))return NULL;
 if(!binding->valid||binding->lookRevision!=cod1GenericLookRevision||
    binding->faceRevision!=cod1FaceResources.revision||
    (scripted&&binding->scriptedRevision!=cod1ScriptedResources.revision)){
  c1ast14Bank_t built;
  if(!(scripted?ActorScriptedSamplerBank(model->full,&built):ActorFaceSamplerBank(model->full,&built)))return NULL;
  binding->bank=built;
  binding->lookRevision=cod1GenericLookRevision;
  binding->faceRevision=cod1FaceResources.revision;
  binding->scriptedRevision=cod1ScriptedResources.revision;
  binding->valid=1;
 }
 return &binding->bank;
}
/* No script runs while the model hierarchy or the final matrix is built.
 * The caller checks the actor again before releasing its output. */
static c1DObjBones_t *ActorFacePrepareBones(C1FActorTagCall *c,C1FActorTagResource *r,unsigned bone,
 const float facial[2][25]){
 c1DObjBones_t *cache;
 C1ActorXAnim *tree=ActorXAnimAcquire(&c->genericBefore);
 C1ActorBoneKey key={0};
 c1DObjBonePlan_t plan;
 c1ab14Accumulator_t compact[128];
 if(!tree || !tree->tree.serverPoseRevision)return NULL;
 key.epoch=c->actor.epoch;key.entityGeneration=c->actor.generation;
 key.treeOwner=c->treeOwnerIdentity;key.topology=c->actorBefore.dobj.summary.topologySerial;
 key.pose=tree->tree.serverPoseRevision;key.face=c->faceRevision;
 key.scripted=c->scriptedRevision;key.source=c->sourceRevision;key.jumper=c->jumperRevision;
 key.look=cod1GenericLookRevision;key.provider=c->sourcePose?2:c->scripted?1:0;
 if(c->sourcePose&&!ActorPronePosePacket(&c->actorBefore,c->now,key.controller))return NULL;
 cache=ActorServerBonesFor(c->lease.actorIndex,r->full,&key);
 if(!cache || !(bone==C1DOBJ_PLAN_ALL?C1DObjPlanAll(cache,&plan):C1DObjPlanBone(cache,bone,&plan)))return NULL;
 if(plan.count){
  if(c->sourcePose){
   unsigned bones;
   if(!ActorSourceTagChannels(c,r,&plan,key.controller,compact,&bones))return NULL;
  }else{
   const c1ast14Bank_t *bank=ActorFaceTagBank(r,c->scripted);
   c1ast14Node_t nodes[C1ASB14_NODES];
   if(!bank || !(c->scripted?C1ASB14_NodesFull(c->weights,c->phases,facial,nodes):
                             C1AFU14_Nodes(c->weights,c->phases,nodes)) ||
      !C1AST14_SampleBones(bank,nodes,c->scripted?C1ASB14_NODES:C1AFU14_NODES,
                           plan.lane,plan.count,compact,128))return NULL;
  }
  if(!C1DObjBuildBones(cache,&plan,compact))return NULL;
 }
 return cache;
}
static int ActorFaceQueryBones(C1FActorTagCall *c,C1FActorTagResource *r,unsigned bone,
 const float facial[2][25],float matrix[16]){
 c1DObjBones_t*cache=ActorFacePrepareBones(c,r,bone,facial);
 return cache&&C1DObjWorldTag(cache,bone,c->origin,c->angles,matrix);
}
static void ActorFaceTagRelease(C1FActorTagCall*c){
 unsigned i;
 if(c){for(i=0;i<8;i++){free(c->models[i]);free(c->parts[i]);}C1AD14_Free(c->stageFull);free(c->stageResource);
 if(cod1FaceTagOperation==c){cod1FaceTagOperation=NULL;if(cod1FaceTagBusy==c->actor.epoch)cod1FaceTagBusy=0;}free(c);}
}
/* A physical read has no named tag. Both paths snapshot the same allocation,
 * graph owner and resource revisions before crossing an import. */
static C1FActorTagCall *ActorFaceTagAcquire(const GscEntityRef*actor,const char*name,int now,
 int(*current)(void*),void*context,const C1ActorPoseRead*read){
 C1FActorTagCall*c;
 if(cod1FaceTagBusy||cod1FaceTagOperation||cod1FaceTagExhausted)return NULL;
 c=calloc(1,sizeof(*c));if(!c)return NULL;c->serial=cod1FaceTagSerial;c->faceRevision=cod1FaceResources.revision;c->scriptedRevision=cod1ScriptedResources.revision;
 c->borrowed=actor;c->actor=*actor;c->name=name;strcpy(c->copiedName,name);c->now=now;c->current=current;c->context=context;c->poseRead=read;
 if(!(current==ActorMapDropCurrent?ActorClockLease(actor,&c->lease):
      ActorGoalLease(actor,&c->lease)||ActorSightDeathTagLease(c)||
#ifdef G_COD1_ACTOR_TAG_FX_H
      (current==ActorTagFxReadCurrent&&ActorTagFxDeathLease(actor,&c->lease))||
#endif
      ActorMapDeathHeadLease(c)||
      (current==ActorMapCollisionCurrent&&!name[0]&&
       (read?(read->pendingMuzzle==C1_POSE_DEATH_HIT&&ActorMapPriorHitLease(actor,&c->lease,read)):
        ActorMapCurrentHitLease(actor,&c->lease)))||
      ((current==ActorLookFence||
         (current==ActorMapCollisionCurrent&&!name[0]&&(!read||read->pendingMuzzle==1)))&&
       (ActorMapDeathPoseLease(actor,&c->lease)||ActorMapPendingTagLease(actor,&c->lease))))||
    (cod1Actors[c->lease.actorIndex].turretMount.mounted&&!ActorMapMountedPhysical(&c->lease)))goto done;
 c->scripted=ActorScriptedClockSelected(c->lease.actorIndex);
 c->actorBefore=cod1Actors[c->lease.actorIndex];c->entityBefore=g_entities[actor->slot];c->genericBefore=cod1GenericActors[c->lease.actorIndex];
 if(!c->genericBefore.used){
  if(!ActorSightTagOwned(c,&c->sourceRevision))goto done;
  return c;
 }
 if(!c->genericBefore.nodes||!c->genericBefore.notify)goto done;
 c->treeOwnerIdentity=c->genericBefore.notify->ownerIdentity;
 return c;
done:
 ActorFaceTagRelease(c);
 return NULL;
}
/* Tag and full physical queries consume the very same pose selection.
 * This only borrows a committed graph. It cannot run animation or script. */
static int ActorFaceTagStart(C1FActorTagCall*c,float facial[2][25]){
 const GscEntityRef*actor=c->borrowed;
 int now=c->now;
 int(*current)(void*)=c->current;
 const C1ActorPoseRead*read=c->poseRead;
 float weights[98],phases[2][21];
 c->jumper=c->scripted&&TrainingJumperAllocation(actor);
 if(c->jumper)c->jumperRevision=cod1JumperResources.revision;
#ifdef G_COD1_ACTOR_TAG_FX_H
 if(current==ActorTagFxReadCurrent){
  if(!ActorTagFxOwned(c,&c->sourceRevision,-1))return 0;
  c->sourcePose=3;
 }else
#endif
 if(current==ActorMapDropCurrent){
  if(!ActorMapDropTagOwned(c,&c->sourceRevision))return 0;
  c->sourcePose=3;
 }else c->sourcePose=ActorMapEyeTagOwned(c,&c->sourceRevision)?3:ActorSightTagOwned(c,&c->sourceRevision)?2:c->scripted?(c->jumper?ActorJumperSourceTagSelected(&c->genericBefore):ActorSourcePoseSelection(&c->genericBefore)):0;
 if(c->sourcePose<0)return 0;
 if(c->sourcePose){
  if(c->sourcePose==1)c->sourceRevision=ActorSourceTagRevision(actor->epoch);
  if((c->sourcePose==1&&!c->sourceRevision)||
     (c->genericBefore.used?!ActorPoseReadAllowed(cod1GenericActors+c->lease.actorIndex,now,read):
                           !ActorFaceInitialSight(c)))return 0;
 }
 memcpy(c->origin,c->entityBefore.r.currentOrigin,12);memcpy(c->angles,c->entityBefore.r.currentAngles,12);
 cod1FaceTagOperation=c;cod1FaceTagBusy=c->actor.epoch;
 if(!c->sourcePose){
 if(!(c->scripted?ActorScriptedSampleFullRead(actor,now,weights,phases,facial,ActorFaceTagUninterrupted,NULL,read):ActorFaceUnmountedSampleRead(actor,now,weights,phases,ActorFaceTagUninterrupted,NULL,read)))return 0;
 memcpy(c->weights,weights,sizeof(weights));memcpy(c->phases,phases,sizeof(phases));
 }
 if(!ActorFaceTagFence(c))return 0;
 return 1;
}
static int ActorFaceModelPose(C1FActorTagCall*c,C1FActorTagResource*r,
 const float facial[2][25],c1aw14Pose_t*pose){
 const c1ast14Bank_t *bank;
 c1ast14Node_t nodes[C1ASB14_NODES];
 c1ab14Accumulator_t accum[128];
 unsigned bones=0;
 if(c->sourcePose){if(!ActorSourceTagSample(c,r,accum,&bones))return 0;}
 else{
  if(!(bank=ActorFaceTagBank(r,c->scripted))||
     !(c->scripted?C1ASB14_NodesFull(c->weights,c->phases,facial,nodes):
                  C1AFU14_Nodes(c->weights,c->phases,nodes))||
     !C1AST14_Sample(bank,nodes,c->scripted?C1ASB14_NODES:C1AFU14_NODES,accum,128))return 0;
  bones=bank->bones;
 }
 return C1AD14_Build(r->full,accum,bones,pose);
}
/* Only between Start's final fence and a successful Resource lookup.
 * A new assembly can be built solely from registered models. Its final
 * provider fence can still run callbacks. Only a complete composition hit
 * has no such boundary after the original owner check. */
static int ActorFaceTagStartHeld(const C1FActorTagCall*c){
 return !c->buildingComposition&&ActorMapSightEnclosed(c);
}
/* Only the matrix caller after Start. A composition hit reads the
 * committed list without an import or a write. For the live GetEye
 * owner, the last GetEye step already ended in ActorFaceTagCurrent.
 * Run its provider again and retain the independent return check. */
static int ActorFaceTagLookupFence(C1FActorTagCall*c){
 if(!c->buildingComposition&&c->sourcePose==3&&c->current==ActorLookFence&&
    ActorMapEyeTagInputsHeld(c)){
  return ActorMapEyeTagStep(c);
 }
 return ActorFaceTagFence(c);
}
/* Only after a successful final ActorFaceTagFence. Both exact live readers
 * have just covered these same two input ranges in ActorFaceTagCurrent.
 * GetEye repeats Current after its provider. Synchronous sight has no
 * provider between Current and the copy. Never retain this across a call. */
static int ActorFaceTagInputsHeld(const C1FActorTagCall*c,const GscEntityRef*actor,const char*name,
 int(*current)(void*),void*context,const C1ActorPoseRead*read){
 return c==cod1FaceTagOperation&&!cod1FaceTagExhausted&&c->serial==cod1FaceTagSerial&&
    c->borrowed==actor&&c->name==name&&c->current==current&&c->context==context&&
    !read&&!c->poseRead&&!c->buildingComposition&&c->actorBefore.alive&&!c->actorBefore.turretMount.mounted&&
    (c->sourcePose==3&&current==ActorLookFence?ActorMapEyeTagInputsHeld(c):ActorMapSightEnclosed(c));
}
/* Fixed internal names live in the issuing stack frame. Ask the same
 * owner walk about all three spans when they are nearby. ActorGoalRanges
 * handles gaps, split spans and overflow exactly. Preserve the two-input
 * alias rule and the actor/output pair optimisation for distant names.
 * No range result is retained, even for an internal request. */
static int ActorFaceTagBuffers(const GscEntityRef*actor,const char*name,size_t n,float*out){
 const uintptr_t a=(uintptr_t)actor;
 if((a>>16)==((uintptr_t)name>>16)&&(a>>16)==((uintptr_t)out>>16)){
  return ActorGoalRanges(actor,sizeof(*actor),out,64,name,n)&&
    !ActorOverlap(actor,sizeof(*actor),out,64)&&!ActorOverlap(name,n,out,64);
 }
 return ActorGoalBuffers(actor,sizeof(*actor),out,64,NULL,0)&&
    !ActorGoalPrivate(name,n)&&!ActorOverlap(name,n,out,64);
}
static int ActorFaceTagMatrixRead(const GscEntityRef *actor,const char *name,int now,float out[16],int(*current)(void*),void *context,const C1ActorPoseRead*read){
 C1FActorTagCall *c=NULL;C1FActorTagResource *r;
 c1aw14Pose_t pose;float matrix[16],facial[2][25];int bone,ok=0;size_t n;
 if(!actor||!name||!out||!current||cod1FaceTagBusy||cod1FaceTagOperation||cod1FaceTagExhausted||now!=level.time||
 !C1DT_String(name)||!name[0])return 0;
 /* ActorGoalPrivate already covers Face tag storage. Check each range
  * once on each side of the provider, and each input against the output. */
 n=strlen(name)+1;
 if(!ActorFaceTagBuffers(actor,name,n,out))return 0;
 c=ActorFaceTagAcquire(actor,name,now,current,context,read);if(!c)return 0;
 if(!ActorFaceTagStart(c,facial))goto done;
 r=ActorFaceTagResource(c);
 if(!r||(!ActorFaceTagStartHeld(c)&&!ActorFaceTagLookupFence(c))||
    (bone=C1AT14_Find(r->full->assembly,c->copiedName))<0)goto done;
#ifdef G_COD1_ACTOR_TAG_FX_H
 if(current==ActorTagFxReadCurrent&&!ActorTagFxOwned(c,NULL,bone))goto done;
#endif
 if(cod1NativeDObjEnabled){
  if(c->sourcePose==3||!ActorFaceQueryBones(c,r,(unsigned)bone,facial,matrix))goto done;
 }else{
 if(!ActorFaceModelPose(c,r,facial,&pose)||!C1AW584_TagMatrix(&pose,c->origin,c->angles,(unsigned)bone,matrix))goto done;
 }

 if(!ActorFaceTagFence(c))goto done;
 n=strlen(c->copiedName)+1;
 if(ActorFaceTagInputsHeld(c,actor,name,current,context,read)){
  /* Output privacy and both input/output overlaps are independent. */
  if(ActorGoalPrivate(out,64)||ActorOverlap(actor,sizeof(*actor),out,64)||ActorOverlap(name,n,out,64))goto done;
 }else if(!ActorFaceTagBuffers(actor,name,n,out))goto done;
 memcpy(out,matrix,64);ok=1;
 if(c->sourcePose&&c->jumper&&g_debugMove.integer>1)G_Printf("[386 jumper eye] owner=%u/%u tick=%d tag=%s phase=%.6f jumpWeight=%.6f runWeight=%.6f xyz=%.6f %.6f %.6f\n",c->actor.slot,c->actor.generation,now,c->copiedName,c->genericBefore.nodes[892].phase,c->genericBefore.nodes[892].currentWeight,c->genericBefore.nodes[164].currentWeight,matrix[12],matrix[13],matrix[14]);
 if(c->sourcePose&&g_debugMove.integer>1)G_Printf("[379 source tag] owner=%u tick=%d tag=%s source_clock=1 xyz=%.6f %.6f %.6f\n",c->actor.slot,now,c->copiedName,matrix[12],matrix[13],matrix[14]);
done:
 ActorFaceTagRelease(c);
 return ok;
}
int G_Cod1ActorFaceTagMatrix(const GscEntityRef*actor,const char*name,int now,float out[16],int(*current)(void*),void*context){
 return ActorFaceTagMatrixRead(actor,name,now,out,current,context,NULL);
}
int G_Cod1ActorFaceTagWorld(const GscEntityRef *actor,const char *name,int now,float origin[3],float angles[3],int(*current)(void*),void *context){
 float matrix[16],a[3];size_t n;
 if(!actor||!name||!origin||!angles||!C1DT_String(name))return 0;n=strlen(name)+1;
 /* Validate each range once per side. The two crossed pairs and
  * the overlap between the two destinations are independent. */
 if(!ActorGoalBuffers(actor,sizeof(*actor),origin,12,NULL,0)||!ActorGoalBuffers(name,n,angles,12,NULL,0)||
    ActorOverlap(actor,sizeof(*actor),angles,12)||ActorOverlap(name,n,origin,12)||ActorOverlap(origin,12,angles,12))return 0;
 if(!G_Cod1ActorFaceTagMatrix(actor,name,now,matrix,current,context)||!C1AT14_MatrixAngles(matrix,a)||
 !ActorGoalBuffers(actor,sizeof(*actor),origin,12,NULL,0)||!ActorGoalBuffers(name,n,angles,12,NULL,0)||
    ActorOverlap(actor,sizeof(*actor),angles,12)||ActorOverlap(name,n,origin,12))return 0;
 memcpy(origin,matrix+12,12);memcpy(angles,a,12);return 1;
}
