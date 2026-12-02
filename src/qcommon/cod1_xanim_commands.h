#ifndef COD1_XANIM_COMMANDS_H
#define COD1_XANIM_COMMANDS_H

#include "cod1_xanim_instance.h"
#include "cod1_actor_generic_metadata14.h"

/* Server commands. The caller owns validated immutable metadata, token/string
 * lifetimes and delivery. The command only changes clocks and registration. */
typedef enum {
    C1XANIM_SET, C1XANIM_SET_WEIGHT, C1XANIM_KNOB, C1XANIM_KNOB_ALL,
    C1XANIM_CLEAR, C1XANIM_CLEAR_CHILDREN
} c1XAnimCommandKind_t;

typedef struct {
    c1XAnimCommandKind_t kind;
    unsigned target, stop, token;
    float weight, blend, rate;
    int restart;
} c1XAnimCommand_t;

static unsigned C1XAC_First(const c1XAnimTxn_t *tx, unsigned node) {
    const c1XAnimRow_t *row = C1XAnimRead(tx, node);
    return row ? row->firstChild : C1XANIM_NONE;
}

static unsigned C1XAC_Next(const c1XAnimTxn_t *tx, unsigned node) {
    return C1XAnimRead(tx, node)->nextSibling;
}

/* ENGINE 47D350 and 47D390. Current weight gates every edge including the
 * root. A weighted internal node with no reachable weighted leaf is idle. */
static int C1XAC_ActiveBelow(const c1XAnimTxn_t *tx, unsigned node) {
    const c1XAnimRow_t *row = C1XAnimRead(tx, node);
    unsigned child;
    if (!row || row->server.currentWeight == 0) return 0;
    if (!tx->tree->defs[node].children) return 1;
    for (child = row->firstChild; child != C1XANIM_NONE; child = C1XAC_Next(tx, child))
        if (C1XAC_ActiveBelow(tx, child)) return 1;
    return 0;
}

static int C1XAC_Active(const c1XAnimTxn_t *tx, unsigned node) {
    unsigned parent = node;
    while (parent) {
        const c1XAnimRow_t *row;
        parent = tx->tree->defs[parent].parent;
        row = C1XAnimRead(tx, parent);
        if (!row || row->server.currentWeight == 0) return 0;
    }
    return C1XAC_ActiveBelow(tx, node);
}

/* ENGINE 47DCF0 chooses the first viable leaf beneath the greatest child
 * goal. The sparse child links retain native definition order on equal goals. */
static unsigned C1XAC_NotifyLeaf(const c1XAnimTxn_t *tx, unsigned node) {
    unsigned child, selected = 0;
    float best = 0;
    if (!tx->tree->defs[node].children) return node;
    for (child = C1XAC_First(tx, node); child != C1XANIM_NONE; child = C1XAC_Next(tx, child)) {
        float weight = C1XAnimRead(tx, child)->server.goalWeight;
        if (weight > best) {
            unsigned leaf = C1XAC_NotifyLeaf(tx, child);
            if (leaf) {
                selected = leaf;
                best = weight;
            }
        }
    }
    return selected;
}

static int C1XAC_Store(c1XAnimTxn_t *tx, unsigned node, const c1atl14Node_t *clock,
                       const c1afl14State_t *flag) {
    const c1XAnimRow_t *old = C1XAnimRead(tx, node);
    c1XAnimRow_t *edit;
    if (!memcmp(&old->server, clock, sizeof(*clock)) && !memcmp(&old->flag, flag, sizeof(*flag)))
        return 1;
    edit = C1XAnimEdit(tx, node);
    if (!edit) return 0;
    edit->server = *clock;
    edit->flag = *flag;
    return 1;
}

/* When registered, the phase of the named node addresses notes of its
 * selected descendant. Exact end has no cursor (ENGINE 47E190 / 47A580). */
