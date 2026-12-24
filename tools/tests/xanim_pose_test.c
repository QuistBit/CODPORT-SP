#include <assert.h>
#include <stdio.h>
#include "cod1_xanim_pose.h"
#include "cod1_actor_source_order14.h"
#include "cod1_actor_source_pose_payload14.h"

static c1agt14Definition_t defs[C1ASP14_CATALOG];
static c1atl14Node_t dense[C1ASP14_CATALOG];
static c1agf14Topology_t topology;
static unsigned order[C1ASP14_CATALOG];
static int first[C1ASP14_CATALOG], next[C1ASP14_CATALOG];
static c1XAnimTree_t tree;
static unsigned matches, refusals, maxPacket;

static void Set(c1XAnimTxn_t *tx, unsigned source, float weight, float phase) {
    c1XAnimRow_t *row = C1XAnimEnsure(tx, source, C1XANIM_SERVER, C1XANIM_ZERO_ANCESTORS);
    assert(row);
    dense[source].phase = phase;
    dense[source].currentWeight = weight;
    row->server = dense[source];
    row->client.currentWeight = 1;
    row->client.phase = .321f;
}

static void SetPath(c1XAnimTxn_t *tx, unsigned n, float phase) {
    Set(tx, n, (n % 7 + 1) / 7.f, phase);
    while (n) {
        n = defs[n].parent;
        Set(tx, n, n ? (n % 11 + 1) / 11.f : 1.f, .625f);
    }
}

static void Begin(void) {
    memset(dense, 0, sizeof(dense));
    assert(C1XAnimInit(&tree, defs, &topology));
}

static int Compare(void) {
    c1asp14Packet_t a, b, before;
    c1asp14Decoded_t da, db, saved;
    int expected, actual;
    memset(&b, 0x75, sizeof(b)); before = b;
    memset(&db, 0x31, sizeof(db)); saved = db;
    expected = C1ASP14_CollectDecoded(defs, dense, C1ASP14_CATALOG, &a, &da);
    actual = C1XAnimCollectPose(&tree, &b, &db);
    assert(expected == actual);
    if (expected) {
        assert(!memcmp(&a, &b, sizeof(a)) && !memcmp(&da, &db, sizeof(da)));
        memset(&b, 0xff, sizeof(b));
        assert(C1XAnimCollectPose(&tree, &b, NULL) && !memcmp(&a, &b, sizeof(a)));
        ++matches;
        if (a.count > maxPacket) maxPacket = a.count;
    } else {
        assert(!memcmp(&before, &b, sizeof(b)) && !memcmp(&saved, &db, sizeof(db)));
        assert(!C1XAnimCollectPose(&tree, &b, NULL) && !memcmp(&before, &b, sizeof(b)));
        ++refusals;
    }
    return actual;
}

static void SingleLeaves(void) {
    unsigned id;
    for (id = 0; id < C1ASP14_RESOURCES; ++id) {
        unsigned source = c1asp14Source[id];
        c1XAnimTxn_t tx;
        c1asp14Packet_t packet, copy;
        c1asp14Decoded_t decoded;
        float payload[C1ASP14_WORDS];
        assert(source < C1ASP14_CATALOG && c1asp14Definition[source].leaf == (int)id);
        assert(c1asp14Name[id] && c1asp14Name[id][0]);
        Begin();
        assert(C1XAnimStart(&tx, &tree));
        SetPath(&tx, source, .375f);
        assert(C1XAnimCommit(&tx));
        assert(C1XAnimCollectPose(&tree, &packet, &decoded));
        assert(C1ASP14_EncodePayload(&packet, payload));
        assert(C1ASP14_DecodePayload(payload, &copy));
        assert(!memcmp(&packet, &copy, sizeof(copy)) && C1ASP14_Decode(&copy, &decoded));
        assert(decoded.leaves == 1 && decoded.resource[0] == id);
        C1XAnimDestroy(&tree);
    }
}

/* A rifle can be cycled while the legs and facial script keep blending.
 * SingleLeaves by itself cannot catch losing the entire upperbody group. */
