/* Complete production cache/group helpers over controlled decoded resources.
 * Real GAME records and lease checks come from the retained Eye fixture.
 * This numerical/cache component has no external callback. The surrounding
 * resource, reentry and actor-provider authority remains a separate boundary. */
#define main ActorFloatFixtureMain
#include "actor_float_query_test.c"
#undef main
#include "actor_eye_layout.inc"
#include "actor_bone_lease.inc"
#include "../../src/game/gsc_host/g_cod1_actor_tag_matrix584.h"
#include "../../src/game/gsc_host/g_cod1_actor_dobj_bones.h"
#include "../../src/qcommon/cod1_actor_look_tree14.h"

enum { BONE_ROWS = 55, BONE_CLIPS = 84 };
static c1at14Resource_t boneAssembly;
static c1ad14Resource_t boneResource;
static c1aw14Skeleton_t boneRaw;
static c1ab14Clip_t boneClips[BONE_CLIPS];
static c1ar14Root_t boneRoots[42];
static uint16_t boneTimes[BONE_CLIPS][BONE_ROWS][2];
static float boneTranslations[BONE_CLIPS][BONE_ROWS][2][3];
static uint64_t cod1GenericLookRevision, cod1TurretAnimationReceipt, cod1TurretBankEpoch;
static c1aut14Bank_t cod1GenericUnmountedBank;
static c1ab14Clip_t *cod1TurretBodies[2][21];
static C1GANotifyState boneNotify[2];
static cod1ActorLease_t boneLeases[2];
static float boneWeights[98], bonePhases[2][21];
static GscEntityRef boneGun;
static uint64_t boneGunTree, boneTopology;
static const float boneOrigin[3] = { -512, 43.5f, 128 }, boneAngles[3] = { 15, 117.625f, -36 };
static unsigned boneCases;
typedef struct {
    uint64_t queries, cacheLookups, resets, plans, plannedRows, samples, sampledRows, builds, builtRows;
} BoneCounters;
static BoneCounters boneCounts;
#ifdef ACTOR_FLOAT_QUERY_TIMING
#define BONECOUNT(field, amount) ((void)0)
#else
#define BONECOUNT(field, amount) (boneCounts.field += (uint64_t)(amount))
#endif

static c1DObjBones_t *ObservedBoneOwner(unsigned index, const c1ad14Resource_t *resource,
                                      const C1ActorBoneKey *key) {
    uint64_t before = cod1ActorServerBones[index].bones.generation;
    c1DObjBones_t *result;
    BONECOUNT(cacheLookups, 1); result = ActorServerBonesFor(index, resource, key);
    if (result && result->generation != before) BONECOUNT(resets, 1);
    return result;
}
static int ObservedBonePlan(const c1DObjBones_t *owner, unsigned bone, c1DObjBonePlan_t *plan) {
    int ok = C1DObjPlanBone(owner, bone, plan);
    BONECOUNT(plans, 1); if (ok) BONECOUNT(plannedRows, plan->count); return ok;
}
static int ObservedBoneSample(const c1ast14Bank_t *bank, const c1ast14Node_t *nodes,
    unsigned n, const unsigned char lane[128], unsigned count, c1ab14Accumulator_t *out, unsigned capacity) {
    BONECOUNT(samples, 1); BONECOUNT(sampledRows, count);
    return C1AST14_SampleBones(bank, nodes, n, lane, count, out, capacity);
}
static int ObservedBoneBuild(c1DObjBones_t *owner, const c1DObjBonePlan_t *plan,
                             const c1ab14Accumulator_t *compact) {
    BONECOUNT(builds, 1); BONECOUNT(builtRows, plan->count); return C1DObjBuildBones(owner, plan, compact);
}
#define malloc QueryMalloc
#define ActorServerBonesFor ObservedBoneOwner
#define C1DObjPlanBone ObservedBonePlan
#define C1AST14_SampleBones ObservedBoneSample
#define C1DObjBuildBones ObservedBoneBuild
#define memcpy QueryCopy
#include "../../src/game/gsc_host/g_cod1_actor_group_bones.inc"
#undef memcpy
#undef C1DObjBuildBones
#undef C1AST14_SampleBones
#undef C1DObjPlanBone
#undef ActorServerBonesFor
#undef malloc

static C1GroupTagBinding *boneBindings[3];

