/* Optional elapsed active server time. One call to SV_FrameWithBudget can
 * service zero, one, or several simulation times. The last time owns the
 * single publication; a drawing interval between two server slices is not
 * part of any segment. Record emission itself is outside all intervals. */
#ifdef _WIN32
#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#else
#include <time.h>
#endif

static cvar_t *svGscTickProfile;
static struct {
    uint64_t frequency, start, carried, idle, longest;
    int time, step, due, ordinal, split, segments, partialCalls, idleCalls, badClock;
} svTickProbe;

static uint64_t SV_TickClock(void) {
#ifdef _WIN32
    LARGE_INTEGER now;
    if(!svTickProbe.frequency) {
        LARGE_INTEGER frequency;
        if(!QueryPerformanceFrequency(&frequency) || frequency.QuadPart<=0)return 0;
        svTickProbe.frequency=(uint64_t)frequency.QuadPart;
    }
    if(QueryPerformanceCounter(&now) && now.QuadPart>0)return (uint64_t)now.QuadPart;
#elif defined(CLOCK_MONOTONIC)
    struct timespec now;
    svTickProbe.frequency=1000000000u;
    if(clock_gettime(CLOCK_MONOTONIC,&now)==0)
        return (uint64_t)now.tv_sec*1000000000u+(uint64_t)now.tv_nsec;
#endif
    if(!svTickProbe.badClock)Com_Printf("[GSC_TICK_INVALID] monotonic clock unavailable\n");
    svTickProbe.badClock=1;
    return 0;
}

static uint64_t SV_TickEntry(void) {
    if(!svGscTickProfile)svGscTickProfile=Cvar_Get("sv_gscTickProfile","0",CVAR_TEMP);
    if (!svGscTickProfile->integer && svTickProbe.split) {
        Com_Printf("[GSC_TICK_ABORT] time=%d\n",svTickProbe.time);
        memset(&svTickProbe,0,sizeof(svTickProbe));
    }
    return svGscTickProfile->integer && !svTickProbe.badClock ? SV_TickClock() : 0;
}

static void SV_TickOpen(uint64_t entry,int step) {
    if(!entry || step<=0)return;
    /* Partial work in the preceding draw belongs to the still-open
     * logical tick. Time spent between service entries is excluded. */
    if(svTickProbe.split) {
        svTickProbe.start=entry;
        if(sv.timeResidual>=step) svTickProbe.due=sv.timeResidual/step;
        return;
    }
    svTickProbe.segments=svTickProbe.partialCalls=0;
    svTickProbe.longest=0;
    svTickProbe.start=entry;
    svTickProbe.carried=0;
    svTickProbe.split=0;
    svTickProbe.step=step;
    svTickProbe.due=sv.timeResidual/step;
    svTickProbe.ordinal=1;
    svTickProbe.time=svs.time+step;
}

static void SV_TickOpenPartial(uint64_t entry,int step) {
    SV_TickOpen(entry,step);
    if(svTickProbe.start && !svTickProbe.due)svTickProbe.due=1;
}

static double SV_TickUsec(uint64_t ticks) {
    return (double)ticks*1000000.0/(double)svTickProbe.frequency;
}

/* A display-loop sample includes cap/event waits, all due ticks,
 * presentation and log publication. Never add it to GSC_TICK. */
uint64_t SV_ProfileFrameStart(void) {
    return svGscTickProfile && svGscTickProfile->integer && !svTickProbe.badClock ? SV_TickClock() : 0;
}
void SV_ProfileFrameEnd(uint64_t start,int number) {
    uint64_t end=SV_ProfileFrameStart();
    if(!start || !end || end<start || !sv_mapname || !svs.clients || svs.clients[0].state!=CS_ACTIVE)return;
    Com_Printf("[GSC_FRAME] map=%s time=%d frame=%d wall_us=%.3f\n",
        sv_mapname->string,svs.time,number,SV_TickUsec(end-start));
}

static void SV_TickReport(uint64_t end,uint64_t publish) {
    uint64_t total, span;
    if(!svTickProbe.start || end<svTickProbe.start) {
        Com_Printf("[GSC_TICK_INVALID] incomplete clock segment\n");
        return;
    }
    span=end-svTickProbe.start;
    total=svTickProbe.carried+span;
    if(!svTickProbe.due) {
        svTickProbe.idle+=total;
        ++svTickProbe.idleCalls;
        return;
    }
    Com_Printf("[GSC_TICK] map=%s active=%d time=%d step=%d n=%d due=%d split=%d total_us=%.3f publish_us=%.3f idle_us=%.3f idle_n=%d segments=%u max_segment_us=%.3f partial_calls=%d\n",
        sv_mapname->string,svs.clients && svs.clients[0].state==CS_ACTIVE,
        svTickProbe.time,svTickProbe.step,svTickProbe.ordinal,svTickProbe.due,
        svTickProbe.split,SV_TickUsec(total),SV_TickUsec(publish),
        SV_TickUsec(svTickProbe.idle),svTickProbe.idleCalls,(unsigned)svTickProbe.segments+1,
        SV_TickUsec(span>svTickProbe.longest?span:svTickProbe.longest), svTickProbe.partialCalls);
    svTickProbe.idle=0;
    svTickProbe.idleCalls=0;
}

static void SV_TickNext(int time) {
    if(!svTickProbe.start || svTickProbe.time==time)return;
    SV_TickReport(SV_TickClock(),0);
    svTickProbe.time=time;
    ++svTickProbe.ordinal;
    svTickProbe.segments=svTickProbe.partialCalls=0;
    svTickProbe.longest=0;
    svTickProbe.split=0;
    svTickProbe.carried=0;
    svTickProbe.start=SV_TickClock();
}

static void SV_TickYield(void) {
    uint64_t now;
    if(!svTickProbe.start)return;
    now=SV_TickClock();
    if(now<svTickProbe.start) {
        Com_Printf("[GSC_TICK_INVALID] clock at slice yield\n");
        svTickProbe.start=0;
        return;
    }
    if(now-svTickProbe.start>svTickProbe.longest)svTickProbe.longest=now-svTickProbe.start;
    ++svTickProbe.segments;
    svTickProbe.carried+=now-svTickProbe.start;
    svTickProbe.start=0;
    svTickProbe.split=1;
}

static void SV_TickReset(void) {
    if(svTickProbe.start || svTickProbe.split)
        Com_Printf("[GSC_TICK_ABORT] time=%d\n",svTickProbe.time);
    memset(&svTickProbe,0,sizeof(svTickProbe));
}