static void UpperBody(void) {
    static const char *names[] = {
        "upperbody_rechamber", "reload_stand_rifle_upperbody",
        "pistol_stand_reload_upperbody", "pistol_crouch_reload_upperbody"
    };
    unsigned j;
    for (j = 0; j < sizeof(names) / sizeof(*names); ++j) {
        unsigned n = 9 + j;
        int id = c1asp14Definition[n].leaf;
        c1XAnimTxn_t tx;
        c1asp14Packet_t packet, copy;
        c1asp14Decoded_t decoded;
        float payload[C1ASP14_WORDS];
        assert(c1asp14Definition[n].parent == 8 && id >= 0 && id < C1ASP14_RESOURCES);
        assert(!strcmp(c1asp14Name[id], names[j]));
        Begin();
        assert(C1XAnimStart(&tx, &tree));
        SetPath(&tx, n, .125f);
        SetPath(&tx, 187, .5f);
        SetPath(&tx, 1612, 0);
        SetPath(&tx, 1620, .75f);
        assert(C1XAnimCommit(&tx) && Compare());
        assert(C1XAnimCollectPose(&tree, &packet, &decoded));
        assert(C1ASP14_EncodePayload(&packet, payload) && C1ASP14_DecodePayload(payload, &copy));
        assert(C1ASP14_Decode(&copy, &decoded) && decoded.leaves == 4);
        assert(c1asp14Source[decoded.resource[0]] == n && c1asp14Source[decoded.resource[1]] == 187);
        assert(c1asp14Source[decoded.resource[2]] == 1612 && c1asp14Source[decoded.resource[3]] == 1620);
        C1XAnimDestroy(&tree);
    }
}

/* Full-body rifle cycling can start while crouch/stand aim fades out.
 * Both body leaves must survive the same packet as the facial layer. */
static void Rechamber(void) {
    unsigned n;
    for (n = 73; n <= 74; ++n) {
        const int id = c1asp14Definition[n].leaf;
        c1XAnimTxn_t tx;
        c1asp14Packet_t packet;
        c1asp14Decoded_t decoded;
        assert(id >= 0 && id < C1ASP14_RESOURCES);
        assert(!strcmp(c1asp14Name[id], n == 73 ? "stand_rechamber" : "crouch_rechamber"));
        Begin();
        assert(C1XAnimStart(&tx, &tree));
        SetPath(&tx, n, 0);
        SetPath(&tx, 131, .95f);
        SetPath(&tx, 1621, .5f);
        assert(C1XAnimCommit(&tx) && Compare());
        assert(C1XAnimCollectPose(&tree, &packet, &decoded) && decoded.leaves == 3);
        assert(c1asp14Source[decoded.resource[0]] == n);
        assert(c1asp14Source[decoded.resource[1]] == 131);
        assert(c1asp14Source[decoded.resource[2]] == 1621);
        C1XAnimDestroy(&tree);
    }
}

/* Reuse the same source channels for a mounted actor and its outgoing
 * blend. Cover the two heights and two yaw samples in each of two groups,
 * plus an independent facial clip. No positional role for a resource id. */
static void TurretBlends(void) {
    const unsigned pair[3][8] = {
        {1402,1403,1410,1411,1427,1428,1435,1436},
        {1344,1345,1350,1351,1363,1364,1369,1370},
        {1363,1364,1369,1370,1382,1383,1388,1389}
    };
    unsigned p, n, k, linked = 0;
    for (n = 1; n < C1ASP14_CATALOG; ++n) {
        if (defs[n].children) continue;
        if (n == 48 || n == 49) {
            assert(c1asp14Definition[n].leaf == -2);
            continue;
        }
        assert(c1asp14Definition[n].leaf >= 0);
        if (C1AGT14_Descendant(defs, n, 1339)) ++linked;
    }
    assert(linked == 117);
    for (p = 0; p < 3; ++p) {
        c1XAnimTxn_t tx;
        c1asp14Packet_t packet, copy;
        c1asp14Decoded_t decoded;
        float payload[C1ASP14_WORDS];
        Begin();
        assert(C1XAnimStart(&tx, &tree));
        for (k = 0; k < 8; ++k)
            SetPath(&tx, pair[p][k], (k + 1) / 16.f);
        SetPath(&tx, 1901, .875f);
        assert(C1XAnimCommit(&tx) && Compare());
        assert(C1XAnimCollectPose(&tree, &packet, &decoded));
        assert(C1ASP14_EncodePayload(&packet, payload));
        assert(C1ASP14_DecodePayload(payload, &copy));
        assert(!memcmp(&packet, &copy, sizeof(copy)) && C1ASP14_Decode(&copy, &decoded));
        assert(decoded.leaves == 9);
        for (k = 0; k < 8; ++k)
            assert(c1asp14Source[decoded.resource[k]] == pair[p][k]);
        assert(c1asp14Source[decoded.resource[8]] == 1901);
        C1XAnimDestroy(&tree);
    }
}