static void BoneResources(void) {
    c1dtModelInput_t input;
    unsigned i, j, k, key;
    memset(&boneAssembly, 0, sizeof(boneAssembly)); memset(&boneRaw, 0, sizeof(boneRaw));
    boneAssembly.count = 1;
    strcpy(boneAssembly.part[0].modelName, "synthetic_bone_model");
    strcpy(boneAssembly.part[0].partsName, "synthetic_bone_parts");
    boneAssembly.part[0].skeleton.boneCount = BONE_ROWS;
    boneAssembly.part[0].skeleton.rootCount = 1;
    for (i = 0; i < BONE_ROWS; ++i) {
        sprintf(boneAssembly.part[0].skeleton.boneName[i], "bone_%02u", i);
        boneAssembly.part[0].skeleton.parent[i] = i ? (int)((i - 1) / 2) : -1;
        for (k = 0; k < 3; ++k) boneAssembly.part[0].skeleton.local[i].p[k] = (float)((int)i - 2 * (int)k) * .03125f;
        boneRaw.bindQ[i][3] = 1;
    }
    boneRaw.magic = C1AW14_MAGIC; boneRaw.source = boneAssembly.part[0].skeleton;
    boneResource.assembly = &boneAssembly; boneResource.raw[0] = &boneRaw;
    input.resource = &boneAssembly.part[0]; input.tagName = "";
    CHECK(C1DT_Build(&input, 1, &boneAssembly.topology) == C1DT_OK);
    memset(&cod1GenericUnmountedBank, 0, sizeof(cod1GenericUnmountedBank));
    for (i = 0; i < BONE_CLIPS; ++i) {
        c1ab14Clip_t *clip = boneClips + i;
        unsigned intervals = i < 2 ? 25 : i < 42 ? 0 : i < 63 ? 0 : 5;
        unsigned flags = i < 2 || i >= 63 ? 3 : i >= 42 || i == 23 || i == 41 ? 2 : 0;
        memset(clip, 0, sizeof(*clip));
        clip->magic = C1AB14_MAGIC; clip->bones = BONE_ROWS; clip->flags = flags; clip->fps = 30;
        clip->frames = intervals ? intervals : 1; clip->intervals = intervals; clip->serializedFrames = intervals + 1;
        for (j = 0; j < BONE_ROWS; ++j) {
            c1ab14Bone_t *track = clip->bone + j;
            strcpy(track->name, boneAssembly.part[0].skeleton.boneName[j]);
            track->simple = 1; track->nt = intervals ? 2 : 1;
            track->ti = boneTimes[i][j]; track->t = boneTranslations[i][j];
            track->ti[0] = 0; track->ti[1] = (uint16_t)intervals;
            for (key = 0; key < 2; ++key) for (k = 0; k < 3; ++k)
                track->t[key][k] = (float)((int)i + 3 * (int)j - 7 * (int)k + 9 * (int)key) * .00390625f;
        }
        if (i < 42) {
            c1ar14Root_t *root = boneRoots + i;
            memset(root, 0, sizeof(*root)); root->magic = C1AR14_MAGIC;
            root->frames = clip->frames; root->intervals = intervals; root->bones = BONE_ROWS;
            root->flags = flags; root->fps = 30;
            if (i < 2) { cod1GenericUnmountedBank.root[i] = root; cod1GenericUnmountedBank.body[i] = clip; }
            else { cod1GenericUnmountedBank.look.root[i - 2] = root; cod1GenericUnmountedBank.look.body[i - 2] = clip; }
        } else cod1TurretBodies[(i - 42) / 21][20 - ((i - 42) % 21)] = clip;
    }
    CHECK(C1AUT14_Ready(&cod1GenericUnmountedBank));
}
static void BoneCleanup(void) {
    unsigned i;
    for (i = 0; i < 3; ++i) { QueryFree(boneBindings[i]); boneBindings[i] = NULL; }
    CHECK(!counts.live);
}
static void BoneWorld(void) {
    unsigned i;
    BoneCleanup(); Setup(2, 0, R243_ACTOR_FLOAT_PATH);
    memset(cod1ActorServerBones, 0, sizeof(cod1ActorServerBones));
    memset(cod1GroupTagInputs, 0, sizeof(cod1GroupTagInputs));
    memset(cod1GenericActors, 0, sizeof(cod1GenericActors)); memset(boneNotify, 0, sizeof(boneNotify));
    for (i = 0; i < 2; ++i) {
        CHECK(ActorGoalLease(&cod1Actors[i].owner, boneLeases + i));
        cod1GenericActors[i].used = 1; cod1GenericActors[i].notify = boneNotify + i;
        boneNotify[i].ownerIdentity = 100 + i;
    }
    cod1GenericLookRevision = 1; cod1TurretAnimationReceipt = 17; cod1TurretBankEpoch = 3;
    boneGun = boneLeases[1].entity; boneGunTree = 11; boneTopology = 101;
}
static void BoneInputs(unsigned provider) {
    unsigned i, g;
    memset(boneWeights, 0, sizeof(boneWeights)); memset(bonePhases, 0, sizeof(bonePhases));
    if (provider == C1BONE_UNMOUNTED) {
        for (i = 0; i < C1AUT14_NODES; ++i) {
            int leaf = c1aut14Definitions[i].leaf;
            boneWeights[i] = leaf < 0 ? 1 : leaf < 2 ? .3f : leaf == 4 ? .5f : 0;
        }
        bonePhases[0][0] = .25f; bonePhases[0][1] = .75f;
    } else {
        for (i = 0; i < C1ALT14_NODES; ++i) {
            int leaf = c1alt14Definitions[i].leaf;
            boneWeights[i] = leaf < 0 ? 1 : leaf < 42 && leaf % 21 == 8 ? .8f : leaf == 44 ? .3f : 0;
        }
        for (g = 0; g < 2; ++g) for (i = 0; i < 21; ++i) bonePhases[g][i] = (float)(i + 2 * g) * .023f;
    }
}
static int BoneQuery(const cod1ActorLease_t *lease, unsigned provider, unsigned bone,
                     const float position[3], const float angles[3], float out[16]) {
    BONECOUNT(queries, 1);
    return ActorGroupQueryBones(lease, boneTopology, &boneResource,
        boneBindings + provider - C1BONE_UNMOUNTED, provider, &cod1GenericUnmountedBank.look,
        boneWeights, bonePhases, provider == C1BONE_MOUNTED_GENERIC ? &boneGun : NULL,
        provider == C1BONE_MOUNTED_GENERIC ? boneGunTree : 0, bone, position, angles, out);
}
static int BoneGuardedQuery(const cod1ActorLease_t *lease, unsigned provider, float out[16]) {
    return ActorLeaseValid(lease) && BoneQuery(lease, provider, 54, boneOrigin, boneAngles, out);
}
static void BoneDense(unsigned provider, c1aw14Pose_t *pose) {
    c1ast14Node_t nodes[C1ALT14_NODES]; c1ab14Accumulator_t all[128]; unsigned count;
    const c1ast14Bank_t *bank = ActorGroupTagBank(boneBindings + provider - C1BONE_UNMOUNTED,
        &boneResource, provider, &cod1GenericUnmountedBank.look);
    CHECK(bank);
    if (provider == C1BONE_UNMOUNTED) { CHECK(C1AUT14_Nodes(boneWeights, bonePhases, nodes)); count = C1AUT14_NODES; }
    else { CHECK(C1ALT14_Nodes(boneWeights, bonePhases, nodes)); count = C1ALT14_NODES; }
    CHECK(C1AST14_Sample(bank, nodes, count, all, 128));
    CHECK(C1AD14_Build(&boneResource, all, BONE_ROWS, pose));
}
static void BoneCompare(unsigned provider, unsigned bone, const float position[3]) {
    c1aw14Pose_t dense; float want[16], got[16];
    BoneDense(provider, &dense); CHECK(BoneQuery(boneLeases, provider, bone, position, boneAngles, got));
    CHECK(C1AW584_TagMatrix(&dense, position, boneAngles, bone, want));
    CHECK(!memcmp(want, got, sizeof(got)));
    CHECK(!memcmp(cod1ActorServerBones[0].bones.pose.matrix[bone], dense.matrix[bone], 64)); ++boneCases;
}
static void BoneGroupCases(void) {
    unsigned provider, i, group; uint64_t serial; float out[16], position[3] = { 5, 6, 7 };
    c1DObjBonePlan_t plan;
    for (provider = C1BONE_UNMOUNTED; provider <= C1BONE_MOUNTED_GENERIC; ++provider) {
        BoneWorld(); BoneInputs(provider); BoneCompare(provider, 54, boneOrigin);
        CHECK(C1DObjPlanBone(&cod1ActorServerBones[0].bones, 54, &plan) && !plan.count);
        CHECK(!C1DObjBoneReady(&cod1ActorServerBones[0].bones, 32));
        serial = cod1ActorServerBones[0].serial;
        BoneCompare(provider, 54, position); CHECK(serial == cod1ActorServerBones[0].serial);
        for (i = 0; i < BONE_ROWS; ++i) BoneCompare(provider, (i * 13 + 7) % BONE_ROWS, boneOrigin);
        CHECK(BoneQuery(boneLeases + 1, provider, 54, boneOrigin, boneAngles, out));
        CHECK(!C1DObjBoneReady(&cod1ActorServerBones[1].bones, 32));
        for (group = 0; group < (provider == C1BONE_UNMOUNTED ? 1u : 2u); ++group) {
            if (provider == C1BONE_UNMOUNTED) bonePhases[0][0] = .875f;
            else for (i = 0; i < 21; ++i) bonePhases[group][i] = .875f;
            BoneCompare(provider, 54, boneOrigin); CHECK(cod1ActorServerBones[0].serial > serial);
            serial = cod1ActorServerBones[0].serial;
        }
        boneWeights[1] *= .5f; BoneCompare(provider, 54, boneOrigin);
        CHECK(cod1ActorServerBones[0].serial > serial); serial = cod1ActorServerBones[0].serial;
        ++cod1GenericLookRevision; BoneCompare(provider, 54, boneOrigin);
        CHECK(cod1ActorServerBones[0].serial > serial); serial = cod1ActorServerBones[0].serial;
        if (provider != C1BONE_UNMOUNTED) {
            ++cod1TurretAnimationReceipt; BoneCompare(provider, 54, boneOrigin);
            CHECK(cod1ActorServerBones[0].serial > serial); serial = cod1ActorServerBones[0].serial;
            ++cod1TurretBankEpoch; BoneCompare(provider, 54, boneOrigin);
            CHECK(cod1ActorServerBones[0].serial > serial); serial = cod1ActorServerBones[0].serial;
        }
        if (provider == C1BONE_MOUNTED_GENERIC) {
            ++boneGun.generation; BoneCompare(provider, 54, boneOrigin);
            CHECK(cod1ActorServerBones[0].serial > serial); serial = cod1ActorServerBones[0].serial;
            ++boneGunTree; BoneCompare(provider, 54, boneOrigin);
            CHECK(cod1ActorServerBones[0].serial > serial); serial = cod1ActorServerBones[0].serial;
        }
        ++boneTopology; BoneCompare(provider, 54, boneOrigin);
        CHECK(cod1ActorServerBones[0].serial > serial); serial = cod1ActorServerBones[0].serial;
        ++boneNotify[0].ownerIdentity; BoneCompare(provider, 54, boneOrigin);
        CHECK(cod1ActorServerBones[0].serial > serial);
        CHECK(ActorGroupTagPrivate(cod1GroupTagInputs, sizeof(cod1GroupTagInputs)));
        ActorGroupBonesForget(provider, provider);
        CHECK(!cod1ActorServerBones[0].bones.resource && !cod1ActorServerBones[1].bones.resource);
    }
}

