/* Build in a temporary directory with cl /nologo /std:c11 SOURCE.c or
 * cc -std=c11 SOURCE.c -o tick-test. The program emits analyzer-compatible
 * log rows and exits nonzero on any accounting mismatch. */
#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

static uint64_t clockUS;
#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
static BOOL tickCounter(LARGE_INTEGER *v) { v->QuadPart = clockUS; return TRUE; }
static BOOL tickFrequency(LARGE_INTEGER *v) { v->QuadPart = 1000000; return TRUE; }
#define QueryPerformanceCounter tickCounter
#define QueryPerformanceFrequency tickFrequency
#else
#include <time.h>
static int tickClock(clockid_t clock, struct timespec *v) {
    assert(clock == CLOCK_MONOTONIC);
    v->tv_sec = clockUS / 1000000;
    v->tv_nsec = (clockUS % 1000000) * 1000;
    return 0;
}
#define clock_gettime tickClock
#endif

enum { CS_ACTIVE = 1, CVAR_TEMP = 0 };
typedef struct { int integer; const char *string; } cvar_t;
static cvar_t enabled = {1, "training"}, *sv_mapname = &enabled;
static struct { int timeResidual; } sv;
static struct client { int state; } client = {CS_ACTIVE};
static struct { int time; struct client *clients; } svs = {100, &client};
static cvar_t *Cvar_Get(const char *name, const char *value, int flags) {
    (void)name; (void)value; (void)flags;
    return &enabled;
}
static const char *rows[] = {
    "[GSC_TICK] map=training active=1 time=150 step=50 n=1 due=2 split=1 total_us=2000.000 publish_us=0.000 idle_us=250.000 idle_n=1 segments=2 max_segment_us=1400.000 partial_calls=0\n",
    "[GSC_TICK] map=training active=1 time=200 step=50 n=2 due=2 split=0 total_us=2600.000 publish_us=400.000 idle_us=0.000 idle_n=0 segments=1 max_segment_us=2600.000 partial_calls=0\n",
    "[GSC_TICK] map=training active=1 time=250 step=50 n=1 due=1 split=0 total_us=500.000 publish_us=50.000 idle_us=0.000 idle_n=0 segments=1 max_segment_us=500.000 partial_calls=0\n",
    "[GSC_TICK] map=training active=1 time=300 step=50 n=1 due=1 split=1 total_us=2100.000 publish_us=100.000 idle_us=0.000 idle_n=0 segments=3 max_segment_us=900.000 partial_calls=0\n"
};
static int emitted;
static void Com_Printf(const char *format, ...) {
    char text[512];
    va_list args;
    va_start(args, format);
    vsnprintf(text, sizeof(text), format, args);
    va_end(args);
    if(emitted==4)assert(!strcmp(text,"[GSC_FRAME] map=training time=250 frame=17 wall_us=25000.000\n"));
    else assert(emitted < 4 && !strcmp(text, rows[emitted]));
    ++emitted;
    fputs(text, stdout);
}

#include "../../src/server/sv_tick_profile.inc"

static void publish(unsigned durationUS) {
    uint64_t start = SV_TickClock();
    clockUS += durationUS;
    SV_TickReport(SV_TickClock(), SV_TickClock() - start);
    svTickProbe.start = 0;
    svTickProbe.split = 0;
}

int main(void) {
    clockUS = 100;
    SV_TickOpen(SV_TickEntry(), 50);
    clockUS = 295;
    publish(55);  /* 250 us of service between due ticks. */

    clockUS = 1000;
    sv.timeResidual = 100;
    SV_TickOpen(SV_TickEntry(), 50);
    SV_TickNext(150);
    clockUS = 1600;
    SV_TickYield();
    clockUS = 13000;  /* 11.4 ms in a client draw. */
    svTickProbe.start = SV_TickClock();
    clockUS = 14400;
    SV_TickNext(200);  /* First tick totals exactly 2 ms. */
    clockUS = 16600;
    publish(400);      /* The catch-up tick owns publication. */

    clockUS = 18000;
    svs.time = 200;
    sv.timeResidual = 50;
    SV_TickOpen(SV_TickEntry(), 50);
    clockUS = 18450;
    publish(50);
    /* Original ENGINE: two draws cost active time before the 50ms deadline.
     * Neither advances published time or emits a record. */
    svs.time=250;
    clockUS=20000; sv.timeResidual=10;
    SV_TickOpenPartial(SV_TickEntry(),50);
    clockUS+=400; SV_TickYield();
    clockUS=31000; sv.timeResidual=20;
    SV_TickOpenPartial(SV_TickEntry(),50);
    clockUS+=800; SV_TickYield();
    assert(emitted==3 && svTickProbe.time==300 && svs.time==250);
    clockUS=55000; sv.timeResidual=50;
    SV_TickOpen(SV_TickEntry(),50);
    clockUS+=800; publish(100);
    SV_TickReset();
    assert(emitted==4);
    enabled.integer=0;assert(!SV_ProfileFrameStart());
    enabled.integer=1;
    {
        uint64_t entry=SV_ProfileFrameStart();
        clockUS+=25000;
        client.state=0;SV_ProfileFrameEnd(entry,16);assert(emitted==4);
        client.state=CS_ACTIVE;SV_ProfileFrameEnd(entry,17);
    }
    return emitted != 5;
}
