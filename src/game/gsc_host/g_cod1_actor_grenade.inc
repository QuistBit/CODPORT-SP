/* GAME 200685A0 and 2005D190. The receiver's existing nativeInteraction1170
 * is the shared readiness cell. grenade1164 is an observation until
 * pickup transfers the missile. A new throw can already be in progress. */
#include "../g_cod1_actor_grenade.h"
#include "g_cod1_actor_point_blocked.h"
#include "../g_cod1_native_grenade.h"
#include "../g_cod1_navigation_route.h"
#include "../g_cod1_actor_face_tags.h"
#include "../bg_cod1_weapondef.h"
#include "../g_cod1_gsc_event_payload.h"
#include "g_cod1_actor_grenade_arc.h"

typedef struct {
    cod1ActorLease_t actor, target;
    GscEntityRef held;
    vec3_t actorOrigin, targetPosition;
    int now, ammo, throwing, health, manual, inventoryPrepared;
    unsigned team, weaponIndex, weaponRevision;
    uint32_t previousReady;
    float gravity;
    int (*current)(void *);
    void *context;
} cod1ActorGrenadeCall_t;

static int ActorGrenadeSentient(const GscEntityRef *ref, cod1ActorLease_t *lease) {
    const cod1SentientRecord_t *sentient;
    unsigned index;

    if (!G_Cod1EntitySameAllocation(ref) || !cod1SentientByEntity[ref->slot])
        return 0;
    index = cod1SentientByEntity[ref->slot] - 1;
    if (index >= COD1_SENTIENT_CAPACITY)
        return 0;
    sentient = cod1Sentients + index;
    memset(lease, 0, sizeof(*lease));
    lease->entity = *ref;
    lease->kind = sentient->kind;
    lease->serial = sentient->serial;
    lease->sentientIndex = index;
    lease->actorIndex = sentient->actorIndex;
    return ActorLeaseValid(lease);
}

#include "g_cod1_actor_enemy_reference.inc"
/* Original Actor field type 6 reads the entity pointer stored at +1164. */
static int ActorScriptReadReference(void *user,const GscEntityRef *ref,const char *name,
    GscEntityRef *out,char *error,size_t size) {
    cod1ActorLease_t lease;
    const cod1ActorRecord_t *actor;
    GscEntityRef grenade;
    (void)user;

    if(name && !Q_stricmp(name,"enemy"))
        return ActorScriptEnemyReference(ref,out,error,size);
    if(!ref || !name || !out || Q_stricmp(name,"grenade") ||
       !ActorArguments(ref,sizeof(*ref),out,sizeof(*out),error,size) ||
       ActorOverlap(ref,sizeof(*ref),out,sizeof(*out)) ||
       !cod1EntityReady || level.spawning || level.restarted ||
       cod1ActorEngineSceneBusyEpoch==ref->epoch || !ActorGrenadeSentient(ref,&lease) ||
       lease.kind!=COD1_ACTOR_LEASE_ACTOR)
        return 0;
    actor=cod1Actors+lease.actorIndex;
    if(actor->modelBusy || actor->modelMethodBusy)return 0;
    grenade=actor->grenade1164;
    if((grenade.epoch || grenade.slot || grenade.generation) &&
       (grenade.epoch!=ref->epoch || !G_Cod1EntitySameAllocation(&grenade))){
        EntityError(error,size,"actor grenade allocation is no longer current");
        return 0;
    }
    *out=grenade;
    return 1;
}

/* The native DObj operator distinguishes absent/capacity from a failed
 * resource transaction. Its caller owns the physical grenade transition. */
int G_Cod1ActorGrenadeEditHeldModel(const GscEntityRef *ref,const char *worldModel,qboolean pickup,
    vec3_t tagOrigin,int (*current)(void *),void *context) {
    static const char tag[]="tag_weapon_right";
    cod1ActorLease_t lease;
    cod1ActorModelRegistration_t base,registration;
    cod1ActorModelComposition_t composition,before;
    cod1ActorRegisteredAttachments_t attachments,originalAttachments;
    cod1ActorAssignedModel_t assigned;
    cod1ModelPrecache_t request={0};
    uint32_t found;
    uint64_t topology;
    int spawning,changed=0,accepted=0;

    if (!worldModel || !current || (!pickup && !tagOrigin) || current(context)!=1 ||
        strlen(worldModel)>=sizeof(request.name) || !Cod1PrecacheName(worldModel,1) ||
        !ActorGrenadeSentient(ref,&lease) || lease.kind!=COD1_ACTOR_LEASE_ACTOR ||
        !ActorRegisteredEdit(&lease,&base,&composition,&attachments))
        return 0;
    before=composition;
    originalAttachments=attachments;
    spawning=!!level.spawning;
    cod1Actors[lease.actorIndex].modelMethodBusy=1;
    if (!ActorMethodLookup(&lease,spawning,&composition,&attachments,worldModel,tag,&found,NULL,0) ||
        current(context)!=1 || !ActorMethodCurrent(&lease,spawning))
        goto done;
    if (found) {
        ActorMethodRemove(&composition,&attachments,found);
        if (!ActorApplyModel(&base,&composition,&attachments,0,&assigned,NULL,0,1))
            goto done;
        changed=1;
        if (current(context)!=1 || !ActorMethodCurrent(&lease,spawning))
            goto done;
    }
    if (!pickup) {
        float matrix[16];

        topology=cod1Actors[lease.actorIndex].dobj.summary.topologySerial;
        cod1Actors[lease.actorIndex].modelMethodBusy=0;
        accepted=G_Cod1ActorFaceTagMatrix(ref,tag,level.time,matrix,current,context) &&
            current(context)==1 && ActorLeaseValid(&lease) &&
            topology==cod1Actors[lease.actorIndex].dobj.summary.topologySerial &&
            C1AG_FiniteVector(matrix+12);
        if (accepted)
            VectorCopy(matrix+12,tagOrigin);
        if (!ActorLeaseValid(&lease) || cod1Actors[lease.actorIndex].modelMethodBusy ||
            cod1Actors[lease.actorIndex].dobj.summary.topologySerial!=topology)
            return 0;
        cod1Actors[lease.actorIndex].modelMethodBusy=1;
        goto done;
    }
    if (attachments.count==COD1_DOBJ_MODELS_MAX-1) {
        accepted=1;
        goto done;
    }
    request.version=COD1_PRECACHE_VERSION;
    request.bytes=sizeof(request);
    Q_strncpyz(request.name,worldModel,sizeof(request.name));
    if (!ActorAcquireModelRegistration(&lease,&request,&registration,NULL,0,1) ||
        current(context)!=1 || !ActorMethodCurrent(&lease,spawning))
        goto done;
    {
        cod1DObjModel_t *descriptor=&composition.descriptors[composition.descriptorCount++];
        memset(descriptor,0,sizeof(*descriptor));
        ActorApplyPath(descriptor->model,registration.nativeName);
        strcpy(descriptor->tag,tag);
    }
    attachments.models[attachments.count++]=registration;
    if (!ActorApplyModel(&base,&composition,&attachments,0,&assigned,NULL,0,1))
        goto done;
    changed=1;
    accepted=current(context)==1 && ActorMethodCurrent(&lease,spawning);
done:
    if (!accepted && changed && ActorMethodCurrent(&lease,spawning))
        ActorApplyModel(&base,&before,&originalAttachments,0,&assigned,NULL,0,1);
    if (ActorLeaseValid(&lease))
        cod1Actors[lease.actorIndex].modelMethodBusy=0;
    return accepted;
}