static void BoneKeyCases(void) {
    static const size_t fields[] = { offsetof(C1ActorBoneKey, epoch), offsetof(C1ActorBoneKey, treeOwner),
        offsetof(C1ActorBoneKey, topology), offsetof(C1ActorBoneKey, pose), offsetof(C1ActorBoneKey, face),
        offsetof(C1ActorBoneKey, scripted), offsetof(C1ActorBoneKey, source), offsetof(C1ActorBoneKey, jumper),
        offsetof(C1ActorBoneKey, look) };
    C1ActorBoneKey key, changed; c1DObjBones_t *owner; c1DObjBonePlan_t stale;
    c1ab14Accumulator_t channels[128] = { 0 }; c1ad14Resource_t alias = boneResource;
    unsigned i; uint64_t serial;
    for (i = 0; i < 17; ++i) {
        BoneWorld(); memset(&key, 0, sizeof(key)); key.epoch = 77; key.pose = 1;
        key.entityGeneration = 1; key.provider = C1BONE_UNMOUNTED;
        owner = ActorServerBonesFor(0, &boneResource, &key); CHECK(owner);
        CHECK(C1DObjPlanBone(owner, 54, &stale) && C1DObjBuildBones(owner, &stale, channels));
        CHECK(C1DObjPlanBone(owner, 32, &stale)); serial = owner->generation; changed = key;
        if (i < 9) { uint64_t value; memcpy(&value, (char *)&changed + fields[i], 8); ++value; memcpy((char *)&changed + fields[i], &value, 8); }
        else if (i == 9) ++changed.entityGeneration;
        else if (i == 10) ++changed.provider;
        else { uint32_t negativeZero = UINT32_C(0x80000000); memcpy(changed.controller + i - 11, &negativeZero, 4); }
        CHECK(ActorServerBonesFor(0, &boneResource, &changed) == owner && owner->generation == serial + 1);
        CHECK(!C1DObjBoneReady(owner, 54) && !C1DObjBuildBones(owner, &stale, channels)); ++boneCases;
    }
    BoneWorld(); memset(&key, 0, sizeof(key)); key.epoch = 77;
    owner = ActorServerBonesFor(0, &boneResource, &key); CHECK(owner); serial = owner->generation;
    CHECK(ActorServerBonesFor(0, &alias, &key) == owner && owner->generation == serial + 1);
    CHECK(C1DObjPlanBone(owner, 54, &stale)); ActorFaceBonesRetire(0);
    CHECK(!owner->resource && !C1DObjBuildBones(owner, &stale, channels));
    CHECK(ActorServerBonesFor(0, &boneResource, &key) == owner);
    cod1ActorServerBones[0].serial = UINT64_MAX; ++key.pose;
    CHECK(!ActorServerBonesFor(0, &boneResource, &key));
    cod1ActorServerBones[0].serial = 1; owner->revision = UINT64_MAX;
    CHECK(!ActorServerBonesFor(0, &boneResource, &key)); ++boneCases;
}

