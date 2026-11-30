#ifndef COD1_XANIM_POSE_H
#define COD1_XANIM_POSE_H

#include "cod1_xanim_instance.h"
#include "cod1_actor_source_pose14.h"

/* The wire describes generic_human by source ordinal. Validate its immutable
 * layout once when the map first requests this projection. */
static int C1XAnimPoseCatalog(const c1agt14Definition_t *defs, unsigned count) {
    unsigned i;
    if (!defs || count != C1ASP14_CATALOG) return 0;
    for (i = 0; i < count; ++i) {
        if (defs[i].parent != c1asp14Definition[i].parent ||
            defs[i].children != c1asp14Definition[i].children) return 0;
    }
    return 1;
}

/* Traverse only the reachable positive server graph. Native siblings of
 * generic_human run in reverse source order. Walking from lastChild yields
 * the usual ascending wire order directly; custom sibling orders still get
 * the same canonical packet and the same downstream blend order. */
static int C1XAnimPoseRows(const c1XAnimTree_t *tree, const c1XAnimRow_t *row,
                           const c1XAnimRow_t **active, unsigned *count) {
    const c1asp14Definition_t *def = c1asp14Definition + row->ordinal;
    unsigned at;
    uint16_t child;
    if (!C1ASP14_Unit(row->server.currentWeight) || !C1ASP14_Unit(row->server.phase)) return 0;
    if (!C1ASP14_Positive(row->server.currentWeight)) return 1;
    if (*count == C1ASP14_MAX || (!def->children && def->leaf < 0)) return 0;
    at = (*count)++;
    while (at && active[at - 1]->ordinal > row->ordinal) {
        active[at] = active[at - 1];
        --at;
    }
    active[at] = row;
    for (child = row->lastChild; child != C1XANIM_NONE; ) {
        const c1XAnimRow_t *part = C1XAnimGet(tree, child);
        if (!C1XAnimPoseRows(tree, part, active, count)) return 0;
        child = part->prevSibling;
    }
    return 1;
}

/* Internal reader, with disjoint outputs and a catalog checked above. The
 * committed instance cannot change inside this callback-free scope. */
static int C1XAnimCollectPose(const c1XAnimTree_t *tree, c1asp14Packet_t *packet,
                             c1asp14Decoded_t *decoded) {
    const c1XAnimRow_t *active[C1ASP14_MAX], *root;
    unsigned i, count = 0;
    if (!tree || tree->count != C1ASP14_CATALOG || !packet) return 0;
    root = C1XAnimGet(tree, 0);
    if (!root || C1ASP14_Bits(root->server.currentWeight) != 0x3f800000u ||
        !C1XAnimPoseRows(tree, root, active, &count)) return 0;
    /* Every row and every parent is known now. Project both destination
     * layouts directly; there is no external packet to parse or validate. */
    memset(packet, 0, sizeof(*packet));
    packet->count = count;
    if (decoded) {
        memset(decoded, 0, sizeof(*decoded));
        decoded->count = count;
    }
    for (i = 0; i < count; ++i) {
        const c1XAnimRow_t *row = active[i];
        const c1asp14Definition_t *def = c1asp14Definition + row->ordinal;
        packet->source[i] = row->ordinal;
        packet->weight[i] = row->server.currentWeight;
        if (!def->children) packet->phase[i] = row->server.phase;
        if (decoded) {
            c1ast14Node_t *node = decoded->node + i;
            unsigned lo = 0, hi = i;
            while (lo < hi) {
                unsigned mid = lo + (hi - lo) / 2;
                if (active[mid]->ordinal < def->parent) lo = mid + 1;
                else hi = mid;
            }
            node->ordinal = row->ordinal;
            node->parent = i ? (int)lo : -1;
            node->currentWeight = packet->weight[i];
            node->phase = packet->phase[i];
            node->leaf = -1;
            if (!def->children) {
                node->leaf = (int)decoded->leaves;
                decoded->resource[decoded->leaves++] = (unsigned)def->leaf;
            }
        }
    }
    return 1;
}

#endif
