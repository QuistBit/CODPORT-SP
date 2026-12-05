/* Actual GetEye caller, ownership helpers and all three tag World wrappers.
 * Reuse the retained GAME registry fixture. Matrix services are controlled
 * providers over a production two-bone DObj pose, with raw-matrix injection.
 * The complete GAME pose/resource/VM chain is outside this component replay. */
#define main ActorFloatFixtureMain
#include "actor_float_query_test.c"
#undef main
#include "../../src/game/g_cod1_actor_face_tags.h"
#include "../../src/game/g_cod1_turret.h"
#include "../../src/game/g_cod1_node_host.h"
#include "../../src/qcommon/cod1_dobj_bone_query.h"
#include "../../src/qcommon/cod1_actor_tags14.h"

typedef struct {
    uint64_t scopeChecks, fences, bufferChecks, leaseChecks, matrixCalls[3];
    uint64_t angles, prepareCalls, currentCalls, fallbackCalls;
} EyeCounters;
static EyeCounters eyeCounts;
#ifdef ACTOR_FLOAT_QUERY_TIMING
#define EYECOUNT(field, amount) ((void)0)
#else
#define EYECOUNT(field, amount) (eyeCounts.field += (uint64_t)(amount))
#endif
static int eyeRoute, eyeRaw, eyePoseReady, eyeProviderFailure, eyePrepareFailure;
static int eyeTraceEnabled = 1, eyeInjection, eyeInjected, eyeMutation;
static unsigned eyeAt, eyeCallbacks, eyeCases, eyeNestedRefusals;
static uint64_t cod1TurretAnimationReceipt = 17;
static int eyeMapReceiptReady = 1;
static char eyeTrace[4096];
static size_t eyeTraceLength;
static float eyeRawMatrix[16];
static GscSpatialNativeRequest eyeRequest;
static GscSpatialNativeResult eyeOutput;
static c1at14Resource_t eyeAssembly;
static c1ad14Resource_t eyeResource;
static c1aw14Skeleton_t eyeRawSkeleton;
static c1DObjBones_t eyeBones;
static void EyeMutate(void);

static void EyeMark(char event) {
    if (eyeTraceEnabled) {
        CHECK(eyeTraceLength + 1 < sizeof(eyeTrace));
        eyeTrace[eyeTraceLength++] = event; eyeTrace[eyeTraceLength] = 0;
    }
}
static void EyeInject(int point) {
    if (eyeTraceEnabled && !eyeInjected && eyeInjection == point) {
        eyeInjected = 1; EyeMutate();
    }
}

#include "actor_eye_layout.inc"

const GscActorGoalHost *G_Cod1ActorGoalHost(void) {
    static const GscActorGoalHost fixture = { 0 }; return &fixture;
}
/* Engine storage authority is a fixture. The real ActorGoalPrivate also
 * checks the actual GAME pools, entities, clients, level and goal facade. */
int G_Cod1EntityStorageProtected(const void *p, size_t size) {
    return ActorOverlap(p, size, &eyeAssembly, sizeof(eyeAssembly)) ||
        ActorOverlap(p, size, &eyeResource, sizeof(eyeResource)) ||
        ActorOverlap(p, size, &eyeRawSkeleton, sizeof(eyeRawSkeleton)) ||
        ActorOverlap(p, size, &eyeBones, sizeof(eyeBones)) ||
        ActorOverlap(p, size, eyeRawMatrix, sizeof(eyeRawMatrix));
}
#include "actor_eye_goals.inc"

