#include <assert.h>
#include <stdio.h>
#include "../../src/qcommon/cod1_shared_dobj_export.h"

static unsigned missing = UINT32_MAX;
static int clip(unsigned ordinal, float *frequency, uint16_t *loop) {
    if (ordinal == missing) return 0;
    *frequency = ordinal * .25f;
    *loop = (uint16_t)(ordinal & 1);
    return 1;
}

int main(void) {
    c1agt14Definition_t defs[7] = {0};
    unsigned order[7] = {0, 6, 5, 4, 3, 2, 1}, i, n;
    c1agf14Topology_t topo;
    c1XAnimTree_t tree = {0};
    c1XAnimTxn_t tx;
    c1spRow_t out[7];
    uint16_t index[7];
    static const unsigned included[] = {2,5,6};
    defs[0].children = 3;
    defs[1].children = 2;
    defs[3].children = 1;
    defs[4].parent = defs[5].parent = 1;
    defs[6].parent = 3;
    assert(C1AGF14_Build(defs, 7, order, &topo));
    assert(C1XAnimInit(&tree, defs, &topo) && C1XAnimStart(&tx, &tree));
    for (i = 0; i < 3; ++i) {
        c1XAnimRow_t *r = C1XAnimEnsure(&tx, included[i], C1XANIM_SERVER, C1XANIM_UNIT_ANCESTORS);
        assert(r);
        r->server.phase = .125f * i;
        r->client.phase = .25f * i;
        r->server.currentWeight = r->client.currentWeight = .75f;
        r->flag.clientType = (uint16_t)(i+1);
    }
    assert(C1XAnimCommit(&tx) && tree.live == 6);
    assert(!C1SP_ExportRows(&tree, out, tree.live-1, index, clip));
    missing = 5;
    assert(!C1SP_ExportRows(&tree, out, tree.live, index, clip));
    missing = UINT32_MAX;
    memset(index, 0xdd, sizeof(index));
    assert(C1SP_ExportRows(&tree, out, tree.live, index, clip));
    assert(index[4] == 0xdddd);
    for (n = 0; n < tree.live; ++n) {
        const c1spRow_t *copy = out+n;
        const c1XAnimRow_t *r = C1XAnimGet(&tree, copy->ordinal);
        assert(r && index[copy->ordinal] == n && copy->generation == r->generation);
        assert(!memcmp(&copy->server,&r->server,sizeof(r->server)));
        assert(!memcmp(&copy->client,&r->client,sizeof(r->client)));
        assert(copy->parent == (n ? index[defs[copy->ordinal].parent] : C1SP_NONE));
        assert(copy->firstChild == (r->firstChild == C1SP_NONE ? C1SP_NONE : index[r->firstChild]));
        assert(copy->nextSibling == (r->nextSibling == C1SP_NONE ? C1SP_NONE : index[r->nextSibling]));
        assert(copy->clientType == r->flag.clientType);
        if (copy->leaf) assert(copy->frequency == copy->ordinal * .25f);
    }
    C1XAnimDestroy(&tree);
    puts("Shared DObj export: both banks, live row order, identity and missing resource checks passed");
    return 0;
}
