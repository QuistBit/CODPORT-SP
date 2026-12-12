/* Compare the existing sparse XAnim clock to the isolated retail leaf witness. */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "cod1_xanim_clock.h"

static c1agc14Step_t packet;

static void Step(c1XAnimTree_t *tree, const c1anm14Metadata_t *metadata, int notify,
                 unsigned resume, unsigned count, int cursor, float used, float phase) {
    c1XAnimTxn_t tx;
    const c1anm14Metadata_t *catalog[] = {NULL, metadata};
    const float frequency[] = {0, 5.0f};
    const c1XAnimRow_t *row;

    assert(C1XAnimStart(&tx, tree));
    assert(C1XAnimStep(&tx, catalog, frequency, .05f, 1, notify, &packet));
    assert(packet.resume == resume && packet.count == count && packet.usedDt == used);
    if (count) {
        assert(packet.event[0].node == 1 && packet.event[0].leaf == 1 &&
               packet.event[0].notify == 2 && packet.event[0].payload == 1);
    }
    assert(C1XAnimCommit(&tx));
    row = C1XAnimGet(tree, 1);
    assert(row && row->server.oldPhase == .125f && row->server.phase == phase);
    assert(row->flag.cursor == cursor);
    printf("step notify=%d resume=%u count=%u used=%.9g phase=%.9g cursor=%d\n",
           notify, resume, count, used, phase, cursor);
}

static void Setup(c1XAnimTree_t *tree, const c1agt14Definition_t *definitions,
                  const c1agf14Topology_t *topology) {
    c1XAnimTxn_t tx;
    c1XAnimRow_t *root, *leaf;

    assert(C1XAnimInit(tree, definitions, topology));
    assert(C1XAnimStart(&tx, tree));
    root = C1XAnimEnsure(&tx, 0, C1XANIM_SERVER, C1XANIM_ZERO_ANCESTORS);
    assert(root);
    root->server.currentWeight = root->server.goalWeight = root->server.rate = 1.0f;
    leaf = C1XAnimEnsure(&tx, 1, C1XANIM_SERVER, C1XANIM_ZERO_ANCESTORS);
    assert(leaf);
    leaf->server.phase = leaf->server.oldPhase = .125f;
    leaf->server.currentWeight = leaf->server.goalWeight = leaf->server.rate = 1.0f;
    leaf->flag.token = 2;
    leaf->flag.cursor = 0;
    assert(C1XAnimCommit(&tx));
}

int main(void) {
    const c1agt14Definition_t definitions[2] = {{.children = 1}, {.parent = 0}};
    const unsigned order[2] = {0, 1};
    c1agf14Topology_t topology;
    c1anm14Metadata_t metadata = {0};
    c1XAnimTree_t tree = {0};

    metadata.magic = C1ANM14_MAGIC;
    metadata.count = 2;
    metadata.authoredCount = 1;
    metadata.frequency = 5.0f;
    metadata.notes[0].token = 1;
    metadata.notes[0].phase = .1875f;
    metadata.notes[1].token = 2;
    metadata.notes[1].phase = 1.0f;
    strcpy(metadata.payload[0], "test_marker");
    strcpy(metadata.payload[1], "end");
    assert(C1AGM14_Valid(&metadata));
    assert(C1AGF14_Build(definitions, 2, order, &topology));

    Setup(&tree, definitions, &topology);
    Step(&tree, &metadata, 1, 1, 1, 1, .0135f, .1925f);
    Step(&tree, &metadata, 1, 0, 0, 1, .05f, .375f);
    C1XAnimDestroy(&tree);

    Setup(&tree, definitions, &topology);
    Step(&tree, &metadata, 0, 0, 0, 0, .05f, .375f);
    C1XAnimDestroy(&tree);

    puts("PASS sparse XAnim retail prediction leaf");
    return 0;
}
