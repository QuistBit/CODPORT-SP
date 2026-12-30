/* Native grenade creation, GAME 0x20025210. Flight/forecast and held transitions
 * use separate owners. The legacy fire_grenade entry below remains independent. */
#include "g_cod1_native_grenade.h"
#include "g_cod1_actor_grenade.h"

enum { COD1_GRENADE_TRACE_MASK = 0x0280e091 };

typedef struct {
    cod1NativeGrenadeRequest_t request;
    GscEntityRef missile;
    int weapon, now, ownerTimer, ownerSpawn, timerConsumed, deadline;
    int damage, innerDamage, outerDamage, radius, explosionType;
    qboolean impact;
    gclient_t *client;
    int (*current)(void *);
    void *context;
    char model[MAX_QPATH];
    vec3_t angles, angularVelocity;
} cod1GrenadeCreation_t;

static uint64_t cod1GrenadeCreationEpoch;
static void NativeGrenadeRegister(const GscEntityRef *ref);
static void NativeGrenadeRecordLauncher(const GscEntityRef *ref,const GscEntityRef *launcher);
static void NativeGrenadeRememberWeapon(const GscEntityRef *ref,const cod1NativeGrenadeRequest_t *request);
static int NativeGrenadeRegistered(const GscEntityRef *ref);

static int NativeGrenadeOverlap(const void *left, size_t leftSize, const void *right, size_t rightSize) {
    uintptr_t a = (uintptr_t)left, b = (uintptr_t)right;
    return a <= b ? b - a < leftSize : a - b < rightSize;
}

static int NativeGrenadeClientCurrent(const cod1GrenadeCreation_t *creation) {
    unsigned slot = creation->request.owner.slot;
    return g_entities[slot].client == creation->client &&
        (!creation->client || (level.clients == g_clients && slot < (unsigned)level.maxclients &&
         creation->client->pers.connected == CON_CONNECTED &&
         creation->client->ps.persistant[PERS_SPAWN_COUNT] == creation->ownerSpawn &&
         creation->client->ps.grenadeTimeLeft == (creation->timerConsumed ? 0 : creation->ownerTimer)));
}

static int NativeGrenadeScope(const cod1GrenadeCreation_t *creation) {
    const GscEntityRef *owner = &creation->request.owner;
    return owner->epoch == cod1GrenadeCreationEpoch && !level.spawning && G_Cod1MapEntities() &&
        G_Cod1RngOwnerReady() && level.time == creation->now &&
        creation->request.revision == CW_RegistryRevision() &&
        G_Cod1EntitySameAllocation(owner) && NativeGrenadeClientCurrent(creation) &&
        (!creation->missile.epoch || G_Cod1EntitySameAllocation(&creation->missile));
}

static int NativeGrenadeCurrent(const cod1GrenadeCreation_t *creation) {
    return NativeGrenadeScope(creation) && creation->current(creation->context) == 1 &&
        NativeGrenadeScope(creation);
}

static int NativeGrenadeInt(const cwDef_t *weapon, const char *field, int *out) {
    double value = CW_Number(weapon, field);
    if (!isfinite(value) || value < INT_MIN || value > INT_MAX || value != (int)value)
        return 0;
    *out = (int)value;
    return 1;
}

static int NativeGrenadeReadWeapon(cod1GrenadeCreation_t *creation) {
    const cwDef_t *weapon = CW_Get(creation->request.definition);
    const char *name, *explosion;
    size_t bytes;

    if (!weapon || weapon->hash != creation->request.resourceHash ||
        strcmp(CW_String(weapon, "weaponType"), "grenade"))
        return 0;
    creation->weapon = CW_ProjectileWeaponForDefinition(creation->request.definition);
    if (creation->weapon == WP_NONE ||
        !NativeGrenadeInt(weapon, "damage", &creation->damage) ||
        !NativeGrenadeInt(weapon, "explosionInnerDamage", &creation->innerDamage) ||
        !NativeGrenadeInt(weapon, "explosionOuterDamage", &creation->outerDamage) ||
        !NativeGrenadeInt(weapon, "explosionRadius", &creation->radius))
        return 0;
    name = CW_String(weapon, "projectileModel");
    bytes = strlen(name) + 1;
    if (bytes > sizeof(creation->model) || (*name && !Cod1PrecacheNameBytes(name, 1, bytes)))
        return 0;
    memcpy(creation->model, name, bytes);
    explosion = CW_String(weapon, "projExplosionType");
    creation->explosionType = !Q_stricmp(explosion, "rocket") ? 1 :
        !Q_stricmp(explosion, "molotov") ? 2 : 0;
    creation->impact = CW_Number(weapon, "projImpactExplode") != 0;
    return 1;
}