static int C1XAC_Cursor(const c1XAnimTxn_t *tx, unsigned node, const c1atl14Node_t *clock,
                        c1afl14State_t *flag, const c1anm14Metadata_t *const *meta) {
    const c1anm14Metadata_t *m;
    unsigned leaf, cursor;
    if (!flag->token) return 1;
    if (clock->phase == 1) {
        flag->cursor = -1;
        return 1;
    }
    leaf = tx->tree->defs[node].children ? flag->descendant : node;
    if (!leaf) return 1;
    m = meta ? meta[leaf] : NULL;
    if (!m || m->magic != C1ANM14_MAGIC || !m->count || m->count > C1ANC14_MAX_NOTES) return 0;
    cursor = C1ANC14_Cursor(m->notes, m->count, clock->phase);
    if (cursor == m->count) return 0;
    flag->cursor = (int16_t)cursor;
    return 1;
}

static int C1XAC_Phase(c1XAnimTxn_t *tx, unsigned node, const c1atl14Node_t *source,
                       const c1anm14Metadata_t *const *meta) {
    const c1XAnimRow_t *row = C1XAnimRead(tx, node);
    c1atl14Node_t clock;
    c1afl14State_t flag;
    if (!row) return 1;
    clock = row->server;
    flag = row->flag;
    clock.phase = source->phase;
    clock.oldPhase = source->oldPhase;
    clock.cycle = source->cycle;
    clock.oldCycle = source->oldCycle;
    if (!C1XAC_Cursor(tx, node, &clock, &flag, meta)) return 0;
    return C1XAC_Store(tx, node, &clock, &flag);
}

static int C1XAC_SyncChildren(c1XAnimTxn_t *tx, unsigned node, const c1atl14Node_t *phase,
                              const c1anm14Metadata_t *const *meta) {
    unsigned child;
    for (child = C1XAC_First(tx, node); child != C1XANIM_NONE; child = C1XAC_Next(tx, child))
        if (!C1XAC_Phase(tx, child, phase, meta) || !C1XAC_SyncChildren(tx, child, phase, meta)) return 0;
    return 1;
}

/* 47E290 drives one sync group, propagates down from target, then up the
 * selected path. An unrelated sibling group retains its own clock. */
static int C1XAC_Restart(c1XAnimTxn_t *tx, unsigned target, int force,
                         const c1anm14Metadata_t *const *meta) {
    const c1agt14Definition_t *defs = tx->tree->defs;
    unsigned sync = target, node;
    const c1XAnimRow_t *row;
    c1atl14Node_t phase = {0};
    while (sync && (!defs[sync].children || !(defs[sync].flags & 4))) sync = defs[sync].parent;
    if (!sync) {
        row = C1XAnimRead(tx, target);
        if (!row) return 1;
        if (defs[target].children || (!force && C1XAC_Active(tx, target))) phase = row->server;
        return C1XAC_Phase(tx, target, &phase, meta);
    }
    row = C1XAnimRead(tx, sync);
    if (!row) return 1;
    if (!force && C1XAC_Active(tx, sync)) phase = row->server;
    /* Native only refreshes the sync node's own cursor if it is the target.
     * Its current phase can still be reset by a restart on a descendant. */
    if (sync != target && (row->server.phase != phase.phase || row->server.oldPhase != phase.oldPhase ||
                           row->server.cycle != phase.cycle || row->server.oldCycle != phase.oldCycle)) {
        c1XAnimRow_t *edit = C1XAnimEdit(tx, sync);
        if (!edit) return 0;
        edit->server.phase = phase.phase;
        edit->server.oldPhase = phase.oldPhase;
        edit->server.cycle = phase.cycle;
        edit->server.oldCycle = phase.oldCycle;
    }
    if (!C1XAC_SyncChildren(tx, target, &phase, meta)) return 0;
    for (node = target; node != sync; node = defs[node].parent)
        if (!C1XAC_Phase(tx, node, &phase, meta)) return 0;
    return target != sync || C1XAC_Phase(tx, target, &phase, meta);
}