typedef struct {
    cod1ActorLease_t lease;
    GscEntityRef missile;
    int (*current)(void *);
    void *context;
} ActorGrenadePickup;

static int ActorGrenadePickupLocal(const ActorGrenadePickup *call) {
    const cod1ActorRecord_t *actor=cod1Actors+call->lease.actorIndex;

    return ActorLeaseValid(&call->lease) && actor->grenadePreparation.busy &&
        ActorRefEqual(&call->missile,&actor->grenade1164);
}

static int ActorGrenadePickupCurrent(void *context) {
    const ActorGrenadePickup *call=context;
    return ActorGrenadePickupLocal(call) && call->current(call->context)==1 &&
        ActorGrenadePickupLocal(call);
}

cod1ActorGrenadeResult_t G_Cod1ActorGrenadePickup(const GscEntityRef *ref,
    int (*current)(void *),void *context) {
    ActorGrenadePickup call={.current=current,.context=context};
    cod1ActorRecord_t *actor;
    int accepted;

    if (!ref || !current || current(context)!=1 || !ActorGrenadeSentient(ref,&call.lease) ||
        call.lease.kind!=COD1_ACTOR_LEASE_ACTOR)
        return COD1_ACTOR_GRENADE_UNAVAILABLE;
    actor=cod1Actors+call.lease.actorIndex;
    if (actor->grenadePreparation.busy || !actor->nativeDataInitialized)
        return COD1_ACTOR_GRENADE_UNAVAILABLE;
    call.missile=actor->grenade1164;
    if (!call.missile.epoch)
        return COD1_ACTOR_GRENADE_UNDEFINED;
    actor->grenadePreparation.busy=1;
    accepted=G_Cod1NativeGrenadePickup(&call.missile,&call.lease.entity,ActorGrenadePickupCurrent,&call);
    if (ActorLeaseValid(&call.lease)) {
        if (accepted) {
            actor->grenadePreparation.inventoryPrepared=0;
            actor->defaults.allocation.cell0120=3;
        }
        actor->grenadePreparation.busy=0;
    }
    return accepted ? COD1_ACTOR_GRENADE_READY : COD1_ACTOR_GRENADE_UNAVAILABLE;
}

static int ActorGrenadeTargetPoint(const cod1ActorLease_t *target, vec3_t point) {
    const gentity_t *entity;
    vec3_t velocity;
    int i;

    if (!ActorLeaseValid(target))
        return 0;
    entity = g_entities + target->entity.slot;
    if (target->kind == COD1_ACTOR_LEASE_ACTOR) {
        const cod1ActorRecord_t *actor = cod1Actors + target->actorIndex;
        if (!actor->nativeDataInitialized)
            return 0;
        memcpy(velocity, actor->defaults.lifeWords + (0x278 - 0x26c) / 4, sizeof(velocity));
    } else {
        unsigned slot = target->entity.slot;
        if (slot >= MAX_CLIENTS || slot >= (unsigned)level.maxclients || !level.clients ||
            entity->client != level.clients + slot || entity->client->pers.connected != CON_CONNECTED)
            return 0;
        VectorCopy(entity->client->ps.velocity, velocity);
    }
    for (i = 0; i < 3; ++i)
        point[i] = C1AG_Float((double)entity->r.currentOrigin[i] + velocity[i]);
    return C1AG_FiniteVector(point);
}

static int ActorGrenadeBegin(const GscEntityRef *ref, cod1ActorGrenadeCall_t *call) {
    const cod1SentientRecord_t *sentient;
    cod1ActorRecord_t *actor;

    memset(call, 0, sizeof(*call));
    if (!cod1EntityReady || level.spawning || level.restarted ||
        !ActorGrenadeSentient(ref, &call->actor) || call->actor.kind != COD1_ACTOR_LEASE_ACTOR ||
        cod1ActorEngineSceneBusyEpoch == ref->epoch)
        return 0;
    actor = cod1Actors + call->actor.actorIndex;
    sentient = cod1Sentients + call->actor.sentientIndex;
    if (!actor->nativeDataInitialized || actor->grenadePreparation.busy || !sentient->enemyKnown ||
        sentient->defaults.team > 4)
        return 0;
    actor->grenadePreparation.busy = 1;
    call->now = level.time;
    call->gravity = g_gravity.value;
    call->ammo = actor->trainingFields.grenadeAmmo;
    call->weaponIndex = actor->trainingFields.grenadeWeaponIndex;
    call->team = sentient->defaults.team;
    call->held = actor->grenade1164;
    call->previousReady = actor->nativeInteraction1170;
    call->inventoryPrepared = actor->grenadePreparation.inventoryPrepared;
    VectorCopy(g_entities[ref->slot].r.currentOrigin, call->actorOrigin);
    return 1;
}

static int ActorGrenadeCurrentLocal(const cod1ActorGrenadeCall_t *call) {
    const cod1ActorRecord_t *actor;
    const cod1SentientRecord_t *sentient;
    vec3_t targetPosition;

    if (!ActorLeaseValid(&call->actor) || !cod1EntityReady || level.spawning || level.restarted ||
        level.time != call->now || (!call->manual && g_gravity.value != call->gravity) ||
        (call->throwing && g_entities[call->actor.entity.slot].health != call->health) ||
        cod1ActorEngineSceneBusyEpoch == call->actor.entity.epoch ||
        (call->weaponRevision && (CW_RegistryRevision() != call->weaponRevision ||
         cod1ActorWeaponFieldsEpoch != call->actor.entity.epoch ||
         cod1ActorWeaponFields.receipt != call->weaponRevision)))
        return 0;
    actor = cod1Actors + call->actor.actorIndex;
    sentient = cod1Sentients + call->actor.sentientIndex;
    if (call->manual)
        return actor->grenadePreparation.busy && actor->nativeDataInitialized &&
            actor->trainingFields.grenadeWeaponIndex==call->weaponIndex;
    if (!actor->grenadePreparation.busy || !actor->nativeDataInitialized ||
        actor->nativeInteraction1170 != call->previousReady ||
        actor->grenadePreparation.inventoryPrepared != call->inventoryPrepared ||
        actor->trainingFields.grenadeAmmo != call->ammo || actor->trainingFields.grenadeWeaponIndex != call->weaponIndex ||
        !ActorRefEqual(&actor->grenade1164, &call->held) || !sentient->enemyKnown ||
        sentient->defaults.team != call->team ||
        !VectorCompare(g_entities[call->actor.entity.slot].r.currentOrigin, call->actorOrigin))
        return 0;
    if (call->held.epoch && !G_Cod1EntitySameAllocation(&call->held))
        return 0;
    return !call->target.serial ||
        (ActorRefEqual(&sentient->enemy, &call->target.entity) &&
         ActorGrenadeTargetPoint(&call->target, targetPosition) &&
         VectorCompare(targetPosition, call->targetPosition));
}

static int ActorGrenadeCurrent(void *context) {
    const cod1ActorGrenadeCall_t *call=context;
    return ActorGrenadeCurrentLocal(call) && (!call->current ||
        (call->current(call->context)==1 && ActorGrenadeCurrentLocal(call)));
}

