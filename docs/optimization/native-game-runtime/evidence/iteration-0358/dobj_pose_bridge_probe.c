/* Production ENGINE bridge with controlled frame provenance and GAME
 * transport. The DObj association and per-resource checks are production. */
#include "server.h"
#include "sv_cod1_dobj_frame_work.h"
#include <assert.h>

server_t sv;
static sharedEntity_t entities[MAX_CLIENTS+8];
static qboolean useState=1;
static int cod1DObjBuildBusy;
static qboolean CS_TableReady(void) { return sv.gentities && sv.num_entities>0; }
static int CS_KeyValid(const cod1SpatialActorKey_t *key) {
    return key && key->epoch && key->lease && key->generation && key->slot<MAX_GENTITIES;
}
static int CS_KeyEqual(const cod1SpatialActorKey_t *a,const cod1SpatialActorKey_t *b) {
    return !memcmp(a,b,sizeof(*a));
}
static int CS_StateValid(int slot,const sharedEntity_t *entity) {
    return useState && entity==&entities[slot];
}
static int CD_ModelPath(const char *path) { return !strcmp(path,"xmodel/fixture"); }

#include "sv_cod1_dobj_pool.h"
typedef struct { int hasDObj; cod1SpatialActorKey_t key; uint64_t topologySerial; }
    cod1SpatialActorState_t;
static cod1SpatialActorState_t cod1SpatialActors[MAX_GENTITIES];
#include "pose_engine_production.inc"
#include "sv_cod1_dobj_pose.inc"

static svCod1DObjFrameWork_t frame;
static cod1DObjInstance_t object;
static c1mrResource_t model;
static float matrix[2][16];
static unsigned slot, calls, visits;
static int mode;
static unsigned staged, published;
vm_t *gvm;

enum { GOOD, NO_CONSUME, GAME_VETO, WRONG_POINTER, WRONG_SNAPSHOT,
       OVERLAP, TWICE, REENTRANT, BEFORE_ENTITY, BEFORE_RESOURCE,
       AFTER_RESOURCE, AFTER_TOPOLOGY, AFTER_FRAME, AFTER_SUPPORT,
       VISITOR_REFUSAL };

svCod1DObjFrameWork_t SV_Cod1DObjFrameWorkCurrent(void) { return frame; }
sharedEntity_t *SV_GentityNum(int num) { return &entities[num]; }

static int consume(const cod1DObjInstance_t *admitted,const float (*rows)[16],
    unsigned count,void *context) {
    assert(admitted==&object && rows==matrix && count==2 && context==&staged);
    ++visits;
    if (mode==VISITOR_REFUSAL)
        return 0;
    staged=(unsigned)(rows[0][12]+rows[1][12]);
    return 1;
}

int QDECL VM_Call(vm_t *vm,int command,...) {
    va_list args;
    uint64_t low, high;
    cod1DObjPoseRequest_t *request, copy;
    int accepted;
    assert(vm==gvm && command==GAME_COD1_DOBJ_PHYSICAL_POSE);
    ++calls;
    va_start(args,command);
    low=(uint32_t)va_arg(args,int); high=(uint32_t)va_arg(args,int);
    va_end(args);
    request=(void *)(uintptr_t)(low | (high<<32));
    copy=*request;
    assert(copy.frame==frame.generation && copy.gameTime==frame.gameTime &&
           copy.serverId==frame.serverId && copy.serial==svDObjPoseSerial &&
           copy.modelCount==1 && copy.boneCount==2 && copy.topology==object.serial);
    assert(SV_Cod1DObjPoseBridge(request,&copy,NULL)==1);
    if (mode==NO_CONSUME) return 1;
    if (mode==WRONG_POINTER) return SV_Cod1DObjPoseBridge(&copy,&copy,matrix);
    if (mode==WRONG_SNAPSHOT) {
        ++copy.serial;
        return SV_Cod1DObjPoseBridge(request,&copy,matrix);
    }
    if (mode==OVERLAP) return SV_Cod1DObjPoseBridge(request,&copy,(void *)request);
    if (mode==REENTRANT)
        assert(!CD_VisitCollisionPose(&object.key,object.serial,consume,&staged));
    if (mode==BEFORE_ENTITY) entities[slot].r.linked=qfalse;
    if (mode==BEFORE_RESOURCE) ++cod1DObjResources[0].identity;
    accepted=SV_Cod1DObjPoseBridge(request,&copy,matrix);
    if (mode==TWICE)
        assert(!SV_Cod1DObjPoseBridge(request,&copy,matrix));
    if (mode==AFTER_RESOURCE) ++cod1DObjResources[0].identity;
    if (mode==AFTER_TOPOLOGY) ++object.serial;
    if (mode==AFTER_FRAME) ++frame.generation;
    if (mode==AFTER_SUPPORT) SV_Cod1SetDObjPoseSupport(0);
    if (mode==GAME_VETO) return 0;
    return accepted;
}

