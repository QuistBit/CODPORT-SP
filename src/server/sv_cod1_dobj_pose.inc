/* Included after the model-lane owner in sv_world.c. A visitor may stage a
 * local hit, but its caller commits it only after the outer visit succeeds.
 * The visitor cannot call GAME or retain a pointer into GAME's cache. */
#include "sv_cod1_dobj_pose.h"
#include "sv_cod1_dobj_frame_work.h"

typedef int (*svCod1DObjPoseVisitor_t)(const cod1DObjInstance_t *object,
    const float (*rows)[16],unsigned int bones,void *context);

static struct {
    const cod1DObjPoseRequest_t *borrowed;
    const cod1DObjInstance_t *object;
    cod1DObjPoseRequest_t request;
    svCod1DObjPoseVisitor_t visit;
    void *context;
    int entered, consumed;
} svDObjPhysicalPose;
static uint64_t svDObjPoseSerial;
static int svDObjPoseSupport;

void SV_Cod1SetDObjPoseSupport(int supported) {
    svDObjPoseSupport = supported;
    memset(&svDObjPhysicalPose,0,sizeof(svDObjPhysicalPose));
}

static int CD_PoseFrameMatches(svCod1DObjFrameWork_t frame,
    const cod1DObjPoseRequest_t *request) {
    return frame.generation && frame.generation == request->frame &&
        frame.serverId == request->serverId && frame.gameTime == request->gameTime;
}

static const cod1DObjInstance_t *CD_PoseObject(const cod1SpatialActorKey_t *key) {
    const cod1DObjInstance_t *object;
    unsigned int slot;
    if (!CS_TableReady() || !CS_KeyValid(key) || cod1DObjBuildBusy)
        return NULL;
    slot = key->slot;
    if (slot < MAX_CLIENTS || slot >= (unsigned int)sv.num_entities)
        return NULL;
    object = cod1DObjInstances[slot];
    if (!object || !CS_KeyEqual(&object->key,key) || !CS_ModelLaneCurrent((int)slot) ||
        !object->entity->r.linked || !CS_StateValid((int)slot,object->entity))
        return NULL;
    return object;
}

static int CD_PoseLive(const cod1DObjPoseRequest_t *borrowed) {
    const cod1DObjInstance_t *object;
    const cod1DObjPoseRequest_t *request = &svDObjPhysicalPose.request;
    if (!svDObjPoseSupport || !borrowed || borrowed != svDObjPhysicalPose.borrowed ||
        !CD_PoseFrameMatches(SV_Cod1DObjFrameWorkCurrent(),request) ||
        memcmp(borrowed,request,sizeof(*request)))
        return 0;
    object = CD_PoseObject(&request->key);
    return object && object == svDObjPhysicalPose.object && object->serial == request->topology &&
        object->topology.modelCount == request->modelCount &&
        object->topology.boneCount == request->boneCount;
}

/* Called from the selected native GAME. A null row pointer is a provenance
 * check. Row publication is single-use, with no pointer surviving this call. */
int SV_Cod1DObjPoseBridge(const cod1DObjPoseRequest_t *borrowed,
    const cod1DObjPoseRequest_t *snapshot,const float (*rows)[16]) {
    const cod1DObjPoseRequest_t *request = &svDObjPhysicalPose.request;
    size_t bytes;
    if (!CD_PoseLive(borrowed) || !snapshot ||
        CD_ExportOverlap(snapshot,sizeof(*snapshot),borrowed,sizeof(*borrowed)) ||
        memcmp(snapshot,request,sizeof(*request)))
        return 0;
    if (!rows)
        return 1;
    bytes = request->boneCount * sizeof(*rows);
    if (svDObjPhysicalPose.entered ||
        (uintptr_t)rows % _Alignof(float) ||
        bytes > UINTPTR_MAX - (uintptr_t)rows ||
        CD_ExportOverlap(rows,bytes,borrowed,sizeof(*borrowed)) ||
        CD_ExportOverlap(rows,bytes,snapshot,sizeof(*snapshot)))
        return 0;
    svDObjPhysicalPose.entered = 1;
    if (svDObjPhysicalPose.visit(svDObjPhysicalPose.object,rows,
        request->boneCount,svDObjPhysicalPose.context) != 1 || !CD_PoseLive(borrowed))
        return 0;
    svDObjPhysicalPose.consumed = 1;
    return 1;
}

/* Invoke only after the outer collision admission. No resource/entity pointer
 * captured here is dereferenced after GAME until its current slot is checked. */
static int CD_VisitCollisionPose(const cod1SpatialActorKey_t *key,uint64_t topology,
    svCod1DObjPoseVisitor_t visit,void *context) {
    svCod1DObjFrameWork_t frame = SV_Cod1DObjFrameWorkCurrent();
    const cod1DObjInstance_t *object;
    cod1DObjPoseRequest_t request = {0};
    uint64_t address;
    int result;

    if (!svDObjPoseSupport || !frame.generation || !visit || !topology ||
        svDObjPoseSerial == UINT64_MAX)
        return 0;
    if (svDObjPhysicalPose.borrowed) {
        if (CD_PoseFrameMatches(frame,&svDObjPhysicalPose.request))
            return 0;
        /* Frame retirement can precede a non-local GAME unwind. */
        memset(&svDObjPhysicalPose,0,sizeof(svDObjPhysicalPose));
    }
    object = CD_PoseObject(key);
    if (!object || object->serial != topology || !object->topology.boneCount ||
        object->topology.boneCount >= COD1_DOBJ_POSE_MAX_BONES)
        return 0;
    request.version = COD1_DOBJ_POSE_VERSION;
    request.bytes = sizeof(request);
    request.key = *key;
    request.topology = topology;
    request.frame = frame.generation;
    request.serial = ++svDObjPoseSerial;
    request.serverId = frame.serverId;
    request.gameTime = frame.gameTime;
    request.modelCount = object->topology.modelCount;
    request.boneCount = object->topology.boneCount;
    svDObjPhysicalPose.borrowed = &request;
    svDObjPhysicalPose.object = object;
    svDObjPhysicalPose.request = request;
    svDObjPhysicalPose.visit = visit;
    svDObjPhysicalPose.context = context;
    address = (uintptr_t)&request;
    result = VM_Call(gvm,GAME_COD1_DOBJ_PHYSICAL_POSE,(int)(uint32_t)address,
                    (int)(uint32_t)(address >> 32));
    result = result == 1 && svDObjPhysicalPose.consumed && CD_PoseLive(&request);
    memset(&svDObjPhysicalPose,0,sizeof(svDObjPhysicalPose));
    return result;
}