/* 47D440 cancels the node's token and cursor and preserves its selected
 * descendant. Descendants are cleared only for the recursive 47D500 path. */
static int C1XAC_ClearOne(c1XAnimTxn_t *tx, unsigned node, float fade) {
    const c1XAnimRow_t *row = C1XAnimRead(tx, node);
    c1atl14Node_t clock;
    c1afl14State_t flag;
    if (!row) return 1;
    if (!C1ATL14_ClearGoalInner(&row->server, fade, C1XAC_Active(tx, node), &clock)) return 0;
    flag = row->flag;
    flag.token = 0;
    flag.cursor = -1;
    return C1XAC_Store(tx, node, &clock, &flag);
}

static int C1XAC_ClearBranch(c1XAnimTxn_t *tx, unsigned node, float fade, int includeNode) {
    unsigned child;
    if (includeNode && !C1XAC_ClearOne(tx, node, fade)) return 0;
    for (child = C1XAC_First(tx, node); child != C1XANIM_NONE; child = C1XAC_Next(tx, child))
        if (!C1XAC_ClearBranch(tx, child, fade, 1)) return 0;
    return 1;
}

static int C1XAC_ClearSiblings(c1XAnimTxn_t *tx, unsigned target, float weight, float blend) {
    unsigned child, parent = tx->tree->defs[target].parent;
    const c1XAnimRow_t *r = C1XAnimRead(tx, target);
    float greatest = fabsf((float)((double)weight - (r ? r->server.currentWeight : 0)));
    float fade;
    for (child = C1XAC_First(tx, parent); child != C1XANIM_NONE; child = C1XAC_Next(tx, child)) {
        float current = C1XAnimRead(tx, child)->server.currentWeight;
        if (child != target && current > greatest) greatest = current;
    }
    fade = (float)((double)greatest * blend);
    if (!C1ATL14_Finite(fade)) return 0;
    for (child = C1XAC_First(tx, parent); child != C1XANIM_NONE; child = C1XAC_Next(tx, child))
        if (child != target && !C1XAC_ClearOne(tx, child, fade)) return 0;
    return 1;
}

static int C1XAC_Goal(c1XAnimTxn_t *tx, unsigned node, unsigned token,
                      float weight, float blend, float rate) {
    const c1XAnimRow_t *row = C1XAnimRead(tx, node);
    c1atl14Node_t clock;
    c1afl14State_t flag;
    /* 47DDBF omits a zero-weight target when its ordinal has no row. */
    if (!row && weight == 0) return 1;
    if (!row) row = C1XAnimEnsure(tx, node, C1XANIM_SERVER, C1XANIM_ZERO_ANCESTORS);
    if (!row || !C1ATL14_SetGoalInner(&row->server, weight, blend, node ? rate : 1, !node, &clock)) return 0;
    flag = row->flag;
    flag.token = (uint16_t)token;
    flag.cursor = -1;
    flag.descendant = 0;
    if (token && tx->tree->defs[node].children && (tx->tree->defs[node].flags & 3)) {
        flag.descendant = (uint16_t)C1XAC_NotifyLeaf(tx, node);
        if (!flag.descendant) return 0;
    }
    return C1XAC_Store(tx, node, &clock, &flag);
}

static int C1XAC_Ancestors(c1XAnimTxn_t *tx, unsigned target, float blend, int promote) {
    unsigned node = target;
    while (node) {
        const c1XAnimRow_t *r;
        node = tx->tree->defs[node].parent;
        r = C1XAnimRead(tx, node);
        if (!promote) {
            if (!r) {
                /* 47E490 creates missing structural ancestors even when the
                 * target itself had zero weight and was never allocated. */
                c1XAnimRow_t *edit = C1XAnimEnsure(tx, node, C1XANIM_SERVER, C1XANIM_ZERO_ANCESTORS);
                if (!edit) return 0;
                edit->server.rate = 1;
            }
            break;
        }
        if ((!r || r->server.goalWeight == 0) && !C1XAC_Goal(tx, node, 0, 1, blend, 1)) return 0;
    }
    return 1;
}

