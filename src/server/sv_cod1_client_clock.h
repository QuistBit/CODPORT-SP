#ifndef SV_COD1_CLIENT_CLOCK_H
#define SV_COD1_CLIENT_CLOCK_H

typedef struct {
    int ready, pending, residual;
    int hasDraw, lastFrame, lastMsec;
} svC1ClientClock_t;

static void SV_C1ClockPublished(svC1ClientClock_t *c, int residual, int step) {
    c->ready = step > 0 && residual >= 0 && residual < step;
    c->pending = c->ready;
    c->residual = residual;
}

static int SV_C1ClockDraw(svC1ClientClock_t *c, int input, int frame, int eligible) {
    int elapsed;
    /* A zero-duration native advance is meaningful. Paused and unready
     * draws must leave the private client clock entirely untouched. */
    if (!eligible || !c->ready || frame < 0 || input < 0) return -1;
    if (c->hasDraw && c->lastFrame == frame) return c->lastMsec;
    elapsed = c->pending ? c->residual : input;
    c->pending = 0;
    c->hasDraw = 1;
    c->lastFrame = frame;
    c->lastMsec = elapsed;
    return elapsed;
}
#endif
