/* Exact production storage wrapper, ControllerPrivate, NamesPrivate and GAME
 * layouts. Other storage subtrees and animation privacy are range fixtures;
 * host tables have actual public types with controlled contents. No provider,
 * VM, resource lifetime or controller transaction is executed here. */
#define main ActorFloatFixtureMain
#include "actor_float_query_test.c"
#undef main
#include "actor_controller_storage_layout.inc"

vmCvar_t g_cod1AIDebugThreat;
static const GscActorScriptedControllerHost cod1ControllerHost = { 0 };
static const GscPlayerNativeHost fixturePlayerHost = { 0 };
static const GscEntityHost fixtureEntityHost = { 0 };
static const GscEntityAccessHost fixtureAccessHost = { 0 };
static const GscEntityControlHost fixtureControlHost = { 0 };
static const GscThreadEntityAuthorityHost fixtureActorThreadHost = { 0 }, fixtureScriptThreadHost = { 0 };
const GscPlayerNativeHost *G_Cod1GrenadePlayerNativeHost(void) { return &fixturePlayerHost; }
const GscEntityHost *G_Cod1EntityHost(void) { return &fixtureEntityHost; }
const GscEntityAccessHost *G_Cod1EntityAccessHost(void) { return &fixtureAccessHost; }
const GscEntityControlHost *G_Cod1EntityControlHost(void) { return &fixtureControlHost; }
const GscThreadEntityAuthorityHost *G_Cod1ActorThreadAuthorityHost(void) { return &fixtureActorThreadHost; }
const GscThreadEntityAuthorityHost *G_Cod1ScriptThreadAuthorityHost(void) { return &fixtureScriptThreadHost; }

enum { LEAF_PLACED = 1, LEAF_BSP, LEAF_TURRET_FACTORY, LEAF_DISCONNECT,
    LEAF_PLAYER, LEAF_WEAPON, LEAF_LINK, LEAF_FACTORY, LEAF_MODEL, LEAF_ATTACHMENT,
    LEAF_DELETE, LEAF_RUNTIME_DELETE, LEAF_TURRET, LEAF_DROPPED, LEAF_CONTROLLER,
    LEAF_NORMAL, LEAF_SCRIPT, LEAF_HINT, LEAF_FRESH, LEAF_ITEM, LEAF_YAW,
    LEAF_START, LEAF_ANIMATION, LEAF_COUNT };
