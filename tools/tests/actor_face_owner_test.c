/* Exact GAME face Current/Fence and generic header ownership checks.
 * Registry, lease, Actor/entity/call layouts, privacy and byte equality are
 * production code. Readiness/selectors, the ENGINE storage-protection leaf
 * and external Current are fixtures. No filesystem, pose or full VM executes. */
#define main ActorFloatFixtureMain
#include "actor_float_query_test.c"
#undef main
#include "actor_eye_layout.inc"
#include "actor_face_owner_layout.inc"

typedef struct {
    uint64_t currentChecks, fences, callbacks, bufferChecks, leaseChecks, actorLeaseChecks;
    uint64_t storageLeafCalls, storageLeafBytes, privateChecks, genericChecks, genericHeaderBytes;
    uint64_t actorComparisons, actorRequestedBytes, entityComparisons, entityRequestedBytes;
    uint64_t memcmpCalls, memcmpRequestedBytes;
} FaceOwnerCounters;
static FaceOwnerCounters faceCounts;
#ifdef ACTOR_FLOAT_QUERY_TIMING
#define FACECOUNT(field, amount) ((void)0)
#else
#define FACECOUNT(field, amount) (faceCounts.field += (uint64_t)(amount))
#endif
static int faceObserve = 1, faceNested, faceAction, faceAuthorityReady = 1;
static unsigned faceCallbacks, faceNestedReads, faceCases;
static unsigned faceCallbackMutation;
static char faceTrace[256]; static size_t faceTraceLength;
static C1FActorTagCall faceFrames[COD1_ACTOR_CAPACITY];
static GscEntityRef faceRefs[COD1_ACTOR_CAPACITY];
static char faceNames[COD1_ACTOR_CAPACITY][128];
static C1GANotifyState faceNotify[COD1_ACTOR_CAPACITY];
static c1atl14Node_t faceNodes[COD1_ACTOR_CAPACITY][C1GA_COUNT];
static int faceSelectors[COD1_ACTOR_CAPACITY];
static struct { uint64_t revision; } cod1FaceResources, cod1ScriptedResources, cod1JumperResources;
static cod1ActorLease_t trainingJumperOwner;
static int faceReady, scriptedReady, jumperReady, sourceReady;
static uint64_t faceSourceRevision;
static C1FActorTagCall *faceActive;
static int ActorFaceTagCurrent(const C1FActorTagCall *);
static int ActorFaceTagFence(C1FActorTagCall *);
static void FaceMutate(unsigned mutation);

static void FaceMark(char event) {
    if (faceObserve) {
        CHECK(faceTraceLength + 1 < sizeof(faceTrace));
        faceTrace[faceTraceLength++] = event; faceTrace[faceTraceLength] = 0;
    }
}
static int FaceLease(const cod1ActorLease_t *lease) {
    FACECOUNT(actorLeaseChecks, 1); return ActorLeaseValid(lease);
}
static int FaceMemcmp(const void *a, const void *b, size_t size) {
    FACECOUNT(memcmpCalls, 1); FACECOUNT(memcmpRequestedBytes, size); return memcmp(a, b, size);
}
static int FaceExact(const void *a, const void *b, size_t size) {
    if (size == sizeof(cod1ActorRecord_t)) { FACECOUNT(actorComparisons, 1); FACECOUNT(actorRequestedBytes, size); }
    if (size == sizeof(gentity_t)) { FACECOUNT(entityComparisons, 1); FACECOUNT(entityRequestedBytes, size); }
    return R242ExactATRBytesEqual(a, b, size);
}

#define ActorFaceTagPrivate ProductionFacePrivate
#include "actor_face_owner_private.inc"
#undef ActorFaceTagPrivate
static int ActorFaceTagPrivate(const void *p, size_t size) {
    FACECOUNT(privateChecks, 1); return ProductionFacePrivate(p, size);
}
const GscActorGoalHost *G_Cod1ActorGoalHost(void) {
    static const GscActorGoalHost fixture = { 0 }; return &fixture;
}
int G_Cod1EntityStorageProtected(const void *p, size_t size) {
    FACECOUNT(storageLeafCalls, 1); FACECOUNT(storageLeafBytes, size);
    return p && size && ActorFaceTagPrivate(p, size);
}
#define EYECOUNT FACECOUNT
#define ActorLeaseValid FaceLease
#include "actor_eye_goals.inc"
#undef ActorLeaseValid
#undef EYECOUNT

