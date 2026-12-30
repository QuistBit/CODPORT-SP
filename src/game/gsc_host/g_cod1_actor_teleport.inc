/* GAME 67D20. The published entity stays on its current spatial lease.
 * Position and trajectory are changed synchronously. The existing Actor
 * or entity pass owns the eventual ENGINE link before the client tail. */
#include "../g_cod1_actor_teleport.h"
#include "g_cod1_actor_point_blocked.h"
#include "../bg_cod1_direct_fog.h"
#include "../bg_cod1_lean.h"
#include "../bg_cod1_path_follow.h"
#include "../g_cod1_player_lifetime.h"

typedef struct {
    cod1ActorLease_t actor;
    GscEntityRef viewer;
    vec3_t actorOrigin, viewerEye;
    int now, previousTime, frame;
    int (*current)(void *);
    void *context;
} ActorTeleportCall;

static int ActorPlayerEye(const GscEntityRef *ref, vec3_t eye) {
    const gentity_t *player;
    const playerState_t *ps;

    if (!G_Cod1EntitySameAllocation(ref))
        return 0;
    player = g_entities + ref->slot;
    if (player != G_Cod1CompletedLocalPlayer() || !player->classname ||
        strcmp(player->classname,"player") || !player->client)
        return 0;
    ps = &player->client->ps;
    VectorCopy(player->r.currentOrigin,eye);
    eye[2] += BG_Cod1LeanEyeHeight(ps);
    if (BG_Cod1LeanActive(ps))
        COD1_LeanOffset(eye,ps->viewangles[YAW],ps->leanf,16.0f,20.0f);
    return C1TeleportFinite(eye);
}

static int ActorTeleportLocal(const ActorTeleportCall *call) {
    cod1ActorLease_t actor;
    vec3_t eye;

    return !level.spawning && !level.restarted && level.time == call->now &&
        level.previousTime == call->previousTime && level.framenum == call->frame &&
        ActorGoalLease(&call->actor.entity,&actor) && actor.serial == call->actor.serial &&
        VectorCompare(g_entities[actor.entity.slot].r.currentOrigin,call->actorOrigin) &&
        (!call->viewer.epoch || (ActorPlayerEye(&call->viewer,eye) &&
         VectorCompare(eye,call->viewerEye)));
}

static int ActorTeleportCurrent(const ActorTeleportCall *call) {
    return ActorTeleportLocal(call) && call->current(call->context) == 1 && ActorTeleportLocal(call);
}

static int ActorTeleportSight(void *opaque, const float eye[3], const float sample[3], int *blocked) {
    ActorTeleportCall *call = opaque;
    cod1SpatialTraceQuery_t query = {0};

    query.version = COD1_SPATIAL_VERSION;
    query.bytes = sizeof(query);
    query.contentsMask = 1;
    query.passEntity[0] = (int)call->viewer.slot;
    query.passEntity[1] = (int)call->actor.entity.slot;
    VectorCopy(eye,query.start);
    VectorCopy(sample,query.end);
    return ActorTeleportLocal(call) &&
        ActorPointBlocked(&query,blocked) && ActorTeleportCurrent(call);
}

static c1TeleportResult ActorTeleportVisibility(ActorTeleportCall *call, const float destination[3]) {
    const gentity_t *player = G_Cod1CompletedLocalPlayer();
    cod1DirectFogVisibility_t fog, after;
    c1TeleportResult seen;

    if (!player || !G_Cod1EntityCapture(player,&call->viewer) ||
        !ActorPlayerEye(&call->viewer,call->viewerEye) ||
        !G_Cod1DirectFogVisibility(&fog) || !ActorTeleportCurrent(call))
        return C1_TELEPORT_UNAVAILABLE;
    seen = C1TeleportVisible(call->viewerEye,destination,fog.squared,ActorTeleportSight,call);
    if (seen == C1_TELEPORT_REFUSED)
        seen = C1TeleportVisible(call->viewerEye,call->actorOrigin,fog.squared,ActorTeleportSight,call);
    if (seen == C1_TELEPORT_UNAVAILABLE || !G_Cod1DirectFogVisibility(&after) ||
        memcmp(&fog,&after,sizeof(fog)) || !ActorTeleportCurrent(call))
        return C1_TELEPORT_UNAVAILABLE;

    /* For the teleport operation, seeing either point refuses the move. */
    return seen == C1_TELEPORT_ACCEPTED ? C1_TELEPORT_REFUSED : C1_TELEPORT_ACCEPTED;
}

static float ActorTeleportAngle(float value) {
    double scaled = (double)value * 182.0444488525390625;
    int64_t units = 0;

    /* Retail's signed conversion yields a zero low word on overflow. */
    if (scaled >= -9223372036854775808.0 && scaled < 9223372036854775808.0)
        units = (int64_t)scaled;
    return (float)((uint64_t)units & 0xffffu) * 0.0054931640625f;
}

