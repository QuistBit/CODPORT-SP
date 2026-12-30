/* Compare the server packet and both copies of every present clock field
 * after each real arithmetic step. Dormant definitions intentionally have no
 * sparse row. Dense sync writes into never-created slots are not observations. */
#include <assert.h>
#include <stdio.h>
#include "cod1_xanim_clock.h"

#define NODE_COUNT 64
#define CLIP_COUNT 4
#define STOCK_CLIP_COUNT 6
typedef struct {
    c1agt14Definition_t defs[NODE_COUNT];
    c1agf14Topology_t topology;
    c1atl14Node_t nodes[NODE_COUNT];
    c1afl14State_t flags[NODE_COUNT];
    const c1anm14Metadata_t *metadata[NODE_COUNT];
    float frequency[NODE_COUNT];
    unsigned char created[NODE_COUNT];
    c1XAnimTree_t tree;
} ClockFixture;

static ClockFixture fixture;
static c1anm14Metadata_t clips[CLIP_COUNT];
static c1anm14Metadata_t stockClips[STOCK_CLIP_COUNT];
static int useStock;
static c1agc14Step_t densePacket, sparsePacket;
static unsigned steps, partials, events, rollbacks, dormantRows, syncStores, repeatedPackets;

static void MakeClips(int overflow) {
    unsigned i, j;
    /* Frequencies from ladder transitions, ladder loops and the port's
     * leaderwalk overlay, plus the zero-interval edge case. */
    static const unsigned intervals[CLIP_COUNT] = {29,20,31,0};
    for (i = 0; i < CLIP_COUNT; ++i) {
        c1anm14Metadata_t *m = clips + i;
        memset(m, 0, sizeof(*m));
        m->count = intervals[i] ? (overflow ? 256 : 5) : 1;
        m->authoredCount = m->count - 1;
        m->frequency = intervals[i] ? (float)(30.0 / intervals[i]) : 0;
        m->loop = i == 1 || i == 2;
        for (j = 0; j < m->count; ++j) {
            static const float phases[] = {0, .14f, .14f, .96f, 1};
            m->notes[j].token = (uint16_t)(j + 1);
            m->notes[j].phase = j == m->count - 1 ? 1 : overflow ? 0 : phases[j];
            strcpy(m->payload[j], j + 1 == m->count ? "end" : "footstep");
        }
        m->magic = C1ANM14_MAGIC;
        assert(C1AGM14_Valid(m));
    }
}

static void Init(unsigned scenario, int overflow) {
    ClockFixture *a = &fixture;
    c1anm14Metadata_t *bank = useStock ? stockClips : clips;
    unsigned count = useStock ? STOCK_CLIP_COUNT : CLIP_COUNT;
    unsigned i, order[NODE_COUNT];
    unsigned seed = scenario / 8;
    float initial = overflow ? 0.f : (scenario & 1) ? .94f : .12f;
    c1XAnimTxn_t tx;
    memset(a, 0, sizeof(*a));
    if (!useStock) MakeClips(overflow);
    /* Source ordinal 8 has parent 0, descendant branch 6, and leaf 1 below
     * that branch. Definition order is neither source nor allocation order. */
    for (i = 1; i < NODE_COUNT; ++i) {
        unsigned parent;
        if (i == 8 || i == 2 || i == 4) parent = 0;
        else if (i == 6) parent = 8;
        else if (i == 45) parent = 4; /* A branch present without children. */
        else parent = i % 3 == 0 ? 2 : i % 2 == 0 ? 8 : 6;
        a->defs[i].parent = parent;
        a->defs[parent].children++;
    }
    a->defs[8].flags = 1u + ((scenario >> 1) & 1);
    a->defs[2].flags = (scenario & 4) ? 2 : 0;
    for (i = 0; i < NODE_COUNT; ++i) {
        unsigned clip = i % count;
        order[i] = (i * 17u + 11u) % NODE_COUNT;
        a->nodes[i].rate = 1;
        a->flags[i].cursor = -1;
        if (a->defs[i].children == 0) {
            a->metadata[i] = bank + clip;
            a->frequency[i] = bank[clip].frequency;
        }
        if (i == 45 || (!a->defs[i].children && i != 1 && (i + seed) % 5 == 0))
            continue;
        a->created[i] = 1;
        a->nodes[i].currentWeight = !i || overflow ? 1.f : (i % 3 + 1) * .25f;
        a->nodes[i].goalWeight = (!overflow && i > 8 && i % 7 == 0) ? 0 : a->nodes[i].currentWeight;
        a->nodes[i].rate = (!i || overflow) ? 1 : (i % 4 + 1) * .54f;
        a->nodes[i].oldPhase = a->nodes[i].phase = initial;
        a->nodes[i].oldCycle = a->nodes[i].cycle = (scenario & 8) ? 65535 : (scenario & 16) ? 32767 : 9;
        if (a->defs[i].children && i != 8) continue;
        if (!overflow && (i + seed) % 3) continue;
        if (i == 8) {
            a->flags[i].descendant = 1;
            clip = 1;
        }
        a->flags[i].token = (uint16_t)(10 + i);
        a->flags[i].cursor = (int16_t)C1ANC14_Cursor(bank[clip].notes, bank[clip].count, initial);
    }
    assert(C1AGF14_Build(a->defs, NODE_COUNT, order, &a->topology));
    assert(C1XAnimInit(&a->tree, a->defs, &a->topology));
    assert(C1XAnimStart(&tx, &a->tree));
    for (i = NODE_COUNT; i-- > 0;) {
        c1XAnimRow_t *row;
        if (!a->created[i]) continue;
        row = C1XAnimEnsure(&tx, i, C1XANIM_SERVER, C1XANIM_ZERO_ANCESTORS);
        assert(row);
    }
    for (i = 0; i < NODE_COUNT; ++i) if (a->created[i]) {
        c1XAnimRow_t *row = C1XAnimEdit(&tx, i);
        assert(row);
        row->server = a->nodes[i];
        row->flag = a->flags[i];
        row->client.rate = 1;
        row->client.currentWeight = .5f;
        if (!overflow && i == 16) {
            row->server.currentWeight = row->server.goalWeight = 0;
            a->nodes[i] = row->server;
        }
    }
    assert(C1XAnimCommit(&tx));
}

