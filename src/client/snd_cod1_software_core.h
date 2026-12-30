#ifndef SND_COD1_SOFTWARE_CORE_H
#define SND_COD1_SOFTWARE_CORE_H
/* E0191 shared software reverb. The x86 instruction order and the
 * intermediate stores are part of the qualified signal path. */
#include <stdint.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>
/* E0183 / E0184. Time is the signed, unpaused audio delta in milliseconds.
 * Store the slope and each intermediate value as single precision. */
static int C1SW_Set(float state[3], float target, int duration) {
    float current = state[0], slope;
    if (!isfinite(current) || !isfinite(target))
        return 0;
    if (duration < 1)
        duration = 1;
    __asm {
        fld target
        fsub current
        fidiv duration
        fstp slope
    }
    if (!isfinite(slope))
        return 0;
    state[1] = target;
    state[2] = slope;
    return 1;
}
static int C1SW_Step(float state[3], int delta) {
    float current = state[0], slope = state[2], next;
    if (!isfinite(current) || !isfinite(state[1]) || !isfinite(slope))
        return 0;
    if (slope == 0)
        return 1;
    __asm {
        fild delta
        fmul slope
        fadd current
        fstp next
    }
    if (!isfinite(next))
        return 0;
    if ((slope > 0 && next >= state[1]) || (slope < 0 && next <= state[1])) {
        next = state[1];
        state[2] = 0;
    }
    state[0] = next;
    return 1;
}

/* E0189/E0191. Wet is mono and independent of left/right pan. The caller
 * supplies the voice gain before the stored-volume power law. */
static int C1SW_Level(float masterVolume, float masterWet, float sampleWet, float raw, int *out) {
    int64_t value;
    double scale = 2048, power;
    float volume;
    if (!out || !isfinite(masterVolume) || !isfinite(masterWet) || !isfinite(sampleWet) ||
        !isfinite(raw) || raw < 0)
        return 0;
    power = pow((double)raw, 1.6666666666666667);
    __asm {
        fld power
        fstp volume
    }
    if (!isfinite(volume))
        return 0;
    __asm {
        fld masterVolume
        fmul masterWet
        fmul sampleWet
        fmul volume
        fmul scale
        fistp value
    }
    *out = (int32_t)value;
    if (*out > 2048)
        *out = 2048;
    return 1;
}