static int ActorGrenadeWeapon(cod1ActorGrenadeCall_t *call) {
    const cod1ActorRegisteredWeaponRow_t *row;
    const cwDef_t *weapon;
    unsigned revision = CW_RegistryRevision();
    int index;

    if (!revision || cod1ActorWeaponFieldsEpoch != call->actor.entity.epoch ||
        cod1ActorWeaponFields.receipt != revision || !cod1ActorWeaponFields.current ||
        call->weaponIndex >= cod1ActorWeaponFields.table.rowCount)
        return -1;
    if (!call->weaponRevision) {
        call->weaponRevision = revision;
        if (cod1ActorWeaponFields.current(revision) != 1 || !ActorGrenadeCurrent(call))
            return -1;
    } else if (call->weaponRevision != revision || !ActorGrenadeCurrent(call)) {
        return -1;
    }
    row = cod1ActorWeaponFields.table.rows + call->weaponIndex;
    if (!row->definitionPresent || !row->namePresent || !memchr(row->name, 0, sizeof(row->name)))
        return -1;
    index = CW_Find(row->name);
    weapon = CW_Get(index);
    return weapon && weapon->hash == row->resourceReceipt ? index : -1;
}

static int ActorGrenadeRadius(cod1ActorGrenadeCall_t *call, int *out) {
    const cwDef_t *weapon = CW_Get(ActorGrenadeWeapon(call));
    double radius;

    if (!weapon)
        return 0;
    radius = CW_Number(weapon, "explosionRadius");
    if (!isfinite(radius) || radius < INT_MIN || radius > INT_MAX || radius != (int)radius)
        return 0;
    *out = (int)radius;
    return 1;
}

static int ActorGrenadeSafety(const vec3_t target, int radius, unsigned hostileTeam) {
    float limit = C1AG_Float((double)radius * 1.2f);
    unsigned i;
    for (i = 0; i < COD1_SENTIENT_CAPACITY; ++i) {
        const cod1SentientRecord_t *row = cod1Sentients + i;
        const float *origin;
        double dy, dz;
        float dx;

        if (row->activation < 0 || row->defaults.team == hostileTeam)
            continue;
        if (!G_Cod1EntitySameAllocation(&row->owner) || cod1SentientByEntity[row->owner.slot] != i + 1)
            return COD1_ACTOR_GRENADE_UNAVAILABLE;
        origin = g_entities[row->owner.slot].r.currentOrigin;
        if (!C1AG_FiniteVector(origin))
            return COD1_ACTOR_GRENADE_UNAVAILABLE;
        dx = C1AG_Float((double)target[0] - origin[0]);
        dy = (double)target[1] - origin[1];
        dz = (double)target[2] - origin[2];
        if ((dz * dz + dy * dy) + (double)dx * dx <= limit)
            return COD1_ACTOR_GRENADE_UNDEFINED;
    }
    return COD1_ACTOR_GRENADE_READY;
}

static int ActorGrenadeWorldTeam(void *context, int *team) {
    GscEntityRef ref;
    cod1ActorLease_t world;
    (void)context;
    if (!cod1SentientByEntity[ENTITYNUM_WORLD])
        return 0;
    if (!G_Cod1EntityCapture(g_entities + ENTITYNUM_WORLD, &ref) || !ActorGrenadeSentient(&ref, &world))
        return -1;
    *team = (int)cod1Sentients[world.sentientIndex].defaults.team;
    return 1;
}

/* A wait may resume before the entity pass which normally publishes
 * a teleport. An arc trace borrows the current spatial body immediately. */
static int ActorTeleportPublish(const GscEntityRef *);
static int ActorGrenadeTracePose(cod1ActorGrenadeCall_t *call) {
    const cod1ActorLease_t *lease=&call->actor;
    if (!ActorLeaseValid(lease)) return 0;
    if (!cod1Actors[lease->actorIndex].teleportLinkCount) return 1;
    return ActorGrenadeCurrent(call) && ActorTeleportPublish(&lease->entity) &&
           ActorGrenadeCurrent(call);
}

static cod1ActorGrenadeResult_t ActorGrenadeCalculate(cod1ActorGrenadeCall_t *call, const vec3_t base,
    const vec3_t offset, cod1ActorArcMode_t mode, cod1ActorGrenadeSolution_t *solution) {
    static const unsigned enemyTeams[5] = {0, 2, 1, 0, 0};
    const GscEntityRef *target = &cod1Sentients[call->actor.sentientIndex].enemy;
    cod1ActorArcOwner_t owner = {0};
    cod1ActorArcPreparation_t prepared;
    cod1ActorArcResult_t arc;
    vec3_t aim;
    int radius, safety;

    if (!ActorGrenadeSentient(target, &call->target) ||
        !ActorGrenadeTargetPoint(&call->target, call->targetPosition) ||
        !ActorGrenadeRadius(call, &radius))
        return COD1_ACTOR_GRENADE_UNAVAILABLE;
    owner.shooterSlot = call->actor.entity.slot;
    owner.hostileTeam = (int)enemyTeams[call->team];
    owner.current = ActorGrenadeCurrent;
    owner.worldTeam = ActorGrenadeWorldTeam;
    owner.context = call;
#if defined(_MSC_VER) && defined(_M_IX86)
    {
        unsigned char saved[108], discard[108];
        unsigned mx, nearestMx = 0x1f80;
        unsigned short nearest = 0x027f;
        __asm fnsave saved
        __asm stmxcsr mx
        __asm fldcw nearest
        __asm ldmxcsr nearestMx
#endif
        safety = ActorGrenadeSafety(call->targetPosition, radius, owner.hostileTeam);
        if (safety == COD1_ACTOR_GRENADE_READY)
            C1AG_Launch(base, call->targetPosition, offset, solution->launch, aim);
#if defined(_MSC_VER) && defined(_M_IX86)
        __asm fnsave discard
        __asm ldmxcsr mx
        __asm frstor saved
    }
#endif
    if (safety != COD1_ACTOR_GRENADE_READY)
        return (cod1ActorGrenadeResult_t)safety;
    if (!C1AG_FiniteVector(solution->launch) || !C1AG_FiniteVector(aim))
        return COD1_ACTOR_GRENADE_UNAVAILABLE;
    if (mode == COD1_ARC_BAD_MODE)
        return ActorGrenadeCurrent(call) ? COD1_ACTOR_GRENADE_BAD_MODE : COD1_ACTOR_GRENADE_UNAVAILABLE;
    if (!ActorGrenadeTracePose(call))
        return COD1_ACTOR_GRENADE_UNAVAILABLE;
    solution->hasLaunch = 1;
    arc = C1AG_Prepare(&owner, mode, solution->launch, aim, call->gravity, &prepared);
    if (arc == COD1_ARC_UNAVAILABLE)
        return COD1_ACTOR_GRENADE_UNAVAILABLE;
    if (prepared.hasVelocity) {
        solution->hasVelocity = 1;
        VectorCopy(prepared.velocity, solution->velocity);
    }
    return arc == COD1_ARC_CLEAR ? COD1_ACTOR_GRENADE_READY : COD1_ACTOR_GRENADE_UNDEFINED;
}

static void ActorGrenadeEnd(const cod1ActorGrenadeCall_t *call) {
    if (ActorLeaseValid(&call->actor))
        cod1Actors[call->actor.actorIndex].grenadePreparation.busy = 0;
}

