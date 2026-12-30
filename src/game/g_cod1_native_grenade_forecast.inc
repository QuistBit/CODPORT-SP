/* The original predictor samples a private trajectory every 100 ms. Its
 * two times have distinct consumers even when the predicted flight stops. */
enum { NATIVE_GRENADE_FORECAST_STEP = 100 };

static int NativeGrenadePredictBounce(trajectory_t *trajectory,const trace_t *trace,
    int sample,int flags) {
    vec3_t position,velocity,change;
    double dot,cutoff,lengthSquared;
    unsigned axis;
    int64_t time;
    cutoff=(double)sample-NATIVE_GRENADE_FORECAST_STEP-
        trunc(-(double)NATIVE_GRENADE_FORECAST_STEP*trace->fraction);
    if (!(cutoff>=INT_MIN && cutoff<=INT_MAX))
        return -1;
    time=(int64_t)cutoff;
    if (!NativeGrenadeTrajectoryPosition(trajectory,time,position))
        return -1;
    BG_EvaluateTrajectoryDelta(trajectory,(int)time,velocity);
    if (!NativeGrenadeVector(velocity))
        return -1;
    dot=((double)velocity[0]*trace->plane.normal[0]+(double)velocity[2]*trace->plane.normal[2])+
        (double)velocity[1]*trace->plane.normal[1];
    for (axis=0;axis<3;++axis) {
        trajectory->trDelta[axis]=(float)((double)velocity[axis]-2.0*dot*trace->plane.normal[axis]);
        change[axis]=trace->plane.normal[axis]*0.1f;
    }
    if (!NativeGrenadeVector(trajectory->trDelta))
        return -1;
    if (flags&EF_BOUNCE_HALF) {
        VectorScale(trajectory->trDelta,0.5f,trajectory->trDelta);
        lengthSquared=((double)trajectory->trDelta[0]*trajectory->trDelta[0]+
            (double)trajectory->trDelta[2]*trajectory->trDelta[2])+
            (double)trajectory->trDelta[1]*trajectory->trDelta[1];
        if (trace->plane.normal[2]>0.7f && lengthSquared<400.0) {
            trajectory->trType=TR_STATIONARY;
            trajectory->trTime=0;
            trajectory->trDuration=0;
            VectorCopy(trace->endpos,trajectory->trBase);
            VectorClear(trajectory->trDelta);
            return 0;
        }
    }
    if (change[2]>0)
        change[2]=0;
    VectorAdd(position,change,trajectory->trBase);
    trajectory->trTime=sample;
    return NativeGrenadeVector(trajectory->trBase) ? 1 : -1;
}

static int NativeGrenadePredict(const GscEntityRef *ref,qboolean allowBounce,
    cod1NativeGrenadeForecast_t *out) {
    C1GrenadeTraceOwner owner;
    cod1NativeGrenadeForecast_t result={0};
    trajectory_t trajectory;
    int64_t sample;
    unsigned mask;
    int bounce;

    if (!G_Cod1LocationImportReady() || !out ||
        NativeGrenadeOverlap(out,sizeof(*out),g_entities,sizeof(g_entities)) ||
        !NativeGrenadeRayOwner(ref,&owner) || !NativeGrenadeVector(owner.origin) ||
        !NativeGrenadeVector(owner.trajectory.trBase) || !NativeGrenadeVector(owner.trajectory.trDelta) ||
        (owner.trajectory.trType!=TR_GRAVITY && owner.trajectory.trType!=TR_LINEAR &&
         owner.trajectory.trType!=TR_STATIONARY))
        return 0;
    trajectory=owner.trajectory;
    mask=(uint32_t)owner.mask&NATIVE_GRENADE_FORECAST_MASK;
    bounce=allowBounce && (owner.flags&(EF_BOUNCE|EF_BOUNCE_HALF));
    if (!NativeGrenadeTrajectoryPosition(&trajectory,owner.now,result.origin))
        return 0;
    result.sampleTime=owner.nextthink;
    for (sample=(int64_t)owner.now+NATIVE_GRENADE_FORECAST_STEP;
         sample<owner.nextthink;sample+=NATIVE_GRENADE_FORECAST_STEP) {
        cod1LocationTraceResult_t hit;
        vec3_t end;
        int continuing=0;
        if (!NativeGrenadeTrajectoryPosition(&trajectory,sample,end) ||
            !NativeGrenadeLocationRay(&owner,result.origin,end,mask,NULL,&hit))
            return 0;
        VectorCopy(hit.trace.endpos,result.origin);
        if (hit.trace.startsolid)
            goto blocked;
        if (hit.trace.fraction==1 || hit.trace.plane.normal[2]>0.7f) {
            VectorCopy(result.origin,end);
            end[2]-=1.5f;
            if (!NativeGrenadeLocationRay(&owner,result.origin,end,mask,NULL,&hit))
                return 0;
            if (hit.trace.fraction==1)
                continue;
            {
                const double raised=(double)hit.trace.endpos[2]+1.5;
                trajectory.trBase[2]=(float)(raised-result.origin[2]+trajectory.trBase[2]);
                VectorCopy(hit.trace.endpos,result.origin);
                result.origin[2]=(float)raised;
                if (!isfinite(trajectory.trBase[2]) || !isfinite(result.origin[2]))
                    return 0;
            }
        }
        if (hit.trace.surfaceFlags&SURF_NOIMPACT)
            goto blocked;
        if (bounce) {
            continuing=NativeGrenadePredictBounce(&trajectory,&hit.trace,(int)sample,owner.flags);
            if (continuing<0)
                return 0;
        }
        if (!continuing) {
            result.sampleTime=(int)sample;
            break;
        }
    }
    if (!bounce && sample>INT_MAX)
        return 0;
    result.returnTime=bounce ? owner.nextthink : (int)sample;
    *out=result;
    return 1;

blocked:
    VectorCopy(owner.origin,result.origin);
    result.returnTime=0;
    result.sampleTime=owner.now;
    *out=result;
    return 1;
}

