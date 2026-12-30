#ifndef G_COD1_ACTOR_DOBJ_BONES_H
#define G_COD1_ACTOR_DOBJ_BONES_H
#include "../../qcommon/cod1_dobj_bone_query.h"

/* Per actor, local to the server. World origin/yaw are applied after the
 * cache lookup. The shared resource describes one immutable composition. */
typedef struct {
 uint64_t epoch,treeOwner,topology,pose,face,scripted,source,jumper,look,physicalFrame;
 uint32_t entityGeneration;
 unsigned provider;
 float controller[6];
} C1ActorBoneKey;
typedef struct {
 C1ActorBoneKey key;
 c1DObjBones_t bones;
 uint64_t serial;
} C1ActorBoneOwner;
static C1ActorBoneOwner cod1ActorServerBones[COD1_ACTOR_CAPACITY];

static void ActorFaceBonesRetire(unsigned index){
 C1ActorBoneOwner *owner=cod1ActorServerBones+index;
 if(owner->bones.resource)(void)C1DObjBonesReset(&owner->bones,NULL,0);
}
static c1DObjBones_t *ActorServerBonesFor(unsigned index,const c1ad14Resource_t *resource,const C1ActorBoneKey *key){
 C1ActorBoneOwner *owner=cod1ActorServerBones+index;
 if(owner->bones.resource!=resource||memcmp(&owner->key,key,sizeof(*key))){
  if(owner->serial==UINT64_MAX || !C1DObjBonesReset(&owner->bones,resource,++owner->serial))return NULL;
  owner->key=*key;
 }
 return &owner->bones;
}
#endif
