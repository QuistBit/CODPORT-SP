#ifndef COD1_SHARED_DOBJ_CLOCK_H
#define COD1_SHARED_DOBJ_CLOCK_H

#include "cod1_shared_dobj.h"
#include "cod1_actor_named_clock14.h"

/* One 0x93 on an independent local DObj. A clip token belongs to its
 * immutable client resource. A global "end" has leaf=C1SP_NONE, token=0. */
typedef struct {
    uint16_t ordinal, leaf, type, token;
    float fraction;
} c1spClientEvent_t;
typedef struct {
    c1spClientEvent_t *events;
    unsigned capacity, count;
} c1spEventQueue_t;
typedef int (*c1spNoteLookup_t)(void *context, unsigned leafOrdinal,
                                const c1anc14Note_t **notes, unsigned *count);
typedef struct {
    c1spRow_t *rows;
    unsigned count;
    float dt;
    c1spNoteLookup_t lookup;
    void *context;
    c1spEventQueue_t *queue;
} c1spClock_t;
typedef struct {
    float before, after, delta;
    uint16_t oldCycle, cycle;
} c1spTime_t;

static int C1SP_ClientLink(const c1spClock_t *clock, unsigned parent, unsigned last,
                           unsigned child) {
    return child > last && child < clock->count && clock->rows[child].parent == parent;
}

/* 47A370 reads the current client weights before stepping the synchronized
 * children. A weighted group rounds its two sums, then returns a quotient. */
static double C1SP_ClientFrequency(const c1spClock_t *clock, unsigned index) {
    const c1spRow_t *row = clock->rows + index;
    float sum = 0, product = 0;
    unsigned child, last = index;
    if (row->leaf) return row->frequency;
    for (child = row->firstChild; child != C1SP_NONE; child = clock->rows[child].nextSibling) {
        const c1atl14Node_t *node;
        double frequency;
        if (!C1SP_ClientLink(clock,index,last,child)) return -1;
        last = child;
        node = &clock->rows[child].client;
        if (!node->currentWeight) continue;
        frequency = C1SP_ClientFrequency(clock,child);
        if (!(frequency >= 0)) return -1;
        if (!frequency) continue;
        sum = (float)((double)sum + node->currentWeight);
        product = (float)(frequency * node->rate * node->currentWeight + product);
    }
    return sum ? (double)product / sum : 0;
}

/* 47A750 shifts only strictly larger fractions, including across siblings. */
static int C1SP_ClientEmit(c1spEventQueue_t *queue, const c1spRow_t *row, unsigned leaf,
                           uint16_t token, float fraction) {
    c1spClientEvent_t event;
    unsigned at = queue->count;
    if (at >= queue->capacity) return 0;
    event.ordinal = row->ordinal;
    event.leaf = (uint16_t)leaf;
    event.type = row->clientType;
    event.token = token;
    event.fraction = fraction;
    while (at && fraction < queue->events[at-1].fraction) {
        queue->events[at] = queue->events[at-1];
        --at;
    }
    queue->events[at] = event;
    ++queue->count;
    return 1;
}

static int C1SP_ClientNotes(c1spClock_t *clock, const c1spRow_t *row,
                            const c1spTime_t *time) {
    const c1anc14Note_t *notes;
    unsigned count, i;
    int wrapped = time->after < time->before;
    if (!row->clientType || !time->delta) return 1;
    if (time->before == 1)
        return C1SP_ClientEmit(clock->queue,row,C1SP_NONE,0,1);
    if (!row->leaf) {
        /* 47A846 tests the definition's child count. A client branch uses
         * the global end, independently of the GAME notification descendant. */
        if (wrapped || time->after == 1)
            return C1SP_ClientEmit(clock->queue,row,C1SP_NONE,0,
                                   (float)((1.0-time->before)/time->delta));
        return 1;
    }
    if (time->after == time->before) return 1;
    if (!clock->lookup || !clock->lookup(clock->context,row->ordinal,&notes,&count) ||
        !notes || !count) return 0;
    /* Immutable processed metadata is in ascending phase order and includes
     * a final authored/implicit phase-1 event. Native lists end in a separate
     * zero token, represented here by count. */
    i = C1ANC14_Cursor(notes,count,time->before);
    for (; i < count; ++i) {
        if (!wrapped && time->after != 1 && notes[i].phase >= time->after) break;
        if (!C1SP_ClientEmit(clock->queue,row,row->ordinal,notes[i].token,
            (float)(((double)notes[i].phase-time->before)/time->delta))) return 0;
    }
    /* 47A9B1/B4: only the wrap head reads the next phase 16 bytes ahead.
     * Multiple completed turns do not duplicate this pass. */
    if (wrapped) for (i = 0; i < count && notes[i].phase < time->after; i += 2) {
        if (!C1SP_ClientEmit(clock->queue,row,row->ordinal,notes[i].token,
            (float)((1.0+((double)notes[i].phase-time->before))/time->delta))) return 0;
    }
    return 1;
}