typedef struct { const void *pointer; size_t bytes; } FixtureRange;
static FixtureRange fixtureRanges[LEAF_COUNT];
typedef struct {
    uint64_t wrapper, controller, names, overlap, inputBytes, protectedBytes, leaves;
    uint64_t leaf[LEAF_COUNT];
} StorageCounters;
static StorageCounters storageCounts;
static unsigned storageCases, storageObserve = 1, storageTrace[128], storageTraceLength;
static const unsigned fullTrace[] = { 1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,23,16,17,18,19,20,21,22 };
static char callerInput[64];
#ifdef ACTOR_FLOAT_QUERY_TIMING
#define STORAGECOUNT(field, amount) ((void)0)
#else
#define STORAGECOUNT(field, amount) (storageCounts.field += (uint64_t)(amount))
#endif
static void StorageMark(unsigned id) {
    if (storageObserve) {
        CHECK(storageTraceLength < sizeof(storageTrace) / sizeof(*storageTrace));
        storageTrace[storageTraceLength++] = id;
    }
}
static int StorageFixture(unsigned id, const void *p, size_t n) {
    STORAGECOUNT(leaves, 1); STORAGECOUNT(leaf[id], 1); StorageMark(id);
    return ActorOverlap(p, n, fixtureRanges[id].pointer, fixtureRanges[id].bytes);
}
#define STORAGE_LEAF(name, id) static int name(const void *p,size_t n) { return StorageFixture(id,p,n); }
STORAGE_LEAF(PlacedFieldProofPrivate, LEAF_PLACED)
STORAGE_LEAF(G_Cod1Bsp592SealPrivate, LEAF_BSP)
STORAGE_LEAF(G_Cod1TurretFactoryPrivate, LEAF_TURRET_FACTORY)
STORAGE_LEAF(G_Cod1LateDisconnectPrivate, LEAF_DISCONNECT)
STORAGE_LEAF(WeaponClassnamePrivate, LEAF_WEAPON)
STORAGE_LEAF(EntityLinkPrivate, LEAF_LINK)
STORAGE_LEAF(ActorFactoryPrivate, LEAF_FACTORY)
STORAGE_LEAF(ActorModelReadStoragePrivate, LEAF_MODEL)
STORAGE_LEAF(ActorAttachmentStoragePrivate, LEAF_ATTACHMENT)
STORAGE_LEAF(DeleteStoragePrivate, LEAF_DELETE)
STORAGE_LEAF(RuntimeActorDeletePrivate, LEAF_RUNTIME_DELETE)
STORAGE_LEAF(TurretStoragePrivate, LEAF_TURRET)
STORAGE_LEAF(G_Cod1DroppedItemStorageProtected, LEAF_DROPPED)
STORAGE_LEAF(ActorNormalPrivate, LEAF_NORMAL)
STORAGE_LEAF(ActorScriptStatePrivate, LEAF_SCRIPT)
STORAGE_LEAF(EntityHintStoragePrivate, LEAF_HINT)
STORAGE_LEAF(FreshStoragePrivate, LEAF_FRESH)
STORAGE_LEAF(G_Cod1ItemLifecycleStorageProtected, LEAF_ITEM)
STORAGE_LEAF(G_Cod1YawMotionStorageProtected, LEAF_YAW)
STORAGE_LEAF(StartOriginPrivate, LEAF_START)
STORAGE_LEAF(ActorControllerAnimationPrivate, LEAF_ANIMATION)
int G_Cod1PlayerLifetimePrivate(const void *p,size_t n) { return StorageFixture(LEAF_PLAYER,p,n); }
#undef STORAGE_LEAF
static int StorageOverlap(const void *a,size_t an,const void *b,size_t bn) {
    STORAGECOUNT(overlap, 1); STORAGECOUNT(inputBytes, an); STORAGECOUNT(protectedBytes, bn);
    return ActorOverlap(a,an,b,bn);
}
#define ActorOverlap StorageOverlap
#define ActorGenericNamesPrivate ProductionNamesPrivate
#include "actor_controller_storage_names.inc"
#undef ActorGenericNamesPrivate
static int ActorGenericNamesPrivate(const void *p,size_t n,const C1GARecord *r) {
    STORAGECOUNT(names, 1); return ProductionNamesPrivate(p,n,r);
}
#define ActorControllerPrivate ProductionControllerPrivate
#include "actor_controller_storage_private.inc"
#undef ActorControllerPrivate
static int ActorControllerPrivate(const void *p,size_t n) {
    STORAGECOUNT(controller, 1); StorageMark(LEAF_CONTROLLER); return ProductionControllerPrivate(p,n);
}
#define G_Cod1EntityStorageProtected ProductionStorageProtected
#include "actor_controller_storage_wrapper.inc"
#undef G_Cod1EntityStorageProtected
#undef ActorOverlap
int G_Cod1EntityStorageProtected(const void *p,size_t n) {
    STORAGECOUNT(wrapper, 1); return ProductionStorageProtected(p,n);
}