static int ActorFaceReady(uint64_t epoch) { return faceReady && epoch == cod1EntityEpoch; }
static int ActorScriptedReady(uint64_t epoch) { return scriptedReady && epoch == cod1EntityEpoch; }
static int ActorJumperReady(uint64_t epoch) { return jumperReady && epoch == cod1EntityEpoch; }
static int ActorScriptedClockSelected(unsigned index) { return index < COD1_ACTOR_CAPACITY && faceSelectors[index]; }
static uint64_t ActorSourceTagRevision(uint64_t epoch) {
    return sourceReady && epoch == cod1EntityEpoch ? faceSourceRevision : 0;
}

#define memcmp FaceMemcmp
#define ActorGenericReadOwnerCurrent ProductionGenericReadOwnerCurrent
#include "actor_face_owner_generic.inc"
#undef ActorGenericReadOwnerCurrent
#undef memcmp
static int ActorGenericReadOwnerCurrent(const C1GARecord *live, const C1GARecord *header, uint64_t identity) {
    FACECOUNT(genericChecks, 1); FACECOUNT(genericHeaderBytes, sizeof(*live)); FaceMark('G');
    return ProductionGenericReadOwnerCurrent(live, header, identity);
}
#include "actor_face_owner_jumper.inc"
#define ActorLeaseValid FaceLease
#define R242ExactATRBytesEqual FaceExact
#define memcmp FaceMemcmp
#define ActorFaceTagCurrent ProductionFaceCurrent
#include "actor_face_owner_current.inc"
#undef ActorFaceTagCurrent
#undef memcmp
#undef R242ExactATRBytesEqual
#undef ActorLeaseValid
static int ActorFaceTagCurrent(const C1FActorTagCall *call) {
    FACECOUNT(currentChecks, 1); FaceMark('V'); return ProductionFaceCurrent(call);
}
#define ActorFaceTagFence ProductionFaceFence
#include "actor_face_owner_fence.inc"
#undef ActorFaceTagFence
static int ActorFaceTagFence(C1FActorTagCall *call) {
    FACECOUNT(fences, 1); FaceMark('F'); return ProductionFaceFence(call);
}
static int FaceExternalCurrent(void *context) {
    C1FActorTagCall *call = context;
    FACECOUNT(callbacks, 1); FaceMark('C');
    if (faceObserve) {
        ++faceCallbacks;
        if (faceAction && !faceNested) {
            faceNested = 1;
            CHECK(ActorFaceTagCurrent(call)); ++faceNestedReads;
            if (faceAction == 2) CHECK(ActorFaceTagFence(call));
            if (faceAction == 3) cod1FaceTagOperation = NULL;
            if (faceAction == 4) cod1FaceTagOperation = faceFrames + 1;
            faceNested = 0;
        }
        if (faceCallbackMutation) {
            unsigned mutation = faceCallbackMutation;
            faceCallbackMutation = 0;
            FaceMutate(mutation);
        }
    }
    return faceAuthorityReady;
}