static int TurretAnimationMapCurrent(uint64_t receipt) {
    return eyeMapReceiptReady && receipt == 17;
}
static int ActorScriptedClockSelected(unsigned index) { return index == 0 && eyeRoute == 0; }
static int EyeCurrent(void *context) {
    EYECOUNT(currentCalls, 1); EyeMark('C');
    if (eyeTraceEnabled) {
        ++eyeCallbacks;
        if (!eyeInjected && eyeInjection == 'C' && eyeCallbacks == eyeAt) {
            eyeInjected = 1; EyeMutate();
        }
    }
    return context == &eyeRequest && callScope;
}
int G_Cod1ActorGenericFrame(const GscEntityRef *entity, int now,
                          int (*current)(void *), void *context) {
    EYECOUNT(prepareCalls, 1); EyeMark('G'); EyeInject('G');
    if (eyePrepareFailure || !G_Cod1EntitySameAllocation(entity) || !current(context)) return 0;
    cod1GenericActors[0].tick = now;
    return current(context);
}
int G_Cod1StandingNode(const float *position, const GscNodeRef *old, GscNodeRef *out) {
    (void)position; (void)old; (void)out; return 0;
}
static int EyeFallback(void *user, const GscSpatialNativeRequest *input,
    GscSpatialNativeResult *out, char *error, size_t capacity,
    int (*current)(void *), void *context) {
    (void)user; (void)input; (void)out; (void)error; (void)capacity; (void)current; (void)context;
    EYECOUNT(fallbackCalls, 1); EyeMark('X'); return 0;
}
const GscSpatialNativeHost *G_Cod1SpatialNativeHost(void) {
    static const GscSpatialNativeHost fixture = { NULL, EyeFallback }; return &fixture;
}
static int ActorFaceTagPrivate(const void *p, size_t size) {
    return G_Cod1EntityStorageProtected(p, size);
}
static int TurretActorTagPrivate(const void *p, size_t size) {
    return G_Cod1EntityStorageProtected(p, size);
}
static int ActorUnmountedTagPrivate(const void *p, size_t size) {
    return G_Cod1EntityStorageProtected(p, size);
}

static int EyeMatrix(int route, const GscEntityRef *entity, const char *name, int now,
                     float out[16], int (*current)(void *), void *context) {
    float matrix[16];
    EYECOUNT(matrixCalls[route], 1); EyeMark((char)('S' + route)); EyeInject('R');
    if (route != eyeRoute || !eyePoseReady || eyeProviderFailure || !entity || !name || !out ||
        !current || now != level.time || !ActorGoalBuffers(entity, sizeof(*entity), out, 64, NULL, 0) ||
        !C1DT_String(name) || C1AT14_Find(&eyeAssembly, name) != 1 || !current(context)) return 0;
    if (eyeRaw) memcpy(matrix, eyeRawMatrix, sizeof(matrix));
    else if (!C1DObjWorldTag(&eyeBones, 1, g_entities[entity->slot].r.currentOrigin,
                           g_entities[entity->slot].r.currentAngles, matrix)) return 0;
    if (!current(context)) return 0;
    memcpy(out, matrix, sizeof(matrix)); EyeMark('r'); EyeInject('r'); return 1;
}
int G_Cod1ActorFaceTagMatrix(const GscEntityRef *entity, const char *name, int now,
                           float out[16], int (*current)(void *), void *context) {
    return EyeMatrix(0, entity, name, now, out, current, context);
}
int G_Cod1TurretActorTagMatrix(const GscEntityRef *entity, const char *name, int now,
                             float out[16], int (*current)(void *), void *context) {
    return EyeMatrix(1, entity, name, now, out, current, context);
}
int G_Cod1ActorUnmountedTagMatrix(const GscEntityRef *entity, const char *name, int now,
                                float out[16], int (*current)(void *), void *context) {
    return EyeMatrix(2, entity, name, now, out, current, context);
}
static int EyeMatrixAngles(const float matrix[16], float angles[3]) {
    EYECOUNT(angles, 1); return C1AT14_MatrixAngles(matrix, angles);
}
#define C1AT14_MatrixAngles EyeMatrixAngles
#include "actor_eye_world.inc"
#undef C1AT14_MatrixAngles

#define malloc QueryMalloc
#define free QueryFree
#define memcpy QueryCopy
#define memset QueryZero
#include "actor_eye_functions.inc"
#undef memset
#undef memcpy
#undef free
#undef malloc

