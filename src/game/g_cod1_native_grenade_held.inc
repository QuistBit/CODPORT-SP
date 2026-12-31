/* The model belongs to the pinned WeaponDef row. The same allocation retains
 * its forecast, fuse and trace exclusion slot when attribution moves. */
typedef struct {
    GscEntityRef missile,actor,launcher;
    trajectory_t trajectory;
    vec3_t origin;
    int time,previousTime,frame,deadline,definition,traceOwner;
    unsigned revision,hash;
    int (*current)(void *);
    void *context;
} NativeGrenadeHandCall;

static int NativeGrenadeHandLocal(const NativeGrenadeHandCall *call) {
    const C1GrenadeForecastOwner *record=NativeGrenadeForecastOwner(&call->missile);
    const gentity_t *missile=g_entities+call->missile.slot;

    return record && record->holding && !level.spawning && !level.restarted &&
        level.time==call->time && level.previousTime==call->previousTime && level.framenum==call->frame &&
        G_Cod1EntitySameAllocation(&call->actor) && G_Cod1EntitySameAllocation(&call->missile) &&
        NativeGrenadeRefEqual(&call->launcher,&record->launcher) &&
        NativeGrenadeLauncherMatches(&call->missile,record) &&
        record->weaponRevision==call->revision && record->weaponHash==call->hash &&
        record->definition==call->definition && record->traceOwner==call->traceOwner &&
        CW_RegistryRevision()==call->revision && missile->s.eType==ET_MISSILE &&
        missile->nextthink==call->deadline && VectorCompare(missile->r.currentOrigin,call->origin) &&
        !memcmp(&missile->s.pos,&call->trajectory,sizeof(call->trajectory));
}

static int NativeGrenadeHandCurrent(void *context) {
    const NativeGrenadeHandCall *call=context;
    return NativeGrenadeHandLocal(call) && call->current(call->context)==1 &&
        NativeGrenadeHandLocal(call);
}

static int NativeGrenadeHandBegin(const GscEntityRef *ref,const GscEntityRef *actor,
    int (*current)(void *),void *context,NativeGrenadeHandCall *call,char worldModel[MAX_QPATH]) {
    C1GrenadeForecastOwner *record=NativeGrenadeForecastOwner(ref);
    const cwDef_t *weapon;
    const char *name;
    const gentity_t *missile;

    if (!record || !actor || !current || record->holding || record->stepping ||
        record->moving || record->bouncing || record->calculating || record->terminal ||
        record->noticing || !record->weaponRevision || !G_Cod1EntitySameAllocation(ref) ||
        !G_Cod1EntitySameAllocation(actor) || ref->epoch!=actor->epoch ||
        !NativeGrenadeLauncherMatches(ref,record) ||
        (record->held && !NativeGrenadeRefEqual(&record->launcher,actor)))
        return 0;
    weapon=CW_Get(record->definition);
    if (!weapon || weapon->hash!=record->weaponHash || CW_RegistryRevision()!=record->weaponRevision)
        return 0;
    name=CW_String(weapon,"worldModel");
    if (!name || !Cod1PrecacheName(name,1) || strlen(name)>=MAX_QPATH)
        return 0;
    Q_strncpyz(worldModel,name,MAX_QPATH);
    missile=g_entities+ref->slot;
    *call=(NativeGrenadeHandCall){.missile=*ref,.actor=*actor,.launcher=record->launcher,
        .trajectory=missile->s.pos,.time=level.time,.previousTime=level.previousTime,.frame=level.framenum,
        .deadline=missile->nextthink,
        .definition=record->definition,.traceOwner=record->traceOwner,.revision=record->weaponRevision,
        .hash=record->weaponHash,.current=current,.context=context};
    VectorCopy(missile->r.currentOrigin,call->origin);
    record->holding=qtrue;
    return 1;
}

static void NativeGrenadeHandEnd(const NativeGrenadeHandCall *call) {
    C1GrenadeForecastOwner *record=NativeGrenadeForecastOwner(&call->missile);
    if (record)
        record->holding=qfalse;
}

