/* Snapshot-only DObj poses. The finite-float bank is available on an
 * otherwise quiet script_model or a stamped native vehicle. The original
 * vehicle pose controls, hull, trajectory, allocation and events stay intact. */
#ifndef BG_COD1_SCRIPT_POSE_H
#define BG_COD1_SCRIPT_POSE_H
#include <stdint.h>
#include <string.h>
#include "bg_cod1_script_entity.h"

#define C1SPX14_WORDS 190u
#define C1SPX14_NODES 32u
#define C1SPX14_PARTS 8u
#define C1SPX14_MARKER 0x535032u
#define C1SPX14_VEHICLE_MARKER 0x535033u
typedef struct {
    unsigned ordinal, parent;
    float currentWeight, phase;
    char clip[64];
} c1spx14Node_t;
typedef struct {
    uint64_t epoch, lease;
    uint32_t generation;
    int tick;
    unsigned parts, count, slot[C1SPX14_PARTS];
    char model[C1SPX14_PARTS][64], tag[C1SPX14_PARTS][64];
    c1spx14Node_t node[C1SPX14_NODES];
} c1spx14Pose_t;

/* A quiet actor version is necessary but insufficient: other entity
 * classes must never be treated as script models. Scale needs a separate
 * renderer contract. Unmarked objects retain all existing behavior. */
static int C1SPX14_Shape(const entityState_t *s) {
    return s && s->number >= MAX_CLIENTS && s->number < ENTITYNUM_WORLD &&
           s->eType == ET_GENERAL && s->density == COD1_SCRIPT_MODEL_NET_MARKER &&
           s->modelindex > 0 && s->modelindex < MAX_MODELS && !s->frame && !s->solid &&
           !(s->eFlags & EF_NODRAW) && !s->effect1Time &&
           !s->cod1TurretVersion && !s->cod1TurretActorVersion &&
           s->angles2[0] == 1 && s->angles2[1] == 1 && s->angles2[2] == 1;
}

static int C1SPX14_Vehicle(const entityState_t *s) {
    return s && s->number >= MAX_CLIENTS && s->number < ENTITYNUM_WORLD &&
           s->eType == ET_GENERAL && s->density == COD1_VEHICLE_NET_MARKER &&
           s->modelindex > 0 && s->modelindex < MAX_MODELS && !s->frame &&
           !(s->eFlags & EF_NODRAW) && s->effect2Time && (s->effect1Time | s->effect3Time) &&
           !s->cod1TurretVersion && !s->cod1TurretActorVersion &&
           s->angles2[0] == 1 && s->angles2[1] == 1 && s->angles2[2] == 1;
}
static int C1SPX14_Owner(const entityState_t *s,const c1spx14Pose_t *p) {
    if (s->density == COD1_SCRIPT_MODEL_NET_MARKER) return p->count >= 2;
    /* A single physical XModel needs the animation bank only for active
     * leaves. Empty/bind-only singles retain the ordinary body path. */
    return ((p->parts == 1 && p->count >= 2) || (p->parts >= 2 && p->count >= 1)) &&
           (uint32_t)s->effect1Time == (uint32_t)(p->epoch >> 32) &&
           (uint32_t)s->effect2Time == p->generation &&
           (uint32_t)s->effect3Time == (uint32_t)p->epoch;
}
static int C1SPX14_Marked(const entityState_t *s) {
    return s && s->eType == ET_GENERAL && !s->cod1TurretActorVersion && !s->cod1TurretVersion &&
           ((s->density == COD1_SCRIPT_MODEL_NET_MARKER &&
             s->cod1TurretActorGenericCurrent[0] == (float)C1SPX14_MARKER) ||
            (s->density == COD1_VEHICLE_NET_MARKER &&
             s->cod1TurretActorGenericCurrent[0] == (float)C1SPX14_VEHICLE_MARKER));
}

static void C1SPX14_Bank(const entityState_t *s, float *words) {
    memcpy(words, s->cod1TurretActorGenericCurrent, 98 * sizeof(float));
    memcpy(words + 98, s->cod1TurretActorPhases, 42 * sizeof(float));
    memcpy(words + 140, s->cod1TurretActorCurrent, 50 * sizeof(float));
}

/* MSG_WriteDeltaEntity transmits exact finite integer floats, including
 * values outside its small integer range. Keep 3 printable 7-bit bytes per
 * integer. The names share prefixes in declaration order. */
typedef struct {
    float *words;
    unsigned at, digits, word;
    int reading;
    char prior[64];
} c1spx14Text_t;

