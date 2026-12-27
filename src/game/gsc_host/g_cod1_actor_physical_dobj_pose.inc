/* Borrow the committed tree from its clock owner. A location query must use
 * the same model-local transforms as a tag read without advancing time. */
#include "../cod1_dobj_physical_pose.h"

typedef struct {
    const cod1DObjPoseRequest_t *borrowed;
    cod1DObjPoseRequest_t request;
} C1PhysicalDObjPose;

static int ActorPhysicalPoseRequestCurrent(void *context) {
    const C1PhysicalDObjPose *call = context;
    return trap_Cod1DObjPhysicalPose(call->borrowed,&call->request,NULL)==1;
}

static int ActorMapPhysicalPose(C1PhysicalDObjPose*,const GscEntityRef*,const cod1ActorLease_t*);

/* The Training mount has its own body clock. On a BSP map state 3
 * uses the same sparse human tree as movement, including the gunner
 * group weights set by the last fit. Neither path traces the gun model. */
static int ActorMountedPhysicalPose(C1PhysicalDObjPose*call,const GscEntityRef*actor,
                                   const cod1ActorLease_t*lease){
    const cod1DObjPoseRequest_t*q=&call->request;
    C1TActorTagCall c;
    C1TActorTagResource*r;
    c1aw14Pose_t body;
    c1at14Frame_t frame;
    float weights[2][25],phases[2][21];
    int accepted=0;
    if(!TurretActorTagBegin(&c,actor,"",q->gameTime,ActorPhysicalPoseRequestCurrent,call))return 0;
    if(memcmp(&c.lease,lease,sizeof(*lease))||c.actorBefore.dobj.summary.topologySerial!=q->topology||
       c.actorBefore.dobj.summary.modelCount!=q->modelCount||
       c.actorBefore.dobj.summary.boneCount!=q->boneCount)goto done;
    r=TurretActorTagResource(&c);
    if(!r||!TurretActorTagFence(&c)||!r->full||!r->full->assembly||
       r->full->assembly->topology.modelCount!=q->modelCount||
       r->full->assembly->topology.boneCount!=q->boneCount)goto done;
    TurretActorTagWeights(&c,weights,phases);
    if(c.generic&&cod1NativeDObjEnabled){
        const c1al14Bank_t*look=ActorGenericLookBankView(&c.actor,c.now);
        c1DObjBones_t*cache=ActorGroupPrepareBones(&c.lease,q->topology,r->full,
            &r->genericBinding,C1BONE_MOUNTED_GENERIC,look,c.genericCurrent,phases,&c.gun.owner,
            c.animation.treeSerial,C1DOBJ_PLAN_ALL,q->frame);
        uint64_t generation,revision;
        if(!cache||!C1DObjAllReady(cache))goto done;
        generation=cache->generation;revision=cache->revision;
        if(!TurretActorTagFence(&c)||cache->generation!=generation||cache->revision!=revision)goto done;
        accepted=trap_Cod1DObjPhysicalPose(call->borrowed,q,cache->pose.matrix)==1&&
            TurretActorTagFence(&c)&&cache->generation==generation&&cache->revision==revision;
    }else{
        if(!TurretActorTagPose(&c,r,weights,phases,&body,&frame))goto done;
        if(!c.generic){
            unsigned i;
            if(frame.bones!=q->boneCount)goto done;
            body.bones=frame.bones;
            for(i=0;i<frame.bones;i++){
                if(!C1AT14_Valid(frame.model+i))goto done;
                C1AW14_Axis(frame.model[i].q,body.matrix[i]);
                memcpy(body.matrix[i]+12,frame.model[i].p,12);
            }
        }
        if(body.bones!=q->boneCount||!TurretActorTagFence(&c))goto done;
        accepted=trap_Cod1DObjPhysicalPose(call->borrowed,q,body.matrix)==1&&TurretActorTagFence(&c);
    }
done:
    TurretActorTagEnd(&c);
    return accepted;
}

/* A query can still hit a linked Actor between damage and transfer.
 * Only its current unmounted map pose is available in this interval.
 * A retired allocation, another clock or a bare health value cannot
 * supply the physical transforms. */
