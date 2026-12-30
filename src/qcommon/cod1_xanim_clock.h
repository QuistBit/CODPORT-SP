#ifndef COD1_XANIM_CLOCK_H
#define COD1_XANIM_CLOCK_H

#include "cod1_actor_generic_clock14.h"
#include "cod1_xanim_instance.h"

/* ENGINE 47CCD0. The catalog, processed XAnim notes and leaf frequencies have
 * map lifetime. Children in an instance are present source ordinals linked in
 * definition order. No script can run inside this step; GAME dispatches a
 * completed packet before asking for the next step. */
typedef struct {
    c1XAnimTxn_t *tx;
    const c1anm14Metadata_t *const *metadata;
    const float *frequency;
    c1agc14Step_t *packet;
    int owner;
} c1XAnimClock_t;

/* 47A370 rounds the weight and product accumulators after every contributing
 * child, including at each nested sync group. A branch with no present
 * children has frequency zero; it is still a branch in the definition. */
static double C1XAnimFrequency(const c1XAnimClock_t *clock, const c1XAnimRow_t *row) {
    uint16_t child;
    float weights = 0, product = 0;
    if (!clock->tx->tree->defs[row->ordinal].children)
        return clock->frequency[row->ordinal];

    for (child = row->firstChild; child != C1XANIM_NONE; ) {
        const c1XAnimRow_t *part = C1XAnimRead(clock->tx, child);
        if (part->server.currentWeight > 0) {
            double frequency = C1XAnimFrequency(clock, part);
            if (frequency > 0) {
                weights = (float)((double)weights + part->server.currentWeight);
                product = (float)(frequency * part->server.rate * part->server.currentWeight + product);
            }
        }
        child = part->nextSibling;
    }
    return weights > 0 ? (double)product / weights : 0;
}

static unsigned C1XAnimNamedLeaf(const c1XAnimClock_t *clock, const c1XAnimRow_t *row) {
    return clock->tx->tree->defs[row->ordinal].children ? row->flag.descendant : row->ordinal;
}

/* Search (47B470) rounds delta to float before adding oldPhase; advance
 * (47BA90) keeps the unrounded product. The comparison with current phase
 * precedes the store of the final float in both paths. */
typedef struct {
    double phase;
    float delta;
    unsigned cycle;
    int reached;
} c1XAnimTarget_t;

static int C1XAnimTarget(const c1XAnimClock_t *clock, const c1XAnimRow_t *row,
                         float dt, int search, c1XAnimTarget_t *target) {
    const c1atl14Node_t *node = &row->server;
    const c1agt14Definition_t *definition = clock->tx->tree->defs + row->ordinal;
    double delta = C1XAnimFrequency(clock, row) * node->rate * dt;
    int loop;
    if (!isfinite(delta) || delta < 0 || delta > 65535) return 0;
    target->reached = 0;
    if (search && delta == 0) return 1;
    if (definition->children) loop = !(definition->flags & 2);
    else {
        const c1anm14Metadata_t *meta = clock->metadata[row->ordinal];
        if (!meta) return 0;
        loop = meta->loop;
    }
    target->delta = (float)delta;
    target->phase = (search ? (double)target->delta : delta) + node->oldPhase;
    target->cycle = node->oldCycle;
    if (loop) {
        while (target->phase >= 1) {
            target->phase -= 1;
            target->cycle = (target->cycle + 1) & 65535u;
        }
    } else if (target->phase >= 1) target->phase = 1;
    else if (!search && target->phase <= 0) return 1;
    target->reached = (double)node->phase - target->phase <= C1AGC14_Cycles(target->cycle, node->cycle);
    return 1;
}

/* An exact-end registration has no next note. A sync restart or a
 * later inherited phase can bring it back into the clip without another
 * registration. Seek from the phase used by this traversal in both the
 * split search and the store. Only -1 denotes an unpositioned cursor. */
static int C1XAnimNoteCursor(const c1anm14Metadata_t *meta, int saved, float phase, unsigned *out) {
    unsigned cursor;
    if (!meta || meta->magic != C1ANM14_MAGIC || !meta->count || meta->count > C1ANC14_MAX_NOTES ||
        saved < -1 || !(phase >= 0 && phase <= 1)) return 0;
    cursor = saved == -1 ? C1ANC14_Cursor(meta->notes, meta->count, phase) : (unsigned)saved;
    if (cursor >= meta->count) return 0;
    *out = cursor;
    return 1;
}

static int C1XAnimNamedFraction(const c1XAnimClock_t *clock, const c1XAnimRow_t *row,
                                const c1agc14Search_t *search, double *fraction) {
    unsigned leaf;
    float notePhase = 1;
    *fraction = 1;
    if (!clock->owner || !row->flag.token) return 1;
    leaf = C1XAnimNamedLeaf(clock, row);
    if (leaf && !(row->flag.cursor == -1 && search->current == 1)) {
        const c1anm14Metadata_t *meta;
        unsigned cursor;
        if (leaf >= clock->tx->tree->count) return 0;
        meta = clock->metadata[leaf];
        if (!C1XAnimNoteCursor(meta, row->flag.cursor, search->current, &cursor)) return 0;
        notePhase = meta->notes[cursor].phase;
    }
    *fraction = C1AGC14_Fraction(search, notePhase);
    return 1;
}