static int ActorGrenadeOutput(const GscEntityRef *ref, const float *offset, const void *out, size_t size) {
    return ref && offset && out && !G_Cod1EntityStorageProtected(out, size) &&
        !ActorOverlap(out, size, ref, sizeof(*ref)) && !ActorOverlap(out, size, offset, sizeof(vec3_t)) &&
        C1AG_FiniteVector(offset);
}

static cod1ActorGrenadeResult_t ActorGrenadeCheck(const GscEntityRef *ref, const vec3_t offset,
    cod1ActorArcMode_t mode, vec3_t result, int (*current)(void *), void *context) {
    cod1ActorGrenadeCall_t call;
    cod1ActorGrenadeSolution_t solution = {0};
    cod1ActorGrenadeResult_t status = COD1_ACTOR_GRENADE_UNDEFINED;
    const GscEntityRef *target;
    vec3_t copiedOffset;

    if (!ActorGrenadeOutput(ref, offset, result, sizeof(vec3_t)) ||
        mode < COD1_ARC_BAD_MODE || mode > COD1_ARC_MAX_TIME || !ActorGrenadeBegin(ref, &call))
        return COD1_ACTOR_GRENADE_UNAVAILABLE;

    VectorCopy(offset, copiedOffset);
    call.current = current;
    call.context = context;
    if (current && !ActorGrenadeCurrent(&call)) {
        ActorGrenadeEnd(&call);
        return COD1_ACTOR_GRENADE_UNAVAILABLE;
    }
    target = &cod1Sentients[call.actor.sentientIndex].enemy;
    if (target->epoch && call.ammo > 0) {
        if (!isfinite(call.gravity) || (call.held.epoch && !G_Cod1EntitySameAllocation(&call.held))) {
            status = COD1_ACTOR_GRENADE_UNAVAILABLE;
        } else if (call.gravity > 0.0f && !call.held.epoch) {
            status = ActorGrenadeCalculate(&call, call.actorOrigin, copiedOffset, mode, &solution);
        }
        if (status == COD1_ACTOR_GRENADE_BAD_MODE) {
            ActorGrenadeEnd(&call);
            return status;
        }
        if (status != COD1_ACTOR_GRENADE_UNAVAILABLE && ActorGrenadeCurrent(&call)) {
            cod1ActorRecord_t *actor = cod1Actors + call.actor.actorIndex;
            actor->nativeInteraction1170 = status == COD1_ACTOR_GRENADE_READY;
            actor->grenadePreparation.inventoryPrepared = actor->nativeInteraction1170;
            if (solution.hasLaunch)
                VectorCopy(solution.launch, actor->grenadePreparation.launch);
            if (solution.hasVelocity)
                VectorCopy(solution.velocity, actor->grenadePreparation.velocity);
            if (status == COD1_ACTOR_GRENADE_READY) {
                actor->grenadePreparation.mode = mode;
                VectorCopy(copiedOffset, actor->grenadePreparation.offset);
                VectorCopy(solution.velocity, result);
            }
        } else {
            status = COD1_ACTOR_GRENADE_UNAVAILABLE;
        }
    }
    ActorGrenadeEnd(&call);
    return status;
}

cod1ActorGrenadeResult_t G_Cod1ActorGrenadeCheck(const GscEntityRef *ref, const vec3_t offset,
    cod1ActorArcMode_t mode, vec3_t result) {
    if (mode < COD1_ARC_MIN_ENERGY || mode > COD1_ARC_MAX_TIME)
        return COD1_ACTOR_GRENADE_UNAVAILABLE;
    return ActorGrenadeCheck(ref, offset, mode, result, NULL, NULL);
}

cod1ActorGrenadeResult_t G_Cod1ActorGrenadeRecompute(const GscEntityRef *ref, const vec3_t base,
    const vec3_t offset, cod1ActorArcMode_t mode, qboolean allowHeld, cod1ActorGrenadeSolution_t *out) {
    cod1ActorGrenadeCall_t call;
    cod1ActorGrenadeSolution_t solution = {0};
    cod1ActorGrenadeResult_t status = COD1_ACTOR_GRENADE_UNDEFINED;
    vec3_t copiedOffset, copiedBase;

    if (!ActorGrenadeOutput(ref, offset, out, sizeof(*out)) || !base || !C1AG_FiniteVector(base) ||
        ActorOverlap(base, sizeof(vec3_t), out, sizeof(*out)) ||
        mode < COD1_ARC_MIN_ENERGY || mode > COD1_ARC_MAX_TIME || !ActorGrenadeBegin(ref, &call))
        return COD1_ACTOR_GRENADE_UNAVAILABLE;
    VectorCopy(offset, copiedOffset);
    VectorCopy(base, copiedBase);
    if (!isfinite(call.gravity) || (call.held.epoch && !G_Cod1EntitySameAllocation(&call.held))) {
        status = COD1_ACTOR_GRENADE_UNAVAILABLE;
    } else if (cod1Sentients[call.actor.sentientIndex].enemy.epoch && call.gravity > 0.0f &&
               (!call.held.epoch || allowHeld)) {
        status = ActorGrenadeCalculate(&call, copiedBase, copiedOffset, mode, &solution);
    }
    if (status != COD1_ACTOR_GRENADE_UNAVAILABLE && ActorGrenadeCurrent(&call))
        *out = solution;
    else
        status = COD1_ACTOR_GRENADE_UNAVAILABLE;
    ActorGrenadeEnd(&call);
    return status;
}

/* Actor preparation is shared. Release publishes the existing allocation
 * and leaves its fuse and ammo untouched. */
