/* Isolated native GAME witness. These controls are compiled into the fixture DLL only. */
#include "../g_cod1_actor_weapon_fields_cw.h"

static const char *testGrenadeWeapon;
static int testGrenadeWeaponBytes;
static cod1ActorLease_t testGrenadeShooter, testGrenadeTarget;
static int testGrenadeCase;

void G_Cod1GrenadeFixtureMarkMap(void);

static int TestGrenadeRead(const char *path, char *out, int capacity) {
    if (strcmp(path, "weapons/sp/fraggrenade"))
        return -1;
    if (testGrenadeWeaponBytes > capacity)
        return -2;
    memcpy(out, testGrenadeWeapon, testGrenadeWeaponBytes);
    return testGrenadeWeaponBytes;
}

static GscEntityRef TestGrenadeEntity(int slot) {
    GscEntityRef ref = {0};
    gentity_t *entity = g_entities + slot;
    memset(entity, 0, sizeof(*entity));
    entity->inuse = qtrue;
    entity->s.number = slot;
    ++cod1EntityGeneration[slot];
    G_Cod1EntityCapture(entity, &ref);
    return ref;
}

__declspec(dllexport) void GrenadeOwnerProbeMutate(void) {
    if (testGrenadeCase == 13) {
        GscEntityRef replacement;
        ActorRetireActor(testGrenadeShooter.actorIndex);
        replacement = TestGrenadeEntity(testGrenadeShooter.entity.slot);
        if (G_Cod1ActorReserve(&replacement, &testGrenadeShooter, NULL, 0))
            cod1Actors[testGrenadeShooter.actorIndex].nativeInteraction1170 = 99;
    } else if (testGrenadeCase == 14) {
        ++g_entities[testGrenadeTarget.entity.slot].r.currentOrigin[1];
    } else if (testGrenadeCase == 15) {
        CW_ResetRegistry();
    }
}