static int C1XAnimSyncSearch(const c1XAnimClock_t *clock, const c1XAnimRow_t *row,
                             const c1agc14Search_t *search, double *fraction) {
    uint16_t child;
    double value;
    float best;
    if (!C1XAnimNamedFraction(clock, row, search, &value)) return 0;
    best = (float)value;
    for (child = row->firstChild; child != C1XANIM_NONE; ) {
        const c1XAnimRow_t *part = C1XAnimRead(clock->tx, child);
        if (part->server.currentWeight > 0 && part->server.goalWeight > 0) {
            if (!C1XAnimSyncSearch(clock, part, search, &value)) return 0;
            if (value < best) best = (float)value;
        }
        child = part->nextSibling;
    }
    *fraction = best;
    return 1;
}

static int C1XAnimSearch(const c1XAnimClock_t *clock, const c1XAnimRow_t *row,
                         float dt, double *fraction) {
    const c1agt14Definition_t *definition = clock->tx->tree->defs + row->ordinal;
    const c1atl14Node_t *node = &row->server;
    c1XAnimTarget_t target;
    c1agc14Search_t search;
    *fraction = 1;
    if (!node->currentWeight || !node->goalWeight) return 1;
    if (definition->children && !(definition->flags & 3)) {
        uint16_t child;
        float best = 1, scaled = (float)((double)dt * node->rate);
        if (!C1ATL14_Finite(scaled)) return 0;
        if (!scaled) return 1;
        for (child = row->firstChild; child != C1XANIM_NONE; ) {
            const c1XAnimRow_t *part = C1XAnimRead(clock->tx, child);
            double value;
            if (!C1XAnimSearch(clock, part, scaled, &value)) return 0;
            if (value < best) best = (float)value;
            child = part->nextSibling;
        }
        *fraction = best;
        return 1;
    }
    if (!C1XAnimTarget(clock, row, dt, 1, &target)) return 0;
    if (!target.reached) return 1;
    search.delta = target.delta;
    search.old = node->oldPhase;
    search.current = node->phase;
    search.next = (float)target.phase;
    search.oldCycle = node->oldCycle;
    search.cycle = node->cycle;
    return definition->children
        ? C1XAnimSyncSearch(clock, row, &search, fraction)
        : C1XAnimNamedFraction(clock, row, &search, fraction);
}

static int C1XAnimEmit(c1XAnimClock_t *clock, const c1XAnimRow_t *row, unsigned leaf, uint16_t payload) {
    c1agc14Event_t *event;
    if (clock->packet->count >= C1AGC14_MAX_EVENTS) return 0;
    event = &clock->packet->event[clock->packet->count++];
    event->node = row->ordinal;
    event->leaf = leaf;
    event->notify = row->flag.token;
    event->payload = payload;
    return 1;
}

static int C1XAnimEmitRange(c1XAnimClock_t *clock, const c1XAnimRow_t *row, unsigned leaf,
                            unsigned first, unsigned end) {
    const c1anm14Metadata_t *meta = clock->metadata[leaf];
    unsigned i;
    for (i = first; i < end; ++i) {
        if (!C1XAnimEmit(clock, row, leaf, meta->notes[i].token)) return 0;
    }
    return 1;
}

/* 47B6F0/47B390: the wrapped interval may have a tail followed by a
 * head. Definitions may contain multiple notes at the same exact phase. */
static int C1XAnimNotify(c1XAnimClock_t *clock, const c1XAnimRow_t *row,
                         float old, float next, int *newCursor) {
    const c1anm14Metadata_t *meta;
    unsigned leaf, cursor, stop;
    *newCursor = row->flag.cursor;
    if (!clock->owner || !row->flag.token) return 1;
    leaf = C1XAnimNamedLeaf(clock, row);
    if (old == 1 || (!leaf && (next < old || next == 1)))
        return C1XAnimEmit(clock, row, 0, 0);
    if (!leaf) return 1;
    if (leaf >= clock->tx->tree->count) return 0;
    meta = clock->metadata[leaf];
    if (!C1XAnimNoteCursor(meta, row->flag.cursor, old, &cursor)) return 0;
    *newCursor = (int)cursor;
    if (next == 1) {
        if (old <= meta->notes[cursor].phase)
            return C1XAnimEmitRange(clock, row, leaf, cursor, meta->count);
        return 1;
    }
    if (next < old && next <= meta->notes[cursor].phase) {
        if (old > meta->notes[cursor].phase) return 1;
        if (!C1XAnimEmitRange(clock, row, leaf, cursor, meta->count)) return 0;
        cursor = 0;
    } else if (next <= meta->notes[cursor].phase || (next >= old && old > meta->notes[cursor].phase)) {
        return 1;
    }
    stop = C1ANC14_Cursor(meta->notes, meta->count, next);
    if (!C1XAnimEmitRange(clock, row, leaf, cursor, stop)) return 0;
    *newCursor = (int)stop;
    return 1;
}