/* Keep the forecast with its missile allocation without changing the existing
 * gentity_t size or the legacy save record. */
typedef struct {
    GscEntityRef ref,launcher,secondary;
    cod1NativeGrenadeForecast_t forecast;
    int lastAiEvent,traceOwner,definition;
    unsigned weaponRevision,weaponHash;
    qboolean holding,held;
    qboolean calculating, moving, bouncing, terminal, stepping, noticing, noticeFailed, mayHaveObservers;
    qboolean forecastPublished;
} C1GrenadeForecastOwner;

static C1GrenadeForecastOwner nativeGrenadeForecasts[MAX_GENTITIES];

struct cod1NativeGrenadeBounceTurn {
    const cod1NativeGrenadeTurn_t *turn;
};

static const cod1NativeGrenadeBounceTurn_t *nativeGrenadeBounceTurn;

int G_Cod1NativeGrenadeStorageProtected(const void *pointer,size_t bytes) {
    return bytes && NativeGrenadeOverlap(pointer,bytes,nativeGrenadeForecasts,sizeof(nativeGrenadeForecasts));
}

static C1GrenadeForecastOwner *NativeGrenadeForecastOwner(const GscEntityRef *ref) {
    C1GrenadeForecastOwner *owner;

    if (!ref || !ref->epoch || ref->slot>=MAX_GENTITIES)
        return NULL;
    owner=nativeGrenadeForecasts+ref->slot;
    if (owner->ref.epoch!=ref->epoch || owner->ref.generation!=ref->generation)
        return NULL;
    return owner;
}

static int NativeGrenadeRefEqual(const GscEntityRef *a,const GscEntityRef *b) {
    return a->epoch==b->epoch && a->slot==b->slot && a->generation==b->generation;
}

static C1GrenadeForecastOwner *NativeGrenadeBounceTurnOwner(
    const cod1NativeGrenadeBounceTurn_t *bounce,const GscEntityRef **source) {
    C1GrenadeForecastOwner *record;
    const GscEntityRef *ref;

    if (!bounce || bounce!=nativeGrenadeBounceTurn)
        return NULL;
    ref=G_Cod1NativeGrenadeTurnCurrent(bounce->turn);
    record=NativeGrenadeForecastOwner(ref);
    if (!record || !record->stepping || record->moving || record->bouncing ||
        record->calculating || record->terminal || !record->forecastPublished)
        return NULL;
    *source=ref;
    return record;
}

const GscEntityRef *G_Cod1NativeGrenadeBounceCurrent(const cod1NativeGrenadeBounceTurn_t *bounce) {
    const GscEntityRef *source;

    return NativeGrenadeBounceTurnOwner(bounce,&source) ? source : NULL;
}

int G_Cod1NativeGrenadeBounceSecondary(const cod1NativeGrenadeBounceTurn_t *bounce,
    cod1NativeGrenadeSecondary_t *out) {
    const GscEntityRef *source;
    const C1GrenadeForecastOwner *record=NativeGrenadeBounceTurnOwner(bounce,&source);

    if (!record || !out ||
        (record->secondary.epoch && !G_Cod1EntitySameAllocation(&record->secondary)))
        return 0;
    out->holder=record->secondary;
    out->deadline=g_entities[source->slot].nextthink;
    return 1;
}

