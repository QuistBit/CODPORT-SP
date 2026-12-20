/* Live bounce uses the published hit and the same GAME RNG stream as launch.
 * Trace contents controls damping; physical target contents controls observers. */
static double NativeGrenadeBounceLengthSquared(const vec3_t vector) {
    return ((double)vector[0]*vector[0]+(double)vector[2]*vector[2])+
        (double)vector[1]*vector[1];
}

static int NativeGrenadeBounceTarget(const trace_t *trace,const GscEntityRef *target,int *contents) {
    *contents=0;
    if (trace->entityNum==ENTITYNUM_WORLD)
        return target==NULL;
    if (!target || trace->entityNum!=(int)target->slot || target->slot>=ENTITYNUM_WORLD ||
        !G_Cod1EntitySameAllocation(target))
        return 0;
    *contents=g_entities[target->slot].r.contents;
    return 1;
}

static int NativeGrenadeBounceApply(const C1GrenadeTraceOwner *owner,const trace_t *trace,
    const GscEntityRef *target,cod1NativeGrenadeBounce_t *out) {
    const int previous=level.previousTime;
    const int64_t elapsed=(int64_t)owner->now-previous;
    const double cutoff=previous+trunc((double)elapsed*trace->fraction);
    gentity_t *missile=g_entities+owner->ref.slot;
    const trajectory_t anglesBefore=missile->s.apos;
    const qboolean floor=trace->plane.normal[2]>0.7f;
    const qboolean damp=(owner->flags&EF_BOUNCE_HALF)!=0;
    const unsigned body=CONTENTS_BODY|CONTENTS_CORPSE;
    cod1LocationPointRequest_t medium={COD1_LOCATION_POINT_VERSION,sizeof(medium),{0,0,0},-1,CONTENTS_WATER};
    vec3_t origin,velocity,reflected,angles,angular;
    int targetContents,contentsAfter,time;
    uint32_t water=0,draw=0;
    double dot,change[3];
    float factor;
    qboolean stopped;
    unsigned axis;

    if (!NativeGrenadeBounceTarget(trace,target,&targetContents) ||
        elapsed<0 || elapsed>INT_MAX || !(cutoff>=INT_MIN && cutoff<=INT_MAX) ||
        cutoff-owner->trajectory.trTime<INT_MIN || cutoff-owner->trajectory.trTime>INT_MAX ||
        (owner->trajectory.trType!=TR_GRAVITY && owner->trajectory.trType!=TR_LINEAR &&
         owner->trajectory.trType!=TR_STATIONARY))
        return 0;
    time=(int)cutoff;
    if (!NativeGrenadeTrajectoryPosition(&anglesBefore,time,angles) ||
        !NativeGrenadeVector(anglesBefore.trDelta))
        return 0;
    VectorCopy(owner->origin,medium.point);
    if (trap_Cod1LocationPoint(&medium,&water)!=COD1_SPATIAL_OK || (water!=0 && water!=CONTENTS_WATER) ||
        !NativeGrenadeRayCurrent(owner) || level.previousTime!=previous ||
        !NativeGrenadeBounceTarget(trace,target,&contentsAfter) || contentsAfter!=targetContents ||
        memcmp(&missile->s.apos,&anglesBefore,sizeof(anglesBefore)))
        return 0;

    BG_EvaluateTrajectoryDelta(&owner->trajectory,time,velocity);
    if (!NativeGrenadeVector(velocity))
        return 0;
    dot=((double)velocity[0]*trace->plane.normal[0]+(double)velocity[2]*trace->plane.normal[2])+
        (double)velocity[1]*trace->plane.normal[1];
    factor=damp ? (water || (trace->contents&body) ? 0.125f : 0.5f) : 1.0f;
    for (axis=0;axis<3;++axis) {
        reflected[axis]=(float)((double)velocity[axis]-2.0*dot*trace->plane.normal[axis]);
        reflected[axis]*=factor;
        change[axis]=(double)reflected[axis]-velocity[axis];
    }
    if (!NativeGrenadeVector(reflected))
        return 0;
    stopped=damp && floor && NativeGrenadeBounceLengthSquared(reflected)<400.0;
    VectorCopy(anglesBefore.trDelta,angular);
    VectorCopy(owner->origin,origin);
    if (!stopped) {
        for (axis=0;axis<3;++axis) {
            const float offset=trace->plane.normal[axis]*0.1f;
            if (axis!=2 || offset<0)
                origin[axis]=(float)((double)owner->origin[axis]+offset);
        }
        if (!NativeGrenadeVector(origin) || !G_Cod1RngDraw15(&draw) ||
            !NativeGrenadeRayCurrent(owner) || level.previousTime!=previous ||
            !NativeGrenadeBounceTarget(trace,target,&contentsAfter) || contentsAfter!=targetContents ||
            memcmp(&missile->s.apos,&anglesBefore,sizeof(anglesBefore)))
            return 0;
    }
    BG_Cod1GrenadeImpactAngles(angles,angular,trace->plane.normal,stopped,draw);
    if (!NativeGrenadeVector(angles) || !NativeGrenadeVector(angular))
        return 0;
    if (floor)
        missile->s.groundEntityNum=trace->entityNum;
    if (stopped) {
        G_SetOrigin(missile,origin);
        G_SetAngle(missile,angles);
    } else {
        VectorCopy(origin,missile->r.currentOrigin);
        VectorCopy(origin,missile->s.pos.trBase);
        VectorCopy(reflected,missile->s.pos.trDelta);
        missile->s.pos.trTime=owner->now;
        VectorCopy(angles,missile->s.apos.trBase);
        VectorCopy(angular,missile->s.apos.trDelta);
        missile->s.apos.trTime=owner->now;
    }
    out->audible=!stopped && !water && (change[0]*change[0]+change[2]*change[2])+change[1]*change[1]>10000.0;
    out->observersPending=!stopped && (targetContents&body)!=0;
    return 1;
}