/* For a sync root every present descendant inherits phase/cycle, including
 * faded rows still kept alive by the client. Only a fully weighted path
 * may emit notes. Interleaving private clock writes with ordered packet
 * construction is safe because neither is visible until the caller commits. */
static int C1XAnimStoreSubtree(c1XAnimClock_t *clock, const c1XAnimRow_t *row, float old,
                               float next, unsigned cycle, int notify) {
    uint16_t child = row->firstChild;
    int cursor = row->flag.cursor;
    if (notify && !C1XAnimNotify(clock, row, old, next, &cursor)) return 0;
    if (row->flag.cursor != cursor || row->server.cycle != cycle ||
        memcmp(&row->server.phase, &next, sizeof(next))) {
        c1XAnimRow_t *edit = C1XAnimEdit(clock->tx, row->ordinal);
        if (!edit) return 0;
        edit->server.phase = next;
        edit->server.cycle = cycle;
        edit->flag.cursor = (int16_t)cursor;
    }
    while (child != C1XANIM_NONE) {
        const c1XAnimRow_t *part = C1XAnimRead(clock->tx, child);
        uint16_t sibling = part->nextSibling;
        int send = notify && part->server.currentWeight > 0 && part->server.goalWeight > 0;
        if (!C1XAnimStoreSubtree(clock, part, old, next, cycle, send)) return 0;
        child = sibling;
    }
    return 1;
}

static int C1XAnimAdvance(c1XAnimClock_t *clock, const c1XAnimRow_t *row, float dt, int notify) {
    const c1agt14Definition_t *definition = clock->tx->tree->defs + row->ordinal;
    const c1atl14Node_t *node = &row->server;
    c1XAnimTarget_t target;
    if (!node->currentWeight) return 1;
    if (!node->goalWeight) notify = 0;
    if (definition->children && !(definition->flags & 3)) {
        uint16_t child = row->firstChild;
        float scaled = (float)((double)dt * node->rate);
        if (!C1ATL14_Finite(scaled)) return 0;
        while (child != C1XANIM_NONE) {
            const c1XAnimRow_t *part = C1XAnimRead(clock->tx, child);
            uint16_t sibling = part->nextSibling;
            if (!C1XAnimAdvance(clock, part, scaled, notify)) return 0;
            child = sibling;
        }
        return 1;
    }
    if (!C1XAnimTarget(clock, row, dt, 0, &target)) return 0;
    if (!target.reached) return 1;
    return C1XAnimStoreSubtree(clock, row, node->phase, (float)target.phase, target.cycle, notify);
}

static int C1XAnimClockStep(c1XAnimClock_t *clock, float dt, int notify) {
    const c1XAnimRow_t *root = C1XAnimRead(clock->tx, 0);
    float used = dt;
    if (!C1ATL14_Finite(dt) || dt < 0 || dt > 60) return 0;
    if (root && notify && clock->owner) {
        double fraction;
        if (!C1XAnimSearch(clock, root, dt, &fraction) || !isfinite(fraction) || fraction < 0) return 0;
        if (fraction != 1) {
            double chosen = fraction * dt + (double)0.001f;
            if (chosen <= dt) {
                used = (float)chosen;
                clock->packet->resume = 1;
            }
        }
    }
    clock->packet->usedDt = used;
    return !root || C1XAnimAdvance(clock, root, used, notify);
}

/* The two immutable resource tables have tree->count entries, indexed by
 * source ordinal. Each reachable leaf needs processed metadata when advanced.
 * tx is an unpublished caller-owned view. On failure discard it. Only
 * event[0..count) belongs to the packet. GAME dispatches after commit. */
static int C1XAnimStep(c1XAnimTxn_t *tx, const c1anm14Metadata_t *const *metadata,
                       const float *frequency, float dt, int owner, int notify, c1agc14Step_t *packet) {
    c1XAnimClock_t clock;
    int ok;
    if (!packet) return C1XAnimFail(tx);
    packet->count = packet->resume = 0;
    packet->usedDt = 0;
    if (!tx || !tx->tree || tx->failed || tx->revision != tx->tree->revision ||
        !metadata || !frequency || (owner != 0 && owner != 1) ||
        (notify != 0 && notify != 1)) return C1XAnimFail(tx);
    clock.tx = tx;
    clock.metadata = metadata;
    clock.frequency = frequency;
    clock.packet = packet;
    clock.owner = owner;
#if defined(_MSC_VER) && defined(_M_IX86)
    {
        unsigned char saved[108];
        unsigned int mx, nearest = 0x1f80;
        const unsigned short cw = 0x027f;
        __asm fnsave saved
        __asm stmxcsr mx
        __asm fldcw cw
        __asm ldmxcsr nearest
        ok = C1XAnimClockStep(&clock, dt, notify);
        __asm ldmxcsr mx
        __asm frstor saved
    }
#else
    ok = C1XAnimClockStep(&clock, dt, notify);
#endif
    if (!ok) {
        packet->count = packet->resume = 0;
        packet->usedDt = 0;
        return C1XAnimFail(tx);
    }
    return ok;
}
#endif