static void Compare(unsigned scenario, unsigned iterations) {
    ClockFixture *a = &fixture;
    int owner = !(scenario & 32), notify = !(scenario & 64);
    float dt = scenario & 128 ? .53f : .05f;
    unsigned it, i;
    Init(scenario, 0);
    for (it = 0; it < iterations; ++it) {
        c1XAnimTxn_t tx;
        assert(C1XAnimStart(&tx, &a->tree));
        assert(C1AGC14_AdvanceDisposable(a->defs, a->nodes, a->flags, &a->topology,
                                         a->metadata, a->frequency, dt, owner, notify, &densePacket));
        assert(C1XAnimStep(&tx, a->metadata, a->frequency, dt, owner, notify, &sparsePacket));
        assert(sparsePacket.count == densePacket.count && sparsePacket.resume == densePacket.resume);
        assert(!memcmp(&sparsePacket.usedDt, &densePacket.usedDt, sizeof(float)));
        assert(!memcmp(sparsePacket.event, densePacket.event, densePacket.count * sizeof(*densePacket.event)));
        steps++;
        events += sparsePacket.count;
        partials += sparsePacket.resume;
        if (it && sparsePacket.count) repeatedPackets++;
        assert(C1XAnimCommit(&tx));
        for (i = 0; i < NODE_COUNT; ++i) {
            const c1XAnimRow_t *row = C1XAnimGet(&a->tree, i);
            if (!a->created[i]) {
                assert(!row);
                dormantRows++;
                continue;
            }
            assert(row && !memcmp(&row->server, &a->nodes[i], sizeof(row->server)));
            assert(!memcmp(&row->flag, &a->flags[i], sizeof(row->flag)));
            assert(row->client.currentWeight == .5f);
            if (i == 16 && row->server.phase != row->server.oldPhase) syncStores++;
        }
        if (!sparsePacket.resume) break;
    }
    C1XAnimDestroy(&a->tree);
}

static void Refusal(void) {
    ClockFixture *a = &fixture;
    c1XAnimTxn_t tx;
    unsigned i;
    Init(0, 1);
    assert(C1XAnimStart(&tx, &a->tree));
    assert(!C1AGC14_AdvanceDisposable(a->defs, a->nodes, a->flags, &a->topology, a->metadata,
                                      a->frequency, .05f, 1, 1, &densePacket));
    assert(!C1XAnimStep(&tx, a->metadata, a->frequency, .05f, 1, 1, &sparsePacket));
    assert(sparsePacket.count == 0 && !C1XAnimCommit(&tx));
    C1XAnimDiscard(&tx);
    for (i = 0; i < NODE_COUNT; ++i) if (a->created[i]) {
        const c1XAnimRow_t *row = C1XAnimGet(&a->tree, i);
        assert(row && row->server.phase == 0);
        if (row->flag.token) assert(row->flag.cursor == 0);
    }
    rollbacks++;
    C1XAnimDestroy(&a->tree);
}

