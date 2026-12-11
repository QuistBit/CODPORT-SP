/* Native GAME factory witness, included after grenade_owner_fixture.inc. */
#include "../g_cod1_native_grenade.h"

void G_ExplodeMissile(gentity_t *entity);

static int factorySlot;
static int factoryCase, factoryReentry, factoryConsent, timerAtModel;
static GscEntityRef factoryOwner;
static cod1NativeGrenadeRequest_t factoryRequest;

static int FactoryCurrent(void *unused) {
    (void)unused;
    return factoryConsent;
}

__declspec(dllexport) void GrenadeFactoryControl(gentity_t *entity, int stage) {
    if (stage == 1) {
        if (g_entities[factoryOwner.slot].client)
            timerAtModel = g_clients[0].ps.grenadeTimeLeft;
        if (factoryCase == 11)
            CW_ResetRegistry();
        if (factoryCase == 13) {
            GscEntityRef nested = {0};
            factoryReentry = G_Cod1NativeGrenadeCreate(&factoryRequest, &nested, FactoryCurrent, NULL);
        }
        return;
    }
    if (!entity)
        return;

    if (stage == 0) {
        entity->r.linked = qfalse;
        return;
    }
    if (factoryCase != 17)
        entity->r.linked = qtrue;
    if (factoryCase == 12) {
        int slot = entity->s.number;
        TestGrenadeEntity(slot);
        g_entities[slot].health = 321;
        g_entities[slot].classname = "factory-replacement";
    } else if (factoryCase == 15 || factoryCase == 25) {
        factoryConsent = 0;
    } else if (factoryCase == 16) {
        level.time += 50;
    } else if (factoryCase == 24) {
        ++g_clients[0].ps.persistant[PERS_SPAWN_COUNT];
        g_clients[0].ps.grenadeTimeLeft = 912;
    }
}