static int C1SP_ClientTarget(const c1spRow_t *row, double frequency, float dt,
                             c1spTime_t *target) {
    double delta = frequency * row->client.rate * dt;
    double phase = delta + row->client.phase;
    unsigned cycles = row->client.cycle;
    target->delta = (float)delta;
    if (!(frequency >= 0) || !C1ATL14_Finite(target->delta) || delta < 0) return 0;
    if (phase >= 1) {
        if (row->leaf ? row->loop : !(row->flags & 2)) {
            /* Subtraction in 47ADD0 / 47AF23 changes only the integral part.
             * Keep the native uint16 wrap without looping on a stalled frame. */
            double turns = floor(phase);
            phase -= turns;
            cycles += (unsigned)fmod(turns,65536.0);
        } else phase = 1;
    }
    target->before = row->client.phase;
    target->after = (float)phase;
    target->oldCycle = (uint16_t)row->client.cycle;
    target->cycle = (uint16_t)cycles;
    return 1;
}

/* Returns 0 on failure, 1 for a retained row and 2 for a released local
 * row. A packet copy retains stable physical slots; unlinking a row only
 * changes the client's private links until the next publication. */
static int C1SP_ClientWalk(c1spClock_t *clock, unsigned index, float dt, int notify,
                           const c1spTime_t *inherited, int reset) {
    c1spRow_t *row = clock->rows + index;
    c1atl14Node_t *node = &row->client;
    c1spTime_t own;
    uint16_t *link;
    unsigned last = index;
    int dormant;

    if (reset) {
        /* 47A480 snaps every descendant of a dormant group to its goal.
         * Its phase is preserved, including for a retained server-only row. */
        node->remaining = 0;
        node->currentWeight = node->goalWeight;
    } else if (!C1ATL14_AdvanceWeightInner(node,clock->dt,node)) return 0;

    if (!node->goalWeight) notify = 0;
    dormant = !node->currentWeight && !node->goalWeight;
    if (!reset && !dormant && !inherited && (row->leaf || (row->flags & 3))) {
        if (!C1SP_ClientTarget(row,C1SP_ClientFrequency(clock,index),dt,&own)) return 0;
        inherited = &own;
    }
    /* 47AA80 writes inherited clocks before its own dormant/prune test. */
    if (!reset && inherited) {
        node->phase = inherited->after;
        node->oldPhase = inherited->before;
        node->cycle = inherited->cycle;
        node->oldCycle = inherited->oldCycle;
        if (notify && !C1SP_ClientNotes(clock,row,inherited)) return 0;
    }
    if (!reset && !dormant && !inherited && !row->leaf) {
        dt = (float)((double)dt * node->rate);
        if (!C1ATL14_Finite(dt)) return 0;
    }
    for (link = &row->firstChild; *link != C1SP_NONE; ) {
        unsigned child = *link;
        c1spRow_t *part;
        int result;
        if (row->leaf || !C1SP_ClientLink(clock,index,last,child)) return 0;
        last = child;
        part = clock->rows + child;
        result = C1SP_ClientWalk(clock,child,dt,notify,inherited,reset || dormant);
        if (!result) return 0;
        if (result == 2) *link = part->nextSibling;
        else link = &part->nextSibling;
    }
    if (dormant && !row->server.currentWeight && !row->server.goalWeight &&
        row->firstChild == C1SP_NONE) return 2;
    return 1;
}

/* rows is the caller's private, topology-validated preorder instance with
 * normalized clocks. lookup borrows processed immutable local clip notes;
 * it must not reenter or mutate the copy. On failure discard or refresh the
 * local instance. No GAME, renderer, sound or script callback is invoked. */
static int C1SP_AdvanceClient(c1spRow_t *rows, unsigned count, float dt,
                              c1spNoteLookup_t lookup, void *context, c1spEventQueue_t *queue) {
    c1spClock_t clock;
    int ok;
    if (!queue) return 0;
    queue->count = 0;
    if ((queue->capacity && !queue->events) || (count && !rows) || count > C1SP_NONE ||
        !C1ATL14_Finite(dt) || dt < 0) return 0;
    if (!count) return 1;
    if (rows[0].parent != C1SP_NONE) return 0;
    clock.rows = rows; clock.count = count; clock.dt = dt;
    clock.lookup = lookup; clock.context = context; clock.queue = queue;
#if defined(_MSC_VER) && defined(_M_IX86)
    {
        unsigned char saved[108];
        unsigned int mx, nearest = 0x1f80;
        const unsigned short cw = 0x027f;
        __asm fnsave saved
        __asm stmxcsr mx
        __asm fldcw cw
        __asm ldmxcsr nearest
        ok = C1SP_ClientWalk(&clock,0,dt,1,NULL,0);
        __asm ldmxcsr mx
        __asm frstor saved
    }
#else
    ok = C1SP_ClientWalk(&clock,0,dt,1,NULL,0);
#endif
    if (!ok) queue->count = 0;
    return ok != 0;
}
#endif