static int ActorTeleportAngles(const float angles[3], cod1ActorOrientationDefaults_t *orientation) {
    float look[3];

    if (!C1TeleportFinite(angles))
        return 0;
    orientation->lookPitch = orientation->pitch = ActorTeleportAngle(angles[PITCH]);
    orientation->lookYaw = orientation->yaw = orientation->yawCopy = ActorTeleportAngle(angles[YAW]);
    VectorSet(look,orientation->lookPitch,orientation->lookYaw,0);
    AngleVectors(look,orientation->lookforward,orientation->lookright,orientation->lookup);
    return 1;
}

c1TeleportResult G_Cod1ActorTeleport(const GscEntityRef *ref,const float *destination,
    const float *angles,int now,int initializing,int (*current)(void *),void *context) {
    ActorTeleportCall call = {0};
    cod1ActorRecord_t *actor;
    cod1SentientRecord_t *sentient;
    gentity_t *entity;
    unsigned char pathBefore[C1PF_BYTES], pathAfter[C1PF_BYTES];
    cod1ActorOrientationDefaults_t orientation;
    vec3_t origin, bodyAngles;
    float distanceSquared;
    int toggle = 0;
    c1TeleportResult visible;

    if (!current || (initializing != 0 && initializing != 1) || now != level.time ||
        !C1TeleportFinite(destination) || !ActorGoalLease(ref,&call.actor))
        return C1_TELEPORT_UNAVAILABLE;
    if (cod1ActorEngineSceneBusyEpoch == ref->epoch)
        return C1_TELEPORT_UNAVAILABLE;
    actor = cod1Actors + call.actor.actorIndex;
    sentient = cod1Sentients + call.actor.sentientIndex;
    entity = g_entities + call.actor.entity.slot;
    call.now = now;
    call.previousTime = level.previousTime;
    call.frame = level.framenum;
    call.current = current;
    call.context = context;
    VectorCopy(entity->r.currentOrigin,call.actorOrigin);
    VectorCopy(destination,origin);
    if (!C1TeleportFinite(call.actorOrigin))
        return C1_TELEPORT_UNAVAILABLE;

    if (angles)
        VectorCopy(angles,bodyAngles);
    memcpy(pathBefore,actor->defaults.pathWords,sizeof(pathBefore));
    if (!ActorTeleportCurrent(&call))
        return C1_TELEPORT_UNAVAILABLE;

    distanceSquared = C1TeleportDisplacement(call.actorOrigin,origin);
    if (!initializing) {
        if (distanceSquared > 100.0f) {
            visible = ActorTeleportVisibility(&call,origin);
            if (visible != C1_TELEPORT_ACCEPTED)
                return visible;
            toggle = distanceSquared > 16384.0f;
        } else if (C1PFShort(pathBefore,0x380) > 0 && C1PFWord(pathBefore,0x3d4)) {
            return C1_TELEPORT_REFUSED;
        }
    }

    /* 5F2E0 sees the new body origin and the previous path before the lengths
     * are cleared. Retain its area and old path-point data. */
    if (C1PFShort(pathBefore,0x380)-1 <= C1PFShort(pathBefore,0x386))
        memcpy(pathAfter,pathBefore,sizeof(pathAfter));
    else if (!C1PFRetire(pathAfter,pathBefore,origin))
        return C1_TELEPORT_UNAVAILABLE;
    if (!ActorTeleportCurrent(&call) || actor->pathPlanning ||
        memcmp(pathBefore,actor->defaults.pathWords,sizeof(pathBefore)))
        return C1_TELEPORT_UNAVAILABLE;
    orientation = actor->nativeData.orientation;
    if (angles && !ActorTeleportAngles(bodyAngles,&orientation))
        return C1_TELEPORT_UNAVAILABLE;
    C1PFSetShort(pathAfter,0x380,0);
    C1PFSetShort(pathAfter,0x382,0);

    if (actor->spatial.linked && (!entity->r.linked || entity->r.linkcount<=0))
        return C1_TELEPORT_UNAVAILABLE;
    if (toggle) {
        entity->s.eFlags ^= EF_TELEPORT_BIT;
        actor->nativeData.entity.cell0010 ^= 8u;
    }
    if (actor->spatial.linked && (distanceSquared>0 ||
        (angles && !VectorCompare(entity->r.currentAngles,bodyAngles))))
        actor->teleportLinkCount=entity->r.linkcount;
    G_SetOrigin(entity,origin);
    VectorCopy(origin,actor->nativeData.entity.origin);
    VectorCopy(origin,actor->nativeData.entity.originTrajectory);
    VectorClear(actor->nativeData.entity.originDelta);
    actor->nativeData.entity.originType = actor->nativeData.entity.originTime =
        actor->nativeData.entity.originDuration = 0;
    memset(actor->defaults.lifeWords + (0x278-0x26c)/4,0,sizeof(vec3_t));
    memset(actor->defaults.lifeWords + (0x298-0x26c)/4,0,sizeof(vec3_t));
    VectorClear(actor->motion.velocity);

    if (angles) {
        G_SetAngle(entity,bodyAngles);
        VectorCopy(bodyAngles,actor->nativeData.entity.angles);
        VectorCopy(bodyAngles,actor->nativeData.entity.angleTrajectory);
        VectorClear(actor->nativeData.entity.angleDelta);
        actor->nativeData.entity.angleType = actor->nativeData.entity.angleTime =
            actor->nativeData.entity.angleDuration = 0;
        actor->nativeData.orientation = orientation;
    }

    memcpy(actor->defaults.pathWords,pathAfter,sizeof(pathAfter));
    actor->pathGraphReceipt = 0;
    actor->defaults.cell0774 = 0;
    if (actor->defaults.allocation.cell025c == 1)
        actor->defaults.allocation.cell025c = 7;
    sentient->observation58 = 0;
    /* Other actors can trace through this hull in the same VM wave,
     * before either this actor or its link tail gets a Think. Refresh
     * the spatial registration while we still own the exact receiver. */
    if (actor->teleportLinkCount && !ActorTeleportPublish(&call.actor.entity))
        return C1_TELEPORT_UNAVAILABLE;
    return C1_TELEPORT_ACCEPTED;
}