int G_Cod1NativeGrenadeBounceClaim(const cod1NativeGrenadeBounceTurn_t *bounce,
    const GscEntityRef *actor,const cod1NativeGrenadeSecondary_t *expected) {
    const GscEntityRef *source;
    C1GrenadeForecastOwner *record=NativeGrenadeBounceTurnOwner(bounce,&source);
    gentity_t *missile;

    if (!record || !expected || !G_Cod1EntitySameAllocation(actor) || actor->epoch!=source->epoch ||
        !NativeGrenadeRefEqual(&record->secondary,&expected->holder))
        return 0;
    missile=g_entities+source->slot;
    if (missile->nextthink!=expected->deadline)
        return 0;
    if (NativeGrenadeRefEqual(actor,&record->secondary))
        return 1;
    if (record->secondary.epoch || missile->nextthink>INT_MAX-1000)
        return 0;
    record->secondary=*actor;
    missile->nextthink+=1000;
    return 1;
}

void G_Cod1NativeGrenadeForgetSecondary(const GscEntityRef *missile,const GscEntityRef *actor) {
    C1GrenadeForecastOwner *record=NativeGrenadeForecastOwner(missile);

    if (record && actor && NativeGrenadeRefEqual(actor,&record->secondary))
        memset(&record->secondary,0,sizeof(record->secondary));
}

static int NativeGrenadeRegistered(const GscEntityRef *ref) {
    return NativeGrenadeForecastOwner(ref)!=NULL;
}

int G_Cod1NativeGrenadeFrameRef(const gentity_t *entity,GscEntityRef *out) {
    GscEntityRef ref;
    if (!entity || !out || entity->s.eType!=ET_MISSILE ||
        !G_Cod1EntityCapture(entity,&ref) || !NativeGrenadeRegistered(&ref))
        return 0;
    *out=ref;
    return 1;
}

static void NativeGrenadeRegister(const GscEntityRef *ref) {
    nativeGrenadeForecasts[ref->slot]=(C1GrenadeForecastOwner){.ref=*ref};
}

static void NativeGrenadeRecordLauncher(const GscEntityRef *ref,const GscEntityRef *launcher) {
    C1GrenadeForecastOwner *record=nativeGrenadeForecasts+ref->slot;

    record->launcher=*launcher;
    record->traceOwner=(int)launcher->slot;
}

static void NativeGrenadeRememberWeapon(const GscEntityRef *ref,const cod1NativeGrenadeRequest_t *request) {
    C1GrenadeForecastOwner *record=nativeGrenadeForecasts+ref->slot;

    record->definition=request->definition;
    record->weaponRevision=request->revision;
    record->weaponHash=request->resourceHash;
}

static C1GrenadeForecastOwner *NativeGrenadeObservationOwner(const GscEntityRef *ref) {
    C1GrenadeForecastOwner *owner=NativeGrenadeForecastOwner(ref);

    if (!owner || owner->moving || owner->calculating || owner->bouncing || owner->terminal ||
        owner->stepping || owner->holding || !G_Cod1EntitySameAllocation(ref) ||
        g_entities[ref->slot].s.eType!=ET_MISSILE)
        return NULL;
    return owner;
}

int G_Cod1NativeGrenadeNotifyObservers(const GscEntityRef *ref) {
    C1GrenadeForecastOwner *owner=NativeGrenadeObservationOwner(ref);
    GscEntityRef source;
    int now=level.time,result;

    if (!owner || owner->noticing)
        return 0;
    if ((int64_t)now-owner->lastAiEvent<500)
        return now!=owner->lastAiEvent || !owner->noticeFailed;
    source=*ref;
    owner->noticing=qtrue;
    result=G_Cod1ActorGrenadeBroadcast(&source,now);
    owner=NativeGrenadeForecastOwner(&source);
    if (!owner)
        return 0;
    owner->noticing=qfalse;
    if (level.time!=now || !NativeGrenadeObservationOwner(&source))
        return 0;
    /* Commit one attempted broadcast after observers, including a refused
     * tail if an earlier observer already published a real event. */
    owner->lastAiEvent=now;
    owner->noticeFailed=!result;
    return result;
}

static int NativeGrenadeLauncherMatches(const GscEntityRef *ref,const C1GrenadeForecastOwner *owner) {
    return G_Cod1EntitySameAllocation(&owner->launcher) &&
        g_entities[ref->slot].parent==g_entities+owner->launcher.slot &&
        g_entities[ref->slot].r.ownerNum==owner->traceOwner &&
        (owner->held || owner->traceOwner==(int)owner->launcher.slot);
}

int G_Cod1NativeGrenadeObservationSource(const GscEntityRef *ref,GscEntityRef *launcher) {
    const C1GrenadeForecastOwner *owner=NativeGrenadeObservationOwner(ref);

    if (!owner || !launcher || !NativeGrenadeLauncherMatches(ref,owner))
        return 0;
    *launcher=owner->launcher;
    return 1;
}