static void BoneLeaseCases(void) {
    cod1ActorLease_t stale; c1DObjBonePlan_t oldPlan; c1ab14Accumulator_t channels[128] = { 0 };
    float out[16], before[16]; uint64_t generation; unsigned slot;
    BoneWorld(); BoneInputs(C1BONE_UNMOUNTED); stale = boneLeases[0]; slot = stale.entity.slot;
    CHECK(BoneGuardedQuery(&stale, C1BONE_UNMOUNTED, out));
    CHECK(C1DObjPlanBone(&cod1ActorServerBones[0].bones, 32, &oldPlan));
    generation = cod1ActorServerBones[0].bones.generation;
    memset(out, 0x7d, sizeof(out)); memcpy(before, out, sizeof(out)); g_entities[slot].inuse = qfalse;
    CHECK(!ActorLeaseValid(&stale) && !BoneGuardedQuery(&stale, C1BONE_UNMOUNTED, out));
    CHECK(!memcmp(out, before, sizeof(out)) && generation == cod1ActorServerBones[0].bones.generation);
    g_entities[slot].inuse = qtrue; ++cod1EntityGeneration[slot]; ++cod1ActorSerial;
    ++cod1Actors[0].owner.generation; ++cod1Actors[0].serial;
    ++cod1Sentients[0].owner.generation; ++cod1Sentients[0].serial;
    CHECK(!ActorLeaseValid(&stale) && ActorGoalLease(&cod1Actors[0].owner, boneLeases));
    CHECK(BoneGuardedQuery(boneLeases, C1BONE_UNMOUNTED, out));
    CHECK(cod1ActorServerBones[0].bones.generation > generation);
    CHECK(!C1DObjBuildBones(&cod1ActorServerBones[0].bones, &oldPlan, channels));
    stale = boneLeases[0]; ++cod1EntityEpoch;
    cod1Actors[0].owner.epoch = cod1Sentients[0].owner.epoch = cod1EntityEpoch;
    CHECK(!ActorLeaseValid(&stale) && ActorGoalLease(&cod1Actors[0].owner, boneLeases));
    CHECK(BoneGuardedQuery(boneLeases, C1BONE_UNMOUNTED, out));
    stale = boneLeases[0]; ++cod1Actors[0].serial; ++cod1Sentients[0].serial;
    CHECK(!ActorLeaseValid(&stale) && ActorGoalLease(&cod1Actors[0].owner, boneLeases));
    CHECK(BoneGuardedQuery(boneLeases, C1BONE_UNMOUNTED, out)); boneCases += 4;
}