static void FaceWorld(unsigned actors) {
    unsigned i;
    Setup(actors, 0, R243_ACTOR_FLOAT_PATH);
    memset(faceFrames, 0, actors * sizeof(*faceFrames));
    memset(faceNotify, 0, actors * sizeof(*faceNotify)); memset(faceNodes, 0, actors * sizeof(*faceNodes));
    memset(cod1GenericActors, 0, sizeof(cod1GenericActors)); memset(faceSelectors, 0, sizeof(faceSelectors));
    cod1FaceTagResources = NULL; cod1FaceTagSerial = 7; cod1FaceTagExhausted = 0;
    cod1FaceTagBusy = cod1EntityEpoch; cod1FaceTagOperation = NULL;
    cod1FaceResources.revision = 11; cod1ScriptedResources.revision = 13; cod1JumperResources.revision = 17;
    faceSourceRevision = 19; faceReady = scriptedReady = jumperReady = sourceReady = faceAuthorityReady = 1;
    faceAction = faceNested = 0; faceCallbacks = faceNestedReads = 0;
    faceCallbackMutation = 0;
    faceTraceLength = 0; faceTrace[0] = 0;
    for (i = 0; i < actors; ++i) {
        cod1ActorRecord_t *actor = cod1Actors + i; C1GARecord *generic = cod1GenericActors + i;
        C1FActorTagCall *call = faceFrames + i;
        actor->dobj.present = 1; actor->dobj.summary.modelCount = 1;
        actor->modelComposition.descriptorCount = 1;
        strcpy(actor->modelComposition.descriptors[0].model, "xmodel/owner_fixture");
        faceRefs[i] = actor->owner; strcpy(faceNames[i], "TAG_EYE");
        CHECK(ActorGoalLease(faceRefs + i, &call->lease));
        generic->used = 1; generic->tick = level.time; generic->runtime = 23; generic->catalog = 29;
        generic->revision = 31; generic->lease = call->lease;
        generic->nodes = faceNodes[i]; generic->notify = faceNotify + i; faceNotify[i].ownerIdentity = 100 + i;
        faceSelectors[i] = 1;
        call->borrowed = faceRefs + i; call->name = faceNames[i]; strcpy(call->copiedName, faceNames[i]);
        call->serial = cod1FaceTagSerial; call->faceRevision = cod1FaceResources.revision;
        call->scriptedRevision = cod1ScriptedResources.revision; call->scripted = 1;
        call->actor = actor->owner; call->actorBefore = *actor; call->entityBefore = g_entities[actor->owner.slot];
        call->genericBefore = *generic; call->treeOwnerIdentity = faceNotify[i].ownerIdentity;
        call->composition = actor->modelComposition; call->now = level.time;
        call->current = FaceExternalCurrent; call->context = call;
    }
    faceActive = faceFrames; cod1FaceTagOperation = faceActive; trainingJumperOwner = faceActive->lease;
}
static void FaceExpect(int accepted, int fence) {
    int actual = fence ? ActorFaceTagFence(faceActive) : ActorFaceTagCurrent(faceActive);
    if (actual != accepted) fprintf(stderr, "face case=%u fence=%d expected=%d actual=%d trace=%s\n", faceCases, fence, accepted, actual, faceTrace);
    CHECK(actual == accepted); ++faceCases;
}

