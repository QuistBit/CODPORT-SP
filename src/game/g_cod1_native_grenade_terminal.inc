#include "bg_cod1_grenade_terminal.h"
#include "g_cod1_actor_grenade.h"

typedef struct {
    GscEntityRef ref,launcher;
    vec3_t origin;
    int now;
} cod1GrenadeTerminal_t;

static int NativeGrenadeTerminalCurrent(const cod1GrenadeTerminal_t *terminal,int type) {
    const gentity_t *missile;

    if (level.time!=terminal->now || !G_Cod1EntitySameAllocation(&terminal->ref))
        return 0;
    missile=g_entities+terminal->ref.slot;
    return missile->s.eType==type && VectorCompare(missile->r.currentOrigin,terminal->origin);
}

static int NativeGrenadeLauncherCurrent(const cod1GrenadeTerminal_t *terminal) {
    const C1GrenadeForecastOwner *owner=NativeGrenadeForecastOwner(&terminal->ref);

    return owner &&
        NativeGrenadeRefEqual(&owner->launcher,&terminal->launcher) &&
        NativeGrenadeLauncherMatches(&terminal->ref,owner);
}

static int NativeGrenadeTerminalBegin(const GscEntityRef *ref,cod1GrenadeTerminal_t *terminal) {
    C1GrenadeForecastOwner *record=NativeGrenadeForecastOwner(ref);

    if (!record || record->holding || record->moving || record->calculating || record->bouncing || record->terminal ||
        !record->launcher.epoch || !G_Cod1EntitySameAllocation(ref))
        return 0;
    terminal->ref=*ref;
    terminal->launcher=record->launcher;
    terminal->now=level.time;
    VectorCopy(g_entities[ref->slot].r.currentOrigin,terminal->origin);
    if (!NativeGrenadeTerminalCurrent(terminal,ET_MISSILE) || !NativeGrenadeLauncherCurrent(terminal))
        return 0;
    record->terminal=qtrue;
    return 1;
}

static int NativeGrenadeTerminalEnd(const cod1GrenadeTerminal_t *terminal,int success) {
    C1GrenadeForecastOwner *record=NativeGrenadeForecastOwner(&terminal->ref);

    if (!record)
        return 0;
    record->terminal=qfalse;
    return success;
}

static int NativeGrenadeTerminalMaterial(const trace_t *trace) {
    const int bits=CI_TraceBits(trace);
    return bits&CI_KNOWN ? bits&31 : 0;
}

static int NativeGrenadeTerminalDirection(const vec3_t start,const vec3_t end,const trace_t *trace) {
    vec3_t reflected,normal;
    float projection;

    VectorCopy(trace->plane.normal,normal);
    if (trace->fraction==1)
        return DirToByte(normal);
    VectorSubtract(end,start,reflected);
    VectorNormalize(reflected);
    projection=-2.0f*DotProduct(reflected,normal);
    VectorMA(reflected,projection,normal,reflected);
    return DirToByte(reflected);
}

static void NativeGrenadeTerminalState(cod1GrenadeTerminal_t *terminal,const vec3_t origin) {
    gentity_t *missile=g_entities+terminal->ref.slot;

    VectorCopy(origin,terminal->origin);
    G_SetOrigin(missile,terminal->origin);
    missile->s.eType=ET_GENERAL;
    missile->nextthink=0;
    missile->freeAfterEvent=qtrue;
    missile->eventTime=terminal->now;
    missile->r.eventTime=terminal->now;
}

static int NativeGrenadeTerminalLink(const cod1GrenadeTerminal_t *terminal,
    const GscEntityRef *hit,qboolean timed,qboolean blast) {
    gentity_t *missile=g_entities+terminal->ref.slot;
    gentity_t *launcher=g_entities+terminal->launcher.slot;
    gentity_t *ignore=timed ? missile : &g_entities[ENTITYNUM_WORLD];
    vec3_t origin;

    if (hit && G_Cod1EntitySameAllocation(hit))
        ignore=g_entities+hit->slot;
    if (blast && missile->splashDamage) {
        if (!NativeGrenadeLauncherCurrent(terminal))
            return 0;
        VectorCopy(terminal->origin,origin);
        G_Cod1RadiusDamage(origin,launcher,missile->splashDamage,missile->cod1ExplosionOuterDamage,
            missile->splashRadius,ignore,missile->splashMethodOfDeath);
        if (!NativeGrenadeTerminalCurrent(terminal,ET_GENERAL))
            return 0;
    }
    trap_LinkEntity(missile);
    return NativeGrenadeTerminalCurrent(terminal,ET_GENERAL);
}

