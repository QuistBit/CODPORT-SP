/* Replay the complete production GAME query and production census/lease code.
 * VM/Session call identity, map/spawner services, completed player receipts and
 * course ownership are controlled host fixtures. Record layouts come from the
 * current GAME headers and registry. See run_actor_float_query_test.py. */
#include "../../src/game/g_local.h"
#include "../../src/game/g_cod1_entity_host.h"
#include "../../src/game/g_cod1_actor.h"
#include "../../src/game/g_cod1_player_lifetime.h"
#include "../../src/game/g_cod1_spawner.h"
#include "../../src/game/cod1_gsc/actor-float-profile.h"
#include "../../src/qcommon/cod1_exact_bytes_r242.h"
#include <errno.h>
#include <inttypes.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CHECK(condition) do { if (!(condition)) { \
    fprintf(stderr, "FAIL line %d: %s\n", __LINE__, #condition); exit(1); } } while (0)

typedef struct {
    uint64_t allocations, allocationFailures, frees, allocatedBytes, live;
    uint64_t copyCalls, copyBytes, zeroCalls, zeroBytes, frameZeroBytes;
    uint64_t exactCalls, exactBytes, leaseChecks, fences;
    uint64_t bufferChecks, hostTimeChecks, exactCallChecks, currentCalls;
    uint64_t censusQueries, censusValidations, playerReads, playerChecks;
} Counters;
static Counters counts;
#ifdef ACTOR_FLOAT_QUERY_TIMING
#define COUNT(field, amount) ((void)0)
#else
#define COUNT(field, amount) (counts.field += (uint64_t)(amount))
#endif
static unsigned functionalCases, callbackNumber, injectAt, nestedRefusals;
static int failAllocation, failPlayerRead, mapAuthority = 1, factoryJumper;
static int traceEnabled = 1, injected, callScope = 1;
static char trace[4096];
static size_t traceLength;
static int injectPoint, mutation;
static void *lastAllocation;
static size_t lastAllocationBytes;
static R243ActorFloatRequest request, sealedRequest;
static R243ActorFloatReply output;
static R243ActorFloatReply *boundOutput = &output;
static char errorText[384];
static cod1PlayerLifetime_t playerLifetimes[MAX_CLIENTS];
static void Mutate(void);

gentity_t g_entities[MAX_GENTITIES];
gclient_t g_clients[MAX_CLIENTS];
level_locals_t level;
vmCvar_t g_gametype;
static uint64_t cod1EntityEpoch;
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static unsigned char cod1EntityRetired[MAX_GENTITIES];
static int cod1EntityReady, cod1EntityActive, cod1EntityCollectionReentered;
static void EntityError(char *, size_t, const char *);
#include "actor_float_layout.inc"
#include "actor_float_core.inc"

static void Mark(char event) {
#ifndef ACTOR_FLOAT_QUERY_TIMING
    if (traceEnabled) {
        CHECK(traceLength + 1 < sizeof(trace));
        trace[traceLength++] = event;
        trace[traceLength] = 0;
    }
#else
    (void)event;
#endif
}
static void Inject(int point) {
    if (!injected && injectPoint == point) {
        injected = 1;
        Mutate();
    }
}

void QDECL G_Printf(const char *format, ...) { (void)format; }
qboolean G_Cod1MapEntities(void) { return mapAuthority ? qtrue : qfalse; }
int G_Cod1SpawnerCapture(const struct gentity_s *entity, GscEntityRef *out) {
    (void)entity; (void)out; return 0;
}
uint64_t G_Cod1SpawnerIntakeIdentity(const GscEntityRef *entity) { (void)entity; return 0; }
int G_Cod1SpawnerCollectAll(GscEntityRef *out, size_t capacity, size_t *used,
                          char *error, size_t size) {
    (void)out; (void)capacity; (void)error; (void)size;
    if (!used) return 0;
    *used = 0; return 1;
}

/* Keep the actual census query/validate implementation behind observable entry
 * wrappers. Captured fixtures have no BSP spawner routes. */
#define G_Cod1AiArrayHost ProductionAiArrayHost
#include "../../src/game/gsc_host/g_cod1_ai_array_host.inc"
#undef G_Cod1AiArrayHost

int G_Cod1PlayerLifetimeRead(const GscEntityRef *entity, cod1PlayerLifetime_t *out) {
    COUNT(playerReads, 1); Mark('G');
    if (failPlayerRead || !entity || !out || entity->slot >= MAX_CLIENTS ||
        !G_Cod1EntitySameAllocation(entity) || !playerLifetimes[entity->slot].completion) return 0;
    *out = playerLifetimes[entity->slot]; return 1;
}
int G_Cod1PlayerLifetimeSameCompleted(const cod1PlayerLifetime_t *life) {
    COUNT(playerChecks, 1); Mark('P');
    return life && life->entity.slot < MAX_CLIENTS && G_Cod1EntitySameAllocation(&life->entity) &&
        !memcmp(life, &playerLifetimes[life->entity.slot], sizeof(*life));
}
static int TrainingJumperAllocation(const GscEntityRef *entity) {
    return factoryJumper && G_Cod1EntitySameAllocation(entity);
}
static int TrainingJumperExitNode(const GscEntityRef *entity, uint64_t assignment,
                                const GscNodeRef *node) {
    (void)node; return factoryJumper && assignment == 7 && G_Cod1EntitySameAllocation(entity);
}
static int TrainingCurrentRoute(const GscEntityRef *entity) {
    return G_Cod1EntitySameAllocation(entity);
}

static int Current(void *context) {
    COUNT(currentCalls, 1); Mark('C');
    if (traceEnabled) {
        ++callbackNumber;
        if (!injected && injectPoint == 'C' && callbackNumber == injectAt) {
            injected = 1; Mutate();
        }
    }
    return context == &request && callScope;
}
int R243ActorFloatExactCallCurrent(const R243ActorFloatRequest *q,
                                 int (*current)(void *), void *context) {
    COUNT(exactCallChecks, 1); Mark('E');
    return q && current == Current && context == &request &&
        !memcmp(q, &sealedRequest, sizeof(*q)) && current(context) == 1 &&
        !memcmp(q, &sealedRequest, sizeof(*q));
}
int R243ActorFloatNativeBuffersCurrent(const R243ActorFloatRequest *q,
    const R243ActorFloatReply *out, const char *error, size_t size,
    int (*current)(void *), void *context) {
    COUNT(bufferChecks, 1); Mark('B');
    return q == &request && out == boundOutput && error == errorText && size == sizeof(errorText) &&
        R243ActorFloatExactCallCurrent(q, current, context);
}
int R243ActorFloatSessionHostTimeCurrent(const R243ActorFloatRequest *q, int hostTime) {
    COUNT(hostTimeChecks, 1); Mark('H');
    return q && q->now >= 0 && q->now <= INT_MAX - 900 && hostTime == q->now + 900 &&
        R243ActorFloatExactCallCurrent(q, Current, &request);
}
int R243ActorFloatValidationRefCurrent(const GscEntityRef *entity) {
    return entity == &request.entity && callScope;
}

static int CensusQuery(void *user, const GscAiArrayRequest *q, GscAiArraySnapshot *out,
    char *error, size_t size, int (*current)(void *), void *context) {
    const GscAiArrayHost *host = ProductionAiArrayHost();
    int accepted;
    (void)user; COUNT(censusQueries, 1); Mark('Q'); Inject('Q');
    accepted = host->query(host->user, q, out, error, size, current, context);
    Mark('q'); Inject('q'); return accepted;
}
static int CensusValidate(void *user, const GscAiArrayRequest *q,
    const GscAiArraySnapshot *expected, char *error, size_t size,
    int (*current)(void *), void *context) {
    const GscAiArrayHost *host = ProductionAiArrayHost();
    int accepted;
    (void)user; COUNT(censusValidations, 1); Mark('V'); Inject('V');
    accepted = host->validate(host->user, q, expected, error, size, current, context);
    Mark('v'); Inject('v'); return accepted;
}
static const GscAiArrayHost *ObservedAiArrayHost(void) {
    static const GscAiArrayHost host = { NULL, CensusQuery, CensusValidate }; return &host;
}

static void *QueryMalloc(size_t size) {
    void *result;
    COUNT(allocations, 1);
    if (failAllocation) { failAllocation = 0; COUNT(allocationFailures, 1); return NULL; }
    result = malloc(size);
    if (result) {
#ifndef ACTOR_FLOAT_QUERY_TIMING
        memset(result, 0xA5, size);
        lastAllocation = result;
        lastAllocationBytes = size;
#endif
        COUNT(allocatedBytes, size); COUNT(live, 1);
    }
    return result;
}
static void QueryFree(void *pointer) {
    if (pointer) { COUNT(frees, 1); COUNT(live, -1); }
    free(pointer);
}
static void *QueryCopy(void *out, const void *input, size_t size) {
    COUNT(copyCalls, 1); COUNT(copyBytes, size); return memcpy(out, input, size);
}
static void *QueryZero(void *out, int value, size_t size) {
    COUNT(zeroCalls, 1); COUNT(zeroBytes, size);
#ifndef ACTOR_FLOAT_QUERY_TIMING
    if ((uintptr_t)out >= (uintptr_t)lastAllocation &&
        (uintptr_t)out - (uintptr_t)lastAllocation < lastAllocationBytes &&
        size <= lastAllocationBytes - ((uintptr_t)out - (uintptr_t)lastAllocation))
        COUNT(frameZeroBytes, size);
#endif
    return memset(out, value, size);
}
static int QueryExact(const void *a, const void *b, size_t size) {
    COUNT(exactCalls, 1); COUNT(exactBytes, size); return R242ExactATRBytesEqual(a, b, size);
}
static int QueryLease(const cod1ActorLease_t *lease) {
    COUNT(leaseChecks, 1); return ActorLeaseValid(lease);
}
#define malloc QueryMalloc
#define free QueryFree
#define memcpy QueryCopy
#define memset QueryZero
#define R242ExactATRBytesEqual QueryExact
#define ActorLeaseValid QueryLease
#define G_Cod1AiArrayHost ObservedAiArrayHost
#include "actor_float_query.inc"
#undef G_Cod1AiArrayHost
#undef ActorLeaseValid
#undef R242ExactATRBytesEqual
#undef memset
#undef memcpy
#undef free
#undef malloc

enum Mutation {
    CHANGE_ACTOR = 1, CHANGE_BODY, DELETE_OWNER, REUSE_SLOT, CHANGE_EPOCH,
    CHANGE_MAP_OWNER, CHANGE_TIME, CHANGE_SPAWNING, CHANGE_RESTART,
    CHANGE_SENTIENT_TEAM, CHANGE_SENTIENT_STAMP, CHANGE_SENTIENT_SERIAL,
    CHANGE_SENTIENT_KIND, CHANGE_SENTIENT_OWNER, CHANGE_REGISTRY,
    CHANGE_DOMAIN_SERIAL, CHANGE_DOMAIN_COMPLETE, CHANGE_DOMAIN_MISSING,
    CHANGE_PLAYER_CONNECT, CHANGE_PLAYER_RECEIPT, CHANGE_BORROWED_REQUEST,
    CURRENT_FALSE, REENTER
};
static void Mutate(void) {
    switch (mutation) {
    case CHANGE_ACTOR: cod1Actors[0].defaults.lifeWords[0] ^= 1; break;
    case CHANGE_BODY: ++g_entities[MAX_CLIENTS].health; break;
    case DELETE_OWNER: g_entities[MAX_CLIENTS].inuse = qfalse; break;
    case REUSE_SLOT:
        ++cod1EntityGeneration[MAX_CLIENTS]; ++cod1ActorSerial;
        ++cod1Actors[0].serial; ++cod1Actors[0].owner.generation;
        ++cod1Sentients[0].serial; ++cod1Sentients[0].owner.generation; break;
    case CHANGE_EPOCH: ++cod1EntityEpoch; break;
    case CHANGE_MAP_OWNER: mapAuthority = 0; break;
    case CHANGE_TIME: ++level.time; break;
    case CHANGE_SPAWNING: level.spawning = qtrue; break;
    case CHANGE_RESTART: level.restarted = qtrue; break;
    case CHANGE_SENTIENT_TEAM: cod1Sentients[1].defaults.team = 2; break;
    case CHANGE_SENTIENT_STAMP: cod1Sentients[1].activation = -1; break;
    case CHANGE_SENTIENT_SERIAL: ++cod1Sentients[1].serial; break;
    case CHANGE_SENTIENT_KIND: cod1Sentients[1].kind = COD1_ACTOR_LEASE_PLAYER; break;
    case CHANGE_SENTIENT_OWNER: ++cod1Sentients[1].owner.generation; break;
    case CHANGE_REGISTRY: cod1ActorByEntity[MAX_GENTITIES - 1] = 1; break;
    case CHANGE_DOMAIN_SERIAL: ++cod1AiDomain.serial; break;
    case CHANGE_DOMAIN_COMPLETE: cod1AiDomain.complete = 0; break;
    case CHANGE_DOMAIN_MISSING: cod1AiDomain.unaccountedRows = 1; break;
    case CHANGE_PLAYER_CONNECT: g_clients[0].pers.connected = CON_DISCONNECTED; break;
    case CHANGE_PLAYER_RECEIPT: ++playerLifetimes[0].completion; break;
    case CHANGE_BORROWED_REQUEST: ++request.call; break;
    case CURRENT_FALSE: callScope = 0; break;
    case REENTER: {
        R243ActorFloatReply nested = { UINT32_C(0xbad0bad0) };
        CHECK(r243ActorFloatGameActive);
        CHECK(!r243_actor_float_game_query(NULL, &request, &nested, errorText,
                                         sizeof(errorText), Current, &request));
        CHECK(nested.bits == UINT32_C(0xbad0bad0)); ++nestedRefusals; break;
    }
    default: CHECK(0);
    }
}

static void Setup(unsigned actors, unsigned players, unsigned method) {
    unsigned i;
    CHECK(!r243ActorFloatGameActive && !counts.live);
    CHECK(actors >= 1 && actors <= COD1_ACTOR_CAPACITY && players <= 4);
    memset(g_entities, 0, sizeof(g_entities)); memset(g_clients, 0, sizeof(g_clients));
    memset(&level, 0, sizeof(level)); memset(&g_gametype, 0, sizeof(g_gametype));
    memset(cod1Actors, 0, sizeof(cod1Actors)); memset(cod1Sentients, 0, sizeof(cod1Sentients));
    memset(cod1ActorByEntity, 0, sizeof(cod1ActorByEntity));
    memset(cod1SentientByEntity, 0, sizeof(cod1SentientByEntity));
    memset(cod1EntityGeneration, 0, sizeof(cod1EntityGeneration));
    memset(cod1EntityRetired, 0, sizeof(cod1EntityRetired));
    memset(playerLifetimes, 0, sizeof(playerLifetimes));
    cod1EntityEpoch = 77; cod1EntityReady = cod1EntityActive = 1;
    cod1EntityCollectionReentered = 0; mapAuthority = callScope = 1;
    g_gametype.integer = GT_SINGLE_PLAYER; level.time = 1000;
    level.maxclients = (int)players; level.clients = g_clients;
    level.num_entities = MAX_CLIENTS + actors;
    for (i = 0; i < COD1_ACTOR_CAPACITY; ++i) cod1Actors[i].activation = -1;
    for (i = 0; i < COD1_SENTIENT_CAPACITY; ++i) cod1Sentients[i].activation = -1;
    for (i = 0; i < actors + players; ++i) {
        unsigned slot = i < actors ? MAX_CLIENTS + i : i - actors;
        GscEntityRef ref;
        memset(&ref, 0, sizeof(ref)); ref.epoch = 77; ref.slot = slot; ref.generation = 1;
        g_entities[slot].inuse = qtrue; g_entities[slot].s.number = (int)slot;
        g_entities[slot].targetname = "runner"; cod1EntityGeneration[slot] = 1;
        cod1Sentients[i].activation = 0; cod1Sentients[i].serial = i + 1;
        cod1Sentients[i].owner = ref; cod1Sentients[i].defaults.team = 1;
        cod1SentientByEntity[slot] = (unsigned char)(i + 1);
        if (i < actors) {
            cod1ActorRecord_t *actor = cod1Actors + i;
            actor->activation = 0; actor->serial = i + 1; actor->owner = ref;
            actor->sentientIndex = i; actor->alive = actor->nativeDataInitialized = actor->dataInitialized = 1;
            cod1ActorByEntity[slot] = (unsigned char)(i + 1);
            cod1Sentients[i].actorIndex = i; cod1Sentients[i].kind = COD1_ACTOR_LEASE_ACTOR;
        } else {
            cod1Sentients[i].actorIndex = COD1_ACTOR_NO_INDEX;
            cod1Sentients[i].kind = COD1_ACTOR_LEASE_PLAYER;
            g_entities[slot].client = g_clients + slot;
            g_clients[slot].pers.connected = CON_CONNECTED;
            playerLifetimes[slot].entity = ref; playerLifetimes[slot].completion = 500 + slot;
            playerLifetimes[slot].activity = 1; playerLifetimes[slot].completed_time = 900;
        }
    }
    cod1ActorSerial = actors + players; cod1AiArrayBusy = cod1AiArrayCancelled = 0;
    Cod1AiDomainBegin(); Cod1AiDomainFinish();
    memset(&request, 0, sizeof(request)); request.entity = cod1Actors[0].owner;
    request.program = 11; request.runtime = 12; request.catalog = 13; request.task = 14;
    request.call = 15; request.now = 100; request.method = method; sealedRequest = request;
    boundOutput = &output; output.bits = UINT32_C(0xdeadbeef);
    memset(errorText, 0, sizeof(errorText));
    callbackNumber = injectAt = nestedRefusals = 0; injectPoint = mutation = injected = 0;
    failAllocation = failPlayerRead = factoryJumper = 0;
    traceLength = 0; trace[0] = 0; r243ActorFloatGameNonce = 0;
}
static int Query(void) {
    int accepted = r243_actor_float_game_query(NULL, &request, boundOutput, errorText,
                                             sizeof(errorText), Current, &request);
    CHECK(!r243ActorFloatGameActive && !counts.live); ++functionalCases; return accepted;
}
static void Expect(int accepted, uint32_t bits) {
    int actual = Query();
    if (actual != accepted) fprintf(stderr,
        "case=%u method=%u expected=%d actual=%d point=%c mutation=%d at=%u callbacks=%u trace=%s error=%s\n",
        functionalCases, request.method, accepted, actual, injectPoint ? injectPoint : '-', mutation,
        injectAt, callbackNumber, trace, errorText);
    CHECK(actual == accepted);
    CHECK(output.bits == (accepted ? bits : UINT32_C(0xdeadbeef)));
}
static void Seal(void) { sealedRequest = request; }

static void SuccessfulCases(void) {
    const char *plain = "BEC" "HEC" "EC" "F" "HEC" "EC" "BEC";
    const char *enemy = "BECHECECG" "FPHECECP" "Q" "FPHECECP" "FPHECECP" "q"
                        "FPHECECP" "BEC" "V" "FPHECECP" "FPHECECP" "vP";
    Setup(4, 1, R243_ACTOR_FLOAT_PATH); Expect(1, 0);
#ifndef ACTOR_FLOAT_QUERY_TIMING
    CHECK(!strcmp(trace, plain));
#endif
    printf("TRACE path=%s\n", trace);
    Setup(4, 1, R243_ACTOR_FLOAT_PATH);
    cod1Actors[0].defaults.pathWords[(0x6f4 - 0x374) / 4] = UINT32_C(0x12340000); Expect(1, 0);
    Setup(4, 1, R243_ACTOR_FLOAT_PATH);
    cod1Actors[0].defaults.pathWords[(0x6f4 - 0x374) / 4] = 1; Expect(0, 0);
    CHECK(strstr(errorText, "nonempty path"));
    Setup(4, 1, COD1_ACTOR_MOTION_ANGLE); Expect(1, 0);
#ifndef ACTOR_FLOAT_QUERY_TIMING
    CHECK(!strcmp(trace, plain));
#endif
    Setup(4, 1, COD1_ACTOR_MOTION_ANGLE);
    cod1Actors[0].motion.active = 1; cod1Actors[0].motion.route.headingValid = 1;
    cod1Actors[0].goal.assigned = 1; cod1Actors[0].goal.assignment = cod1Actors[0].motion.assignment = 7;
    cod1Actors[0].motion.route.heading[1] = 1; Expect(1, UINT32_C(0x42b40000));
    Setup(4, 1, COD1_ACTOR_MOTION_ANGLE);
    factoryJumper = 1; cod1Actors[0].motion.active = 1; cod1Actors[0].motion.route.phase = 2;
    cod1Actors[0].motion.route.tower.length = 1; cod1Actors[0].motion.route.tower.aim[1] = 1;
    cod1Actors[0].goal.assigned = 1; cod1Actors[0].goal.assignment = cod1Actors[0].motion.assignment = 7;
    g_entities[MAX_CLIENTS].r.currentAngles[YAW] = 180; Expect(1, UINT32_C(0xc2b40000));
    Setup(4, 1, R243_ACTOR_FLOAT_ENEMY); Expect(1, UINT32_C(0x4cbebc20));
#ifndef ACTOR_FLOAT_QUERY_TIMING
    if (strcmp(trace, enemy)) fprintf(stderr, "enemy trace actual=%s expected=%s\n", trace, enemy);
    CHECK(!strcmp(trace, enemy));
#endif
    printf("TRACE enemy=%s\n", trace);
    Setup(32, 4, R243_ACTOR_FLOAT_ENEMY); Expect(1, UINT32_C(0x4cbebc20));
    Setup(32, 4, R243_ACTOR_FLOAT_ENEMY);
    cod1Sentients[35].defaults.team = 2; Expect(0, 0);
    CHECK(strstr(errorText, "observation owner HOLD"));
    Setup(4, 1, R243_ACTOR_FLOAT_ENEMY);
    cod1Actors[0].dataInitialized = 0; Expect(1, UINT32_C(0x4cbebc20));
    Setup(4, 1, R243_ACTOR_FLOAT_PATH); cod1Actors[0].dataInitialized = 0; Expect(0, 0);
    Setup(4, 1, R243_ACTOR_FLOAT_ENEMY); cod1Sentients[0].defaults.team = 3; Expect(0, 0);
    CHECK(strstr(errorText, "no-AddFloat"));
    Setup(4, 1, R243_ACTOR_FLOAT_ENEMY);
    cod1Sentients[1].defaults.team = 2; cod1Actors[1].alive = 0;
    cod1Actors[1].nativeDataInitialized = 0;
    CHECK(!cod1Sentients[1].enemyKnown && !cod1Sentients[1].observation54);
    Expect(0, 0); CHECK(strstr(errorText, "observation owner HOLD"));
    Setup(4, 1, R243_ACTOR_FLOAT_ENEMY); cod1Sentients[4].defaults.team = 2; Expect(0, 0);
    CHECK(strstr(errorText, "observation owner HOLD"));
    Setup(4, 1, R243_ACTOR_FLOAT_ENEMY);
    cod1Sentients[35].defaults.team = 2; Expect(1, UINT32_C(0x4cbebc20));
}

static void BoundaryCases(void) {
    static const unsigned methods[] = { R243_ACTOR_FLOAT_PATH, R243_ACTOR_FLOAT_ENEMY, COD1_ACTOR_MOTION_ANGLE };
    static const int mutations[] = { CHANGE_ACTOR, CHANGE_BODY, DELETE_OWNER, REUSE_SLOT,
        CHANGE_EPOCH, CHANGE_MAP_OWNER, CHANGE_TIME, CHANGE_SPAWNING, CHANGE_RESTART,
        CHANGE_BORROWED_REQUEST, CURRENT_FALSE };
    static const int roster[] = { CHANGE_SENTIENT_TEAM, CHANGE_SENTIENT_STAMP, CHANGE_SENTIENT_SERIAL,
        CHANGE_SENTIENT_KIND, CHANGE_SENTIENT_OWNER, CHANGE_REGISTRY, CHANGE_DOMAIN_SERIAL,
        CHANGE_DOMAIN_COMPLETE, CHANGE_DOMAIN_MISSING, CHANGE_PLAYER_CONNECT, CHANGE_PLAYER_RECEIPT };
    unsigned i, j, call, last;
    const char *points = "QqVv";
    for (i = 0; i < sizeof(methods) / sizeof(methods[0]); ++i) {
        Setup(4, 1, methods[i]); CHECK(Query()); last = callbackNumber;
        for (j = 0; j < sizeof(mutations) / sizeof(mutations[0]); ++j) {
            for (call = 4; call <= last; ++call) {
                Setup(4, 1, methods[i]); injectPoint = 'C'; injectAt = call; mutation = mutations[j];
                Expect(0, 0); CHECK(injected);
            }
        }
        Setup(4, 1, methods[i]); injectPoint = 'C'; injectAt = 4; mutation = REENTER;
        Expect(1, methods[i] == R243_ACTOR_FLOAT_ENEMY ? UINT32_C(0x4cbebc20) : 0);
        CHECK(nestedRefusals == 1);
    }
    for (i = 0; i < 4; ++i) {
        for (j = 0; j < sizeof(mutations) / sizeof(mutations[0]); ++j) {
            Setup(4, 1, R243_ACTOR_FLOAT_ENEMY); injectPoint = points[i]; mutation = mutations[j];
            /* A VM-only retirement introduced after the real census callback
             * is checked by the enclosing Session/VM after the GAME return. */
            if (points[i] == 'v' && mutation == CURRENT_FALSE) {
                Expect(1, UINT32_C(0x4cbebc20));
                CHECK(!R243ActorFloatExactCallCurrent(&request, Current, &request));
            } else Expect(0, 0);
            CHECK(injected);
        }
        for (j = 0; j < sizeof(roster) / sizeof(roster[0]); ++j) {
            Setup(4, 1, R243_ACTOR_FLOAT_ENEMY); injectPoint = points[i]; mutation = roster[j];
            Expect(0, 0); CHECK(injected);
        }
        Setup(4, 1, R243_ACTOR_FLOAT_ENEMY); injectPoint = points[i]; mutation = REENTER;
        Expect(1, UINT32_C(0x4cbebc20)); CHECK(nestedRefusals == 1);
    }
    for (j = 0; j < sizeof(roster) / sizeof(roster[0]); ++j) {
        Setup(4, 1, R243_ACTOR_FLOAT_ENEMY); injectPoint = 'C'; injectAt = 16; mutation = roster[j];
        Expect(0, 0); CHECK(injected);
    }
}

static void FailureCases(void) {
    uint64_t nonce;
    R243ActorFloatGameFrame active;
    Setup(4, 1, R243_ACTOR_FLOAT_ENEMY); failAllocation = 1; Expect(0, 0); CHECK(!injected);
    Setup(4, 1, R243_ACTOR_FLOAT_ENEMY); cod1AiDomain.epoch = 0; Expect(0, 0);
    Setup(4, 1, R243_ACTOR_FLOAT_ENEMY); failPlayerRead = 1; Expect(0, 0);
    Setup(4, 1, R243_ACTOR_FLOAT_ENEMY); level.maxclients = MAX_CLIENTS + 1; Expect(0, 0);
    Setup(4, 1, R243_ACTOR_FLOAT_ENEMY);
    CHECK(!r243_actor_float_game_query(NULL, NULL, &output, errorText, sizeof(errorText), Current, &request));
    CHECK(!r243_actor_float_game_query(NULL, &request, NULL, errorText, sizeof(errorText), Current, &request));
    CHECK(!r243_actor_float_game_query(NULL, &request, &output, errorText, sizeof(errorText), NULL, &request));
    CHECK(!r243_actor_float_game_query(NULL, &request, &output, errorText, sizeof(errorText) - 1, Current, &request));
    CHECK(!r243_actor_float_game_query(NULL, &request, &output, (char *)&output, sizeof(output), Current, &request));
    CHECK(!r243_actor_float_game_query(NULL, &request, (R243ActorFloatReply *)&request, errorText, sizeof(errorText), Current, &request));
    CHECK(output.bits == UINT32_C(0xdeadbeef)); functionalCases += 6;
    Setup(4, 1, R243_ACTOR_FLOAT_PATH); request.method = UINT32_MAX; Seal(); Expect(0, 0);
    Setup(4, 1, R243_ACTOR_FLOAT_PATH); request.program = 0; Seal(); Expect(0, 0);
    Setup(4, 1, R243_ACTOR_FLOAT_PATH); request.runtime = 0; Seal(); Expect(0, 0);
    Setup(4, 1, R243_ACTOR_FLOAT_PATH); request.catalog = 0; Seal(); Expect(0, 0);
    Setup(4, 1, R243_ACTOR_FLOAT_PATH); request.call = 0; Seal(); Expect(0, 0);
    Setup(4, 1, R243_ACTOR_FLOAT_PATH); request.entity.slot = MAX_GENTITIES; Seal(); Expect(0, 0);
    Setup(4, 1, R243_ACTOR_FLOAT_PATH); request.entity.generation = 0; Seal(); Expect(0, 0);
    Setup(4, 1, R243_ACTOR_FLOAT_PATH); request.now = -1; Seal(); Expect(0, 0);
    Setup(4, 1, R243_ACTOR_FLOAT_PATH); cod1Actors[0].spatial.busy = 1; Expect(0, 0);
    Setup(4, 1, R243_ACTOR_FLOAT_PATH); cod1Actors[0].dobj.busy = 1; Expect(0, 0);
    Setup(4, 1, R243_ACTOR_FLOAT_PATH); r243ActorFloatGameNonce = UINT64_MAX; Expect(0, 0);
    Setup(4, 1, R243_ACTOR_FLOAT_PATH);
    nonce = r243ActorFloatGameNonce; boundOutput = (R243ActorFloatReply *)&r243ActorFloatGameNonce;
    CHECK(!Query() && nonce == r243ActorFloatGameNonce); boundOutput = &output;
    Setup(4, 1, R243_ACTOR_FLOAT_PATH); r243ActorFloatGameActive = &active;
    CHECK(!r243_actor_float_game_query(NULL, &request, &output, errorText, sizeof(errorText), Current, &request));
    CHECK(r243ActorFloatGameActive == &active && output.bits == UINT32_C(0xdeadbeef));
    r243ActorFloatGameActive = NULL; ++functionalCases;
    Setup(4, 1, R243_ACTOR_FLOAT_PATH); Expect(1, 0);
}

static void PrintLayout(void) {
    printf("LAYOUT {\"frame\":%zu,\"actor\":%zu,\"body\":%zu,\"sentient\":%zu,"
           "\"sentients\":%zu,\"actor_registry\":%zu,\"sentient_registry\":%zu,"
           "\"players\":%zu,\"connected\":%zu,\"census_request\":%zu,\"census\":%zu,"
           "\"sentients_offset\":%zu,\"players_offset\":%zu,\"enemy_block\":%zu}\n",
           sizeof(R243ActorFloatGameFrame), sizeof(cod1ActorRecord_t), sizeof(gentity_t),
           sizeof(cod1SentientRecord_t), sizeof(((R243ActorFloatGameFrame *)0)->sentients),
           sizeof(((R243ActorFloatGameFrame *)0)->actorByEntity),
           sizeof(((R243ActorFloatGameFrame *)0)->sentientByEntity),
           sizeof(((R243ActorFloatGameFrame *)0)->players),
           sizeof(((R243ActorFloatGameFrame *)0)->connected),
           sizeof(GscAiArrayRequest), sizeof(GscAiArraySnapshot),
           offsetof(R243ActorFloatGameFrame, sentients), offsetof(R243ActorFloatGameFrame, players),
           offsetof(R243ActorFloatGameFrame, players) - offsetof(R243ActorFloatGameFrame, sentients));
}
static void PrintCounters(void) {
    printf("COUNTERS {\"allocations\":%" PRIu64 ",\"allocation_failures\":%" PRIu64
           ",\"frees\":%" PRIu64 ",\"allocated_bytes\":%" PRIu64 ",\"live\":%" PRIu64
           ",\"query_memcpy_calls\":%" PRIu64 ",\"query_memcpy_bytes\":%" PRIu64
           ",\"query_memset_calls\":%" PRIu64 ",\"query_memset_bytes\":%" PRIu64
           ",\"frame_zero_bytes\":%" PRIu64 ",\"exact_calls\":%" PRIu64
           ",\"exact_requested_bytes\":%" PRIu64 ",\"lease_checks\":%" PRIu64
           ",\"fences\":%" PRIu64 ",\"buffer_checks\":%" PRIu64
           ",\"host_time_checks\":%" PRIu64 ",\"exact_call_checks\":%" PRIu64
           ",\"current_callbacks\":%" PRIu64 ",\"census_queries\":%" PRIu64
           ",\"census_validations\":%" PRIu64 ",\"player_reads\":%" PRIu64
           ",\"player_checks\":%" PRIu64 "}\n",
           counts.allocations, counts.allocationFailures, counts.frees, counts.allocatedBytes, counts.live,
           counts.copyCalls, counts.copyBytes, counts.zeroCalls, counts.zeroBytes, counts.frameZeroBytes,
           counts.exactCalls, counts.exactBytes, counts.leaseChecks, counts.fences, counts.bufferChecks,
           counts.hostTimeChecks, counts.exactCallChecks, counts.currentCalls, counts.censusQueries,
           counts.censusValidations, counts.playerReads, counts.playerChecks);
}
static unsigned Positive(const char *text, unsigned limit) {
    char *end; unsigned long value;
    errno = 0; value = strtoul(text, &end, 10);
    if (errno || !*text || *end || text[0] == '-' || !value || value > limit) return 0;
    return (unsigned)value;
}
static int Benchmark(int argc, char **argv) {
    unsigned iterations, rows, actors, players, method = R243_ACTOR_FLOAT_ENEMY, i;
    uint64_t checksum = 0;
    if (argc < 4 || argc > 5 || !(iterations = Positive(argv[2], 10000000)) ||
        !(rows = Positive(argv[3], 36))) return 2;
    if (argc == 5) {
        if (!strcmp(argv[4], "path")) method = R243_ACTOR_FLOAT_PATH;
        else if (!strcmp(argv[4], "motion")) method = COD1_ACTOR_MOTION_ANGLE;
        else if (strcmp(argv[4], "enemy")) return 2;
    }
    actors = rows > 32 ? 32 : rows; players = rows - actors;
    traceEnabled = 0; Setup(actors, players, method); memset(&counts, 0, sizeof(counts));
    for (i = 0; i < iterations; ++i) {
        CHECK(r243_actor_float_game_query(NULL, &request, &output, errorText,
                                        sizeof(errorText), Current, &request));
        CHECK(output.bits == (method == R243_ACTOR_FLOAT_ENEMY ? UINT32_C(0x4cbebc20) : 0));
        checksum = (checksum * UINT64_C(16777619)) ^ output.bits;
    }
    CHECK(!counts.live && !r243ActorFloatGameActive);
    printf("BENCHMARK {\"iterations\":%u,\"active_sentients\":%u,\"method\":%u,"
           "\"checksum\":%" PRIu64 ",\"snapshot_assignment_bytes_per_query\":%zu}\n",
           iterations, rows, method, checksum,
           sizeof(cod1ActorRecord_t) + sizeof(gentity_t) +
           (method == R243_ACTOR_FLOAT_ENEMY ? 0 : sizeof(cod1SentientRecord_t)));
    PrintCounters(); return 0;
}
int main(int argc, char **argv) {
    PrintLayout();
#ifdef ACTOR_FLOAT_QUERY_TIMING
    puts("MODE timing counters=0 malloc_poison=0");
#else
    puts("MODE functional counters=1 malloc_poison=0xA5");
#endif
    if (argc > 1) return !strcmp(argv[1], "benchmark") ? Benchmark(argc, argv) : 2;
    SuccessfulCases(); BoundaryCases(); FailureCases();
    printf("PASS actor float query functional_cases=%u retained_allocations=%" PRIu64 "\n", functionalCases, counts.live);
    PrintCounters(); return 0;
}