static int ActorPhysicalLease(const GscEntityRef*actor,cod1ActorLease_t*lease){
 if(ActorGoalLease(actor,lease))return 1;
 return (ActorMapDeathHitLease(actor,lease)||ActorMapPendingTagLease(actor,lease))&&
        (!cod1Actors[lease->actorIndex].turretMount.mounted||ActorMapMountedPhysical(lease))&&
        ActorFaceClockSelected(lease->actorIndex);
}
static int ActorPhysicalRefused(const GscEntityRef*actor,const char*stage) {
    cod1ActorLease_t lease;
    if (g_debugMove.integer) {
        if (ActorClockLease(actor,&lease)) {
            const cod1ActorRecord_t*a=cod1Actors+lease.actorIndex;
            const C1FaceFrame*f=cod1FaceFrames+lease.actorIndex;
            G_Printf("[physical pose] refused owner=%u tick=%d stage=%s alive=%d base=%d action=%d "
                     "contents=%08x selected=%llu clock=%llu at=%d open=%d done=%d suppressed=%d notes=%u\n",
                     actor->slot,level.time,stage,(int)a->alive,(int)a->turretMount.currentStack[0],
                     (int)a->scriptedController.timer28,(unsigned)a->nativeData.entity.nativeContents,
                     (unsigned long long)a->mapPath.frame,(unsigned long long)f->frame,
                     f->tick,(int)f->open,(int)f->done,(int)f->suppressed,(unsigned)f->count);
        } else G_Printf("[physical pose] refused owner=%u tick=%d stage=%s no clock\n",actor->slot,level.time,stage);
    }
    return 0;
}
int G_Cod1ActorPhysicalDObjPose(const cod1DObjPoseRequest_t *borrowed) {
    static const char noTag[] = "";
    C1PhysicalDObjPose call;
    C1UActorTagCall tagCall;
    C1UActorTagResource *resource;
    C1GARecord *row, saved;
    C1ActorXAnim *tree;
    c1DObjBones_t *cache;
    GscEntityRef actor;
    cod1ActorLease_t lease;
    cod1SpatialActorKey_t key;
    uint64_t identity, revision, cacheGeneration, cacheRevision;
    int detached, accepted = 0;

    if (!borrowed || cod1UnmountedTagBusy || cod1FaceTagBusy || cod1TurretActorTagBusy ||
        TurretActorTagPrivate(borrowed,sizeof(*borrowed)) ||
        !ActorGoalBuffers(borrowed,sizeof(*borrowed),NULL,0,NULL,0) ||
        ActorUnmountedTagPrivate(borrowed,sizeof(*borrowed)) ||
        ActorFaceTagPrivate(borrowed,sizeof(*borrowed)))
        return 0;
    call.borrowed = borrowed;
    call.request = *borrowed;
    if (call.request.version != COD1_DOBJ_POSE_VERSION ||
        call.request.bytes != sizeof(call.request) || !call.request.frame ||
        !call.request.serial || !call.request.topology || !call.request.boneCount ||
        call.request.boneCount >= COD1_DOBJ_POSE_MAX_BONES ||
        call.request.gameTime != level.time || call.request.key.slot >= MAX_GENTITIES ||
        !ActorPhysicalPoseRequestCurrent(&call) ||
        !G_Cod1EntityCapture(g_entities+call.request.key.slot,&actor))
        return 0;
    if (!ActorPhysicalLease(&actor,&lease))
        return ActorPhysicalRefused(&actor,"lease");
    key = ActorSpatialKey(&lease);
    if (memcmp(&key,&call.request.key,sizeof(key)))
        return ActorPhysicalRefused(&actor,"key");
    if (cod1Actors[lease.actorIndex].turretMount.mounted) {
        if (!cod1GenericMapOwner.program) return ActorMountedPhysicalPose(&call,&actor,&lease);
        if (!ActorMapMountedPhysical(&lease)||!ActorFaceClockSelected(lease.actorIndex)) return 0;
    }
    if (ActorFaceClockSelected(lease.actorIndex))
        return ActorMapPhysicalPose(&call,&actor,&lease) || ActorPhysicalRefused(&actor,"sample");
    if (!cod1NativeDObjEnabled || !ActorUnmountedTagBegin(&tagCall,&actor,noTag,call.request.gameTime,
        ActorPhysicalPoseRequestCurrent,&call))
        return 0;
    if (!tagCall.actorBefore.dobj.present ||
        tagCall.actorBefore.dobj.summary.topologySerial != call.request.topology ||
        tagCall.actorBefore.dobj.summary.modelCount != call.request.modelCount ||
        tagCall.actorBefore.dobj.summary.boneCount != call.request.boneCount ||
        !G_Cod1ActorUnmountedSample(&actor,tagCall.now,tagCall.weights,tagCall.phases,
            ActorPhysicalPoseRequestCurrent,&call) || !ActorUnmountedTagFence(&tagCall))
        goto done;
    resource = ActorUnmountedTagResource(&tagCall);
    if (!resource || !ActorUnmountedTagFence(&tagCall) ||
        resource->full->assembly->topology.modelCount != call.request.modelCount ||
        resource->full->assembly->topology.boneCount != call.request.boneCount)
        goto done;
    row = cod1GenericActors+lease.actorIndex;
    saved = *row;
    if (!saved.notify)
        goto done;
    identity = saved.notify->ownerIdentity;
    tree = ActorXAnimAcquire(&saved);
    if (!tree || !(revision = tree->tree.serverPoseRevision))
        goto done;
    detached = !!saved.detachedMG;
    cache = ActorGroupPrepareBones(&lease,call.request.topology,resource->full,
        &resource->binding[detached],detached ? C1BONE_DISMOUNT : C1BONE_UNMOUNTED,
        &cod1GenericLookBank,tagCall.weights,tagCall.phases,NULL,0,
        C1DOBJ_PLAN_ALL,call.request.frame);
    if (!cache || !C1DObjAllReady(cache))
        goto done;
    cacheGeneration = cache->generation;
    cacheRevision = cache->revision;
    if (!ActorUnmountedTagFence(&tagCall) ||
        cache->generation != cacheGeneration || cache->revision != cacheRevision ||
        !ActorGenericReadOwnerCurrent(row,&saved,identity) ||
        (tree = ActorXAnimAcquire(row)) == NULL || tree->tree.serverPoseRevision != revision)
        goto done;
    accepted = trap_Cod1DObjPhysicalPose(borrowed,&call.request,cache->pose.matrix)==1 &&
        ActorUnmountedTagFence(&tagCall) && ActorGenericReadOwnerCurrent(row,&saved,identity) &&
        (tree = ActorXAnimAcquire(row)) != NULL && tree->tree.serverPoseRevision == revision &&
        cache->generation == cacheGeneration && cache->revision == cacheRevision;

done:
    ActorUnmountedTagEnd(&tagCall);
    return accepted;
}