__declspec(dllexport) int GrenadeOwnerProbe(int scenario, const char *weapon, int bytes, float *observe) {
    const vec3_t offset = {0,0,0};
    GscEntityRef shooter, target, ally, held = {0};
    cod1ActorLease_t allyLease;
    cod1ActorRecord_t *actor;
    cod1ActorGrenadeSolution_t solution = {0};
    cod1ActorGrenadeResult_t status;
    vec3_t result = {-777,-777,-777}, launchBase = {0,0,0}, targetVelocity = {0,0,0};
    const int player = (scenario == 1);
    int readsScratch;

    testGrenadeCase = scenario;
    if (bytes <= 0 || !weapon || !observe)
        return 0;
    testGrenadeWeapon = weapon;
    testGrenadeWeaponBytes = bytes;

    ++cod1EntityEpoch;
    cod1EntityReady = cod1EntityActive = 1;
    ActorPoolReset();
    memset(&level, 0, sizeof(level));
    level.gentities = g_entities;
    level.clients = g_clients;
    level.maxclients = 1;
    level.num_entities = MAX_CLIENTS + 8;
    level.time = 150;
    g_gametype.integer = GT_SINGLE_PLAYER;
    g_gravity.value = (scenario == 4) ? 0.0f : 800.0f;
    G_Cod1GrenadeFixtureMarkMap();

    shooter = TestGrenadeEntity(MAX_CLIENTS+1);
    target = TestGrenadeEntity(player ? 0 : MAX_CLIENTS+2);
    ally = TestGrenadeEntity(MAX_CLIENTS+3);
    if (!G_Cod1ActorReserve(&shooter, &testGrenadeShooter, NULL, 0))
        return 0;
    if (player) {
        g_entities[0].client = g_clients;
        memset(g_clients, 0, sizeof(*g_clients));
        g_clients[0].pers.connected = CON_CONNECTED;
        VectorSet(g_clients[0].ps.velocity, 8, 6, 0);
        VectorSet(g_entities[0].r.currentOrigin, 384, -6, 0);
        if (!G_Cod1PlayerSentientReserve(&target, &testGrenadeTarget, NULL, 0))
            return 0;
    } else {
        if (!G_Cod1ActorReserve(&target, &testGrenadeTarget, NULL, 0))
            return 0;
        cod1Actors[testGrenadeTarget.actorIndex].nativeDataInitialized = 1;
        if (scenario == 0) {
            VectorSet(targetVelocity, 12, -6, 8);
            VectorSet(g_entities[target.slot].r.currentOrigin, 384, 6, -8);
            memcpy(cod1Actors[testGrenadeTarget.actorIndex].defaults.lifeWords + (0x278-0x26c)/4,
                   targetVelocity, sizeof(targetVelocity));
        } else {
            VectorSet(g_entities[target.slot].r.currentOrigin, 384,0,0);
        }
    }
    if (!G_Cod1ActorReserve(&ally, &allyLease, NULL, 0))
        return 0;
    cod1Sentients[testGrenadeShooter.sentientIndex].defaults.team = 1;
    cod1Sentients[testGrenadeTarget.sentientIndex].defaults.team = 2;
    cod1Sentients[allyLease.sentientIndex].defaults.team = scenario == 8 ? 2 : 1;
    if (scenario <= 1)
        VectorSet(g_entities[ally.slot].r.currentOrigin, 460,0,0);
    else if (scenario == 8)
        VectorSet(g_entities[ally.slot].r.currentOrigin, 384,0,0);
    else
        VectorSet(g_entities[ally.slot].r.currentOrigin, 384 + (scenario == 6 ? 24.5f : 25.0f),0,0);
    if (scenario != 2)
        cod1Sentients[testGrenadeShooter.sentientIndex].enemy = target;
    if (scenario == 5 || scenario == 10 || scenario == 11) {
        held = TestGrenadeEntity(MAX_CLIENTS+4);
        g_entities[held.slot].s.eType = ET_MISSILE;
    }

    CW_ResetRegistry();
    if (CW_AddFamily(TestGrenadeRead, "fraggrenade") != 0 ||
        CW_Number(CW_Get(0), "explosionRadius") != 512.0 ||
        !G_Cod1ActorSelectCWWeaponFields(NULL, 0))
        return 0;
    if (scenario == 12)
        CW_ResetRegistry();

    actor = cod1Actors + testGrenadeShooter.actorIndex;
    actor->nativeDataInitialized = 1;
    actor->nativeInteraction1170 = 7;
    actor->grenadePreparation.mode = COD1_ARC_MAX_TIME;
    VectorSet(actor->grenadePreparation.launch, -111,-111,-111);
    VectorSet(actor->grenadePreparation.offset, -222,-222,-222);
    VectorSet(actor->grenadePreparation.velocity, -333,-333,-333);
    actor->grenade1164 = held;
    actor->trainingFields.grenadeAmmo = scenario == 3 ? 0 : 4;
    actor->trainingFields.grenadeWeaponIndex = 1;

    if (scenario == 10 || scenario == 11) {
        VectorSet(launchBase,12,0,0);
        status = G_Cod1ActorGrenadeRecompute(&shooter, launchBase, offset, COD1_ARC_MIN_ENERGY,
                                             scenario == 11, &solution);
        VectorCopy(solution.velocity, result);
    } else {
        status = G_Cod1ActorGrenadeCheck(&shooter, offset, COD1_ARC_MIN_ENERGY, result);
    }

    /* Read current replacement allocation if the VM callback retired self. */
    actor = cod1Actors + testGrenadeShooter.actorIndex;
    readsScratch = scenario != 13;
    observe[0] = (float)status;
    observe[1] = (float)actor->nativeInteraction1170;
    observe[2] = (float)actor->trainingFields.grenadeAmmo;
    observe[3] = (float)actor->grenadePreparation.busy;
    observe[4] = readsScratch ? (float)actor->grenadePreparation.mode : -1;
    observe[5] = (float)solution.hasLaunch;
    observe[6] = (float)solution.hasVelocity;
    VectorCopy(result, observe + 7);
    VectorCopy(readsScratch ? actor->grenadePreparation.launch : vec3_origin, observe + 10);
    VectorCopy(readsScratch ? actor->grenadePreparation.offset : vec3_origin, observe + 13);
    VectorCopy(readsScratch ? actor->grenadePreparation.velocity : vec3_origin, observe + 16);
    return 1;
}