static cod1ActorGrenadeResult_t ActorGrenadeThrowOwned(const GscEntityRef *ref,GscEntityRef *out,
    int (*current)(void *),void *context,qboolean allowHeld) {
    enum { ACTOR_THROW_FUSE_MSEC = 5000 };
    cod1ActorGrenadeCall_t call;
    cod1ActorGrenadeSolution_t solution = {0};
    cod1ActorGrenadeResult_t status = COD1_ACTOR_GRENADE_UNAVAILABLE;
    cod1NativeGrenadeRequest_t request = {0};
    cod1ActorRecord_t *actor;
    const cwDef_t *weapon;
    int index, fromInventory;
    vec3_t offset;

    if (!ref || !out || G_Cod1EntityStorageProtected(out, sizeof(*out)) ||
        ActorOverlap(ref, sizeof(*ref), out, sizeof(*out)) || !ActorGrenadeBegin(ref, &call))
        return status;
    actor = cod1Actors + call.actor.actorIndex;
    call.throwing = 1;
    call.health = g_entities[ref->slot].health;
    call.current=current;
    call.context=context;
    if (!ActorGrenadeCurrent(&call))
        goto done;
    if (call.health <= 0) {
        actor->nativeInteraction1170 = 0;
        actor->grenadePreparation.inventoryPrepared = 0;
        actor->grenadePreparation.mode = COD1_ARC_MIN_ENERGY;
        status = COD1_ACTOR_GRENADE_UNDEFINED;
        goto done;
    }
    /* A nearby missile can be reported during the wind-up. Keep that
     * observation intact and spend the prepared inventory round. A
     * pickup or bounce retask clears this provenance. */
    fromInventory = call.previousReady && call.inventoryPrepared;
    if (!fromInventory && call.held.epoch && !allowHeld)
        goto done;
    if (!fromInventory && !call.held.epoch) {
        status = COD1_ACTOR_GRENADE_UNPREPARED;
        goto done;
    }
    if (!isfinite(call.gravity))
        goto done;
    if (call.gravity > 0.0f && cod1Sentients[call.actor.sentientIndex].enemy.epoch) {
        VectorCopy(actor->grenadePreparation.offset, offset);
        status = ActorGrenadeCalculate(&call, call.actorOrigin, offset,
            actor->grenadePreparation.mode, &solution);
        if (status == COD1_ACTOR_GRENADE_UNAVAILABLE)
            goto done;
    }
    if (!fromInventory) {
        const float *launch=status==COD1_ACTOR_GRENADE_READY ? solution.launch : actor->grenadePreparation.launch;
        const float *velocity=status==COD1_ACTOR_GRENADE_READY ? solution.velocity : actor->grenadePreparation.velocity;

        if (!G_Cod1NativeGrenadeRelease(&call.held,&call.actor.entity,launch,velocity,ActorGrenadeCurrent,&call)) {
            status=COD1_ACTOR_GRENADE_UNAVAILABLE;
            goto done;
        }
        if (!ActorLeaseValid(&call.actor)) {
            status=COD1_ACTOR_GRENADE_UNAVAILABLE;
            goto done;
        }
        *out=call.held;
        goto published;
    }
    index = ActorGrenadeWeapon(&call);
    weapon = CW_Get(index);
    if (!weapon) {
        status = COD1_ACTOR_GRENADE_UNAVAILABLE;
        goto done;
    }
    request.owner = call.actor.entity;
    request.definition = index;
    request.revision = call.weaponRevision;
    request.resourceHash = weapon->hash;
    request.fuseMsec = ACTOR_THROW_FUSE_MSEC;
    if (status == COD1_ACTOR_GRENADE_READY) {
        VectorCopy(solution.launch, request.origin);
        VectorCopy(solution.velocity, request.velocity);
    } else {
        VectorCopy(actor->grenadePreparation.launch, request.origin);
        VectorCopy(actor->grenadePreparation.velocity, request.velocity);
    }
    if (!G_Cod1NativeGrenadeCreate(&request, out, ActorGrenadeCurrent, &call)) {
        status = COD1_ACTOR_GRENADE_UNAVAILABLE;
        goto done;
    }
    if (actor->trainingFields.grenadeAmmo > 0)
        --actor->trainingFields.grenadeAmmo;
published:
    actor->nativeInteraction1170 = 0;
    actor->grenadePreparation.inventoryPrepared = 0;
    actor->grenadePreparation.mode = COD1_ARC_MIN_ENERGY;
    status = COD1_ACTOR_GRENADE_READY;
done:
    ActorGrenadeEnd(&call);
    return status;
}


cod1ActorGrenadeResult_t G_Cod1ActorGrenadeThrowNew(const GscEntityRef *ref,GscEntityRef *out) {
    return ActorGrenadeThrowOwned(ref,out,NULL,NULL,qfalse);
}

cod1ActorGrenadeResult_t G_Cod1ActorGrenadeThrow(const GscEntityRef *ref,GscEntityRef *out,
    int (*current)(void *),void *context) {
    return current ? ActorGrenadeThrowOwned(ref,out,current,context,qtrue) : COD1_ACTOR_GRENADE_UNAVAILABLE;
}

static cod1ActorArcMode_t ActorGrenadeMode(const char *mode) {
    if (!strcmp(mode, "min energy"))
        return COD1_ARC_MIN_ENERGY;
    if (!strcmp(mode, "min time"))
        return COD1_ARC_MIN_TIME;
    if (!strcmp(mode, "max time"))
        return COD1_ARC_MAX_TIME;
    return COD1_ARC_BAD_MODE;
}

/* GAME 31F30. This statement creates a fresh game entity. It can run
 * during the death script and does not consume the Actor's held reference,
 * cached preparation or count. The common factory owns publication. */
static cod1ActorGrenadeResult_t ActorGrenadeManual(const cod1ActorLease_t *receiver,
    const GscActorMethodRequest *q,int (*current)(void *),void *context) {
    cod1ActorGrenadeCall_t call={0};
    cod1NativeGrenadeRequest_t create={0};
    cod1ActorRecord_t *actor;
    GscEntityRef created={0};
    const cwDef_t *definition;
    double ticks;
    int index;
    cod1ActorGrenadeResult_t result=COD1_ACTOR_GRENADE_UNAVAILABLE;
    if(!ActorLeaseValid(receiver) || receiver->kind!=COD1_ACTOR_LEASE_ACTOR ||
        !cod1EntityReady || level.spawning || level.restarted || !current ||
        q->now_ms!=level.time || cod1ActorEngineSceneBusyEpoch==receiver->entity.epoch ||
        !C1AG_FiniteVector(q->operand.manual.origin) || !C1AG_FiniteVector(q->operand.manual.motion) ||
        (unsigned)q->operand.manual.has_time>1)return result;
    /* Binary32 VM scalar, extended product, then truncation toward zero. */
    ticks=q->operand.manual.has_time?(double)q->operand.manual.seconds*1000.0:5000.0;
    if(!isfinite(ticks) || ticks>=2147483648.0 || ticks<=-2147483649.0)return result;
    actor=cod1Actors+receiver->actorIndex;
    if(!actor->nativeDataInitialized || actor->grenadePreparation.busy)return result;
    call.actor=*receiver;
    call.now=level.time;
    call.manual=1;
    call.current=current;
    call.context=context;
    call.weaponIndex=actor->trainingFields.grenadeWeaponIndex;
    create.owner=receiver->entity;
    create.fuseMsec=(int)ticks;
    memcpy(create.origin,q->operand.manual.origin,sizeof(create.origin));
    memcpy(create.velocity,q->operand.manual.motion,sizeof(create.velocity));
    actor->grenadePreparation.busy=1;
    index=ActorGrenadeWeapon(&call);
    if(index>=0 && (definition=CW_Get(index))!=NULL){
        create.definition=index;
        create.revision=call.weaponRevision;
        create.resourceHash=definition->hash;
        if(G_Cod1NativeGrenadeCreate(&create,&created,ActorGrenadeCurrent,&call))
            result=COD1_ACTOR_GRENADE_READY;
    }
    ActorGrenadeEnd(&call);
    return result;
}