static void reset(void) {
    sv.gentities=entities; sv.num_entities=MAX_CLIENTS+8;
    slot=MAX_CLIENTS+1;
    object.key.epoch=5; object.key.lease=7; object.key.generation=3; object.key.slot=slot;
    object.entity=&entities[slot]; object.serial=11;
    object.entity->s.number=(int)slot; object.entity->r.linked=qtrue;
    object.topology.modelCount=1; object.topology.boneCount=2;
    object.topology.models[0].resource=&model;
    object.topology.models[0].boneCount=2; model.skeleton.boneCount=2;
    object.resources[0].identity=13; object.resources[0].slot=0;
    cod1DObjResources[0].references=1; cod1DObjResources[0].identity=13;
    cod1DObjResources[0].resource=&model; strcpy(cod1DObjResources[0].path,"xmodel/fixture");
    cod1DObjInstances[slot]=&object;
    cod1SpatialActors[slot].hasDObj=1;
    cod1SpatialActors[slot].topologySerial=object.serial;
    cod1SpatialActors[slot].key=object.key;
    frame.generation=17; frame.serverId=21; frame.gameTime=1050;
    frame.command=GAME_RUN_FRAME_SLICE;
    matrix[0][12]=2; matrix[1][12]=3;
    SV_Cod1SetDObjPoseSupport(1);
    cod1DObjBuildBusy=0; useState=1; staged=0; published=123;
}

int main(void) {
    unsigned consumed=0, callbacks=0;
    cod1DObjPoseRequest_t stale = {0};
    for (mode=GOOD;mode<=VISITOR_REFUSAL;++mode) {
        int ok, expected=mode==GOOD||mode==TWICE||mode==REENTRANT;
        reset();
        calls=visits=0;
        ok=CD_VisitCollisionPose(&object.key,object.serial,consume,&staged);
        if (ok) published=staged;
        assert(calls==1 && visits<=1 && ok==expected && published==(expected?5u:123u));
        assert(!SV_Cod1DObjPoseBridge(&stale,&stale,matrix));
        assert(!svDObjPhysicalPose.borrowed);
        consumed+=visits; callbacks+=calls;
    }

    reset(); calls=visits=0;
    ++object.key.lease;
    assert(!CD_VisitCollisionPose(&object.key,object.serial,consume,&staged));
    reset(); ++object.key.generation;
    assert(!CD_VisitCollisionPose(&object.key,object.serial,consume,&staged));
    reset(); frame.generation=0;
    assert(!CD_VisitCollisionPose(&object.key,object.serial,consume,&staged));
    reset(); cod1DObjBuildBusy=1;
    assert(!CD_VisitCollisionPose(&object.key,object.serial,consume,&staged));
    reset(); useState=0;
    assert(!CD_VisitCollisionPose(&object.key,object.serial,consume,&staged));
    assert(!calls && !visits);

    printf("ENGINE protected pose: cases=20 dispatched=%u visits=%u\n",callbacks,consumed);
    return 0;
}