int G_Cod1NativeGrenadeMarkObserved(const GscEntityRef *ref) {
    C1GrenadeForecastOwner *owner=NativeGrenadeObservationOwner(ref);

    if (!owner)
        return 0;
    owner->mayHaveObservers=qtrue;
    return 1;
}

/* Source retirement takes place before the allocator clears this generation.
 * A timed terminal path that cleared its observers has already reset the flag. */
void G_Cod1NativeGrenadeBeforeFree(const GscEntityRef *ref) {
    C1GrenadeForecastOwner *owner=NativeGrenadeForecastOwner(ref);

    if (owner && G_Cod1EntitySameAllocation(ref)) {
        if (owner->mayHaveObservers)
            G_Cod1ActorGrenadeForgetObservers(ref);
        owner->mayHaveObservers=qfalse;
        memset(&owner->secondary,0,sizeof(owner->secondary));
    }
}

void G_Cod1NativeGrenadeRetire(const GscEntityRef *ref) {
    C1GrenadeForecastOwner *owner=NativeGrenadeForecastOwner(ref);

    if (owner)
        memset(owner,0,sizeof(*owner));
}

static int NativeGrenadeCachedForecast(const GscEntityRef *ref,cod1NativeGrenadeForecast_t *out) {
    static const vec3_t empty={0};
    C1GrenadeForecastOwner *owner=NativeGrenadeForecastOwner(ref);
    cod1NativeGrenadeForecast_t forecast;
    GscEntityRef identity;
    int success;

    if (!owner || !out || owner->calculating || !G_Cod1EntitySameAllocation(ref) ||
        g_entities[ref->slot].s.eType!=ET_MISSILE ||
        G_Cod1EntityStorageProtected(out,sizeof(*out)) ||
        NativeGrenadeOverlap(out,sizeof(*out),g_entities,sizeof(g_entities)) ||
        NativeGrenadeOverlap(out,sizeof(*out),g_clients,sizeof(g_clients)) ||
        NativeGrenadeOverlap(out,sizeof(*out),&level,sizeof(level)) ||
        NativeGrenadeOverlap(out,sizeof(*out),ref,sizeof(*ref)))
        return 0;
    if (!VectorCompare(owner->forecast.origin,empty)) {
        *out=owner->forecast;
        return 1;
    }

    identity=*ref;
    owner->calculating=qtrue;
    success=NativeGrenadePredict(&identity,qtrue,&forecast);
    owner=NativeGrenadeForecastOwner(&identity);
    if (!owner)
        return 0;
    owner->calculating=qfalse;
    if (!success || !G_Cod1EntitySameAllocation(&identity) ||
        g_entities[identity.slot].s.eType!=ET_MISSILE ||
        ref->epoch!=identity.epoch || ref->slot!=identity.slot || ref->generation!=identity.generation)
        return 0;
    owner->forecast=forecast;
    owner->forecastPublished=qtrue;
    *out=forecast;
    return 1;
}

/* Retask borrows the result already published by the active predictor,
 * including a legitimate zero vector. It never schedules a second forecast. */
int G_Cod1NativeGrenadeReadRetaskSource(const GscEntityRef *ref,cod1NativeGrenadeRetaskSource_t *out) {
    const C1GrenadeForecastOwner *owner=NativeGrenadeForecastOwner(ref);

    if (!owner || !out || !owner->forecastPublished || owner->holding || owner->calculating || owner->moving ||
        owner->bouncing || owner->noticing || owner->terminal || !G_Cod1EntitySameAllocation(ref) ||
        g_entities[ref->slot].s.eType!=ET_MISSILE || !NativeGrenadeLauncherMatches(ref,owner) ||
        G_Cod1EntityStorageProtected(out,sizeof(*out)) ||
        NativeGrenadeOverlap(out,sizeof(*out),g_entities,sizeof(g_entities)) ||
        NativeGrenadeOverlap(out,sizeof(*out),g_clients,sizeof(g_clients)) ||
        NativeGrenadeOverlap(out,sizeof(*out),&level,sizeof(level)) ||
        NativeGrenadeOverlap(out,sizeof(*out),ref,sizeof(*ref)))
        return 0;
    out->launcher=owner->launcher;
    out->forecast=owner->forecast;
    return 1;
}

int G_Cod1NativeGrenadeCachedForecast(const GscEntityRef *ref,cod1NativeGrenadeForecast_t *out) {
    const C1GrenadeForecastOwner *record=NativeGrenadeForecastOwner(ref);

    return record && !record->bouncing && !record->terminal && NativeGrenadeCachedForecast(ref,out);
}
