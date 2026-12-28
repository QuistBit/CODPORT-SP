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
static const char *drawRows[] = {
    "[GSC_FRAME] map=training time=300 frame=17 wall_us=25000.000 slice_us=0.000 service_us=0.000 yields=0 closed=0 idle_n=0\n",
    "[GSC_FRAME] map=training time=300 frame=18 wall_us=2050.000 slice_us=800.000 service_us=50.000 yields=2 closed=0 idle_n=1\n",
    "[GSC_TICK] map=training active=1 time=350 step=50 n=1 due=2 split=1 total_us=2000.000 publish_us=0.000 idle_us=50.000 idle_n=1 segments=3 max_segment_us=1200.000 partial_calls=0\n",
    "[GSC_TICK] map=training active=1 time=400 step=50 n=2 due=2 split=0 total_us=800.000 publish_us=100.000 idle_us=0.000 idle_n=0 segments=1 max_segment_us=800.000 partial_calls=0\n",
    "[GSC_FRAME] map=training time=400 frame=19 wall_us=4000.000 slice_us=2000.000 service_us=0.000 yields=0 closed=2 idle_n=0\n",
    "[GSC_FRAME_INVALID] server segment outside frame 20\n"
};
static int emitted, threadRows;
static const char *cpuOutput[] = {
    " time=450 step=50 n=1 due=2 split=1 total_us=2000.000 ",
    " time=500 step=50 n=2 due=2 split=0 total_us=800.000 ",
    " time=500 frame=21 wall_us=4000.000 ",
    " time=550 step=50 n=1 due=1 split=0 total_us=300.000 ",
    " time=600 step=50 n=1 due=1 split=1 total_us=600.000 "
};
static const char *cpuFields[] = {
    " thread_100ns=8000 thread_cycles=1800000\n",
    " thread_100ns=3200 thread_cycles=720000\n",
    " thread_100ns=16000 thread_cycles=3600000\n",
    " thread_100ns=-1 thread_cycles=270000\n",
    " thread_100ns=-1 thread_cycles=-1\n"
};
static void Com_Printf(const char *format, ...) {
    char text[512];
    va_list args;
    va_start(args, format);
    vsnprintf(text, sizeof(text), format, args);
    va_end(args);
    if(emitted==10) {
        assert(threadRows<5 && strstr(text,cpuOutput[threadRows]));
        assert(strstr(text,cpuFields[threadRows]));
        ++threadRows;
        return;
    }
    if(emitted>=4)assert(emitted<10 && !strcmp(text,drawRows[emitted-4]));
    else assert(!strcmp(text,rows[emitted]));
    ++emitted;
    if(emitted!=10)fputs(text, stdout);
}

static unsigned cpuCalls, good=3;
#define SV_PROFILE_THREAD_READ() (++cpuCalls,(svProfileStamp_t){clockUS*4,clockUS*900,good})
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
        uint64_t entry;
        svs.time=300;entry=SV_ProfileFrameStart();
        clockUS+=25000;
        client.state=0;SV_ProfileFrameEnd(entry,16);assert(emitted==4);
        client.state=CS_ACTIVE;entry=SV_ProfileFrameStart();
        clockUS+=25000;SV_ProfileFrameEnd(entry,17);
        SV_ProfileFrameEnd(entry,17);assert(emitted==5);

        /* The next tick spans two frames. Idle service belongs to the first
         * draw only. The second draw closes both the carried and a fresh tick. */
        entry=SV_ProfileFrameStart();
        sv.timeResidual=0;
        SV_TickOpen(SV_TickEntry(),50);clockUS+=35;publish(15);
        sv.timeResidual=10;clockUS+=100;
        SV_TickOpenPartial(SV_TickEntry(),50);clockUS+=250;SV_TickYield();
        clockUS+=900;
        SV_TickOpenPartial(SV_TickEntry(),50);clockUS+=550;SV_TickYield();
        clockUS+=200;SV_ProfileFrameEnd(entry,18);
        entry=SV_ProfileFrameStart();clockUS+=1000;
        sv.timeResidual=100;SV_TickOpen(SV_TickEntry(),50);
        clockUS+=1200;SV_TickNext(400);
        clockUS+=700;publish(100);
        svs.time=400;clockUS+=1000;
        SV_ProfileFrameEnd(entry,19);

        entry=SV_ProfileFrameStart();
        sv.timeResidual=10;SV_TickOpenPartial(SV_TickEntry(),50);
        clockUS+=250;SV_TickYield();
        svTickProbe.start=clockUS-1;
        clockUS+=50;SV_TickYield();
        SV_ProfileFrameEnd(entry,20);
    }
    /* Discard the intentionally invalid segment before starting a fresh
     * independent series. The optional counters were never queried above. */
    memset(&svTickProbe,0,sizeof(svTickProbe));
    assert(!cpuCalls && emitted==10);
    enabled.integer=2;
    {
        uint64_t entry;
        sv.timeResidual=10; SV_TickOpenPartial(SV_TickEntry(),50);
        clockUS+=800; SV_TickYield();
        clockUS+=20000;
        entry=SV_ProfileFrameStart(); clockUS+=1000;
        sv.timeResidual=100; SV_TickOpen(SV_TickEntry(),50);
        clockUS+=1200; SV_TickNext(500);
        clockUS+=700; publish(100);
        svs.time=500; clockUS+=1000; SV_ProfileFrameEnd(entry,21);
        assert(cpuCalls==8 && threadRows==3);
        sv.timeResidual=50; SV_TickOpen(SV_TickEntry(),50);
        good=2; clockUS+=200; publish(100);
        svs.time=550; good=3;
        sv.timeResidual=10; SV_TickOpenPartial(SV_TickEntry(),50);
        clockUS+=300; SV_TickYield();
        enabled.integer=1;
        sv.timeResidual=50; SV_TickOpen(SV_TickEntry(),50);
        clockUS+=200; publish(100);
        assert(cpuCalls==12 && threadRows==5);
    }
    return emitted != 10;
}