enum EyeMutation {
    EYE_ACTOR = 1, EYE_BODY, EYE_DELETE, EYE_REUSE, EYE_MAP, EYE_MAP_OWNER,
    EYE_TIME, EYE_SPAWN, EYE_RESTART, EYE_REQUEST, EYE_CURRENT_FALSE,
    EYE_RECEIPT, EYE_REENTER
};
static void EyeMutate(void) {
    switch (eyeMutation) {
    case EYE_ACTOR: cod1Actors[0].defaults.lifeWords[0] ^= 1; break;
    case EYE_BODY: ++g_entities[MAX_CLIENTS].health; break;
    case EYE_DELETE: g_entities[MAX_CLIENTS].inuse = qfalse; break;
    case EYE_REUSE:
        ++cod1EntityGeneration[MAX_CLIENTS]; ++cod1ActorSerial;
        ++cod1Actors[0].owner.generation; ++cod1Actors[0].serial;
        ++cod1Sentients[0].owner.generation; ++cod1Sentients[0].serial; break;
    case EYE_MAP: ++cod1EntityEpoch; break;
    case EYE_MAP_OWNER: mapAuthority = 0; break;
    case EYE_TIME: ++level.time; break;
    case EYE_SPAWN: level.spawning = qtrue; break;
    case EYE_RESTART: level.restarted = qtrue; break;
    case EYE_REQUEST: ++eyeRequest.now_ms; break;
    case EYE_CURRENT_FALSE: callScope = 0; break;
    case EYE_RECEIPT: eyeMapReceiptReady = 0; break;
    case EYE_REENTER: {
        GscSpatialNativeResult nested, before;
        memset(&nested, 0x7d, sizeof(nested)); before = nested;
        CHECK(!ActorEyeInvoke(NULL, &eyeRequest, &nested, errorText, sizeof(errorText), EyeCurrent, &eyeRequest));
        CHECK(!memcmp(&nested, &before, sizeof(nested))); ++eyeNestedRefusals; break;
    }
    default: CHECK(0);
    }
}

static void EyePose(void) {
    c1dtModelInput_t input;
    c1DObjBonePlan_t plan;
    c1ab14Accumulator_t compact[2];
    unsigned i;
    memset(&eyeAssembly, 0, sizeof(eyeAssembly)); memset(&eyeResource, 0, sizeof(eyeResource));
    memset(&eyeRawSkeleton, 0, sizeof(eyeRawSkeleton)); memset(&eyeBones, 0, sizeof(eyeBones));
    eyeAssembly.count = 1; eyeAssembly.part[0].skeleton.boneCount = 2;
    strcpy(eyeAssembly.part[0].modelName, "eye_fixture_model");
    strcpy(eyeAssembly.part[0].partsName, "eye_fixture_parts");
    eyeAssembly.part[0].skeleton.rootCount = 1;
    strcpy(eyeAssembly.part[0].skeleton.boneName[0], "root");
    strcpy(eyeAssembly.part[0].skeleton.boneName[1], "bip01 head");
    eyeAssembly.part[0].skeleton.parent[0] = -1; eyeAssembly.part[0].skeleton.parent[1] = 0;
    eyeAssembly.part[0].skeleton.local[1].p[0] = 4;
    eyeAssembly.part[0].skeleton.local[1].p[1] = -2;
    eyeAssembly.part[0].skeleton.local[1].p[2] = 64;
    eyeRawSkeleton.magic = C1AW14_MAGIC; eyeRawSkeleton.source = eyeAssembly.part[0].skeleton;
    for (i = 0; i < 2; ++i) eyeRawSkeleton.bindQ[i][3] = 1;
    eyeResource.assembly = &eyeAssembly; eyeResource.raw[0] = &eyeRawSkeleton;
    input.resource = &eyeAssembly.part[0]; input.tagName = "";
    CHECK(C1DT_Build(&input, 1, &eyeAssembly.topology) == C1DT_OK);
    CHECK(C1DObjBonesReset(&eyeBones, &eyeResource, 1));
    CHECK(C1DObjPlanBone(&eyeBones, 1, &plan) && plan.count == 2);
    memset(compact, 0, sizeof(compact));
    CHECK(C1DObjBuildBones(&eyeBones, &plan, compact));
    CHECK(C1DObjWorldTag(&eyeBones, 1, g_entities[MAX_CLIENTS].r.currentOrigin,
                        g_entities[MAX_CLIENTS].r.currentAngles, eyeRawMatrix));
}
static void EyeSetup(int route) {
    Setup(1, 0, R243_ACTOR_FLOAT_PATH);
    memset(&cod1ActorLookOperation, 0, sizeof(cod1ActorLookOperation));
    memset(cod1ActorEyes, 0, sizeof(cod1ActorEyes));
    memset(cod1GenericActors, 0, sizeof(cod1GenericActors));
    cod1GenericActors[0].used = 1; cod1GenericActors[0].tick = level.time;
    eyeRoute = route; cod1Actors[0].turretMount.mounted = route == 1;
    g_entities[MAX_CLIENTS].r.currentOrigin[0] = 100;
    g_entities[MAX_CLIENTS].r.currentOrigin[1] = -32;
    g_entities[MAX_CLIENTS].r.currentOrigin[2] = 7;
    memset(&eyeRequest, 0, sizeof(eyeRequest)); eyeRequest.receiver = cod1Actors[0].owner;
    eyeRequest.kind = GSC_SPATIAL_GET_EYE; eyeRequest.now_ms = level.time;
    memset(&eyeOutput, 0x6d, sizeof(eyeOutput)); memset(errorText, 0, sizeof(errorText));
    eyeMapReceiptReady = eyePoseReady = 1; cod1TurretAnimationReceipt = 17;
    eyeRaw = eyeProviderFailure = eyePrepareFailure = eyeInjection = eyeMutation = eyeInjected = 0;
    eyeAt = eyeCallbacks = eyeNestedRefusals = 0; eyeTraceLength = 0; eyeTrace[0] = 0;
    EyePose();
}
static void EyeExpect(int accepted, const float vector[3]) {
    GscSpatialNativeResult before = eyeOutput, expected;
    int actual = ActorEyeInvoke(NULL, &eyeRequest, &eyeOutput, errorText, sizeof(errorText), EyeCurrent, &eyeRequest);
    if (actual != accepted) fprintf(stderr, "eye case=%u route=%d expected=%d actual=%d mutation=%d point=%c at=%u trace=%s\n",
        eyeCases, eyeRoute, accepted, actual, eyeMutation, eyeInjection ? eyeInjection : '-', eyeAt, eyeTrace);
    CHECK(actual == accepted);
    if (accepted) {
        memset(&expected, 0, sizeof(expected)); expected.kind = GSC_SPATIAL_RESULT_VECTOR;
        memcpy(expected.vector, vector, 12); CHECK(!memcmp(&expected, &eyeOutput, sizeof(expected)));
    } else CHECK(!memcmp(&eyeOutput, &before, sizeof(before)));
    CHECK(!counts.live && !cod1ActorLookOperation.busy && !cod1ActorLookOperation.stage && !cod1ActorLookOperation.bytes);
    ++eyeCases;
}