/* GAME has finished dispatching this frame's scripts. A later real
 * Actor movement/record link supersedes the pending teleport publication.
 * A free or a new allocation cannot inherit the pending link count. */
static int ActorTeleportPublish(const GscEntityRef *owner){
    const unsigned slot=owner->slot;
    unsigned index;
    cod1ActorRecord_t *actor;
    cod1ActorLease_t lease;
    gentity_t *entity;
    int count,now=level.time,frame=level.framenum;
    if(slot>=MAX_GENTITIES)return 0;
    index=cod1ActorByEntity[slot];
    if(!index)return 1;
    if(index>COD1_ACTOR_CAPACITY)return 0;
    actor=cod1Actors+index-1;
    count=actor->teleportLinkCount;
    if(!count)return 1;
    entity=g_entities+slot;
    if(!ActorClockLease(owner,&lease)||lease.actorIndex!=index-1||!actor->spatial.linked||
       !entity->r.linked||entity->r.linkcount<count||
       !VectorCompare(entity->r.currentOrigin,actor->nativeData.entity.origin)||
       !VectorCompare(entity->r.currentAngles,actor->nativeData.entity.angles))return 0;
    if(entity->r.linkcount==count){
        if(count==INT_MAX||!MotionLink(&lease)||level.time!=now||level.framenum!=frame||
           !ActorLeaseValid(&lease)||!G_Cod1EntitySameAllocation(owner)||
           actor->teleportLinkCount!=count||!entity->r.linked||entity->r.linkcount!=count+1||
           !VectorCompare(entity->r.currentOrigin,actor->nativeData.entity.origin)||
           !VectorCompare(entity->r.currentAngles,actor->nativeData.entity.angles))return 0;
    }
    actor->teleportLinkCount=0;
    return 1;
}

/* A script may teleport and use a DObj before the actor/entity tail.
 * Publish that pending transform under its own lease. A superseding motion
 * link consumes the marker without linking again. The caller supplies its
 * private pre-call images; only the pose publication delta may be adopted.
 * The subsequent model operation still has relink=0 for attachments. */
static int ActorTeleportBeforeDObj(const cod1ActorLease_t*l,
                                   cod1ActorRecord_t*before,gentity_t*body){
    int i,pending;
    if(!ActorLeaseValid(l)||!before||!body)return 0;
    pending=before->teleportLinkCount;
    if(pending<=0||!before->spatial.linked||before->spatial.busy||
       before->modelBusy||before->modelMethodBusy||before->dobj.busy||
       !body->r.linked||body->r.linkcount<pending||
       memcmp(before,cod1Actors+l->actorIndex,sizeof(*before))||
       memcmp(body,g_entities+l->entity.slot,sizeof(*body)))return 0;
    if(!ActorTeleportPublish(&l->entity)||!ActorLeaseValid(l))return 0;
    before->teleportLinkCount=0;
    if(body->r.linkcount==pending){
        if(pending==INT_MAX)return 0;
        ++body->r.linkcount;
        for(i=0;i<3;i++){
            float low=body->r.currentOrigin[i]+body->r.mins[i];
            float high=body->r.currentOrigin[i]+body->r.maxs[i];
            if(!(low<=high))return 0;
            body->r.absmin[i]=low-1;
            body->r.absmax[i]=high+1;
        }
    }
    return !memcmp(before,cod1Actors+l->actorIndex,sizeof(*before))&&
           !memcmp(body,g_entities+l->entity.slot,sizeof(*body));
}