const char *G_Cod1ActorGrenadeInvoke(const GscActorMethodRequest *request, GscActorMethodReply *out,
    int (*current)(void *), void *context) {
    GscActorMethodReply reply = {0};
    cod1ActorGrenadeResult_t result;
    cod1ActorLease_t receiver;
    GscEntityRef thrown;

    if (!request || !out || !current ||
        G_Cod1EntityStorageProtected(out, sizeof(*out)) ||
        ActorOverlap(request, sizeof(*request), out, sizeof(*out)) ||
        current(context) != 1 || !ActorGrenadeSentient(&request->entity, &receiver) ||
        receiver.kind != COD1_ACTOR_LEASE_ACTOR || !cod1Actors[receiver.actorIndex].nativeDataInitialized)
        return "receiver has no live native Actor";

    switch (request->method) {
    case GSC_ACTOR_MAGIC_MANUAL:
        if(request->invalid_operands)return "MagicGrenadeManual expects two vectors and an optional number";
        result=ActorGrenadeManual(&receiver,request,current,context);
        reply.kind=GSC_ACTOR_METHOD_RESULT_VOID;
        break;
    case GSC_ACTOR_GRENADE_CHECK:
        if (request->invalid_operands || !memchr(request->operand.grenade.mode, 0, sizeof(request->operand.grenade.mode)) ||
            !C1AG_FiniteVector(request->operand.grenade.offset))
            return "checkGrenadeThrow expects a vector and a mode string";
        result = ActorGrenadeCheck(&receiver.entity, request->operand.grenade.offset, ActorGrenadeMode(request->operand.grenade.mode),
                                  reply.vector, current, context);
        reply.kind = result == COD1_ACTOR_GRENADE_READY ?
            GSC_ACTOR_METHOD_RESULT_VECTOR : GSC_ACTOR_METHOD_RESULT_UNDEFINED;
        break;
    case GSC_ACTOR_GRENADE_PICKUP:
        result = G_Cod1ActorGrenadePickup(&receiver.entity, current, context);
        reply.kind = GSC_ACTOR_METHOD_RESULT_VOID;
        break;
    case GSC_ACTOR_GRENADE_THROW:
        result = G_Cod1ActorGrenadeThrow(&receiver.entity, &thrown, current, context);
        reply.kind = GSC_ACTOR_METHOD_RESULT_VOID;
        break;
    default:
        return "unknown Actor grenade method";
    }

    if (current(context) != 1 || !ActorLeaseValid(&receiver))
        return "Actor grenade receiver retired";
    switch (result) {
    case COD1_ACTOR_GRENADE_BAD_MODE:
        return "checkGrenadeThrow has an unsupported mode";
    case COD1_ACTOR_GRENADE_UNPREPARED:
        return "throwGrenade requires a prepared throw or a held grenade";
    case COD1_ACTOR_GRENADE_READY:
    case COD1_ACTOR_GRENADE_UNDEFINED:
        *out = reply;
        return NULL;
    default:
        return "Actor grenade state or resources unavailable";
    }
}

typedef struct {
    cod1ActorGrenadeCall_t actor;
    cod1NativeGrenadeRetaskSource_t missile;
    cod1ActorLease_t launcher,enemy;
    GscEntityRef enemyRef;
    vec3_t launcherOrigin,enemyOrigin;
    unsigned launcherTeam;
    const cod1NativeGrenadeBounceTurn_t *bounce;
    cod1NativeGrenadeSecondary_t secondary;
} ActorGrenadeRetask;

static int ActorGrenadeBounceRetaskCurrent(const ActorGrenadeRetask *call) {
    const GscEntityRef *source=G_Cod1NativeGrenadeBounceCurrent(call->bounce);
    cod1NativeGrenadeSecondary_t secondary;

    return source && ActorRefEqual(source,&call->actor.held) &&
        cod1Actors[call->actor.actor.actorIndex].critical.stack[0]==5 &&
        G_Cod1NativeGrenadeBounceSecondary(call->bounce,&secondary) &&
        ActorRefEqual(&secondary.holder,&call->secondary.holder) &&
        secondary.deadline==call->secondary.deadline;
}

static int ActorGrenadeRetaskCurrent(void *context) {
    ActorGrenadeRetask *call=context;
    cod1NativeGrenadeRetaskSource_t source;

    if (!ActorGrenadeCurrent(&call->actor) || !ActorLeaseValid(&call->launcher) ||
        (call->bounce && !ActorGrenadeBounceRetaskCurrent(call)) ||
        !G_Cod1NativeGrenadeReadRetaskSource(&call->actor.held,&source) ||
        !ActorRefEqual(&source.launcher,&call->missile.launcher) ||
        !VectorCompare(source.forecast.origin,call->missile.forecast.origin) ||
        source.forecast.returnTime!=call->missile.forecast.returnTime ||
        source.forecast.sampleTime!=call->missile.forecast.sampleTime ||
        !VectorCompare(g_entities[call->launcher.entity.slot].r.currentOrigin,call->launcherOrigin) ||
        cod1Sentients[call->launcher.sentientIndex].defaults.team!=call->launcherTeam ||
        !ActorRefEqual(&cod1Sentients[call->actor.actor.sentientIndex].enemy,&call->enemyRef))
        return 0;
    return !call->enemy.serial || (ActorLeaseValid(&call->enemy) &&
        VectorCompare(g_entities[call->enemy.entity.slot].r.currentOrigin,call->enemyOrigin));
}

static int ActorGrenadeRetaskPoints(const ActorGrenadeRetask *call,cod1ActorGrenadeRetaskPlan_t *plan,vec3_t aim) {
    const vec3_t offset={0,0,60};
    const float *forecast=call->missile.forecast.origin;
    float x=C1AG_Float((double)call->actor.actorOrigin[0]-forecast[0]);
    float y=C1AG_Float((double)call->actor.actorOrigin[1]-forecast[1]);

    if (C1AG_NormalizeXY(&x,&y)>96.0f)
        return 0;
    if (call->enemy.serial) {
        x=C1AG_Float((double)forecast[0]-call->enemyOrigin[0]);
        y=C1AG_Float((double)forecast[1]-call->enemyOrigin[1]);
        C1AG_NormalizeXY(&x,&y);
    }
    plan->pickup[0]=C1AG_Float((double)x*32.0+forecast[0]);
    plan->pickup[1]=C1AG_Float((double)y*32.0+forecast[1]);
    plan->pickup[2]=forecast[2];
    C1AG_Launch(plan->pickup,call->launcherOrigin,offset,plan->launch,aim);
    return 1;
}

/* 5D8C0 resolves the throw; the live caller can keep the same Actor fence
 * across its subsequent path transaction. */
static cod1ActorGrenadeResult_t ActorGrenadePlanRetask(ActorGrenadeRetask *call,
    const GscEntityRef *missile,cod1ActorGrenadeRetaskPlan_t *out) {
    static const unsigned enemyTeams[5]={0,2,1,0,0};
    cod1ActorArcOwner_t owner={0};
    cod1ActorArcPreparation_t arc;
    cod1ActorGrenadeRetaskPlan_t plan;
    cod1ActorGrenadeResult_t status=COD1_ACTOR_GRENADE_UNAVAILABLE;
    const cod1SentientRecord_t *sentient;
    vec3_t aim;
    int solved;

    if (!ActorRefEqual(missile,&call->actor.held) ||
        !G_Cod1NativeGrenadeReadRetaskSource(&call->actor.held,&call->missile) ||
        !ActorGrenadeSentient(&call->missile.launcher,&call->launcher))
        goto done;
    call->launcherTeam=cod1Sentients[call->launcher.sentientIndex].defaults.team;
    if (call->launcherTeam!=enemyTeams[call->actor.team]) {
        status=COD1_ACTOR_GRENADE_UNDEFINED;
        goto done;
    }
    VectorCopy(g_entities[call->launcher.entity.slot].r.currentOrigin,call->launcherOrigin);
    sentient=cod1Sentients+call->actor.actor.sentientIndex;
    call->enemyRef=sentient->enemy;
    if (call->enemyRef.epoch) {
        if (!ActorGrenadeSentient(&call->enemyRef,&call->enemy))
            goto done;
        VectorCopy(g_entities[call->enemy.entity.slot].r.currentOrigin,call->enemyOrigin);
    }
    if (!isfinite(call->actor.gravity) || call->actor.gravity<=0 ||
        !C1AG_FiniteVector(call->actor.actorOrigin) || !C1AG_FiniteVector(call->launcherOrigin) ||
        !C1AG_FiniteVector(call->missile.forecast.origin) ||
        (call->enemy.serial && !C1AG_FiniteVector(call->enemyOrigin)))
        goto done;
    solved=ActorGrenadeRetaskPoints(call,&plan,aim);
    if (!solved) {
        status=COD1_ACTOR_GRENADE_UNDEFINED;
        goto done;
    }
    if (!C1AG_FiniteVector(plan.pickup) || !C1AG_FiniteVector(plan.launch) || !C1AG_FiniteVector(aim))
        goto done;
    owner.shooterSlot=(int)call->actor.actor.entity.slot;
    owner.hostileTeam=(int)enemyTeams[call->actor.team];
    owner.current=ActorGrenadeRetaskCurrent;
    owner.worldTeam=ActorGrenadeWorldTeam;
    owner.context=call;
    solved=C1AG_PrepareRetask(&owner,plan.launch,aim,call->actor.gravity,&arc);
    if (solved==COD1_ARC_UNAVAILABLE || !ActorGrenadeRetaskCurrent(call))
        goto done;
    if (solved==COD1_ARC_CLEAR && arc.hasVelocity) {
        VectorCopy(arc.velocity,plan.velocity);
        *out=plan;
        status=COD1_ACTOR_GRENADE_READY;
    } else {
        status=COD1_ACTOR_GRENADE_UNDEFINED;
    }

done:
    return status;
}

