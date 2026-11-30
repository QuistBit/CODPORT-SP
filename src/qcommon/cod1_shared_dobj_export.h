#ifndef COD1_SHARED_DOBJ_EXPORT_H
#define COD1_SHARED_DOBJ_EXPORT_H
#include "cod1_shared_dobj.h"
#include "cod1_xanim_instance.h"

/* A completely committed tree is borrowed only during this traversal.
 * Number a child when visited, so its parent already has an output index.
 * The immutable definition may contain thousands of absent ordinals.
 * No output or index initialization visits those ordinals. */
typedef int (*c1spClipInfo_t)(unsigned ordinal, float *frequency, uint16_t *loop);

static int C1SP_ExportRows(const c1XAnimTree_t *tree, c1spRow_t *rows, unsigned capacity,
                          uint16_t *index, c1spClipInfo_t clipInfo) {
    const c1XAnimRow_t *row;
    unsigned ordinal = 0, count = 0, i;
    if (!tree || !rows || !index || !clipInfo || !tree->live || tree->live > capacity ||
        tree->count >= C1SP_NONE) return 0;
    while (ordinal != C1SP_NONE) {
        c1spRow_t *out;
        row = C1XAnimGet(tree, ordinal);
        if (!row || count >= tree->live) return 0;
        index[ordinal] = (uint16_t)count;
        out = rows + count++;
        memset(out, 0, sizeof(*out));
        out->generation = row->generation;
        out->ordinal = (uint16_t)ordinal;
        out->parent = ordinal ? index[tree->defs[ordinal].parent] : C1SP_NONE;
        out->firstChild = row->firstChild;
        out->nextSibling = row->nextSibling;
        out->flags = (uint16_t)tree->defs[ordinal].flags;
        out->leaf = !tree->defs[ordinal].children;
        out->clientType = row->flag.clientType;
        out->descendant = row->flag.descendant;
        out->server = row->server;
        out->client = row->client;
        if (out->leaf && !clipInfo(ordinal, &out->frequency, &out->loop) &&
            (out->server.currentWeight || out->server.goalWeight || out->client.currentWeight ||
             out->client.goalWeight || out->clientType)) return 0;
        if (row->firstChild != C1SP_NONE) {
            ordinal = row->firstChild;
            continue;
        }
        while (ordinal && row->nextSibling == C1SP_NONE) {
            ordinal = tree->defs[ordinal].parent;
            row = C1XAnimGet(tree, ordinal);
            if (!row) return 0;
        }
        ordinal = row->nextSibling;
    }
    if (count != tree->live) return 0;
    for (i = 0; i < count; ++i) {
        c1spRow_t *out = rows+i;
        if (out->firstChild != C1SP_NONE) out->firstChild = index[out->firstChild];
        if (out->nextSibling != C1SP_NONE) out->nextSibling = index[out->nextSibling];
    }
    return 1;
}
#endif