static int NativeGrenadeBounce(const GscEntityRef *ref,const cod1LocationTraceResult_t *contact,
    const GscEntityRef *target,cod1NativeGrenadeBounce_t *out) {
    C1GrenadeTraceOwner owner;
    C1GrenadeForecastOwner *record=NativeGrenadeForecastOwner(ref);
    cod1NativeGrenadeBounce_t result={0};
    cod1NativeGrenadeForecast_t forecast;
    cod1LocationTraceResult_t hit;
    GscEntityRef hitTarget;
    int success;

    if (!record || record->moving || record->calculating || record->bouncing || record->terminal || !contact || !out ||
        !G_Cod1LocationImportReady() || G_Cod1EntityStorageProtected(out,sizeof(*out)) ||
        G_Cod1NativeGrenadeStorageProtected(out,sizeof(*out)) ||
        NativeGrenadeOverlap(out,sizeof(*out),g_entities,sizeof(g_entities)) ||
        NativeGrenadeOverlap(out,sizeof(*out),g_clients,sizeof(g_clients)) ||
        NativeGrenadeOverlap(out,sizeof(*out),&level,sizeof(level)) ||
        NativeGrenadeOverlap(out,sizeof(*out),ref,sizeof(*ref)) ||
        NativeGrenadeOverlap(out,sizeof(*out),contact,sizeof(*contact)) ||
        (target && NativeGrenadeOverlap(out,sizeof(*out),target,sizeof(*target))) ||
        !NativeGrenadeRayOwner(ref,&owner))
        return 0;
    hit=*contact;
    if (!NativeGrenadeRayReply(&hit) || hit.trace.fraction==1)
        return 0;
    if (target) {
        hitTarget=*target;
        target=&hitTarget;
    }
    record->bouncing=qtrue;
    success=NativeGrenadeBounceApply(&owner,&hit.trace,target,&result);
    if (success && result.observersPending) {
        /* Unlike ordinary brush bounces, a continuing entity bounce
         * invalidates XYZ only before the normal cached predictor updates it. */
        VectorClear(record->forecast.origin);
        record->forecastPublished=qfalse;
        success=NativeGrenadeCachedForecast(&owner.ref,&forecast);
    }
    record=NativeGrenadeForecastOwner(&owner.ref);
    if (!record)
        return 0;
    record->bouncing=qfalse;
    if (success && G_Cod1EntitySameAllocation(&owner.ref) && level.time==owner.now &&
        ref->epoch==owner.ref.epoch && ref->slot==owner.ref.slot && ref->generation==owner.ref.generation) {
        *out=result;
        return 1;
    }
    return 0;
}

int G_Cod1NativeGrenadeBounce(const GscEntityRef *ref,const cod1LocationTraceResult_t *contact,
    const GscEntityRef *target,cod1NativeGrenadeBounce_t *out) {
    const C1GrenadeForecastOwner *record=NativeGrenadeForecastOwner(ref);

    return record && !record->stepping && !record->noticing ? NativeGrenadeBounce(ref,contact,target,out) : 0;
}