static void EyeFunctional(void) {
    const float expected[3] = { 104, -34, 71 };
    static const char *sequences[] = { "FCFCFCSFCFCrFC", "FCFCTFCFCrFC", "FCFCFCUFCFCrFC" };
    unsigned route, count, call, mode;
    const char *providerPoints = "Rr";
    for (route = 0; route < 3; ++route) {
        EyeSetup((int)route); EyeExpect(1, expected); count = eyeCallbacks;
        printf("TRACE route=%u callbacks=%u sequence=%s\n", route, count, eyeTrace);
        CHECK(count == (route == 1 ? 5u : 6u) && !strcmp(eyeTrace, sequences[route]));
        for (mode = EYE_ACTOR; mode <= EYE_REENTER; ++mode) {
            for (call = 1; call <= count; ++call) {
                EyeSetup((int)route); eyeInjection = 'C'; eyeAt = call; eyeMutation = mode;
                EyeExpect(0, expected); CHECK(eyeInjected);
                if (mode == EYE_REENTER) CHECK(eyeNestedRefusals == 1);
            }
            for (call = 0; call < 2; ++call) {
                EyeSetup((int)route); eyeInjection = providerPoints[call]; eyeMutation = mode;
                EyeExpect(0, expected); CHECK(eyeInjected);
            }
        }
        EyeSetup((int)route); eyePoseReady = 0; EyeExpect(0, expected); CHECK(!strchr(eyeTrace, 'X'));
        EyeSetup((int)route); eyeProviderFailure = 1; EyeExpect(0, expected); CHECK(!strchr(eyeTrace, 'X'));
        EyeSetup((int)route); failAllocation = 1; EyeExpect(0, expected);
        EyeSetup((int)route); cod1GenericActors[0].used = 0;
        EyeExpect(route == 1, expected);
        EyeSetup((int)route); cod1GenericActors[0].tick = level.time + 1;
        EyeExpect(route == 1, expected);
        EyeSetup((int)route); cod1GenericActors[0].tick = level.time - 50; EyeExpect(1, expected);
        EyeSetup((int)route); cod1GenericActors[0].tick = level.time - 50; eyePrepareFailure = 1;
        EyeExpect(route == 1, expected);
        EyeSetup((int)route); cod1ActorLookOperation.serial = UINT64_MAX; EyeExpect(0, expected);
    }
}
static void EyeMatrixDomain(void) {
    static const uint32_t invalid[] = { UINT32_C(0x7f800000), UINT32_C(0xff800000),
        UINT32_C(0x7fc00000), UINT32_C(0x7f800001), UINT32_C(0x49742401), UINT32_C(0xc9742401) };
    static const uint32_t valid[] = { UINT32_C(0x49742400), UINT32_C(0xc9742400),
        UINT32_C(0x00000001), UINT32_C(0x80000000) };
    unsigned route, cell, kind;
    for (route = 0; route < 3; ++route) {
        for (cell = 0; cell < 16; ++cell) {
            for (kind = 0; kind < sizeof(invalid) / sizeof(invalid[0]); ++kind) {
                EyeSetup((int)route); eyeRaw = 1; memcpy(eyeRawMatrix + cell, invalid + kind, 4);
                EyeExpect(0, eyeRawMatrix + 12);
            }
            for (kind = 0; kind < sizeof(valid) / sizeof(valid[0]); ++kind) {
                EyeSetup((int)route); eyeRaw = 1; memcpy(eyeRawMatrix + cell, valid + kind, 4);
                EyeExpect(1, eyeRawMatrix + 12);
            }
        }
        EyeSetup((int)route); eyeRaw = 1; memset(eyeRawMatrix, 0, sizeof(eyeRawMatrix));
        EyeExpect(1, eyeRawMatrix + 12);
        EyeSetup((int)route); eyeRaw = 1; eyeRawMatrix[0] = 2; eyeRawMatrix[1] = .5f;
        EyeExpect(1, eyeRawMatrix + 12);
    }
}
static void EyeInvalidBuffers(void) {
    GscSpatialNativeResult before;
    const float expected[3] = { 104, -34, 71 };
    EyeSetup(0); before = eyeOutput;
    CHECK(!ActorEyeInvoke(NULL, NULL, &eyeOutput, errorText, sizeof(errorText), EyeCurrent, &eyeRequest));
    CHECK(!ActorEyeInvoke(NULL, &eyeRequest, NULL, errorText, sizeof(errorText), EyeCurrent, &eyeRequest));
    CHECK(!ActorEyeInvoke(NULL, &eyeRequest, &eyeOutput, errorText, sizeof(errorText), NULL, &eyeRequest));
    CHECK(!ActorEyeInvoke(NULL, &eyeRequest, (GscSpatialNativeResult *)&eyeRequest, errorText, sizeof(errorText), EyeCurrent, &eyeRequest));
    CHECK(!ActorEyeInvoke(NULL, &eyeRequest, &eyeOutput, (char *)&eyeOutput, sizeof(eyeOutput), EyeCurrent, &eyeRequest));
    CHECK(!ActorEyeInvoke(NULL, &eyeRequest, &eyeOutput, NULL, 1, EyeCurrent, &eyeRequest));
    CHECK(!ActorEyeInvoke(NULL, &eyeRequest, (GscSpatialNativeResult *)cod1Actors, errorText, sizeof(errorText), EyeCurrent, &eyeRequest));
    CHECK(!ActorEyeInvoke(NULL, &eyeRequest, (GscSpatialNativeResult *)&cod1ActorLookFacade, errorText, sizeof(errorText), EyeCurrent, &eyeRequest));
    CHECK(!memcmp(&eyeOutput, &before, sizeof(before))); eyeCases += 8;
    EyeSetup(0); eyeRequest.other.generation = 1; EyeExpect(0, expected);
    EyeSetup(0); ++eyeRequest.now_ms; EyeExpect(0, expected);
    EyeSetup(0); cod1Actors[0].modelBusy = 1; EyeExpect(0, expected);
    EyeSetup(0); eyeRequest.receiver.slot = MAX_GENTITIES; EyeExpect(0, expected);
    EyeSetup(0); EyeExpect(1, expected);
}