static int NativeGrenadeModel(const cod1GrenadeCreation_t *creation,
    cod1ModelResourceReference_t *receipt) {
    cod1ModelPrecache_t model = {0}, expected;
    cod1ModelResourceReference_t query = {0}, queryExpected;
    char config[MAX_STRING_CHARS];
    int resourceSlot, slot;

    if (!creation->model[0])
        return 0;
    model.version = COD1_PRECACHE_VERSION;
    model.bytes = sizeof(model);
    Q_strncpyz(model.name, creation->model, sizeof(model.name));
    expected = model;
    resourceSlot = trap_Cod1ModelPrecache(&model);
    if (!NativeGrenadeCurrent(creation) || resourceSlot <= 0 ||
        resourceSlot > COD1_PRECACHE_MODELS || memcmp(&model, &expected, sizeof(model)))
        return -1;
    query.version = COD1_MODEL_RESOURCE_REFERENCE_VERSION;
    query.bytes = sizeof(query);
    query.operation = COD1_MODEL_RESOURCE_QUERY;
    query.slot = resourceSlot;
    Q_strncpyz(query.name, creation->model, sizeof(query.name));
    queryExpected = query;
    if (trap_Cod1ModelResourceReference(&query, receipt) != 1 || !NativeGrenadeCurrent(creation) ||
        memcmp(&query, &queryExpected, sizeof(query)) || receipt->version != query.version ||
        receipt->bytes != query.bytes || receipt->operation != query.operation ||
        receipt->slot != query.slot || !receipt->scene || receipt->reserved ||
        memcmp(receipt->name, query.name, sizeof(query.name)))
        return -1;
    receipt->operation = COD1_MODEL_RESOURCE_VALIDATE;
    /* This is the configstring prefix used by G_ModelIndex. Each read is
     * fenced so a lost allocation cannot create a model in a successor map. */
    for (slot = 1; slot < MAX_MODELS; ++slot) {
        memset(config, 0, sizeof(config));
        trap_GetConfigstring(CS_MODELS + slot, config, sizeof(config));
        if (!NativeGrenadeCurrent(creation) || !memchr(config, 0, sizeof(config)))
            return -1;
        if (!strcmp(config, creation->model))
            return slot;
        if (!config[0]) {
            trap_SetConfigstring(CS_MODELS + slot, creation->model);
            return NativeGrenadeCurrent(creation) ? slot : -1;
        }
    }
    return -1;
}

static int NativeGrenadeModelCurrent(const cod1GrenadeCreation_t *creation, int modelSlot,
    const cod1ModelResourceReference_t *receipt) {
    cod1ModelResourceReference_t query = *receipt, result = {0};
    char config[MAX_STRING_CHARS] = {0};

    if (!modelSlot)
        return 1;
    if (trap_Cod1ModelResourceReference(&query, &result) != 1 || !NativeGrenadeCurrent(creation) ||
        memcmp(&query, receipt, sizeof(query)) || memcmp(&result, receipt, sizeof(result)))
        return 0;
    trap_GetConfigstring(CS_MODELS + modelSlot, config, sizeof(config));
    return NativeGrenadeCurrent(creation) && memchr(config, 0, sizeof(config)) &&
        !strcmp(config, creation->model);
}

static int NativeGrenadeLaunchCurrent(const cod1GrenadeCreation_t *creation, const gentity_t *missile) {
    return missile->s.eType == ET_MISSILE && missile->think == G_ExplodeMissile &&
        missile->nextthink == creation->deadline && missile->s.weapon == creation->weapon &&
        missile->r.ownerNum == (int)creation->request.owner.slot &&
        missile->parent == g_entities + creation->request.owner.slot &&
        missile->damage == creation->damage && missile->splashDamage == creation->innerDamage &&
        missile->cod1ExplosionOuterDamage == creation->outerDamage &&
        missile->splashRadius == (float)creation->radius &&
        missile->clipmask == COD1_GRENADE_TRACE_MASK && missile->s.pos.trType == TR_GRAVITY &&
        missile->s.pos.trTime == creation->now && missile->s.apos.trType == TR_LINEAR &&
        missile->s.apos.trTime == creation->now &&
        VectorCompare(missile->s.pos.trBase, creation->request.origin) &&
        VectorCompare(missile->r.currentOrigin, creation->request.origin) &&
        VectorCompare(missile->s.pos.trDelta, creation->request.velocity) &&
        VectorCompare(missile->s.apos.trBase, creation->angles) &&
        VectorCompare(missile->r.currentAngles, creation->angles) &&
        VectorCompare(missile->s.apos.trDelta, creation->angularVelocity);
}

static int NativeGrenadeSetLaunch(cod1GrenadeCreation_t *creation, gentity_t *missile) {
    missile->classname = "grenade";
    missile->nextthink = creation->deadline;
    missile->think = G_ExplodeMissile;
    missile->s.eType = ET_MISSILE;
    missile->s.weapon = creation->weapon;
    missile->s.eFlags = EF_BOUNCE | EF_BOUNCE_HALF;
    missile->r.svFlags = SVF_USE_CURRENT_ORIGIN | SVF_BROADCAST;
    missile->r.ownerNum = creation->request.owner.slot;
    missile->parent = g_entities + creation->request.owner.slot;
    missile->damage = creation->damage;
    missile->splashDamage = creation->innerDamage;
    missile->cod1ExplosionOuterDamage = creation->outerDamage;
    missile->splashRadius = (float)creation->radius;
    missile->methodOfDeath = MOD_GRENADE;
    missile->splashMethodOfDeath = MOD_GRENADE_SPLASH;
    missile->cod1ExplosionType = creation->explosionType;
    missile->cod1ImpactExplode = creation->impact;
    missile->clipmask = COD1_GRENADE_TRACE_MASK;
    missile->s.pos.trType = TR_GRAVITY;
    missile->s.pos.trTime = creation->now;
    VectorCopy(creation->request.origin, missile->s.pos.trBase);
    VectorCopy(creation->request.origin, missile->r.currentOrigin);
    VectorCopy(creation->request.velocity, missile->s.pos.trDelta);
    if (!G_Cod1InitGrenadeAngles(missile, creation->request.velocity))
        return 0;
    VectorCopy(missile->s.apos.trBase, creation->angles);
    VectorCopy(missile->s.apos.trDelta, creation->angularVelocity);
    return 1;
}