static int C1SPX14_Unsigned(float x, unsigned limit, unsigned *out) {
    unsigned v;
    if (!(x >= 0 && x <= (float)limit)) return 0;
    v = (unsigned)x;
    if (x != (float)v) return 0;
    *out = v;
    return 1;
}

static int C1SPX14_Byte(c1spx14Text_t *t, unsigned *value) {
    if (t->at >= C1SPX14_WORDS) return 0;
    if (t->reading) {
        if (!t->digits && !C1SPX14_Unsigned(t->words[t->at], 0x1fffffu, &t->word)) return 0;
        *value = t->word & 127u;
        t->word >>= 7;
    } else {
        if (*value > 127) return 0;
        t->word |= *value << (t->digits * 7);
        t->words[t->at] = (float)t->word;
    }
    if (++t->digits == 3) {
        t->digits = t->word = 0;
        ++t->at;
    }
    return 1;
}

static int C1SPX14_Name(c1spx14Text_t *t, const char *input, char *out, int empty) {
    unsigned n = 0, same = 0, j, c;
    char current[64];
    if (!t->reading) {
        while (n < 64 && input[n]) ++n;
        if (n == 64) return 0;
        while (same < n && input[same] == t->prior[same]) ++same;
    }
    if (!C1SPX14_Byte(t, &n) || !C1SPX14_Byte(t, &same) ||
        n >= 64 || (!n && !empty) || same > n || same > strlen(t->prior)) return 0;
    memcpy(current, t->prior, same);
    for (j = same; j < n; ++j) {
        c = t->reading ? 0u : (unsigned char)input[j];
        if (!C1SPX14_Byte(t, &c) || c < 32 || c >= 127 ||
            strchr("/\\:@|;\"", c) || (j == same && t->prior[j] == (char)c)) return 0;
        current[j] = (char)c;
    }
    current[n] = 0;
    if (strstr(current, "..")) return 0;
    if (t->reading) memcpy(out, current, n + 1);
    memcpy(t->prior, current, n + 1);
    return 1;
}

static void C1SPX14_Put64(float *w, uint64_t value) {
    w[0] = (float)(value & 0xffffffu);
    w[1] = (float)((value >> 24) & 0xffffffu);
    w[2] = (float)(value >> 48);
}

static int C1SPX14_Get64(const float *w, uint64_t *value) {
    unsigned a,b,c;
    if (!C1SPX14_Unsigned(w[0],0xffffffu,&a) || !C1SPX14_Unsigned(w[1],0xffffffu,&b) ||
        !C1SPX14_Unsigned(w[2],0xffffu,&c)) return 0;
    *value = a | ((uint64_t)b << 24) | ((uint64_t)c << 48);
    return 1;
}

/* Index zero is the implicit root at weight one. Sparse parent indices
 * refer to this packet, while ordinals retain the compiled tree order. */
static int C1SPX14_Node(const c1spx14Pose_t *p, unsigned i) {
    const c1spx14Node_t *n = p->node + i;
    return n->ordinal > p->node[i-1].ordinal && n->ordinal < C1SPX14_NODES &&
           n->parent < i && !p->node[n->parent].clip[0] &&
           n->currentWeight > 0 && n->currentWeight <= 1 &&
           n->phase >= 0 && n->phase <= 1;
}