#if defined(_MSC_VER) && defined(_M_IX86)
static void EyeCallerFP(void) {
    uint32_t mx, hostileMX, afterMX, bits;
    unsigned short cw, hostileCW, afterCW, status, afterStatus;
    unsigned kind, route;
    int accepted;
    const uint32_t cases[] = { UINT32_C(0x7f800001), UINT32_C(0x7fc00000), UINT32_C(0x3f800000) };
    for (route = 0; route < 3; ++route) for (kind = 0; kind < sizeof(cases) / sizeof(cases[0]); ++kind) {
        EyeSetup((int)route); eyeRaw = 1; bits = cases[kind]; memcpy(eyeRawMatrix + 3, &bits, 4);
        __asm fnstcw cw
        __asm stmxcsr mx
        hostileMX = (mx & ~UINT32_C(0x3f)) | UINT32_C(0xe044);
        hostileCW = (unsigned short)(cw | 0x0c00);
        __asm ldmxcsr hostileMX
        __asm fldcw hostileCW
        __asm fnstsw status
        accepted = ActorEyeInvoke(NULL, &eyeRequest, &eyeOutput, errorText, sizeof(errorText), EyeCurrent, &eyeRequest);
        __asm stmxcsr afterMX
        __asm fnstcw afterCW
        __asm fnstsw afterStatus
        __asm ldmxcsr mx
        __asm fldcw cw
        CHECK(accepted == (kind == 2));
        CHECK(afterCW == hostileCW && afterMX == hostileMX && (afterStatus & 0x3fu) == (status & 0x3fu));
        CHECK(!counts.live); ++eyeCases;
    }
}
#endif
static void EyePrintCounters(void) {
    printf("EYE_COUNTERS {\"allocations\":%" PRIu64 ",\"frees\":%" PRIu64
           ",\"allocated_bytes\":%" PRIu64 ",\"live\":%" PRIu64
           ",\"memcpy_bytes\":%" PRIu64 ",\"scope_checks\":%" PRIu64
           ",\"fences\":%" PRIu64 ",\"buffer_checks\":%" PRIu64
           ",\"lease_checks\":%" PRIu64 ",\"current_callbacks\":%" PRIu64
           ",\"face_matrix\":%" PRIu64 ",\"turret_matrix\":%" PRIu64
           ",\"unmounted_matrix\":%" PRIu64 ",\"angle_conversions\":%" PRIu64
           ",\"prepare_calls\":%" PRIu64 ",\"fallback_calls\":%" PRIu64 "}\n",
           counts.allocations, counts.frees, counts.allocatedBytes, counts.live, counts.copyBytes,
           eyeCounts.scopeChecks, eyeCounts.fences, eyeCounts.bufferChecks, eyeCounts.leaseChecks,
           eyeCounts.currentCalls, eyeCounts.matrixCalls[0], eyeCounts.matrixCalls[1], eyeCounts.matrixCalls[2],
           eyeCounts.angles, eyeCounts.prepareCalls, eyeCounts.fallbackCalls);
}
static int EyeBenchmark(int argc, char **argv) {
    unsigned iterations, i, route = 0;
    uint32_t vector[3]; uint64_t checksum = 0;
    if (argc < 3 || argc > 4 || !(iterations = Positive(argv[2], 10000000))) return 2;
    if (argc == 4) {
        if (!strcmp(argv[3], "turret")) route = 1;
        else if (!strcmp(argv[3], "unmounted")) route = 2;
        else if (strcmp(argv[3], "face")) return 2;
    }
    eyeTraceEnabled = traceEnabled = 0; EyeSetup((int)route);
    memset(&counts, 0, sizeof(counts)); memset(&eyeCounts, 0, sizeof(eyeCounts));
    for (i = 0; i < iterations; ++i) {
        CHECK(ActorEyeInvoke(NULL, &eyeRequest, &eyeOutput, errorText, sizeof(errorText), EyeCurrent, &eyeRequest));
        memcpy(vector, eyeOutput.vector, 12);
        CHECK(vector[0] == UINT32_C(0x42d00000) && vector[1] == UINT32_C(0xc2080000) && vector[2] == UINT32_C(0x428e0000));
        checksum = (checksum * UINT64_C(16777619)) ^ vector[0] ^ vector[1] ^ vector[2];
    }
    CHECK(!counts.live);
    printf("EYE_BENCHMARK {\"iterations\":%u,\"route\":%u,\"checksum\":%" PRIu64 "}\n", iterations, route, checksum);
    EyePrintCounters(); return 0;
}
int main(int argc, char **argv) {
    printf("EYE_LAYOUT {\"snapshot\":%zu,\"actor\":%zu,\"entity\":%zu,\"call\":%zu,\"generic_record\":%zu}\n",
        sizeof(C1ALEyeSnapshot), sizeof(cod1ActorRecord_t), sizeof(gentity_t), sizeof(C1ALCall), sizeof(C1GARecord));
    if (argc > 1) return !strcmp(argv[1], "benchmark") ? EyeBenchmark(argc, argv) : 2;
    EyeFunctional(); EyeMatrixDomain(); EyeInvalidBuffers();
#if defined(_MSC_VER) && defined(_M_IX86)
    EyeCallerFP();
#endif
    CHECK(!counts.live);
    printf("PASS actor eye query functional_cases=%u retained_allocations=%" PRIu64 "\n", eyeCases, counts.live);
    EyePrintCounters(); return 0;
}