int G_Cod1NativeGrenadeCreate(const cod1NativeGrenadeRequest_t *request, GscEntityRef *out,
    int (*current)(void *), void *context) {
    cod1GrenadeCreation_t creation = {0};
    cod1ModelResourceReference_t model = {0};
    gentity_t *missile;
    uint64_t epoch = G_Cod1EntityMapEpoch();
    int64_t deadline;
    int axis, modelSlot, success = 0;

    if (!request || !out || !current || !epoch || cod1GrenadeCreationEpoch == epoch ||
        G_Cod1EntityStorageProtected(out, sizeof(*out)) ||
        NativeGrenadeOverlap(out, sizeof(*out), request, sizeof(*request)) ||
        NativeGrenadeOverlap(out, sizeof(*out), g_entities, sizeof(g_entities)) ||
        NativeGrenadeOverlap(out, sizeof(*out), g_clients, sizeof(g_clients)) ||
        !G_Cod1EntitySameAllocation(&request->owner) || !G_Cod1MapEntities() || !G_Cod1RngOwnerReady() ||
        !request->revision || request->revision != CW_RegistryRevision() || level.spawning ||
        level.num_entities > ENTITYNUM_MAX_NORMAL ||
        (level.num_entities == ENTITYNUM_MAX_NORMAL && !G_EntitiesFree()))
        return 0;
    for (axis = 0; axis < 3; ++axis)
        if (!isfinite(request->origin[axis]) || !isfinite(request->velocity[axis]))
            return 0;
    creation.request = *request;
    creation.current = current;
    creation.context = context;
    creation.now = level.time;
    creation.client = g_entities[request->owner.slot].client;
    if (creation.client) {
        unsigned slot = request->owner.slot;
        if (slot >= MAX_CLIENTS || slot >= (unsigned)level.maxclients || level.clients != g_clients ||
            creation.client != level.clients + slot || creation.client->pers.connected != CON_CONNECTED)
            return 0;
        creation.ownerTimer = creation.client->ps.grenadeTimeLeft;
        creation.ownerSpawn = creation.client->ps.persistant[PERS_SPAWN_COUNT];
    }
    deadline = (int64_t)creation.now + (creation.ownerTimer ? creation.ownerTimer : request->fuseMsec);
    if (deadline < INT_MIN || deadline > INT_MAX || !NativeGrenadeReadWeapon(&creation))
        return 0;
    creation.deadline = (int)deadline;
    cod1GrenadeCreationEpoch = epoch;
    if (!NativeGrenadeCurrent(&creation))
        goto done;
    missile = G_Spawn();
    if (!G_Cod1EntityCapture(missile, &creation.missile) || !NativeGrenadeCurrent(&creation))
        goto done;
    if (creation.client && creation.ownerTimer) {
        creation.client->ps.grenadeTimeLeft = 0;
        creation.timerConsumed = 1;
    }
    if (!NativeGrenadeSetLaunch(&creation, missile))
        goto done;
    modelSlot = NativeGrenadeModel(&creation, &model);
    if (modelSlot < 0 || !NativeGrenadeModelCurrent(&creation, modelSlot, &model) ||
        !NativeGrenadeLaunchCurrent(&creation, missile))
        goto done;
    missile->s.modelindex = modelSlot;
    trap_LinkEntity(missile);
    if (!NativeGrenadeCurrent(&creation) || !NativeGrenadeModelCurrent(&creation, modelSlot, &model) ||
        missile->s.modelindex != modelSlot ||
        !NativeGrenadeLaunchCurrent(&creation, missile))
        goto done;
    NativeGrenadeRegister(&creation.missile);
    NativeGrenadeRecordLauncher(&creation.missile,&creation.request.owner);
    NativeGrenadeRememberWeapon(&creation.missile,&creation.request);
    *out = creation.missile;
    success = 1;
done:
    if (!success && G_Cod1EntitySameAllocation(&creation.missile))
        G_FreeEntity(g_entities + creation.missile.slot);
    if (!success && creation.timerConsumed && G_Cod1EntitySameAllocation(&creation.request.owner) &&
        NativeGrenadeClientCurrent(&creation))
        creation.client->ps.grenadeTimeLeft = creation.ownerTimer;
    if (cod1GrenadeCreationEpoch == epoch)
        cod1GrenadeCreationEpoch = 0;
    return success;
}
