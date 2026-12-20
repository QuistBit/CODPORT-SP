/* Read phase only. GAME retains the live missile and the predictor's local
 * trajectory. Both submit their own mask to the same ENGINE point ray. */
#define NATIVE_GRENADE_FORECAST_MASK UINT32_C(0xfdff3fff)

typedef struct {
    GscEntityRef ref;
    trajectory_t trajectory;
    vec3_t origin;
    int now, owner, mask, nextthink, flags;
} C1GrenadeTraceOwner;

static const unsigned char cod1GrenadeHitPriorities[COD1_LOCATION_PRIORITIES]={
    1,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,0,0
};

static int NativeGrenadeVector(const vec3_t value) {
    return isfinite(value[0]) && isfinite(value[1]) && isfinite(value[2]);
}

static int NativeGrenadeRayOwner(const GscEntityRef *ref,C1GrenadeTraceOwner *owner) {
    const gentity_t *entity;
    if (!ref || !G_Cod1EntitySameAllocation(ref))
        return 0;
    entity=g_entities+ref->slot;
    if (entity->s.eType!=ET_MISSILE || entity->clipmask!=COD1_GRENADE_TRACE_MASK)
        return 0;
    owner->ref=*ref;
    owner->now=level.time;
    owner->owner=entity->r.ownerNum;
    owner->mask=entity->clipmask;
    owner->nextthink=entity->nextthink;
    owner->flags=entity->s.eFlags;
    owner->trajectory=entity->s.pos;
    VectorCopy(entity->r.currentOrigin,owner->origin);
    return 1;
}

static int NativeGrenadeRayCurrent(const C1GrenadeTraceOwner *owner) {
    const gentity_t *entity;
    if (level.time!=owner->now || !G_Cod1EntitySameAllocation(&owner->ref))
        return 0;
    entity=g_entities+owner->ref.slot;
    return entity->s.eType==ET_MISSILE && entity->r.ownerNum==owner->owner &&
        entity->clipmask==owner->mask && entity->nextthink==owner->nextthink &&
        entity->s.eFlags==owner->flags && VectorCompare(entity->r.currentOrigin,owner->origin) &&
        !memcmp(&entity->s.pos,&owner->trajectory,sizeof(owner->trajectory));
}

static int NativeGrenadeRayReply(const cod1LocationTraceResult_t *result) {
    static const cod1LocationPart_t none={0};
    const trace_t *trace=&result->trace;
    const cod1LocationPart_t *part=&result->part;
    if (result->version!=COD1_LOCATION_TRACE_VERSION || result->bytes!=sizeof(*result) ||
        !isfinite(trace->fraction) || trace->fraction>1 || !NativeGrenadeVector(trace->endpos) ||
        !NativeGrenadeVector(trace->plane.normal) || !isfinite(trace->plane.dist) ||
        (trace->startsolid!=qfalse && trace->startsolid!=qtrue) ||
        (trace->allsolid!=qfalse && trace->allsolid!=qtrue) ||
        trace->entityNum<0 || trace->entityNum>ENTITYNUM_NONE)
        return 0;
    if (!part->kind)
        return trace->fraction>=0 && !memcmp(part,&none,sizeof(none));
    return ((part->kind==COD1_LOCATION_BOX && trace->fraction>=0) ||
         part->kind==COD1_LOCATION_SURFACE) &&
        trace->entityNum<ENTITYNUM_WORLD && part->actor.slot==(uint32_t)trace->entityNum &&
        part->actor.epoch && part->actor.generation && part->actor.lease && part->topology &&
        part->model<8 && part->bone<128 && part->hitGroup<COD1_LOCATION_PRIORITIES;
}

static int NativeGrenadeLocationRay(const C1GrenadeTraceOwner *owner,const vec3_t start,
    const vec3_t end,uint32_t mask,const GscEntityRef *suppress,cod1LocationTraceResult_t *out) {
    cod1LocationTraceRequest_t request={0};
    cod1LocationTraceResult_t result={0};
    int contents=0,status;
    if (!NativeGrenadeVector(start) || !NativeGrenadeVector(end) || !NativeGrenadeRayCurrent(owner))
        return 0;
    request.version=COD1_LOCATION_TRACE_VERSION;
    request.bytes=sizeof(request);
    request.owner=owner->owner;
    request.mask=mask;
    request.suppressedEntity=ENTITYNUM_NONE;
    VectorCopy(start,request.start);
    VectorCopy(end,request.end);
    memcpy(request.priorities,cod1GrenadeHitPriorities,sizeof(request.priorities));
    if (suppress) {
        if (suppress->slot==owner->ref.slot || !G_Cod1EntitySameAllocation(suppress))
            return 0;
        request.suppressedEntity=suppress->slot;
        contents=g_entities[suppress->slot].r.contents;
        g_entities[suppress->slot].r.contents=0;
    }
    status=trap_Cod1LocationTrace(&request,&result);
    if (suppress) {
        if (!G_Cod1EntitySameAllocation(suppress) || g_entities[suppress->slot].r.contents!=0)
            return 0;
        g_entities[suppress->slot].r.contents=contents;
    }
    if (status!=COD1_SPATIAL_OK ||
        !NativeGrenadeRayCurrent(owner) || !NativeGrenadeRayReply(&result))
        return 0;
    *out=result;
    return 1;
}

/* GAME 0x20001270 keeps the float milliseconds constant and the
 * intermediate trajectory arithmetic in the wider working precision. */
