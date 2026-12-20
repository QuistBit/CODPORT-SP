/* The native entity dispatcher supplies the pre-motion AI event before here.
 * This physical path never runs the separate legacy RTCW missile owner. */
static int NativeGrenadeStepBounce(const cod1NativeGrenadeTurn_t *turn,
    const cod1GrenadeTerminal_t *terminal,const cod1LocationTraceResult_t *contact,
    const GscEntityRef *target,qboolean notifySurface) {
    cod1NativeGrenadeBounce_t bounce;
    gentity_t *missile=g_entities+terminal->ref.slot;

    if (!NativeGrenadeBounce(&terminal->ref,contact,target,&bounce) ||
        level.time!=terminal->now || !G_Cod1EntitySameAllocation(&terminal->ref) ||
        missile->s.eType!=ET_MISSILE)
        return 0;
    if (bounce.observersPending) {
        const cod1NativeGrenadeBounceTurn_t observerTurn={turn};
        int accepted;

        if (nativeGrenadeBounceTurn || !G_Cod1NativeGrenadeTurnCurrent(turn))
            return 0;
        nativeGrenadeBounceTurn=&observerTurn;
        accepted=G_Cod1ActorGrenadeBounce(&observerTurn);
        nativeGrenadeBounceTurn=NULL;
        if (!accepted || !G_Cod1NativeGrenadeTurnCurrent(turn))
            return 0;
    }
    if (notifySurface && bounce.audible && !contact->trace.startsolid) {
        if (missile->classname && !strcmp(missile->classname,"flamebarrel"))
            G_AddEvent(missile,EV_FLAMEBARREL_BOUNCE,0);
        else
            G_AddEvent(missile,EV_COD1_GRENADE_BOUNCE,NativeGrenadeTerminalMaterial(&contact->trace));
    }
    return 1;
}

static int NativeGrenadeStepImpact(const cod1NativeGrenadeTurn_t *turn,
    cod1GrenadeTerminal_t *terminal,const cod1NativeGrenadeMove_t *move) {
    gentity_t *missile=g_entities+terminal->ref.slot;
    gentity_t *other;
    const GscEntityRef *target=move->target.epoch ? &move->target : NULL;
    const trace_t *trace=&move->contact.trace;
    qboolean markedHit=qfalse,impact=missile->cod1ImpactExplode;
    vec3_t velocity,point;

    if (target) {
        if (!G_Cod1EntitySameAllocation(target))
            return 0;
        other=g_entities+target->slot;
    } else {
        if (trace->entityNum!=ENTITYNUM_WORLD)
            return 0;
        other=&g_entities[ENTITYNUM_WORLD];
    }
    if (other->takedamage) {
        if (missile->damage) {
            gentity_t *launcher=g_entities+terminal->launcher.slot;

            markedHit=(other!=launcher && launcher->client && other->client &&
                other->client->ps.stats[STAT_HEALTH]>0);
            BG_EvaluateTrajectoryDelta(&missile->s.pos,terminal->now,velocity);
            if (!NativeGrenadeVector(velocity))
                return 0;
            if (VectorLength(velocity)==0)
                velocity[2]=1;
            VectorCopy(terminal->origin,point);
            G_Damage(other,missile,launcher,velocity,point,missile->damage,0,missile->methodOfDeath);
            if (!NativeGrenadeTerminalCurrent(terminal,ET_MISSILE) || !NativeGrenadeLauncherCurrent(terminal))
                return 0;
        }
        if (!impact)
            return NativeGrenadeStepBounce(turn,terminal,&move->contact,target,qfalse);
    } else if (missile->s.eFlags&(EF_BOUNCE|EF_BOUNCE_HALF)) {
        if (!NativeGrenadeStepBounce(turn,terminal,&move->contact,target,qtrue))
            return 0;
        if (!impact)
            return 1;
    }
    if (!NativeGrenadeLauncherCurrent(terminal))
        return 0;
    return NativeGrenadeImpactFinish(&terminal->ref,&move->contact,target,move->start,markedHit);
}

static int NativeGrenadeStep(const cod1NativeGrenadeTurn_t *turn,cod1GrenadeTerminal_t *terminal) {
    cod1NativeGrenadeMove_t move;
    gentity_t *missile=g_entities+terminal->ref.slot;
    int motion=NativeGrenadeMove(&terminal->ref,G_Cod1NativeGrenadePublishWater,NULL,&move);

    if (motion==COD1_NATIVE_GRENADE_RAY_STILL)
        return NativeGrenadeFuse(&terminal->ref);
    if (motion!=COD1_NATIVE_GRENADE_RAY_READY)
        return 0;
    VectorCopy(move.published,terminal->origin);
    if (!NativeGrenadeTerminalCurrent(terminal,ET_MISSILE) || !NativeGrenadeLauncherCurrent(terminal) ||
        !G_Cod1NativeGrenadeSegment(&terminal->ref,move.start,move.published) ||
        !NativeGrenadeTerminalCurrent(terminal,ET_MISSILE) || !NativeGrenadeLauncherCurrent(terminal))
        return 0;
    if (move.contact.trace.fraction!=1) {
        if (move.contact.trace.surfaceFlags&SURF_NOIMPACT) {
            G_FreeEntity(missile);
            return !G_Cod1EntitySameAllocation(&terminal->ref);
        }
        if (!NativeGrenadeStepImpact(turn,terminal,&move))
            return 0;
        if (!G_Cod1EntitySameAllocation(&terminal->ref) || level.time!=terminal->now)
            return 0;
        if (missile->s.eType!=ET_MISSILE)
            return 1;
    }
    return NativeGrenadeFuse(&terminal->ref);
}

int G_Cod1NativeGrenadeFlightStep(const cod1NativeGrenadeTurn_t *turn) {
    const GscEntityRef *ref=G_Cod1NativeGrenadeTurnCurrent(turn);
    C1GrenadeForecastOwner *record=NativeGrenadeForecastOwner(ref);
    cod1GrenadeTerminal_t terminal;
    int result;

    if (!record || record->stepping || record->holding || record->noticing || record->moving || record->calculating ||
        record->bouncing ||
        record->terminal || !G_Cod1EntitySameAllocation(ref) || !record->launcher.epoch)
        return 0;
    terminal.ref=*ref;
    terminal.launcher=record->launcher;
    terminal.now=level.time;
    VectorCopy(g_entities[ref->slot].r.currentOrigin,terminal.origin);
    if (!NativeGrenadeTerminalCurrent(&terminal,ET_MISSILE) || !NativeGrenadeLauncherCurrent(&terminal))
        return 0;
    record->stepping=qtrue;
    result=NativeGrenadeStep(turn,&terminal);
    record=NativeGrenadeForecastOwner(&terminal.ref);
    if (record)
        record->stepping=qfalse;
    return result;
}