int G_Cod1NativeGrenadePickup(const GscEntityRef *ref,const GscEntityRef *actor,
    int (*current)(void *),void *context) {
    NativeGrenadeHandCall call;
    char worldModel[MAX_QPATH];
    int accepted;

    if (!NativeGrenadeHandBegin(ref,actor,current,context,&call,worldModel))
        return 0;
    accepted=NativeGrenadeHandCurrent(&call) &&
        G_Cod1ActorGrenadeEditHeldModel(&call.actor,worldModel,qtrue,NULL,NativeGrenadeHandCurrent,&call) &&
        NativeGrenadeHandLocal(&call);
    if (accepted) {
        C1GrenadeForecastOwner *record=NativeGrenadeForecastOwner(&call.missile);
        gentity_t *missile=g_entities+call.missile.slot;

        missile->s.pos.trType=TR_STATIONARY;
        missile->parent=g_entities+call.actor.slot;
        record->launcher=call.actor;
        record->held=qtrue;
    }
    NativeGrenadeHandEnd(&call);
    return accepted;
}

int G_Cod1NativeGrenadeRelease(const GscEntityRef *ref,const GscEntityRef *actor,
    const vec3_t launch,const vec3_t velocity,int (*current)(void *),void *context) {
    NativeGrenadeHandCall call;
    C1GrenadeForecastOwner *record;
    gentity_t *missile;
    char worldModel[MAX_QPATH];
    vec3_t hand,point,delta;
    int accepted=0;

    /* Observers share a missile reference. Only a completed pickup
     * authorizes detaching it and changing its trajectory. */
    record=NativeGrenadeForecastOwner(ref);
    if (!record || !record->held || !actor || !NativeGrenadeRefEqual(&record->launcher,actor) ||
        !launch || !velocity || !NativeGrenadeVector(launch) || !NativeGrenadeVector(velocity))
        return 0;
    VectorCopy(launch,point);
    VectorCopy(velocity,delta);
    if (!NativeGrenadeHandBegin(ref,actor,current,context,&call,worldModel))
        return 0;
    if (!NativeGrenadeHandCurrent(&call) ||
        !G_Cod1ActorGrenadeEditHeldModel(&call.actor,worldModel,qfalse,hand,NativeGrenadeHandCurrent,&call) ||
        !NativeGrenadeHandLocal(&call) || !NativeGrenadeVector(hand))
        goto done;
    record=NativeGrenadeForecastOwner(&call.missile);
    missile=g_entities+call.missile.slot;

    /* The release applies the hand transform, then the script's throw
     * overwrites its point and velocity before the single link. */
    VectorCopy(hand,missile->r.currentOrigin);
    VectorCopy(hand,missile->s.pos.trBase);
    VectorClear(missile->s.pos.trDelta);
    missile->s.pos.trType=TR_GRAVITY;
    missile->s.pos.trTime=call.time;
    record->held=qfalse;
    memset(&record->secondary,0,sizeof(record->secondary));
    VectorClear(record->forecast.origin);
    record->forecastPublished=qfalse;
    VectorCopy(point,missile->r.currentOrigin);
    VectorCopy(point,missile->s.pos.trBase);
    VectorCopy(delta,missile->s.pos.trDelta);
    missile->parent=g_entities+call.actor.slot;
    missile->r.ownerNum=(int)call.actor.slot;
    NativeGrenadeRecordLauncher(&call.missile,&call.actor);
    trap_LinkEntity(missile);

    record=NativeGrenadeForecastOwner(&call.missile);
    accepted=record && record->holding && !record->held &&
        G_Cod1EntitySameAllocation(&call.missile) && NativeGrenadeLauncherMatches(&call.missile,record) &&
        level.time==call.time && level.previousTime==call.previousTime && level.framenum==call.frame &&
        missile->s.eType==ET_MISSILE &&
        missile->nextthink==call.deadline && missile->s.pos.trType==TR_GRAVITY &&
        missile->s.pos.trTime==call.time && VectorCompare(missile->s.pos.trBase,point) &&
        VectorCompare(missile->r.currentOrigin,point) && VectorCompare(missile->s.pos.trDelta,delta);
done:
    NativeGrenadeHandEnd(&call);
    return accepted;
}