enum FaceMutation {
    FACE_ACTOR = 1, FACE_ENTITY, FACE_DELETE, FACE_REUSE, FACE_EPOCH, FACE_MAP_OWNER,
    FACE_NOT_READY, FACE_SPAWNING, FACE_RESTARTED, FACE_TIME, FACE_GENERIC_TICK,
    FACE_GENERIC_REVISION, FACE_NOTIFY_POINTER, FACE_NOTIFY_IDENTITY, FACE_NODES_POINTER,
    FACE_GENERIC_LEASE, FACE_TOPOLOGY, FACE_SKIPPED, FACE_MODEL_COUNT, FACE_MOUNTED,
    FACE_RESOURCE_REVISION, FACE_SCRIPT_REVISION, FACE_SOURCE_REVISION, FACE_NOT_READY_RESOURCE,
    FACE_NOT_READY_SCRIPT, FACE_SCRIPT_SELECTOR, FACE_JUMPER_REVISION, FACE_NOT_READY_JUMPER,
    FACE_NOT_READY_SOURCE, FACE_BORROWED_REF, FACE_BORROWED_NAME, FACE_OPERATION, FACE_SERIAL, FACE_EXHAUSTED
};
static void FaceMutate(unsigned mutation) {
    unsigned slot = faceActive->actor.slot;
    switch (mutation) {
    case FACE_ACTOR: cod1Actors[0].defaults.lifeWords[0] ^= 1; break;
    case FACE_ENTITY: ++g_entities[slot].health; break;
    case FACE_DELETE: g_entities[slot].inuse = qfalse; break;
    case FACE_REUSE:
        ++cod1EntityGeneration[slot]; ++cod1Actors[0].serial; ++cod1Sentients[0].serial;
        ++cod1Actors[0].owner.generation; ++cod1Sentients[0].owner.generation; break;
    case FACE_EPOCH: ++cod1EntityEpoch; break;
    case FACE_MAP_OWNER: mapAuthority = 0; break;
    case FACE_NOT_READY: cod1EntityReady = 0; break;
    case FACE_SPAWNING: level.spawning = qtrue; break;
    case FACE_RESTARTED: level.restarted = qtrue; break;
    case FACE_TIME: ++level.time; break;
    case FACE_GENERIC_TICK: ++cod1GenericActors[0].tick; break;
    case FACE_GENERIC_REVISION: ++cod1GenericActors[0].revision; break;
    case FACE_NOTIFY_POINTER: cod1GenericActors[0].notify = (C1GANotifyState *)(uintptr_t)1; break;
    case FACE_NOTIFY_IDENTITY: ++faceNotify[0].ownerIdentity; break;
    case FACE_NODES_POINTER: cod1GenericActors[0].nodes = NULL; break;
    case FACE_GENERIC_LEASE: ++cod1GenericActors[0].lease.serial; break;
    case FACE_TOPOLOGY: ++cod1Actors[0].dobj.summary.topologySerial; break;
    case FACE_SKIPPED: ++cod1Actors[0].dobj.summary.skippedCount; break;
    case FACE_MODEL_COUNT: ++cod1Actors[0].dobj.summary.modelCount; break;
    case FACE_MOUNTED: cod1Actors[0].turretMount.mounted = 1; break;
    case FACE_RESOURCE_REVISION: ++cod1FaceResources.revision; break;
    case FACE_SCRIPT_REVISION: ++cod1ScriptedResources.revision; break;
    case FACE_SOURCE_REVISION: ++faceSourceRevision; break;
    case FACE_NOT_READY_RESOURCE: faceReady = 0; break;
    case FACE_NOT_READY_SCRIPT: scriptedReady = 0; break;
    case FACE_SCRIPT_SELECTOR: faceSelectors[0] = 0; break;
    case FACE_JUMPER_REVISION: ++cod1JumperResources.revision; break;
    case FACE_NOT_READY_JUMPER: jumperReady = 0; break;
    case FACE_NOT_READY_SOURCE: sourceReady = 0; break;
    case FACE_BORROWED_REF: ++faceRefs[0].generation; break;
    case FACE_BORROWED_NAME: faceNames[0][0] = 'x'; break;
    case FACE_OPERATION: cod1FaceTagOperation = NULL; break;
    case FACE_SERIAL: ++cod1FaceTagSerial; break;
    case FACE_EXHAUSTED: cod1FaceTagExhausted = 1; break;
    default: CHECK(0);
    }
}
static void FaceFunctional(void) {
    unsigned mutation, fence, i;
    for (fence = 0; fence < 2; ++fence) {
        FaceWorld(1); FaceExpect(1, fence);
        CHECK(!strcmp(faceTrace, fence ? "FVGCVG" : "VG")); CHECK(faceCallbacks == fence);
        printf("TRACE mode=%u sequence=%s\n", fence, faceTrace);
        for (mutation = FACE_ACTOR; mutation <= FACE_EXHAUSTED; ++mutation) {
            FaceWorld(1);
            if (mutation == FACE_SOURCE_REVISION || mutation == FACE_NOT_READY_SOURCE) {
                faceActive->sourcePose = 1; faceActive->sourceRevision = faceSourceRevision;
            }
            if (mutation == FACE_JUMPER_REVISION || mutation == FACE_NOT_READY_JUMPER) {
                faceActive->jumper = 1; faceActive->jumperRevision = cod1JumperResources.revision; factoryJumper = 1;
            }
            FaceMutate(mutation); FaceExpect(0, fence);
        }
    }
    FaceWorld(1); faceAuthorityReady = 0; FaceExpect(1, 0); FaceExpect(0, 1);
    FaceWorld(1); faceActive->sourcePose = 1; faceActive->sourceRevision = faceSourceRevision; FaceExpect(1, 1);
    FaceWorld(1); faceActive->jumper = 1; faceActive->jumperRevision = cod1JumperResources.revision;
    factoryJumper = 1; FaceExpect(1, 1);
    for (i = 1; i <= 4; ++i) {
        FaceWorld(2); faceAction = (int)i; FaceExpect(i <= 2, 1); CHECK(faceNestedReads == 1);
    }
    for (mutation = FACE_ACTOR; mutation <= FACE_EXHAUSTED; ++mutation) {
        FaceWorld(1);
        if (mutation == FACE_SOURCE_REVISION || mutation == FACE_NOT_READY_SOURCE) {
            faceActive->sourcePose = 1; faceActive->sourceRevision = faceSourceRevision;
        }
        if (mutation == FACE_JUMPER_REVISION || mutation == FACE_NOT_READY_JUMPER) {
            faceActive->jumper = 1; faceActive->jumperRevision = cod1JumperResources.revision; factoryJumper = 1;
        }
        faceCallbackMutation = mutation;
        FaceExpect(0, 1);
        CHECK(faceCallbacks == 1 && !faceCallbackMutation);
    }
    FaceWorld(32);
    for (i = 0; i < 32; ++i) { faceActive = faceFrames + i; cod1FaceTagOperation = faceActive; faceTraceLength = 0; FaceExpect(1, 1); }
}
static void FaceGenericLifetimeCases(void) {
    C1GARecord changed, empty; C1FActorTagCall *old;
    FaceWorld(1); changed = cod1GenericActors[0]; changed.notify = (C1GANotifyState *)(uintptr_t)1;
    CHECK(!ActorGenericReadOwnerCurrent(&changed, &faceActive->genericBefore, faceActive->treeOwnerIdentity)); ++faceCases;
    changed = faceActive->genericBefore; changed.notify = (C1GANotifyState *)(uintptr_t)1;
    CHECK(!ActorGenericReadOwnerCurrent(cod1GenericActors, &changed, faceActive->treeOwnerIdentity)); ++faceCases;
    ++faceNotify[0].ownerIdentity; FaceExpect(0, 0);
    memset(&empty, 0, sizeof(empty)); empty.notify = (C1GANotifyState *)(uintptr_t)1;
    CHECK(ActorGenericReadOwnerCurrent(&empty, &empty, 0));
    CHECK(!ActorGenericReadOwnerCurrent(&empty, &empty, 1)); faceCases += 2;
    FaceWorld(1); faceNodes[0][0].phase = .5f; ++faceNotify[0].pending[0];
    CHECK(ActorGenericReadOwnerCurrent(cod1GenericActors, &faceActive->genericBefore, faceActive->treeOwnerIdentity)); ++faceCases;
    old = malloc(sizeof(*old)); CHECK(old); *old = *faceActive; cod1FaceTagOperation = old;
    CHECK(ActorFaceTagCurrent(old)); cod1FaceTagOperation = faceActive; free(old);
    CHECK(!ActorFaceTagCurrent(old)); ++faceCases;
    CHECK(!ActorFaceTagCurrent(NULL) && !ActorFaceTagFence(NULL)); ++faceCases;
}
static void FacePrivateCases(void) {
    static C1FActorTagResource resource, stage;
    static c1ad14Resource_t full;
    static c1at14Resource_t assembly;
    static c1aw14Skeleton_t raw;
    static char readBuffer[64], model[64], parts[64];
    const void *targets[12]; unsigned i;
    FaceWorld(1); memset(&resource, 0, sizeof(resource)); memset(&stage, 0, sizeof(stage));
    memset(&full, 0, sizeof(full)); full.assembly = &assembly; full.raw[0] = &raw;
    resource.full = &full; cod1FaceTagResources = &resource;
    faceActive->stageResource = &stage; faceActive->stageFull = &full;
    faceActive->readBuffer = readBuffer; faceActive->readBytes = sizeof(readBuffer);
    faceActive->models[0] = model; faceActive->modelBytes[0] = sizeof(model);
    faceActive->parts[0] = parts; faceActive->partBytes[0] = sizeof(parts);
    targets[0] = &cod1ActorServerBones[0]; targets[1] = &cod1FaceTagBusy; targets[2] = &cod1FaceTagOperation;
    targets[3] = &resource; targets[4] = &full; targets[5] = &assembly; targets[6] = &raw;
    targets[7] = faceActive; targets[8] = &stage; targets[9] = readBuffer; targets[10] = model; targets[11] = parts;
    for (i = 0; i < 12; ++i) {
        CHECK(ActorFaceTagPrivate(targets[i], 1));
        CHECK(!ActorGoalBuffers(targets[i], 1, NULL, 0, NULL, 0)); ++faceCases;
    }
    CHECK(ActorGoalBuffers(NULL, 0, NULL, 0, NULL, 0));
    CHECK(!ActorGoalBuffers(NULL, 1, NULL, 0, NULL, 0)); faceCases += 2;
    faceActive->borrowed = &faceActive->actor; FaceExpect(0, 0);
    faceActive->borrowed = faceRefs; faceActive->name = faceActive->copiedName; FaceExpect(0, 0);
}
static void FacePrintCounters(void) {
    printf("FACE_OWNER_COUNTERS {\"current_checks\":%" PRIu64 ",\"fences\":%" PRIu64
           ",\"external_current\":%" PRIu64 ",\"goal_buffers\":%" PRIu64 ",\"goal_lease\":%" PRIu64
           ",\"actor_lease\":%" PRIu64 ",\"storage_fixture_calls\":%" PRIu64
           ",\"storage_fixture_requested_bytes\":%" PRIu64 ",\"face_private\":%" PRIu64
           ",\"generic_header_checks\":%" PRIu64 ",\"generic_header_requested_bytes\":%" PRIu64
           ",\"actor_exact_checks\":%" PRIu64 ",\"actor_requested_bytes\":%" PRIu64
           ",\"entity_exact_checks\":%" PRIu64 ",\"entity_requested_bytes\":%" PRIu64
           ",\"memcmp_calls\":%" PRIu64 ",\"memcmp_requested_bytes\":%" PRIu64 "}\n",
           faceCounts.currentChecks, faceCounts.fences, faceCounts.callbacks, faceCounts.bufferChecks,
           faceCounts.leaseChecks, faceCounts.actorLeaseChecks, faceCounts.storageLeafCalls,
           faceCounts.storageLeafBytes, faceCounts.privateChecks, faceCounts.genericChecks,
           faceCounts.genericHeaderBytes, faceCounts.actorComparisons, faceCounts.actorRequestedBytes,
           faceCounts.entityComparisons, faceCounts.entityRequestedBytes, faceCounts.memcmpCalls,
           faceCounts.memcmpRequestedBytes);
}
static int FaceBenchmark(int argc, char **argv) {
    unsigned iterations, actors = 1, mode, i; uint64_t accepted = 0, checksum = 0;
    int (*volatile currentCheck)(const C1FActorTagCall *) = ActorFaceTagCurrent;
    int (*volatile fenceCheck)(C1FActorTagCall *) = ActorFaceTagFence;
    if (argc < 4 || argc > 5 || !(iterations = Positive(argv[2], 10000000))) return 2;
    if (!strcmp(argv[3], "current")) mode = 0;
    else if (!strcmp(argv[3], "fence")) mode = 1;
    else return 2;
    if (argc == 5 && !(actors = Positive(argv[4], COD1_ACTOR_CAPACITY))) return 2;
    faceObserve = traceEnabled = 0; FaceWorld(actors); memset(&faceCounts, 0, sizeof(faceCounts));
    for (i = 0; i < iterations; ++i) {
        C1FActorTagCall *call = faceFrames + i % actors;
        int result;
        cod1FaceTagOperation = call; cod1FaceTagBusy = call->actor.epoch;
        result = mode ? fenceCheck(call) : currentCheck(call); accepted += result == 1;
        checksum = (checksum * UINT64_C(16777619)) ^ (unsigned)result;
    }
    CHECK(accepted == iterations);
    printf("FACE_OWNER_BENCHMARK {\"iterations\":%u,\"mode\":%u,\"actors\":%u,\"accepted\":%" PRIu64 ",\"checksum\":%" PRIu64 "}\n",
           iterations, mode, actors, accepted, checksum); FacePrintCounters(); return 0;
}
int main(int argc, char **argv) {
    printf("FACE_OWNER_LAYOUT {\"actor\":%zu,\"entity\":%zu,\"generic_header\":%zu,\"call\":%zu,\"resource\":%zu,\"notify\":%zu,\"avx2\":%d}\n",
        sizeof(cod1ActorRecord_t), sizeof(gentity_t), sizeof(C1GARecord), sizeof(C1FActorTagCall),
        sizeof(C1FActorTagResource), sizeof(C1GANotifyState), R325_HasAvx2());
    if (argc > 1) return !strcmp(argv[1], "benchmark") ? FaceBenchmark(argc, argv) : 2;
    FaceFunctional(); FaceGenericLifetimeCases(); FacePrivateCases();
    printf("PASS actor face owner cases=%u retained_allocations=%" PRIu64 "\n", faceCases, counts.live);
    FacePrintCounters(); return 0;
}
