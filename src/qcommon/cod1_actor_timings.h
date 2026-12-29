/* Experimental Windows SP frame timings. Compiled into WolfSP only. */
#ifndef COD1_ACTOR_TIMINGS_H
#define COD1_ACTOR_TIMINGS_H
#if defined(COD1_ACTOR_TELEMETRY) && COD1_ACTOR_TELEMETRY
#include <stdint.h>
enum {
    C1AT_SERVER, C1AT_CLIENT, C1AT_CAP, C1AT_STEP, C1AT_PUBLISH,
    C1AT_SLICE, C1AT_BARRIER, C1AT_WRITE, C1AT_FLUSH, C1AT_POLL, C1AT_EVENT, C1AT_THINK, C1AT_COUNT
};
typedef struct {
    int id, time, residual, smooth;
    char map[64];
} c1atServer_t;
typedef struct { uint64_t start; long epoch; } c1atFlip_t;
int SV_ReadActorTiming(c1atServer_t *out);
uint64_t C1AT_Clock(void);
void C1AT_Span(int kind, uint64_t begin);
c1atFlip_t C1AT_FlipBegin(void);
void C1AT_FlipEnd(c1atFlip_t stamp, int ok);
#endif
#endif