static void BoneFailureCases(void) {
    float out[16], before[16]; uint32_t nan = UINT32_C(0x7fc00000); uint16_t last;
    BoneWorld(); BoneInputs(C1BONE_UNMOUNTED); memset(out, 0x6d, sizeof(out)); memcpy(before, out, sizeof(out));
    failAllocation = 1;
    CHECK(!BoneQuery(boneLeases, C1BONE_UNMOUNTED, 54, boneOrigin, boneAngles, out));
    CHECK(!boneBindings[0] && !cod1GroupTagInputs[0].revision && !memcmp(out, before, sizeof(out)));
    BoneCompare(C1BONE_UNMOUNTED, 54, boneOrigin);
    ++cod1GenericLookRevision; last = boneTimes[0][0][1]; boneTimes[0][0][1] = 0;
    CHECK(!BoneQuery(boneLeases, C1BONE_UNMOUNTED, 54, boneOrigin, boneAngles, out));
    CHECK(!memcmp(out, before, sizeof(out))); boneTimes[0][0][1] = last;
    BoneCompare(C1BONE_UNMOUNTED, 54, boneOrigin);
    memcpy(bonePhases[0], &nan, 4);
    CHECK(!BoneQuery(boneLeases, C1BONE_UNMOUNTED, 54, boneOrigin, boneAngles, out));
    CHECK(!memcmp(out, before, sizeof(out))); BoneInputs(C1BONE_UNMOUNTED);
    BoneCompare(C1BONE_UNMOUNTED, 54, boneOrigin);
    cod1GroupTagInputs[0].revision = UINT64_MAX; bonePhases[0][0] = .625f;
    CHECK(!BoneQuery(boneLeases, C1BONE_UNMOUNTED, 54, boneOrigin, boneAngles, out));
    CHECK(!memcmp(out, before, sizeof(out))); boneCases += 4;
    BoneWorld(); BoneInputs(C1BONE_UNMOUNTED); cod1GenericActors[0].used = 0;
    CHECK(!BoneQuery(boneLeases, C1BONE_UNMOUNTED, 54, boneOrigin, boneAngles, out));
    cod1GenericActors[0].used = 1; cod1GenericActors[0].notify = NULL;
    CHECK(!BoneQuery(boneLeases, C1BONE_UNMOUNTED, 54, boneOrigin, boneAngles, out));
    CHECK(!memcmp(out, before, sizeof(out))); boneCases += 2;
}