typedef struct {
    float wet, time, damping, predelay;
} C1SWRoom;
typedef struct {
    unsigned rate, frames, ring, read, write, total, offset[6], length[6], cursor[6];
    float memory[4], gain[6], filter[3], time, predelay, damping, wet;
    uint32_t deadline, tail;
    int active, room;
    float *data;
} C1SWCore;
/* Four comb delays followed by two allpass delays, in seconds. */
static const float c1swDelay[6] = {.0297f, .0371f, .0411f, .0437f, .005f, .0017f};
static int64_t C1SW_Count(float v, int rate) {
    int64_t n;
    __asm {
        fld v
        fimul rate
        fistp n
    }
    return n;
}
static void C1SW_Coefficients(C1SWCore *s) {
    float reciprocal, delay, one = 1, angle = .39269909262657166f, af0, af1, af2, damper = s->damping;
    double exponent, result, base = (double).001f, two = 2;
    unsigned i;
    {
        float time = s->time;
        __asm {
            fld one
            fdiv time
            fstp reciprocal
        }
    }
    for (i = 0; i < 6; i++) {
        delay = c1swDelay[i];
        if (i < 4) {
            __asm {
                fld reciprocal
                fmul delay
                fstp exponent
            }
        } else {
            float divisor = i == 4 ? .09685350209474564f : .032924000173807144f;
            __asm {
                fld delay
                fdiv divisor
                fstp exponent
            }
        }
        result = pow(base, exponent);
        __asm {
            fld result
            fstp delay
        }
        s->gain[i] = delay;
    }
    __asm {
        fld damper
        fmul angle
        fptan
        fstp st(0)
        fdivr one
        fld two
        fsqrt
        fld st(0)
        fadd st(0),st(2)
        fmul st(0),st(2)
        fadd one
        fdivr one
        fst af0
        fld st(2)
        fmul st(0),st(3)
        fld one
        fsub st(0),st(1)
        fmul st(0),st(2)
        fadd st(0),st(0)
        fstp af1
        fxch st(2)
        fmul st(0),st(3)
        fsubr one
        fadd st(0),st(2)
        fmul st(0),st(1)
        fstp af2
        fstp st(0)
        fstp st(0)
        fstp st(0)
    }
    s->filter[0] = af0;
    s->filter[1] = af1;
    s->filter[2] = af2;
}
static int C1SW_Init(C1SWCore *s, unsigned rate, unsigned frames) {
    int64_t n;
    unsigned i, bytes, mono = frames * 4, offset;
    float ms = 500, scale = .001f, minus = -4;
    int r = (int)rate;
    if (!s || !rate || rate > INT_MAX / 4 || !frames || frames > INT_MAX / 8)
        return 0;
    memset(s, 0, sizeof(*s));
    s->rate = rate;
    s->frames = frames;
    s->room = -1;
    __asm {
        fild r
        fld ms
        fmul scale
        fmul st(0), st(1)
        fmul minus
        fistp n
        fstp st(0)
    }
    bytes = ((mono - (uint32_t)n - 1) / mono) * mono;
    if (!bytes || bytes > INT_MAX / 2)
        return 0;
    s->ring = bytes / 4;
    offset = (s->ring + 3) & ~3u;
    for (i = 0; i < 6; i++) {
        n = C1SW_Count(c1swDelay[i], r);
        if (n < 1 || n > INT_MAX / 8)
            return 0;
        s->offset[i] = offset;
        s->length[i] = (unsigned)n;
        if (offset > UINT_MAX - ((unsigned)n + 3u))
            return 0;
        offset += ((unsigned)n + 3u) & ~3u;
    }
    s->total = offset;
    s->data = calloc(offset, sizeof(float));
    return s->data != NULL;
}
static void C1SW_Arm(C1SWCore *s, uint32_t now) {
    if (s->wet > .0001f && s->time > .0001f) {
        s->active = 1;
        s->deadline = now + s->tail + 100;
    }
}
/* Reprogram in place. The previous master controls predelay repositioning. */
static void C1SW_Room(C1SWCore *s, const C1SWRoom *p, int room, uint32_t now) {
    int64_t value;
    float time = p->time, pre = p->predelay, thousand = 1000;
    int rate = (int)s->rate;
    s->time = time;
    s->predelay = pre;
    s->damping = p->damping;
    __asm {
        fld time
        fadd pre
        fmul thousand
        fistp value
    }
    s->tail = (uint32_t)value;
    if (s->wet > .0001f && time > .0001f) {
        C1SW_Arm(s, now);
        value = C1SW_Count(pre, rate);
        s->read = (s->write + s->ring - (unsigned)value) % s->ring;
    }
    C1SW_Coefficients(s);
    s->wet = p->wet;
    C1SW_Arm(s, now);
    s->room = room;
}
/* The strict unsigned deadline is shared by the device, including its tail. */
static void C1SW_Before(C1SWCore *s, uint32_t now, unsigned frames) {
    unsigned i;
    if (s->active && now > s->deadline)
        s->active = 0;
    if (!s->active)
        return;
    for (i = 0; i < frames; i++)
        s->data[(s->write + i) % s->ring] = 0;
}
static void C1SW_Send(C1SWCore *s, const int *mono, unsigned frames, uint32_t now) {
    unsigned i;
    if (!s->active)
        return;
    C1SW_Arm(s, now);
    for (i = 0; i < frames; i++) {
        uint32_t value;
        void *target = s->data + (s->write + i) % s->ring;
        memcpy(&value, target, 4);
        value += (uint32_t)mono[i];
        memcpy(target, &value, 4);
    }
}
/* Advance the room once per stereo frame after all voice sends. */
static void C1SW_Process(C1SWCore *s, int *pairs, unsigned frames) {
    unsigned i, j;
    float old[6], next[6], *m = s->memory, *g = s->gain, *f = s->filter, comb, ap0, term;
    float tiny = 1e-10f, quarter = .25f, decor = .15f;
    int64_t left, right;
    int input;
    if (!s->active)
        return;
    for (i = 0; i < frames; i++) {
        memcpy(&input, s->data + s->read, 4);
        for (j = 0; j < 6; j++)
            old[j] = s->data[s->offset[j] + s->cursor[j]];
        __asm {
            mov esi,m
            mov edi,f
            fild input
            fmul dword ptr [edi]
            fld dword ptr [esi]
            fadd st(0),st(0)
            fadd dword ptr [esi+4]
            fadd st(0),st(1)
            fld dword ptr [esi+8]
            fmul dword ptr [edi+4]
            fsubp st(1),st(0)
            fld dword ptr [esi+12]
            fmul dword ptr [edi+8]
            fsubp st(1),st(0)
            fxch st(1)
            mov eax,dword ptr [esi]
            mov dword ptr [esi+4],eax
            fstp dword ptr [esi]
            mov eax,dword ptr [esi+8]
            mov dword ptr [esi+12],eax
            fld tiny
            fadd st(0),st(1)
            fstp dword ptr [esi+8]
            fld old[4]
            fadd old[0]
            fadd old[12]
            fadd old[8]
            fstp comb
            mov edi,g
            fld dword ptr [edi]
            fmul old[0]
            fadd st(0),st(1)
            fstp next[0]
            fld dword ptr [edi+4]
            fmul old[4]
            fadd st(0),st(1)
            fstp next[4]
            fld dword ptr [edi+8]
            fmul old[8]
            fadd st(0),st(1)
            fstp next[8]
            fld dword ptr [edi+12]
            fmul old[12]
            fadd st(0),st(1)
            fstp next[12]
            fstp st(0)
            fld old[16]
            fld dword ptr [edi+16]
            fmul st(0),st(1)
            fadd comb
            fst next[16]
            fld dword ptr [edi+16]
            fmul st(0),st(1)
            fsubr st(0),st(2)
            fstp ap0
            fstp st(0)
            fstp st(0)
            fld dword ptr [edi+20]
            fmul old[20]
            fstp term
            fld ap0
            fmul quarter
            fadd term
            fst next[20]
            fmul dword ptr [edi+20]
            fsubr old[20]
            fistp left
            fld ap0
            fmul decor
            fadd term
            fmul dword ptr [edi+20]
            fsubr old[20]
            fistp right
        }
        for (j = 0; j < 6; j++) {
            s->data[s->offset[j] + s->cursor[j]] = next[j];
            if (++s->cursor[j] == s->length[j])
                s->cursor[j] = 0;
        }
        pairs[2 * i] = (int32_t)((uint32_t)pairs[2 * i] + (uint32_t)left);
        pairs[2 * i + 1] = (int32_t)((uint32_t)pairs[2 * i + 1] + (uint32_t)right);
        if (++s->read == s->ring)
            s->read = 0;
    }
    s->write = (s->write + frames) % s->ring;
}
#endif
