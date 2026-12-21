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

    if (!borrowed || cod1UnmountedTagBusy || cod1FaceTagBusy ||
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
        !G_Cod1EntityCapture(g_entities+call.request.key.slot,&actor) ||
        !ActorGoalLease(&actor,&lease))
        return 0;
    key = ActorSpatialKey(&lease);
    if (memcmp(&key,&call.request.key,sizeof(key)))
        return 0;
    if (ActorFaceClockSelected(lease.actorIndex))
        return ActorMapPhysicalPose(&call,&actor,&lease);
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