static void BoneWarmRefusal(unsigned provider, unsigned bone, const float position[3], const float angles[3]) {
    c1DObjBones_t beforeCache = cod1ActorServerBones[0].bones;
    float out[16], before[16];
    memset(out, 0x6d, sizeof(out)); memcpy(before, out, sizeof(out));
    CHECK(!BoneQuery(boneLeases, provider, bone, position, angles, out));
    CHECK(!memcmp(out, before, sizeof(out)));
    CHECK(!memcmp(&cod1ActorServerBones[0].bones, &beforeCache, sizeof(beforeCache))); ++boneCases;
}
static void BonePlacedResult(unsigned provider, unsigned bone, const c1aw14Pose_t *dense,
                             const float position[3], const float angles[3]) {
    float expected[16], actual[16];
    CHECK(C1AW584_TagMatrix(dense, position, angles, bone, expected));
    CHECK(BoneQuery(boneLeases, provider, bone, position, angles, actual));
    CHECK(!memcmp(expected, actual, sizeof(actual))); ++boneCases;
}
#if defined(_MSC_VER) && defined(_M_IX86)
static void BoneWarmFP(unsigned provider) {
    unsigned kind; uint32_t mx, hostileMX, afterMX, snan = UINT32_C(0x7f800001);
    unsigned short cw, hostileCW, afterCW, status, afterStatus;
    unsigned char callerX87[108];
    float position[3], out[16], before[16]; int accepted;
    for (kind = 0; kind < 2; ++kind) {
        memcpy(position, boneOrigin, sizeof(position));
        if (!kind) memcpy(position, &snan, sizeof(snan));
        memset(out, 0x6d, sizeof(out)); memcpy(before, out, sizeof(out));
        __asm fnstcw cw
        __asm stmxcsr mx
        hostileCW = (unsigned short)(cw | 0x0c3fu);
        hostileMX = (mx & ~UINT32_C(0x3f)) | UINT32_C(0xe044);
        __asm fnsave callerX87
        __asm fldcw hostileCW
        __asm ldmxcsr hostileMX
        __asm fnstsw status
        accepted = BoneQuery(boneLeases, provider, 54, position, boneAngles, out);
        __asm fnstsw afterStatus
        __asm fnstcw afterCW
        __asm stmxcsr afterMX
        __asm ldmxcsr mx
        __asm frstor callerX87
        CHECK(accepted == (kind != 0));
        CHECK(afterCW == hostileCW && afterMX == hostileMX && (afterStatus & 0x3fu) == (status & 0x3fu));
        if (!kind) CHECK(!memcmp(out, before, sizeof(out)));
        ++boneCases;
    }
}
#endif
static void BoneWarmGuardCases(void) {
    static const uint32_t invalid[] = { UINT32_C(0x7fc00000), UINT32_C(0x7f800001),
        UINT32_C(0x7f800000), UINT32_C(0xff800000) };
    c1aw14Pose_t dense; c1DObjBones_t beforeCache;
    float position[16], angles[3], expected[16]; unsigned provider, kind, axis;
    for (provider = C1BONE_UNMOUNTED; provider <= C1BONE_MOUNTED_GENERIC; ++provider) {
        BoneWorld(); BoneInputs(provider); BoneCompare(provider, 54, boneOrigin); BoneDense(provider, &dense);
        BoneWarmRefusal(provider, BONE_ROWS, boneOrigin, boneAngles);
        BoneWarmRefusal(provider, UINT_MAX, boneOrigin, boneAngles);
        BoneWarmRefusal(provider, 54, NULL, boneAngles);
        BoneWarmRefusal(provider, 54, boneOrigin, NULL);
        beforeCache = cod1ActorServerBones[0].bones;
        CHECK(!BoneQuery(boneLeases, provider, 54, boneOrigin, boneAngles, NULL));
        CHECK(!memcmp(&beforeCache, &cod1ActorServerBones[0].bones, sizeof(beforeCache))); ++boneCases;
        for (axis = 0; axis < 3; ++axis) for (kind = 0; kind < sizeof(invalid) / sizeof(invalid[0]); ++kind) {
            memcpy(position, boneOrigin, 12); memcpy(position + axis, invalid + kind, 4);
            BoneWarmRefusal(provider, 54, position, boneAngles);
            memcpy(angles, boneAngles, 12); memcpy(angles + axis, invalid + kind, 4);
            BoneWarmRefusal(provider, 54, boneOrigin, angles);
        }
        for (axis = 0; axis < 3; ++axis) {
            uint32_t beyond = UINT32_C(0x45610001), edge = UINT32_C(0x45610000);
            memcpy(angles, boneAngles, 12); memcpy(angles + axis, &beyond, 4);
            BoneWarmRefusal(provider, 54, boneOrigin, angles);
            beyond |= UINT32_C(0x80000000); memcpy(angles + axis, &beyond, 4);
            BoneWarmRefusal(provider, 54, boneOrigin, angles);
            memcpy(angles + axis, &edge, 4); BonePlacedResult(provider, 54, &dense, boneOrigin, angles);
            edge |= UINT32_C(0x80000000); memcpy(angles + axis, &edge, 4);
            BonePlacedResult(provider, 54, &dense, boneOrigin, angles);
        }
        { const uint32_t placement[3] = { UINT32_C(0x80000000), UINT32_C(0x00000001), UINT32_C(0x7f7fffff) };
          memcpy(position, placement, 12); BonePlacedResult(provider, 54, &dense, position, boneAngles); }
        beforeCache = cod1ActorServerBones[0].bones;
        CHECK(!BoneQuery(boneLeases, provider, 54, boneOrigin, boneAngles,
                         (float *)&cod1ActorServerBones[0].bones));
        CHECK(!memcmp(&beforeCache, &cod1ActorServerBones[0].bones, sizeof(beforeCache))); ++boneCases;
        CHECK(!BoneQuery(boneLeases, provider, 54, boneOrigin, boneAngles,
                         cod1ActorServerBones[0].bones.pose.matrix[54]));
        CHECK(!memcmp(&beforeCache, &cod1ActorServerBones[0].bones, sizeof(beforeCache))); ++boneCases;
        memcpy(position, boneOrigin, 12);
        CHECK(C1AW584_TagMatrix(&dense, position, boneAngles, 54, expected));
        CHECK(BoneQuery(boneLeases, provider, 54, position, boneAngles, position));
        CHECK(!memcmp(position, expected, sizeof(expected))); ++boneCases;
        BonePlacedResult(provider, 32, &dense, boneOrigin, boneAngles);
        BonePlacedResult(provider, 54, &dense, boneOrigin, boneAngles);
#if defined(_MSC_VER) && defined(_M_IX86)
        BoneWarmFP(provider);
#endif
        cod1ActorServerBones[0].serial = UINT64_MAX;
        BonePlacedResult(provider, 54, &dense, boneOrigin, boneAngles);
        cod1ActorServerBones[0].bones.revision = UINT64_MAX;
        BonePlacedResult(provider, 54, &dense, boneOrigin, boneAngles);
        ++boneTopology; BoneWarmRefusal(provider, 54, boneOrigin, boneAngles);
    }
}