static int C1SPX14_Write(entityState_t *s, const c1spx14Pose_t *p) {
    static const float zero[C1SPX14_WORDS] = {0};
    float words[C1SPX14_WORDS];
    c1spx14Text_t text = {0};
    unsigned i, at = 11, leaves = 0;
    if ((!C1SPX14_Shape(s) && !C1SPX14_Vehicle(s)) || !p || !p->epoch ||
        !p->generation || !p->lease || p->tick < 0 || !C1SPX14_Owner(s,p) ||
        !p->parts || p->parts > C1SPX14_PARTS || p->count > C1SPX14_NODES ||
        p->tag[0][0] || p->node[0].ordinal || p->node[0].clip[0]) return 0;
    C1SPX14_Bank(s, words);
    if (memcmp(zero, words, sizeof(words))) return 0;
    words[0] = (float)(s->density == COD1_VEHICLE_NET_MARKER ? C1SPX14_VEHICLE_MARKER : C1SPX14_MARKER);
    words[1] = (float)((p->parts - 1) * 32 + p->count - 1);
    C1SPX14_Put64(words + 2, p->epoch);
    C1SPX14_Put64(words + 5, p->lease);
    C1SPX14_Put64(words + 8, p->generation | ((uint64_t)p->tick << 32));
    text.words = words;
    text.at = at;
    if (!C1SPX14_Name(&text, p->model[0], NULL, 0)) return 0;
    for (i = 1; i < p->parts; ++i) {
        unsigned lo = p->slot[i] & 127u, hi = (p->slot[i] >> 7) + (p->tag[i][0] ? 2 : 0);
        if (!p->slot[i] || p->slot[i] >= MAX_MODELS || hi > 3 ||
            !C1SPX14_Byte(&text, &lo) || !C1SPX14_Byte(&text, &hi) ||
            (p->tag[i][0] && !C1SPX14_Name(&text, p->tag[i], NULL, 0))) return 0;
    }
    /* Keep model references at fixed offsets during leaf changes. */
    at = text.at + !!text.digits;
    if (at + 3u * (p->count - 1) > C1SPX14_WORDS) return 0;
    text.digits = text.word = 0;
    for (i = 1; i < p->count; ++i) {
        const c1spx14Node_t *n = p->node + i;
        if (!C1SPX14_Node(p, i)) return 0;
        words[at++] = (float)(n->ordinal + n->parent * 32 + (n->clip[0] ? 1024 : 0));
        words[at++] = n->currentWeight;
        words[at++] = n->phase;
    }
    text.at = at;
    for (i = 1; i < p->count; ++i) if (p->node[i].clip[0]) {
        if (!C1SPX14_Name(&text, p->node[i].clip, NULL, 0)) return 0;
        ++leaves;
    }
    if (!leaves && p->count != 1) return 0;
    memcpy(s->cod1TurretActorGenericCurrent, words, 98 * sizeof(float));
    memcpy(s->cod1TurretActorPhases, words + 98, 42 * sizeof(float));
    memcpy(s->cod1TurretActorCurrent, words + 140, 50 * sizeof(float));
    return 1;
}

static int C1SPX14_Read(const entityState_t *s, int now, c1spx14Pose_t *out) {
    float words[C1SPX14_WORDS];
    c1spx14Pose_t p = {0};
    c1spx14Text_t text = {0};
    unsigned i, u, at = 11, leaves = 0;
    uint64_t stamps;
    if (!out || now < 0 || (!C1SPX14_Shape(s) && !C1SPX14_Vehicle(s)) ||
        !C1SPX14_Marked(s)) return 0;
    C1SPX14_Bank(s, words);
    if (!C1SPX14_Unsigned(words[1], 255, &u) ||
        !C1SPX14_Get64(words + 2, &p.epoch) || !C1SPX14_Get64(words + 5, &p.lease) ||
        !C1SPX14_Get64(words + 8, &stamps) || !p.epoch || !p.lease ||
        !(uint32_t)stamps || (stamps >> 32) != (uint64_t)now) return 0;
    p.generation = (uint32_t)stamps;
    p.tick = now;
    p.parts = (u >> 5) + 1;
    p.count = (u & 31) + 1;
    if (!C1SPX14_Owner(s,&p)) return 0;
    p.node[0].currentWeight = 1;
    text.reading = 1;
    text.words = words;
    text.at = at;
    if (!C1SPX14_Name(&text, NULL, p.model[0], 0)) return 0;
    for (i = 1; i < p.parts; ++i) {
        unsigned lo, hi;
        if (!C1SPX14_Byte(&text, &lo) || !C1SPX14_Byte(&text, &hi) || hi > 3) return 0;
        p.slot[i] = lo + ((hi & 1u) << 7);
        if (!p.slot[i] || p.slot[i] >= MAX_MODELS ||
            ((hi & 2u) && !C1SPX14_Name(&text, NULL, p.tag[i], 0))) return 0;
    }
    if (text.word) return 0;
    at = text.at + !!text.digits;
    if (at + 3u * (p.count - 1) > C1SPX14_WORDS) return 0;
    text.digits = text.word = 0;
    for (i = 1; i < p.count; ++i) {
        c1spx14Node_t *n = p.node + i;
        if (!C1SPX14_Unsigned(words[at++], 2047, &u)) return 0;
        n->ordinal = u & 31;
        n->parent = (u >> 5) & 31;
        n->clip[0] = (char)(u >> 10);
        n->currentWeight = words[at++];
        n->phase = words[at++];
        if (!C1SPX14_Node(&p, i)) return 0;
    }
    text.at = at;
    for (i = 1; i < p.count; ++i) if (p.node[i].clip[0]) {
        if (!C1SPX14_Name(&text, NULL, p.node[i].clip, 0)) return 0;
        ++leaves;
    }
    if ((!leaves && p.count != 1) || text.word) return 0;
    for (i = text.at + !!text.digits; i < C1SPX14_WORDS; ++i)
        if (words[i] != 0) return 0;
    *out = p;
    return 1;
}
#endif