static int NativeGrenadeTrajectoryPosition(const trajectory_t *trajectory,int64_t time,vec3_t out) {
    const int64_t elapsed=time-trajectory->trTime;
    double seconds,gravity=0;
    unsigned axis;

    if (time<INT_MIN || time>INT_MAX || elapsed<INT_MIN || elapsed>INT_MAX)
        return 0;
    if (trajectory->trType==TR_STATIONARY) {
        VectorCopy(trajectory->trBase,out);
        return NativeGrenadeVector(out);
    }
    if (trajectory->trType!=TR_LINEAR && trajectory->trType!=TR_GRAVITY)
        return 0;
    seconds=(double)elapsed*(double)0.001f;
    if (trajectory->trType==TR_GRAVITY)
        gravity=seconds*seconds*(0.5*DEFAULT_GRAVITY);
    for (axis=0;axis<2;++axis)
        out[axis]=(float)(seconds*trajectory->trDelta[axis]+trajectory->trBase[axis]);
    out[2]=(float)((seconds*trajectory->trDelta[2]+trajectory->trBase[2])-gravity);
    return NativeGrenadeVector(out);
}

static int NativeGrenadeFlightStart(const C1GrenadeTraceOwner *owner,vec3_t end,vec3_t delta,
    cod1LocationTraceResult_t *out) {
    uint32_t mask;

    if (!NativeGrenadeVector(owner->origin) || !NativeGrenadeVector(owner->trajectory.trBase) ||
        !NativeGrenadeVector(owner->trajectory.trDelta) ||
        !NativeGrenadeTrajectoryPosition(&owner->trajectory,owner->now,end))
        return COD1_NATIVE_GRENADE_RAY_UNAVAILABLE;
    VectorSubtract(end,owner->origin,delta);
    if (!NativeGrenadeVector(delta))
        return COD1_NATIVE_GRENADE_RAY_UNAVAILABLE;
    if (VectorLength(delta)<=0.001f)
        return COD1_NATIVE_GRENADE_RAY_STILL;
    mask=(uint32_t)owner->mask;
    /* Retail compares the stored trajectory delta, including gravity paths. */
    if (fabsf(owner->trajectory.trDelta[2])>30.0f) {
        cod1LocationPointRequest_t request={COD1_LOCATION_POINT_VERSION,sizeof(request),
            {0,0,0},-1,CONTENTS_WATER};
        uint32_t contents=0;
        VectorCopy(owner->origin,request.point);
        if (trap_Cod1LocationPoint(&request,&contents)!=COD1_SPATIAL_OK ||
            (contents!=0 && contents!=CONTENTS_WATER))
            return COD1_NATIVE_GRENADE_RAY_UNAVAILABLE;
        if (!contents)
            mask|=CONTENTS_WATER;
    }
    return NativeGrenadeLocationRay(owner,owner->origin,end,mask,NULL,out) ?
        COD1_NATIVE_GRENADE_RAY_READY : COD1_NATIVE_GRENADE_RAY_UNAVAILABLE;
}

int G_Cod1NativeGrenadeFlightRay(const GscEntityRef *ref,cod1LocationTraceResult_t *out) {
    C1GrenadeTraceOwner owner;
    vec3_t end,delta;

    if (!G_Cod1LocationImportReady() || !out ||
        NativeGrenadeOverlap(out,sizeof(*out),g_entities,sizeof(g_entities)) ||
        !NativeGrenadeRayOwner(ref,&owner))
        return COD1_NATIVE_GRENADE_RAY_UNAVAILABLE;
    return NativeGrenadeFlightStart(&owner,end,delta,out);
}

/* The caller supplies the original movement endpoint and the first hit.
 * A registered target can bypass exactly its own contents for this retry. */
int G_Cod1NativeGrenadeRetrace(const GscEntityRef *ref,const vec3_t end,int suppressedEntity,
    cod1LocationTraceResult_t *out) {
    C1GrenadeTraceOwner owner;
    GscEntityRef target;
    if (!G_Cod1LocationImportReady() || !end || !out ||
        G_Cod1EntityStorageProtected(out,sizeof(*out)) ||
        NativeGrenadeOverlap(out,sizeof(*out),g_entities,sizeof(g_entities)) ||
        NativeGrenadeOverlap(out,sizeof(*out),g_clients,sizeof(g_clients)) ||
        NativeGrenadeOverlap(out,sizeof(*out),&level,sizeof(level)) ||
        !NativeGrenadeRayOwner(ref,&owner) || !NativeGrenadeRegistered(ref) ||
        !GrenadeBypassTarget(suppressedEntity,&target))
        return 0;
    return NativeGrenadeLocationRay(&owner,owner.origin,end,owner.mask,&target,out);
}

int G_Cod1NativeGrenadeForecastRay(const GscEntityRef *ref,const vec3_t start,
    const vec3_t end,cod1LocationTraceResult_t *out) {
    C1GrenadeTraceOwner owner;
    if (!G_Cod1LocationImportReady() || !start || !end || !out ||
        NativeGrenadeOverlap(out,sizeof(*out),g_entities,sizeof(g_entities)) ||
        !NativeGrenadeRayOwner(ref,&owner))
        return COD1_NATIVE_GRENADE_RAY_UNAVAILABLE;
    return NativeGrenadeLocationRay(&owner,start,end,(uint32_t)owner.mask&NATIVE_GRENADE_FORECAST_MASK,NULL,out) ?
        COD1_NATIVE_GRENADE_RAY_READY : COD1_NATIVE_GRENADE_RAY_UNAVAILABLE;
}