static void Runs(unsigned reverse) {
    unsigned i, s, frontier;
    c1XAnimTxn_t tx;
    if (reverse) for (i = 0; i < C1ASP14_CATALOG; ++i) order[i] = i;
    else assert(C1AGO14_Build(defs, C1ASP14_CATALOG, first, next, order, &frontier));
    assert(C1AGF14_Build(defs, C1ASP14_CATALOG, order, &topology));
    SingleLeaves();
    UpperBody();
    Rechamber();
    TurretBlends();
    for (s = 0; s < C1ASP14_RESOURCES; ++s) {
        Begin();
        assert(C1XAnimStart(&tx, &tree));
        for (i = 0; i < 7; ++i) {
            unsigned id = (s + 37 * i) % C1ASP14_RESOURCES;
            SetPath(&tx, c1asp14Source[id], (float)id / C1ASP14_RESOURCES);
        }
        assert(C1XAnimCommit(&tx) && Compare());
        C1XAnimDestroy(&tree);
    }
    Begin();
    assert(!Compare()); /* no root */
    assert(C1XAnimStart(&tx, &tree));
    SetPath(&tx, 318, -0.f);
    SetPath(&tx, 319, 1.f);
    SetPath(&tx, 48, .875f);
    Set(&tx, 48, 0, .875f); /* client weight remains positive */
    assert(C1XAnimCommit(&tx) && Compare());
    assert(C1XAnimStart(&tx, &tree));
    Set(&tx, 48, 1, .875f); /* unknown active leaf */
    assert(C1XAnimCommit(&tx) && !Compare());
    C1XAnimDestroy(&tree);
    Begin();
    /* Rows can outlive a zeroed branch. Its unknown leaf never enters the
     * request. An independently active known subtree still produces a pose. */
    assert(C1XAnimStart(&tx, &tree));
    SetPath(&tx, 318, 1.f);
    SetPath(&tx, 49, .25f);
    Set(&tx, defs[49].parent, 0, .5f);
    assert(C1XAnimCommit(&tx) && Compare());
    C1XAnimDestroy(&tree);
    Begin();
    for (i = 0; i < C1ASP14_RESOURCES; ++i) {
        assert(C1XAnimStart(&tx, &tree));
        SetPath(&tx, c1asp14Source[i], 1.f);
        assert(C1XAnimCommit(&tx));
        if (!Compare()) break;
    }
    assert(i < C1ASP14_RESOURCES);
    C1XAnimDestroy(&tree);
}

int main(void) {
    unsigned i;
    for (i = 0; i < C1ASP14_CATALOG; ++i) {
        defs[i].parent = c1asp14Definition[i].parent;
        defs[i].children = c1asp14Definition[i].children;
    }
    assert(C1XAnimPoseCatalog(defs, C1ASP14_CATALOG));
    defs[C1ASP14_CATALOG - 1].parent++;
    assert(!C1XAnimPoseCatalog(defs, C1ASP14_CATALOG));
    defs[C1ASP14_CATALOG - 1].parent--;
    Runs(0);
    Runs(1);
    printf("source pose: %u identical packets and decoded poses, %u atomic refusals, "
           "largest packet %u, all %u mapped leaves, native and reversed sibling orders\n",
           matches, refusals, maxPacket, C1ASP14_RESOURCES);
    return 0;
}