cod1ActorGrenadeResult_t G_Cod1ActorGrenadePlanRetask(const GscEntityRef *actor,const GscEntityRef *missile,
    cod1ActorGrenadeRetaskPlan_t *out) {
    ActorGrenadeRetask call={0};
    cod1ActorGrenadeResult_t status;

    if (!actor || !missile || !out ||
        ActorOverlap(actor,sizeof(*actor),out,sizeof(*out)) ||
        ActorOverlap(missile,sizeof(*missile),out,sizeof(*out)) ||
        G_Cod1EntityStorageProtected(out,sizeof(*out)) || !ActorGrenadeBegin(actor,&call.actor))
        return COD1_ACTOR_GRENADE_UNAVAILABLE;
    status=ActorGrenadePlanRetask(&call,missile,out);
    ActorGrenadeEnd(&call.actor);
    return status;
}

static int ActorGrenadeObservationCurrent(const cod1ActorLease_t *actor,const GscEntityRef *missile,
    const GscEntityRef *launcher,const vec3_t sourceOrigin,int time) {
    GscEntityRef currentLauncher;

    return cod1EntityReady && !level.spawning && !level.restarted && level.time==time &&
        cod1ActorEngineSceneBusyEpoch!=actor->entity.epoch && ActorLeaseValid(actor) &&
        ActorRefEqual(&cod1Actors[actor->actorIndex].grenade1164,missile) &&
        G_Cod1NativeGrenadeObservationSource(missile,&currentLauncher) && ActorRefEqual(launcher,&currentLauncher) &&
        VectorCompare(g_entities[missile->slot].r.currentOrigin,sourceOrigin);
}

/* 5D4C0: a clear path within blast range is danger. The original does not
 * issue the sight request outside that sphere, even if XY alone is close. */
static cod1ActorGrenadeResult_t ActorGrenadePositionDanger(const cod1ActorLease_t *actor,
    const GscEntityRef *missile,const GscEntityRef *launcher,const vec3_t sourceOrigin,
    const cod1NativeGrenadeForecast_t *forecast,int time) {
    const gentity_t *receiver=g_entities+actor->entity.slot;
    const gentity_t *shot=g_entities+missile->slot;
    float radius=shot->splashRadius;
    vec3_t position;
    cod1SpatialTraceQuery_t query={0};
    double x,y,z,limit;
    int blocked=0;

    VectorCopy(receiver->r.currentOrigin,position);
    if (!C1AG_FiniteVector(position) || !C1AG_FiniteVector(forecast->origin) ||
        !isfinite(radius) || radius<0)
        return COD1_ACTOR_GRENADE_UNAVAILABLE;
    x=(double)position[0]-forecast->origin[0];
    y=(double)position[1]-forecast->origin[1];
    z=(double)position[2]-forecast->origin[2];
    limit=(double)radius*1.2f;
    if (z*z+y*y+x*x>limit*limit)
        return COD1_ACTOR_GRENADE_UNDEFINED;

    query.version=COD1_SPATIAL_VERSION;
    query.bytes=sizeof(query);
    query.contentsMask=0x11;
    query.passEntity[0]=(int)actor->entity.slot;
    query.passEntity[1]=ENTITYNUM_NONE;
    VectorCopy(forecast->origin,query.start);
    VectorCopy(position,query.end);
    query.start[2]+=36;
    query.end[2]+=36;
    if (!ActorPointBlocked(&query,&blocked) ||
        !ActorGrenadeObservationCurrent(actor,missile,launcher,sourceOrigin,time) ||
        !VectorCompare(receiver->r.currentOrigin,position) || shot->splashRadius!=radius)
        return COD1_ACTOR_GRENADE_UNAVAILABLE;
    return blocked ? COD1_ACTOR_GRENADE_UNDEFINED : COD1_ACTOR_GRENADE_READY;
}

/* 5DC20: the Actor owns one observation. The source survives independent
 * observations by other actors and trusts only a registered live missile. */
static cod1ActorGrenadeResult_t ActorGrenadeObserve(const cod1ActorLease_t *actor,
    const GscEntityRef *missile,const GscEntityRef *launcher,const vec3_t origin,int time) {
    cod1ActorLease_t launcherActor;
    cod1ActorRecord_t *record=cod1Actors+actor->actorIndex;
    cod1NativeGrenadeForecast_t forecast;
    cod1ActorGrenadeResult_t status=COD1_ACTOR_GRENADE_UNAVAILABLE;
    uint32_t draw;
    float awareness=record->defaults.allocation.grenadeawareness;

    if (record->grenade1164.epoch || record->grenade1164.slot || record->grenade1164.generation)
        return COD1_ACTOR_GRENADE_UNDEFINED;
    if (!isfinite(awareness) || !G_Cod1RngDraw15(&draw))
        return status;
    if (draw>(double)awareness*32767)
        return COD1_ACTOR_GRENADE_UNDEFINED;
    if (!G_Cod1NativeGrenadeMarkObserved(missile))
        return status;

    record->grenade1164=*missile;
    if (ActorGrenadeSentient(launcher,&launcherActor) &&
        cod1Sentients[launcherActor.sentientIndex].defaults.team==cod1Sentients[actor->sentientIndex].defaults.team &&
        (!G_Cod1GscActorGrenadeDanger(&actor->entity,missile,time) ||
         !ActorGrenadeObservationCurrent(actor,missile,launcher,origin,time)))
        goto refused;
    if (!G_Cod1NativeGrenadeCachedForecast(missile,&forecast) ||
        !ActorGrenadeObservationCurrent(actor,missile,launcher,origin,time))
        goto refused;
    status=ActorGrenadePositionDanger(actor,missile,launcher,origin,&forecast,time);
    if (status==COD1_ACTOR_GRENADE_READY)
        return status;

refused:
    if (ActorLeaseValid(actor) && ActorRefEqual(&record->grenade1164,missile))
        memset(&record->grenade1164,0,sizeof(record->grenade1164));
    return status;
}