/* Guards put real typed objects away from each other's one-past boundaries. */
static struct { char pre[32]; cod1ActorRecord_t value; char post[32]; } beforeStore, stageStore;
static struct { char pre[32]; gentity_t value; char post[32]; } entityStore;
static struct { char pre[32]; C1ControllerExpected value; char post[32]; } expectedStore;
static struct { char pre[32]; c1atl14Node_t value[C1GA_COUNT]; char post[32]; } nodeStore;
static struct { char pre[32]; C1GANameEntry value[C1GA_COUNT]; char post[32]; } nameStore;
static struct { char pre[32]; C1GANotifyState value; char post[32]; } notifyStore;
static void StorageSetup(int occupied) {
    memset(&cod1ControllerOperation,0,sizeof(cod1ControllerOperation));
    memset(&cod1ControllerProviderGate,0,sizeof(cod1ControllerProviderGate));
    memset(&cod1SpawnControllerScope,0,sizeof(cod1SpawnControllerScope));
    memset(&cod1PlacedControllerScope,0,sizeof(cod1PlacedControllerScope));
    memset(fixtureRanges,0,sizeof(fixtureRanges)); storageTraceLength = 0;
    cod1PlacedInitBusy = cod1PlacedInitCancelled = 0;
    if (occupied) {
        memset(&beforeStore.value,0,sizeof(beforeStore.value)); memset(&stageStore.value,0,sizeof(stageStore.value));
        memset(&entityStore.value,0,sizeof(entityStore.value)); memset(&expectedStore.value,0,sizeof(expectedStore.value));
        memset(nodeStore.value,0,sizeof(nodeStore.value)); memset(nameStore.value,0,sizeof(nameStore.value));
        memset(&notifyStore.value,0,sizeof(notifyStore.value));
        cod1ControllerOperation.before = &beforeStore.value; cod1ControllerOperation.stage = &stageStore.value;
        cod1ControllerOperation.entity = &entityStore.value; cod1ControllerOperation.expected = &expectedStore.value;
        expectedStore.value.generic.nodes = nodeStore.value;
        expectedStore.value.generic.names = nameStore.value; expectedStore.value.generic.notify = &notifyStore.value;
    }
}
static void StorageExpect(const void *p,size_t n,int expected,int wrapper) {
    int actual;
    storageTraceLength = 0;
    actual = wrapper ? G_Cod1EntityStorageProtected(p,n) : ActorControllerPrivate(p,n);
    if (actual != expected) fprintf(stderr,"storage case=%u wrapper=%d n=%zu expected=%d actual=%d\n",storageCases,wrapper,n,expected,actual);
    CHECK(actual == expected); ++storageCases;
}
static void StorageTracePrefix(unsigned count) {
    unsigned i; CHECK(storageTraceLength == count);
    for (i=0;i<count;++i) CHECK(storageTrace[i] == fullTrace[i]);
}
static void StorageRange(const void *p,size_t n,int controller) {
    StorageExpect(p,1,1,1); StorageExpect((const char *)p+n-1,1,1,1);
    StorageExpect(p,n,1,1); StorageExpect(p,0,0,1); CHECK(!storageTraceLength);
    if (controller) { StorageExpect(p,1,1,0); StorageExpect((const char *)p+n-1,1,1,0); }
}
static void StorageFunctional(void) {
    unsigned i, leaf; FixtureRange actual[24]; unsigned count = 0;
    StorageSetup(1);
    StorageExpect(callerInput,1,0,1); StorageTracePrefix(sizeof(fullTrace)/sizeof(*fullTrace));
    printf("TRACE wrapper disjoint:"); for(i=0;i<storageTraceLength;++i) printf(" %u",storageTrace[i]); puts("");
    StorageExpect(NULL,0,0,1); CHECK(!storageTraceLength);
    StorageExpect(callerInput,0,0,0);
    CHECK(storageTraceLength==2 && storageTrace[0]==LEAF_CONTROLLER && storageTrace[1]==LEAF_ANIMATION);
    StorageExpect((const void *)(uintptr_t)UINTPTR_MAX,SIZE_MAX,0,1); /* size is nonzero: classify, never dereference input. */
    StorageExpect(NULL,1,0,1); StorageTracePrefix(sizeof(fullTrace)/sizeof(*fullTrace));
    for (i=0;i<sizeof(fullTrace)/sizeof(*fullTrace);++i) {
        leaf=fullTrace[i]; if(leaf==LEAF_CONTROLLER) continue;
        fixtureRanges[leaf].pointer=callerInput; fixtureRanges[leaf].bytes=sizeof(callerInput);
        StorageExpect(callerInput,1,1,1); StorageTracePrefix(i+1);
        fixtureRanges[leaf].pointer=NULL; fixtureRanges[leaf].bytes=0;
    }
#define CONTROLLER_RANGE(p) do { actual[count].pointer=(p); actual[count++].bytes=sizeof(*(p)); } while(0)
    CONTROLLER_RANGE(&g_cod1AIDebugThreat); CONTROLLER_RANGE(&cod1SpawnControllerScope);
    CONTROLLER_RANGE(&cod1PlacedControllerScope); CONTROLLER_RANGE(&cod1PlacedInitBusy);
    CONTROLLER_RANGE(&cod1PlacedInitCancelled); CONTROLLER_RANGE(&cod1ControllerHost);
    CONTROLLER_RANGE(&cod1ControllerProviderGate); CONTROLLER_RANGE(&cod1ControllerOperation);
    CONTROLLER_RANGE(&beforeStore.value); CONTROLLER_RANGE(&stageStore.value);
    CONTROLLER_RANGE(&entityStore.value); CONTROLLER_RANGE(&expectedStore.value);
    actual[count].pointer=nodeStore.value; actual[count++].bytes=sizeof(nodeStore.value);
    actual[count].pointer=nameStore.value; actual[count++].bytes=sizeof(nameStore.value);
    CONTROLLER_RANGE(&notifyStore.value);
#undef CONTROLLER_RANGE
    for(i=0;i<count;++i) StorageRange(actual[i].pointer,actual[i].bytes,1);
    StorageExpect(&cod1ControllerOperation.frameBefore, sizeof(cod1ControllerOperation.frameBefore),1,0);
    StorageExpect(&cod1ControllerOperation.recordBefore, sizeof(cod1ControllerOperation.recordBefore),1,0);
    StorageExpect(&expectedStore.value.frame,sizeof(expectedStore.value.frame),1,0);
    StorageExpect(&expectedStore.value.record,sizeof(expectedStore.value.record),1,0);
    StorageRange(scriptModelThreads,sizeof(scriptModelThreads),0);
    StorageRange(&cod1CarbineSpawn,sizeof(cod1CarbineSpawn),0);
    StorageRange(&cod1CarbineSpawnEpoch,sizeof(cod1CarbineSpawnEpoch),0);
    StorageRange(&fixturePlayerHost,sizeof(fixturePlayerHost),0);
    StorageRange(&fixtureEntityHost,sizeof(fixtureEntityHost),0);
    StorageRange(&fixtureAccessHost,sizeof(fixtureAccessHost),0);
    StorageRange(&fixtureControlHost,sizeof(fixtureControlHost),0);
    StorageRange(&fixtureActorThreadHost,sizeof(fixtureActorThreadHost),0);
    StorageRange(&fixtureScriptThreadHost,sizeof(fixtureScriptThreadHost),0);
    StorageRange(&g_gametype,sizeof(g_gametype),0);
    /* A zero-size wrapper must not inspect even unavailable controller state. */
    cod1ControllerOperation.expected=(C1ControllerExpected *)(uintptr_t)1;
    StorageExpect(callerInput,0,0,1); CHECK(!storageTraceLength); StorageSetup(1);
    /* Frame/expected ranges remain private with idle and cancelled flags. */
    cod1ControllerOperation.busy=0; cod1ControllerOperation.cancelled=0;
    StorageExpect(&expectedStore.value,1,1,0);
    cod1ControllerOperation.busy=1; cod1ControllerOperation.cancelled=1;
    StorageExpect(&expectedStore.value,1,1,0);
    StorageSetup(1); expectedStore.value.readTreeRevision=UINT64_MAX;
    StorageExpect(nameStore.value+C1GA_COUNT-1,sizeof(*nameStore.value),1,0);
    expectedStore.value.readTreeRevision=0; StorageExpect(nameStore.value+C1GA_COUNT-1,sizeof(*nameStore.value),1,0);
    for(i=0;i<3;++i) {
        notifyStore.value.nameCount=i==0?0:(i==1?C1GA_COUNT:C1GA_COUNT+1);
        StorageExpect((const char *)nameStore.value+sizeof(nameStore.value)-1,1,1,0);
    }
    expectedStore.value.generic.notify=NULL;
    StorageExpect(nameStore.value+C1GA_COUNT-1,sizeof(*nameStore.value),1,0);
    CHECK(!ActorGenericNamesPrivate(callerInput,1,NULL)); ++storageCases;
    expectedStore.value.generic.names=NULL;
    CHECK(!ActorGenericNamesPrivate(nameStore.value,1,&expectedStore.value.generic)); ++storageCases;
    StorageSetup(0); StorageExpect(callerInput,1,0,0); StorageExpect(callerInput,1,0,1);
    StorageSetup(1);
    /* Protected-range boundaries use actual objects, not pointer probes. */
    StorageExpect(beforeStore.pre+sizeof(beforeStore.pre)-1,1,0,0);
    StorageExpect(beforeStore.pre+sizeof(beforeStore.pre)-1,2,1,0);
    StorageExpect(beforeStore.post,1,0,0);
    StorageExpect((char *)&beforeStore.value+sizeof(beforeStore.value)-1,2,1,0);
    StorageExpect(nameStore.pre+sizeof(nameStore.pre)-1,1,0,0);
    StorageExpect(nameStore.pre+sizeof(nameStore.pre)-1,2,1,0);
    StorageExpect(nameStore.post,1,0,0);
}
static void StorageOverlapCases(void) {
    CHECK(!ActorOverlap(NULL,SIZE_MAX,(void *)1000,20));
    CHECK(!ActorOverlap((void *)1000,0,(void *)1000,20));
    CHECK(!ActorOverlap((void *)1000,10,(void *)1010,1));
    CHECK(ActorOverlap((void *)1000,10,(void *)1009,1));
    CHECK(ActorOverlap((void *)1009,1,(void *)1000,10));
    CHECK(!ActorOverlap((void *)1010,1,(void *)1000,10));
    CHECK(ActorOverlap((void *)1000,SIZE_MAX,(void *)2000,16));
    CHECK(!ActorOverlap((void *)(uintptr_t)(UINTPTR_MAX-4),8,(void *)1000,16));
    CHECK(ActorOverlap((void *)(uintptr_t)(UINTPTR_MAX-4),8,(void *)(uintptr_t)(UINTPTR_MAX-1),1));
    storageCases+=9;
}
static void StorageLifetimeCases(void) {
    cod1ActorRecord_t *old,*fresh; C1ControllerExpected *expected; uintptr_t address; int reused;
    StorageSetup(0); old=malloc(sizeof(*old)); CHECK(old); address=(uintptr_t)old;
    cod1ControllerOperation.before=old; StorageExpect(old,1,1,0);
    cod1ControllerOperation.before=NULL; free(old);
    StorageExpect((const void *)address,1,0,0); /* Input address is compared, never read. */
    fresh=malloc(sizeof(*fresh)); CHECK(fresh); reused=(uintptr_t)fresh==address;
    cod1ControllerOperation.before=fresh; StorageExpect(fresh,1,1,0);
    cod1ControllerOperation.before=NULL; free(fresh);
    expected=calloc(1,sizeof(*expected)); CHECK(expected); address=(uintptr_t)expected;
    cod1ControllerOperation.expected=expected; StorageExpect(expected,1,1,0);
    cod1ControllerOperation.expected=NULL; free(expected); StorageExpect((const void *)address,1,0,0);
    printf("LIFECYCLE allocator_reused_actor_address=%d input_bytes_read=0\n",reused);
}
static void StoragePrintCounters(void) {
    unsigned i;
    printf("CONTROLLER_STORAGE_COUNTERS {\"wrapper_checks\":%" PRIu64 ",\"controller_checks\":%" PRIu64
        ",\"names_checks\":%" PRIu64 ",\"production_overlap_calls\":%" PRIu64
        ",\"input_requested_bytes\":%" PRIu64 ",\"protected_requested_bytes\":%" PRIu64
        ",\"fixture_leaf_calls\":%" PRIu64 ",\"leaf_calls\":[",storageCounts.wrapper,storageCounts.controller,
        storageCounts.names,storageCounts.overlap,storageCounts.inputBytes,storageCounts.protectedBytes,storageCounts.leaves);
    for(i=1;i<LEAF_COUNT;++i) printf("%s%" PRIu64,i==1?"":",",storageCounts.leaf[i]); puts("]}");
}
static int StorageBenchmark(int argc,char **argv) {
    unsigned iterations,mode,i,occupied=1; uint64_t accepted=0,checksum=0;
    int (*volatile query)(const void *,size_t);
    if(argc<4||argc>5||!(iterations=Positive(argv[2],100000000)))return 2;
    if(!strcmp(argv[3],"wrapper"))mode=0;else if(!strcmp(argv[3],"controller"))mode=1;else return 2;
    if(argc==5){if(!strcmp(argv[4],"empty"))occupied=0;else if(strcmp(argv[4],"occupied"))return 2;}
    storageObserve=traceEnabled=0; StorageSetup(occupied); memset(&storageCounts,0,sizeof(storageCounts));
    query=mode?ActorControllerPrivate:G_Cod1EntityStorageProtected;
    for(i=0;i<iterations;++i){int value=query(callerInput,sizeof(callerInput));accepted+=value==0;checksum=checksum*UINT64_C(16777619)^(unsigned)(value+1);}
    CHECK(accepted==iterations);
    printf("CONTROLLER_STORAGE_BENCHMARK {\"iterations\":%u,\"mode\":%u,\"occupied\":%u,\"accepted\":%" PRIu64 ",\"checksum\":%" PRIu64 "}\n",iterations,mode,occupied,accepted,checksum);
    StoragePrintCounters(); return 0;
}
int main(int argc,char **argv) {
    printf("CONTROLLER_STORAGE_LAYOUT {\"operation\":%zu,\"expected\":%zu,\"provider_gate\":%zu,\"spawn_scope\":%zu,\"placed_scope\":%zu,\"normal_record\":%zu,\"face_frame\":%zu,\"generic_header\":%zu,\"nodes\":%zu,\"names\":%zu,\"notify\":%zu,\"capacity\":%u}\n",
        sizeof(C1ControllerOperation),sizeof(C1ControllerExpected),sizeof(C1ControllerProviderGate),sizeof(C1SpawnControllerScope),sizeof(C1PlacedControllerScope),sizeof(C1NormalRecord),sizeof(C1FaceFrame),sizeof(C1GARecord),sizeof(nodeStore.value),sizeof(nameStore.value),sizeof(C1GANotifyState),C1GA_COUNT);
    if(argc>1)return !strcmp(argv[1],"benchmark")?StorageBenchmark(argc,argv):2;
    StorageFunctional(); StorageOverlapCases(); StorageLifetimeCases();
    printf("PASS actor controller storage cases=%u\n",storageCases); StoragePrintCounters(); return 0;
}