/* 248xx: expiry is probed from the final position after the missile
 * becomes its own short-lived event. Only grenades own AI observations. */
static int NativeProjectileExpireEvent(const cod1GrenadeTerminal_t *terminal,const vec3_t previous,
    int rocket,int (*current)(void *),void *user) {
    gentity_t *missile=g_entities+terminal->ref.slot;
    const float *point=terminal->origin;
    cod1SpatialTraceQuery_t down={0};
    cod1LocationPointRequest_t medium={COD1_LOCATION_POINT_VERSION,sizeof(medium),{0,0,0},-1,CONTENTS_WATER};
    vec3_t normal;
    cod1GrenadeTerminalEvent_t event={0};
    trace_t floor={0};
    uint32_t water=0;

    event.effect=missile->cod1ExplosionType;
    if (!current(user) || !NativeGrenadeTerminalCurrent(terminal,ET_GENERAL) ||
        event.effect<0 || event.effect>3) return 0;
    down.version=COD1_SPATIAL_VERSION;
    down.bytes=sizeof(down);
    VectorCopy(point,down.start);
    VectorCopy(point,down.end);
    down.end[2]-=16.0f;
    down.passEntity[0]=(int)terminal->ref.slot;
    down.passEntity[1]=ENTITYNUM_NONE;
    down.contentsMask=0x11;
    if (trap_Cod1SpatialBoxTrace(&down,&floor)!=COD1_SPATIAL_OK ||
        !current(user) || !NativeGrenadeTerminalCurrent(terminal,ET_GENERAL) || !NativeGrenadeVector(floor.plane.normal) ||
        !(floor.fraction>=0 && floor.fraction<=1))
        return 0;

    VectorCopy(floor.plane.normal,normal);
    event.normal=DirToByte(normal);
    event.direction=event.effect==2 ? NativeGrenadeTerminalDirection(previous,point,&floor) : 0;
    event.surface=floor.fraction<1;
    if (rocket&&!event.surface) {
        VectorSet(normal,0,0,1);
        event.normal=DirToByte(normal);
    }
    G_AddEvent(missile,rocket?EV_COD1_ROCKET_EXPLODE_NOMARKS:EV_COD1_GRENADE_TERMINAL,event.normal);
    VectorCopy(point,medium.point);
    if (trap_Cod1LocationPoint(&medium,&water)!=COD1_SPATIAL_OK || (water!=0 && water!=CONTENTS_WATER) ||
        !current(user) || !NativeGrenadeTerminalCurrent(terminal,ET_GENERAL))
        return 0;
    event.material=water ? 20 : NativeGrenadeTerminalMaterial(&floor);
    if (rocket) {
        /* No impact decal on timeout. A liquid volume wins over the
         * ground probe. A clear airburst has the default material. */
        CR_WriteExpiryEvent(&missile->s,normal);
        if (water || event.surface) missile->s.time2|=event.material;
        return CR_IsEvent(&missile->s);
    }
    return CGT_PackTerminal(&missile->s,&event);
}

static int NativeGrenadeExpiryCurrent(void *user) {
    return NativeGrenadeTerminalCurrent(user,ET_GENERAL);
}

static int NativeGrenadeExpire(cod1GrenadeTerminal_t *terminal) {
    gentity_t *missile=g_entities+terminal->ref.slot;
    C1GrenadeForecastOwner *record=NativeGrenadeForecastOwner(&terminal->ref);
    vec3_t point,previous;

    if (!record || missile->cod1ExplosionType<0 || missile->cod1ExplosionType>3 || !NativeGrenadeTrajectoryPosition(&missile->s.pos,terminal->now,point))
        return 0;
    VectorCopy(terminal->origin,previous);
    VectorCopy(point,terminal->origin);
    G_SetOrigin(missile,terminal->origin);
    if (!G_Cod1ActorGrenadeClearObserved(&terminal->ref) || !NativeGrenadeTerminalCurrent(terminal,ET_MISSILE))
        return 0;
    record->mayHaveObservers=qfalse;
    memset(&record->secondary,0,sizeof(record->secondary));
    NativeGrenadeTerminalState(terminal,point);
    if (missile->classname && !strcmp(missile->classname,"flamebarrel"))
        return NativeGrenadeTerminalLink(terminal,NULL,qtrue,qfalse);

    return NativeProjectileExpireEvent(terminal,previous,0,NativeGrenadeExpiryCurrent,terminal) &&
           NativeGrenadeTerminalLink(terminal,NULL,qtrue,qtrue);
}