/* 59790/59C60: event 8 supplies all teams and uses the table's 512-unit
 * coarse sphere before the Actor's own RNG, forecast and blast-radius test. */
int G_Cod1ActorGrenadeBroadcast(const GscEntityRef *missile,int frameTime) {
    GscEntityRef launcher;
    vec3_t origin;
    unsigned index;

    if (!cod1EntityReady || level.spawning || level.restarted || level.time!=frameTime ||
        !G_Cod1NativeGrenadeObservationSource(missile,&launcher) ||
        cod1ActorEngineSceneBusyEpoch==missile->epoch)
        return 0;
    VectorCopy(g_entities[missile->slot].r.currentOrigin,origin);
    if (!C1AG_FiniteVector(origin))
        return 0;

    for (index=0;index<COD1_ACTOR_CAPACITY;++index) {
        const cod1ActorRecord_t *record=cod1Actors+index;
        const float *position;
        cod1ActorLease_t actor;
        double x,y,z;

        if (record->activation<0 || !ActorGrenadeSentient(&record->owner,&actor) ||
            actor.kind!=COD1_ACTOR_LEASE_ACTOR || actor.actorIndex!=index)
            continue;
        position=g_entities[actor.entity.slot].r.currentOrigin;
        if (!C1AG_FiniteVector(position))
            return 0;
        x=(double)position[0]-origin[0];
        y=(double)position[1]-origin[1];
        z=(double)position[2]-origin[2];
        if (z*z+y*y+x*x>512.0*512.0)
            continue;
        if (ActorGrenadeObserve(&actor,missile,&launcher,origin,frameTime)==COD1_ACTOR_GRENADE_UNAVAILABLE)
            return 0;
    }
    return 1;
}

static int ActorGrenadeObserverLease(const cod1ActorRecord_t *actor,unsigned index,
    const GscEntityRef *missile,cod1ActorLease_t *lease) {
    return actor->activation>=0 && ActorRefEqual(&actor->grenade1164,missile) &&
        ActorGrenadeSentient(&actor->owner,lease) && lease->kind==COD1_ACTOR_LEASE_ACTOR &&
        lease->actorIndex==index && lease->serial==actor->serial;
}

/* 46380 compares the allocation being freed even after it changed type. */
void G_Cod1ActorGrenadeForgetObservers(const GscEntityRef *missile) {
    unsigned i;

    if (!G_Cod1EntitySameAllocation(missile))
        return;
    for (i=0;i<COD1_ACTOR_CAPACITY;++i) {
        cod1ActorRecord_t *actor=cod1Actors+i;
        cod1ActorLease_t lease;
        if (ActorGrenadeObserverLease(actor,i,missile,&lease))
            memset(&actor->grenade1164,0,sizeof(actor->grenade1164));
    }
}

int G_Cod1ActorGrenadeClearObserved(const GscEntityRef *missile) {
    if (!G_Cod1EntitySameAllocation(missile) || g_entities[missile->slot].s.eType!=ET_MISSILE)
        return 0;
    G_Cod1ActorGrenadeForgetObservers(missile);
    return 1;
}

/* With the actual secondary assignment and signed path established, the
 * ready state, mode, arc, association and deadlines publish without callbacks. */
static int ActorGrenadePublishBounceRetask(ActorGrenadeRetask *call,
    const cod1ActorGrenadeRetaskPlan_t *plan) {
    static const vec3_t offset={0,0,60};
    const GscEntityRef *actorRef=&call->actor.actor.entity;
    cod1ActorRecord_t *actor=cod1Actors+call->actor.actor.actorIndex;
    qboolean fresh=!call->secondary.holder.epoch;

    if ((fresh && call->actor.now>INT_MAX-550) ||
        !G_Cod1NativeGrenadeBounceClaim(call->bounce,actorRef,&call->secondary))
        return 0;
    actor->nativeInteraction1170=1;
    actor->grenadePreparation.inventoryPrepared=0;
    actor->grenadePreparation.mode=COD1_ARC_MIN_TIME;
    VectorCopy(plan->launch,actor->grenadePreparation.launch);
    VectorCopy(offset,actor->grenadePreparation.offset);
    VectorCopy(plan->velocity,actor->grenadePreparation.velocity);
    if (fresh) {
        actor->scriptedController.timer28=605;
        actor->scriptedController.timer2c=call->actor.now+50;
        actor->scriptedController.timer34=call->actor.now+550;
    }
    return 1;
}

static int ActorGrenadeBounceRetask(const cod1NativeGrenadeBounceTurn_t *turn,
    const cod1ActorLease_t *lease,const GscEntityRef *missile) {
    ActorGrenadeRetask call={0};
    cod1ActorGrenadeRetaskPlan_t plan;
    cod1ActorRouteRequest_t request={0};
    C1PNActorRouteResult route;
    cod1ActorGrenadeResult_t planned;
    cod1ActorRecord_t *actor=cod1Actors+lease->actorIndex;
    int accepted=0;

    call.bounce=turn;
    if (!G_Cod1NativeGrenadeBounceSecondary(turn,&call.secondary) ||
        (!ActorRefEqual(&call.secondary.holder,&lease->entity) &&
         (call.secondary.holder.epoch || actor->nativeInteraction1170)) ||
        !ActorGrenadeBegin(&lease->entity,&call.actor))
        return 0;
    if (!ActorGrenadeCurrent(&call.actor) || !ActorGrenadeBounceRetaskCurrent(&call))
        goto done;
    planned=ActorGrenadePlanRetask(&call,missile,&plan);
    if (planned==COD1_ACTOR_GRENADE_READY) {
        request.actor=lease->entity;
        request.time=call.actor.now;
        request.allowTraverse=1;
        VectorCopy(plan.pickup,request.goal);
        if (!G_Cod1GscActorGrenadeRoute(turn,&request,ActorGrenadeRetaskCurrent,&call,&route))
            goto done;
        if (!ActorGrenadeRetaskCurrent(&call))
            goto done;
        if (C1PFShort((const unsigned char*)actor->defaults.pathWords,0x380)>0) {
            accepted=ActorGrenadePublishBounceRetask(&call,&plan);
            goto done;
        }
    }
    if (planned!=COD1_ACTOR_GRENADE_UNAVAILABLE && ActorGrenadeCurrent(&call.actor) &&
        ActorGrenadeBounceRetaskCurrent(&call))
        G_Cod1NativeGrenadeForgetSecondary(missile,&lease->entity);
    /* 5D4C0/5D5B0 still require the live pathnode claim and retreat owner. */
done:
    ActorGrenadeEnd(&call.actor);
    return accepted;
}

int G_Cod1ActorGrenadeBounce(const cod1NativeGrenadeBounceTurn_t *turn) {
    const GscEntityRef *source=G_Cod1NativeGrenadeBounceCurrent(turn);
    unsigned i;

    if (!source)
        return 0;
    for (i=0;i<COD1_ACTOR_CAPACITY;++i) {
        const cod1ActorRecord_t *actor=cod1Actors+i;
        cod1ActorLease_t lease;

        if (actor->critical.stack[0]!=5 || !ActorGrenadeObserverLease(actor,i,source,&lease))
            continue;
        if (!ActorGrenadeBounceRetask(turn,&lease,source) ||
            !G_Cod1NativeGrenadeBounceCurrent(turn))
            return 0;
    }
    return 1;
}