static void BonePrintCounters(void) {
    printf("BONE_COUNTERS {\"queries\":%" PRIu64 ",\"cache_lookups\":%" PRIu64
           ",\"cache_resets\":%" PRIu64 ",\"plans\":%" PRIu64 ",\"planned_rows\":%" PRIu64
           ",\"samples\":%" PRIu64 ",\"sampled_rows\":%" PRIu64 ",\"builds\":%" PRIu64
           ",\"built_rows\":%" PRIu64 ",\"binding_allocations\":%" PRIu64 ",\"allocation_failures\":%" PRIu64
           ",\"group_input_memcpy_bytes\":%" PRIu64 ",\"live\":%" PRIu64 "}\n",
           boneCounts.queries, boneCounts.cacheLookups, boneCounts.resets, boneCounts.plans,
           boneCounts.plannedRows, boneCounts.samples, boneCounts.sampledRows, boneCounts.builds,
           boneCounts.builtRows, counts.allocations, counts.allocationFailures, counts.copyBytes, counts.live);
}
static int BoneBenchmark(int argc, char **argv) {
    unsigned iterations, provider, i, mode; float out[16]; c1aw14Pose_t dense; uint64_t checksum = 0; uint32_t word;
    if (argc != 5 || !(iterations = Positive(argv[2], 10000000))) return 2;
    if (!strcmp(argv[3], "unmounted")) provider = C1BONE_UNMOUNTED;
    else if (!strcmp(argv[3], "dismount")) provider = C1BONE_DISMOUNT;
    else if (!strcmp(argv[3], "mounted")) provider = C1BONE_MOUNTED_GENERIC;
    else return 2;
    if (!strcmp(argv[4], "warm")) mode = 0;
    else if (!strcmp(argv[4], "cold")) mode = 1;
    else if (!strcmp(argv[4], "dense")) mode = 2;
    else return 2;
    BoneWorld(); BoneInputs(provider); memset(&counts, 0, sizeof(counts)); memset(&boneCounts, 0, sizeof(boneCounts));
    for (i = 0; i < iterations; ++i) {
        if (mode == 1) bonePhases[0][provider == C1BONE_UNMOUNTED ? 0 : 8] = (i & 1u) ? .75f : .25f;
        if (mode == 2) { BoneDense(provider, &dense); CHECK(C1AW584_TagMatrix(&dense, boneOrigin, boneAngles, 54, out)); }
        else CHECK(BoneQuery(boneLeases, provider, 54, boneOrigin, boneAngles, out));
        memcpy(&word, out + 12, 4); checksum = (checksum * UINT64_C(16777619)) ^ word;
    }
    BoneCleanup();
    printf("BONE_BENCHMARK {\"iterations\":%u,\"provider\":%u,\"mode\":%u,\"checksum\":%" PRIu64 "}\n",
           iterations, provider, mode, checksum); BonePrintCounters(); return 0;
}
int main(int argc, char **argv) {
    BoneResources();
    printf("BONE_LAYOUT {\"key\":%zu,\"owner\":%zu,\"group_inputs\":%zu,\"binding\":%zu,\"physical_bones\":%u,\"synthetic_clips\":%u}\n",
        sizeof(C1ActorBoneKey), sizeof(C1ActorBoneOwner), sizeof(C1GroupTagInputs), sizeof(C1GroupTagBinding), BONE_ROWS, BONE_CLIPS);
    if (argc > 1) return !strcmp(argv[1], "benchmark") ? BoneBenchmark(argc, argv) : 2;
    BoneGroupCases(); BoneKeyCases(); BoneLeaseCases(); BoneFailureCases(); BoneWarmGuardCases(); BoneCleanup();
    printf("PASS actor bone provider cases=%u retained_allocations=%" PRIu64 "\n", boneCases, counts.live);
    BonePrintCounters(); return 0;
}