static int NativeGrenadeFuse(const GscEntityRef *ref) {
    cod1GrenadeTerminal_t terminal;
    gentity_t *missile;
    int result;

    if (!NativeGrenadeTerminalBegin(ref,&terminal))
        return 0;
    missile=g_entities+ref->slot;
    if (missile->nextthink<=0 || missile->nextthink>terminal.now)
        return NativeGrenadeTerminalEnd(&terminal,1);
    /* Signed GAME deadline. A synchronous callback observes a consumed fuse. */
    missile->nextthink=0;
    result=NativeGrenadeExpire(&terminal);
    return NativeGrenadeTerminalEnd(&terminal,result);
}

static int NativeGrenadeImpactFinish(const GscEntityRef *ref,const cod1LocationTraceResult_t *contact,
    const GscEntityRef *target,const vec3_t start,qboolean markedHit) {
    cod1GrenadeTerminal_t terminal;
    cod1GrenadeTerminalEvent_t event={0};
    cod1LocationTraceResult_t hit;
    GscEntityRef targetIdentity;
    gentity_t *missile;
    vec3_t flightStart,normal;
    int result=0;

    if (!contact || !start || !NativeGrenadeVector(start))
        return 0;
    hit=*contact;
    VectorCopy(start,flightStart);
    if (!Cod1AreaRayReply(&hit) || hit.trace.fraction==1 || (hit.trace.surfaceFlags&SURF_NOIMPACT) ||
        (target ? (target->slot>=ENTITYNUM_WORLD || hit.trace.entityNum!=(int)target->slot) :
                  hit.trace.entityNum!=ENTITYNUM_WORLD))
        return 0;
    if (target) {
        targetIdentity=*target;
        target=&targetIdentity;
    }
    if (!NativeGrenadeTerminalBegin(ref,&terminal))
        return 0;

    missile=g_entities+terminal.ref.slot;
    event.effect=missile->cod1ExplosionType;
    if (event.effect<0 || event.effect>3)
        goto done;
    if (missile->damage &&
        (!G_Cod1NativeGrenadeImpactBrush(&terminal.ref,&terminal.launcher,terminal.origin,hit.trace.endpos) ||
         !NativeGrenadeTerminalCurrent(&terminal,ET_MISSILE) || !NativeGrenadeLauncherCurrent(&terminal)))
        goto done;
    event.markedHit=markedHit;
    event.surface=qtrue;
    VectorCopy(hit.trace.plane.normal,normal);
    event.normal=DirToByte(normal);
    event.direction=event.effect==2 ? NativeGrenadeTerminalDirection(flightStart,terminal.origin,&hit.trace) : 0;
    event.material=NativeGrenadeTerminalMaterial(&hit.trace);
    G_AddEvent(missile,EV_COD1_GRENADE_TERMINAL,event.normal);
    if (!CGT_PackTerminal(&missile->s,&event))
        goto done;
    NativeGrenadeTerminalState(&terminal,hit.trace.endpos);
    result=NativeGrenadeTerminalLink(&terminal,target,qfalse,qtrue);

done:
    return NativeGrenadeTerminalEnd(&terminal,result);
}

int G_Cod1NativeGrenadeFuse(const GscEntityRef *ref) {
    const C1GrenadeForecastOwner *record=NativeGrenadeForecastOwner(ref);

    return record && !record->stepping && !record->noticing && NativeGrenadeFuse(ref);
}

int G_Cod1NativeGrenadeImpactFinish(const GscEntityRef *ref,const cod1LocationTraceResult_t *contact,
    const GscEntityRef *target,const vec3_t start,qboolean markedHit) {
    const C1GrenadeForecastOwner *record=NativeGrenadeForecastOwner(ref);

    return record && !record->stepping && !record->noticing && NativeGrenadeImpactFinish(ref,contact,target,start,markedHit);
}