#if defined(_MSC_VER)
__declspec(noinline)
#endif
static int C1XAC_Execute(c1XAnimTxn_t *tx, const c1XAnimCommand_t *cmd,
                                          const c1anm14Metadata_t *const *meta) {
    unsigned node;
    float weight;
    if (!tx || !tx->tree || !cmd || (unsigned)cmd->kind > C1XANIM_CLEAR_CHILDREN ||
        cmd->target >= tx->tree->count || !C1ATL14_Finite(cmd->blend) || cmd->blend < 0) return 0;
    node = cmd->target;
    if (cmd->kind == C1XANIM_CLEAR || cmd->kind == C1XANIM_CLEAR_CHILDREN)
        return C1XAC_ClearBranch(tx, node, cmd->blend, cmd->kind == C1XANIM_CLEAR);
    if (!C1ATL14_Finite(cmd->weight) || cmd->weight < 0 || cmd->weight > 1 ||
        !C1ATL14_Finite(cmd->rate) || cmd->rate < 0 || cmd->rate > 100 ||
        (cmd->restart != 0 && cmd->restart != 1) || cmd->token > UINT16_MAX) return 0;
    if (cmd->kind == C1XANIM_KNOB_ALL) {
        unsigned p = node;
        while (p && p != cmd->stop) p = tx->tree->defs[p].parent;
        if (p != cmd->stop || node == cmd->stop) return 0;
    }
    weight = cmd->weight < .001f ? 0 : cmd->weight;
    for (;;) {
        float rate = node == cmd->target ? cmd->rate : 1;
        unsigned token = node == cmd->target ? cmd->token : 0;
        if (node && (cmd->kind == C1XANIM_KNOB || cmd->kind == C1XANIM_KNOB_ALL) &&
            !C1XAC_ClearSiblings(tx, node, weight, cmd->blend)) return 0;
        if (!C1XAC_Goal(tx, node, token, weight, cmd->blend, rate)) return 0;
        if (node == cmd->target && !C1XAC_Ancestors(tx, node, cmd->blend,
                         cmd->kind == C1XANIM_KNOB || cmd->kind == C1XANIM_SET)) return 0;
        if (!C1XAC_Restart(tx, node, cmd->restart, meta)) return 0;
        if (cmd->kind != C1XANIM_KNOB_ALL || tx->tree->defs[node].parent == cmd->stop) break;
        node = tx->tree->defs[node].parent;
        weight = 1;
    }
    return 1;
}

/* For a batch the owner starts one transaction. Any rejection poisons that
 * transaction, including errors discovered after earlier siblings changed. */
static int C1XAnimCommandStage(c1XAnimTxn_t *tx, const c1XAnimCommand_t *cmd,
                               const c1anm14Metadata_t *const *meta) {
    int ok;
    if (!tx || tx->failed) return 0;
    if (!cmd) return C1XAnimFail(tx);
    /* Borrow request bytes only until the first journal edit. */
    c1XAnimCommand_t request = *cmd;
#if defined(_MSC_VER) && defined(_M_IX86)
    {
        unsigned char environment[108];
        uint32_t oldMx, nearestMx = 0x1f80;
        const unsigned short control = 0x027f;
        __asm fnsave environment
        __asm stmxcsr oldMx
        __asm fldcw control
        __asm ldmxcsr nearestMx
        ok = C1XAC_Execute(tx, &request, meta);
        __asm ldmxcsr oldMx
        __asm frstor environment
    }
#else
    ok = C1XAC_Execute(tx, &request, meta);
#endif
    return ok ? 1 : C1XAnimFail(tx);
}

#endif