static void RestartedSyncCursor(void) {
    ClockFixture *a = &fixture;
    c1XAnimTxn_t tx;
    c1XAnimRow_t *row;
    const c1XAnimRow_t *live;
    unsigned i, cursor;
    Init(8, 0);
    assert(C1XAnimStart(&tx, &a->tree));
    for (i = 0; i < NODE_COUNT; ++i) if (a->created[i]) {
        row = C1XAnimEdit(&tx, i);
        assert(row);
        row->flag.token = 0;
    }
    row = C1XAnimEdit(&tx, 8);
    row->server.phase = row->server.oldPhase = 0;
    row->server.cycle = row->server.oldCycle = 4;
    row->flag.token = 22;
    row->flag.descendant = 1;
    row->flag.cursor = -1;
    row->registrationGeneration = 98;
    assert(C1XAnimCommit(&tx));
    assert(C1XAnimStart(&tx, &a->tree));
    assert(C1XAnimStep(&tx, a->metadata, a->frequency, 0, 1, 1, &sparsePacket));
    assert(!sparsePacket.count && !sparsePacket.resume && C1XAnimRead(&tx, 8)->flag.cursor == 0);
    C1XAnimDiscard(&tx);
    assert(C1XAnimGet(&a->tree, 8)->flag.cursor == -1);
    assert(C1XAnimStart(&tx, &a->tree));
    assert(C1XAnimStep(&tx, a->metadata, a->frequency, .05f, 1, 1, &sparsePacket));
    assert(sparsePacket.resume && sparsePacket.count == 1 && sparsePacket.event[0].node == 8 &&
           sparsePacket.event[0].leaf == 1 && sparsePacket.event[0].notify == 22 &&
           sparsePacket.event[0].payload == 1 && sparsePacket.usedDt == .001f);
    assert(C1XAnimCommit(&tx));
    live = C1XAnimGet(&a->tree, 8);
    assert(live->flag.cursor == 1 && live->registrationGeneration == 98);
    assert(C1XAnimStart(&tx, &a->tree));
    assert(C1XAnimStep(&tx, a->metadata, a->frequency, .05f, 1, 1, &sparsePacket));
    assert(!sparsePacket.count && C1XAnimCommit(&tx));
    assert(C1XAnimNoteCursor(clips + 1, -1, .14f, &cursor) && cursor == 1);
    assert(C1XAnimNoteCursor(clips + 1, -1, .15f, &cursor) && cursor == 3);
    assert(!C1XAnimNoteCursor(clips + 1, -2, .14f, &cursor));
    assert(!C1XAnimNoteCursor(clips + 1, 5, .14f, &cursor));
    assert(!C1XAnimNoteCursor(NULL, -1, 0, &cursor));
    C1XAnimDestroy(&a->tree);
}

static void ReopenedStep(void) {
    ClockFixture *a = &fixture;
    c1XAnimTxn_t tx, stale;
    c1XAnimRow_t *row;
    unsigned i, k, changed = 0;
    Init(128, 0);
    assert(C1XAnimStart(&tx, &a->tree));
    assert(C1XAnimStep(&tx, a->metadata, a->frequency, .53f, 1, 1, &sparsePacket));
    assert(C1AGC14_AdvanceDisposable(a->defs, a->nodes, a->flags, &a->topology, a->metadata,
                                     a->frequency, .53f, 1, 1, &densePacket));
    assert(sparsePacket.resume && densePacket.resume && C1XAnimCommit(&tx));

    /* Model the callback between two GAME entries. An already-open reader
     * belongs to the old revision. Remove the other subscriptions so that
     * only the newly created leaf can choose the next split. */
    assert(C1XAnimStart(&stale, &a->tree));
    assert(C1XAnimStart(&tx, &a->tree));
    for (i = 0; i < NODE_COUNT; ++i) if (a->created[i] && a->flags[i].token) {
        row = C1XAnimEdit(&tx, i);
        assert(row);
        row->flag.token = a->flags[i].token = 0;
    }
    row = C1XAnimEnsure(&tx, 45, C1XANIM_SERVER, C1XANIM_ZERO_ANCESTORS);
    assert(row);
    a->nodes[45].currentWeight = a->nodes[45].goalWeight = 1;
    a->nodes[45].rate = 1;
    a->flags[45].token = 604;
    a->flags[45].cursor = 0;
    row->server = a->nodes[45];
    row->flag = a->flags[45];
    a->created[45] = 1;
    assert(C1XAnimCommit(&tx));
    assert(!C1XAnimStep(&stale, a->metadata, a->frequency, .53f, 1, 1, &sparsePacket));
    assert(!C1XAnimCommit(&stale));
    C1XAnimDiscard(&stale);

    assert(C1XAnimStart(&tx, &a->tree));
    assert(C1XAnimStep(&tx, a->metadata, a->frequency, .53f, 1, 1, &sparsePacket));
    assert(C1AGC14_AdvanceDisposable(a->defs, a->nodes, a->flags, &a->topology, a->metadata,
                                     a->frequency, .53f, 1, 1, &densePacket));
    assert(sparsePacket.count == densePacket.count && sparsePacket.resume == densePacket.resume);
    assert(!memcmp(&sparsePacket.usedDt, &densePacket.usedDt, sizeof(float)));
    for (k = 0; k < sparsePacket.count; ++k) {
        assert(!memcmp(&densePacket.event[k], &sparsePacket.event[k], sizeof(densePacket.event[k])));
        assert(sparsePacket.event[k].node == 45 && sparsePacket.event[k].notify == 604);
        changed++;
    }
    assert(changed && C1XAnimCommit(&tx));
    for (i = 0; i < NODE_COUNT; ++i) if (a->created[i]) {
        assert(!memcmp(&C1XAnimGet(&a->tree, i)->server, &a->nodes[i], sizeof(a->nodes[i])));
        assert(!memcmp(&C1XAnimGet(&a->tree, i)->flag, &a->flags[i], sizeof(a->flags[i])));
    }
    C1XAnimDestroy(&a->tree);
}