__declspec(dllexport) int GrenadeFactoryProbe(int scenario, const char *weapon, int bytes, float *observe) {
    GscEntityRef target, ally;
    cod1ActorLease_t targetLease, allyLease;
    cod1ActorRecord_t *actor = NULL;
    GscEntityRef result = {0};
    gentity_t *owner, *missile;
    int slot, beforeGeneration, status, active;
    uint32_t nextDraw;
    const int useActor = scenario == 6 || scenario == 7 || scenario == 8 || scenario == 9 ||
        (scenario >= 18 && scenario <= 20);
    const int useClient = scenario == 2 || scenario == 3 || scenario == 24 || scenario == 25;

    if (!weapon || bytes <= 0 || !observe)
        return 0;
    testGrenadeWeapon = weapon;
    testGrenadeWeaponBytes = bytes;
    factoryCase = scenario;
    factoryConsent = scenario != 14;
    factoryReentry = -1;
    timerAtModel = -1;
    factorySlot = scenario == 23 ? MAX_CLIENTS+4 : MAX_CLIENTS;
    ++cod1EntityEpoch;
    cod1EntityReady = cod1EntityActive = 1;
    ActorPoolReset();
    memset(g_entities, 0, sizeof(g_entities));
    memset(g_clients, 0, sizeof(g_clients));
    memset(&level, 0, sizeof(level));
    level.gentities = g_entities;
    level.clients = g_clients;
    level.maxclients = 1;
    level.num_entities = MAX_CLIENTS+4;
    level.time = 550;
    g_gametype.integer = GT_SINGLE_PLAYER;
    g_gravity.value = 800;
    G_Cod1GrenadeFixtureMarkMap();
    G_Cod1RngOwnerBegin(0);
    if (!G_Cod1RngOwnerReady())
        return 0;

    factoryOwner = TestGrenadeEntity(useClient ? 0 : MAX_CLIENTS+1);
    owner = g_entities + factoryOwner.slot;
    owner->health = scenario == 18 ? 0 : 100;
    if (useClient) {
        owner->client = g_clients;
        g_clients[0].pers.connected = CON_CONNECTED;
        g_clients[0].ps.grenadeTimeLeft = scenario == 3 ? 0 : 1351;
    }
    CW_ResetRegistry();
    if (CW_AddFamily(TestGrenadeRead, "fraggrenade") != 0 ||
        !G_Cod1ActorSelectCWWeaponFields(NULL, 0))
        return 0;
    memset(&factoryRequest, 0, sizeof(factoryRequest));
    factoryRequest.owner = factoryOwner;
    factoryRequest.definition = 0;
    factoryRequest.revision = CW_RegistryRevision();
    factoryRequest.resourceHash = CW_Get(0)->hash;
    factoryRequest.fuseMsec = scenario == 1 ? 0 : scenario == 2 || scenario == 3 ? 2100 :
        scenario == 4 ? 2900 : 775;
    VectorSet(factoryRequest.origin, 14.25f, -3.5f, 72.125f);
    VectorSet(factoryRequest.velocity, 0, 0, scenario == 9 ? -315.625f : 483.125f);

    if (scenario == 10)
        --factoryRequest.revision;
    if (scenario == 23) {
        for (slot = MAX_CLIENTS; slot < level.num_entities; ++slot)
            if (!g_entities[slot].inuse)
                TestGrenadeEntity(slot);
    }

    if (useActor) {
        if (!G_Cod1ActorReserve(&factoryOwner, &testGrenadeShooter, NULL, 0))
            return 0;
        actor = cod1Actors + testGrenadeShooter.actorIndex;
        actor->nativeDataInitialized = 1;
        actor->nativeInteraction1170 = scenario != 19;
        actor->grenadePreparation.mode = COD1_ARC_MIN_ENERGY;
        actor->trainingFields.grenadeAmmo = scenario == 8 ? 0 : 4;
        actor->trainingFields.grenadeWeaponIndex = 1;
        cod1Sentients[testGrenadeShooter.sentientIndex].defaults.team = 1;
        VectorCopy(factoryRequest.origin, actor->grenadePreparation.launch);
        VectorCopy(factoryRequest.velocity, actor->grenadePreparation.velocity);
        if (scenario == 7) {
            const vec3_t velocity = {12,-6,8};
            target = TestGrenadeEntity(MAX_CLIENTS+2);
            ally = TestGrenadeEntity(MAX_CLIENTS+3);
            if (!G_Cod1ActorReserve(&target, &targetLease, NULL, 0) ||
                !G_Cod1ActorReserve(&ally, &allyLease, NULL, 0))
                return 0;
            cod1Sentients[testGrenadeShooter.sentientIndex].enemy = target;
            cod1Sentients[targetLease.sentientIndex].defaults.team = 2;
            cod1Sentients[allyLease.sentientIndex].defaults.team = 1;
            cod1Actors[targetLease.actorIndex].nativeDataInitialized = 1;
            VectorSet(g_entities[target.slot].r.currentOrigin, 384,6,-8);
            VectorSet(g_entities[ally.slot].r.currentOrigin, 460,0,0);
            memcpy(cod1Actors[targetLease.actorIndex].defaults.lifeWords + (0x278-0x26c)/4,
                velocity, sizeof(velocity));
        }
        if (scenario == 20) {
            actor->grenade1164 = TestGrenadeEntity(MAX_CLIENTS+2);
            g_entities[actor->grenade1164.slot].s.eType = ET_MISSILE;
        }
    }

    beforeGeneration = cod1EntityGeneration[factorySlot];
    memset(observe, 0, 40 * sizeof(float));
    result.slot = 1999;
    status = useActor ? G_Cod1ActorGrenadeThrowNew(&factoryOwner, &result) :
        G_Cod1NativeGrenadeCreate(&factoryRequest, &result, FactoryCurrent, NULL);
    missile = g_entities + factorySlot;
    active = G_Cod1EntitySameAllocation(&result);
    observe[0] = (float)status;
    observe[1] = (float)active;
    observe[2] = (float)(cod1EntityGeneration[factorySlot] - beforeGeneration);
    observe[3] = (float)result.slot;
    observe[4] = (float)missile->inuse;
    observe[5] = (float)missile->health;
    observe[6] = (float)factoryReentry;
    observe[7] = useClient ? (float)g_clients[0].ps.grenadeTimeLeft : -1;
    observe[8] = actor ? (float)actor->trainingFields.grenadeAmmo : -1;
    observe[9] = actor ? (float)actor->nativeInteraction1170 : -1;
    observe[10] = actor ? (float)actor->grenadePreparation.busy : -1;
    observe[11] = actor ? (float)(actor->grenade1164.epoch != 0) : -1;
    if (active) {
        observe[12] = (float)missile->nextthink;
        observe[13] = (float)missile->s.modelindex;
        observe[14] = (float)missile->damage;
        observe[15] = (float)missile->splashDamage;
        observe[16] = (float)missile->cod1ExplosionOuterDamage;
        observe[17] = missile->splashRadius;
        observe[18] = (float)(missile->clipmask == 0x0280e091);
        observe[19] = (float)(missile->s.eType == ET_MISSILE && missile->think == G_ExplodeMissile &&
            missile->s.eFlags == (EF_BOUNCE | EF_BOUNCE_HALF) &&
            missile->r.svFlags == (SVF_USE_CURRENT_ORIGIN | SVF_BROADCAST) &&
            missile->methodOfDeath == MOD_GRENADE && missile->splashMethodOfDeath == MOD_GRENADE_SPLASH);
        observe[20] = (float)(missile->r.ownerNum == (int)factoryOwner.slot && missile->parent == owner);
        observe[21] = (float)(missile->s.weapon == WP_GRENADE_PINEAPPLE);
        observe[22] = (float)missile->s.pos.trTime;
        observe[23] = (float)missile->s.apos.trTime;
        observe[24] = (float)(missile->s.pos.trType == TR_GRAVITY && missile->s.apos.trType == TR_LINEAR);
        observe[25] = (float)(VectorCompare(missile->r.currentOrigin, missile->s.pos.trBase) &&
            VectorCompare(missile->r.currentAngles, missile->s.apos.trBase));
        VectorCopy(missile->s.pos.trBase, observe + 26);
        VectorCopy(missile->s.pos.trDelta, observe + 29);
        VectorCopy(missile->s.apos.trBase, observe + 32);
        VectorCopy(missile->s.apos.trDelta, observe + 35);
    }
    if (!G_Cod1RngDraw15(&nextDraw))
        return 0;
    observe[38] = (float)nextDraw;
    observe[39] = (float)timerAtModel;
    return 1;
}