#if defined(_MSC_VER) && defined(_M_IX86)
static void CallerFP(void) {
    ClockFixture *a = &fixture;
    c1XAnimTxn_t tx;
    uint32_t mx, hostileMX, afterMX;
    unsigned short cw, hostileCW, afterCW;
    Init(128, 0);
    assert(C1XAnimStart(&tx, &a->tree));
    __asm fnstcw cw
    __asm stmxcsr mx
    hostileMX = mx | 0xe040u;
    hostileCW = (unsigned short)(cw | 0x0c00);
    __asm ldmxcsr hostileMX
    __asm fldcw hostileCW
    assert(C1XAnimStep(&tx, a->metadata, a->frequency, .53f, 1, 1, &sparsePacket));
    __asm stmxcsr afterMX
    __asm fnstcw afterCW
    __asm ldmxcsr mx
    __asm fldcw cw
    assert(afterCW == hostileCW && afterMX == hostileMX);
    assert(C1AGC14_AdvanceDisposable(a->defs, a->nodes, a->flags, &a->topology, a->metadata,
                                     a->frequency, .53f, 1, 1, &densePacket));
    assert(densePacket.count == sparsePacket.count && densePacket.resume == sparsePacket.resume);
    assert(!memcmp(&densePacket.usedDt, &sparsePacket.usedDt, sizeof(float)));
    assert(!memcmp(densePacket.event, sparsePacket.event, densePacket.count * sizeof(*densePacket.event)));
    C1XAnimDiscard(&tx);
    C1XAnimDestroy(&a->tree);
}
#endif


/* Use exactly the metadata and frequency adapter used when GAME opens a
 * locomotion resource. Raw XAnims are read from the user's own pak0.pk3. */
static void StockAssets(char **paths) {
    unsigned i, scenario, oldSteps = steps, oldEvents = events, oldPartials = partials;
    for (i = 0; i < STOCK_CLIP_COUNT; ++i) {
        FILE *file = fopen(paths[i], "rb");
        c1ar14Root_t *root = NULL;
        unsigned char *raw;
        long size;
        assert(file && !fseek(file, 0, SEEK_END));
        size = ftell(file);
        assert(size > 0 && size <= C1AR14_CLIP_LIMIT && !fseek(file, 0, SEEK_SET));
        raw = malloc((size_t)size);
        assert(raw && fread(raw, 1, (size_t)size, file) == (size_t)size);
        fclose(file);
        assert(C1AR14_Decode(raw, (size_t)size, &root));
        assert(C1AGM14_Build(root, &stockClips[i]));
        printf("%s: %u fps / %u intervals, %u authored notes\n",
               paths[i], root->fps, root->intervals, root->noteCount);
        C1AR14_Free(root);
        free(raw);
    }
    useStock = 1;
    for (scenario = 0; scenario < 256; ++scenario) Compare(scenario, 12);
    assert(events > oldEvents && partials > oldPartials);
    printf("stock XAnims: %u differential steps, %u partial, %u events\n",
           steps - oldSteps, partials - oldPartials, events - oldEvents);
}

int main(int argc, char **argv) {
    unsigned scenario;
    for (scenario = 0; scenario < 256; ++scenario) Compare(scenario, 12);
    Refusal();
    ReopenedStep();
    RestartedSyncCursor();
#if defined(_MSC_VER) && defined(_M_IX86)
    CallerFP();
#endif
    assert(partials && events && repeatedPackets && syncStores && dormantRows && rollbacks);
    printf("sparse XAnim: %u differential steps, %u partial, %u events, %u packets on repeated "
           "steps, %u held sync rows, %u absent checks, %u rollback\n",
           steps, partials, events, repeatedPackets, syncStores, dormantRows, rollbacks);
    assert(argc == 1 || argc == 1 + STOCK_CLIP_COUNT);
    if (argc > 1) StockAssets(argv + 1);
    return 0;
}
