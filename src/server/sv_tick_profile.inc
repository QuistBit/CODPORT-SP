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

/* Optional low-volume thread measurements at the same boundaries as the
 * wall clock. Sum only active segments. The draw interval and a split tick
 * are independent views. OS CPU accounting may be coarser than a segment. */
typedef struct {
    uint64_t cpu, cycles;
    unsigned valid;
} svProfileStamp_t;
typedef struct {
    svProfileStamp_t first, sum;
    int enabled;
} svProfileThread_t;
static svProfileThread_t svProfileTickThread, svProfileDrawThread;

#ifndef SV_PROFILE_THREAD_READ
static svProfileStamp_t SV_ProfileThreadRead(void) {
    svProfileStamp_t value = {0,0,0};
#ifdef _WIN32
    typedef BOOL (WINAPI *cyclesFn)(HANDLE, PULONG64);
    static cyclesFn cycles;
    static int resolved;
    FILETIME created, exited, kernel, user;
    HANDLE thread = GetCurrentThread();
    if (!resolved) {
        HMODULE dll = GetModuleHandleA("kernel32.dll");
        if (dll) cycles = (cyclesFn)GetProcAddress(dll,"QueryThreadCycleTime");
        resolved = 1;
    }
    if (GetThreadTimes(thread,&created,&exited,&kernel,&user)) {
        value.cpu = (((uint64_t)kernel.dwHighDateTime << 32) | kernel.dwLowDateTime)
                  + (((uint64_t)user.dwHighDateTime << 32) | user.dwLowDateTime);
        value.valid |= 1;
    }
    if (cycles && cycles(thread,&value.cycles)) value.valid |= 2;
#elif defined(CLOCK_THREAD_CPUTIME_ID)
    struct timespec now;
    if (clock_gettime(CLOCK_THREAD_CPUTIME_ID,&now)==0) {
        value.cpu = (uint64_t)now.tv_sec*10000000u+(uint64_t)now.tv_nsec/100u;
        value.valid |= 1;
    }
#endif
    return value;
}
#define SV_PROFILE_THREAD_READ() SV_ProfileThreadRead()
#endif

static void SV_ProfileThreadBegin(svProfileThread_t *p,int carry) {
    int active = svGscTickProfile && svGscTickProfile->integer==2;
    if (!carry) {
        p->enabled = active;
        if (active) {
            p->sum.cpu=p->sum.cycles=0;
            p->sum.valid=3;
        }
    } else if (active!=p->enabled) {
        p->enabled=1;
        p->sum.valid=0;
    }
    if (p->enabled && p->sum.valid) p->first=SV_PROFILE_THREAD_READ();
}

static void SV_ProfileThreadEnd(svProfileThread_t *p) {
    svProfileStamp_t end;
    if (!p->enabled || !p->sum.valid) return;
    end=SV_PROFILE_THREAD_READ();
    p->sum.valid &= p->first.valid & end.valid;
    if (end.cpu<p->first.cpu) p->sum.valid&=~1u;
    if (end.cycles<p->first.cycles) p->sum.valid&=~2u;
    if (p->sum.valid&1) p->sum.cpu+=end.cpu-p->first.cpu;
    if (p->sum.valid&2) p->sum.cycles+=end.cycles-p->first.cycles;
}

/* Use the same portable numeric formatting as the wall fields. Never
 * present an unavailable reading as zero CPU work. */
static const char *SV_ProfileThreadText(const svProfileThread_t *p,char text[96]) {
    if (!p->enabled) return "";
    snprintf(text,96," thread_100ns=%.0f thread_cycles=%.0f",
        (p->sum.valid&1) ? (double)p->sum.cpu : -1.,
        (p->sum.valid&2) ? (double)p->sum.cycles : -1.);
    return text;
}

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
    if (!svGscTickProfile->integer || svTickProbe.badClock) return 0;
    SV_ProfileThreadBegin(&svProfileTickThread,svTickProbe.split);
    return SV_TickClock();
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

/* Timings belong to two independent views. The tick may carry work over
 * several draws. The display frame owns only nonoverlapping segments that
 * actually ran between its two clock readings. Keep no-tick service distinct
 * from partial simulation. Diagnostic formatting is outside this sum. */
static struct {
    uint64_t start, lastEnd, simulation, service;
    unsigned yields, closed, idle;
    int invalid;
} svProfileDraw;

static uint64_t SV_ProfileDrawClock(void) {
    return svGscTickProfile && svGscTickProfile->integer && !svTickProbe.badClock ? SV_TickClock() : 0;
}
uint64_t SV_ProfileFrameStart(void) {
    uint64_t start;
    if (svGscTickProfile && svGscTickProfile->integer) SV_ProfileThreadBegin(&svProfileDrawThread,0);
    start=SV_ProfileDrawClock();
    memset(&svProfileDraw,0,sizeof(svProfileDraw));
    svProfileDraw.start=svProfileDraw.lastEnd=start;
    return start;
}
static void SV_ProfileSegment(uint64_t end,int yielding) {
    uint64_t begin=svTickProbe.start;
    if(!svProfileDraw.start)return;
    if(begin<svProfileDraw.lastEnd || end<begin) {
        svProfileDraw.invalid=1;
        return;
    }
    svProfileDraw.lastEnd=end;
    if(!yielding && !svTickProbe.due) {
        svProfileDraw.service+=end-begin;
        ++svProfileDraw.idle;
    } else {
        svProfileDraw.simulation+=end-begin;
        if(yielding)++svProfileDraw.yields;
        else ++svProfileDraw.closed;
    }
}
void SV_ProfileFrameEnd(uint64_t start,int number) {
    char fields[96];
    uint64_t end=SV_ProfileDrawClock();
    if(!start || start!=svProfileDraw.start)return;
    SV_ProfileThreadEnd(&svProfileDrawThread);
    svProfileDraw.start=0;
    if(!end || !sv_mapname || !svs.clients || svs.clients[0].state!=CS_ACTIVE)return;
    if(svProfileDraw.invalid || end<svProfileDraw.lastEnd) {
        Com_Printf("[GSC_FRAME_INVALID] server segment outside frame %d\n",number);
        return;
    }
    Com_Printf("[GSC_FRAME] map=%s time=%d frame=%d wall_us=%.3f"
               " slice_us=%.3f service_us=%.3f yields=%u closed=%u idle_n=%u%s\n",
        sv_mapname->string,svs.time,number,SV_TickUsec(end-start),
        SV_TickUsec(svProfileDraw.simulation),SV_TickUsec(svProfileDraw.service),
        svProfileDraw.yields,svProfileDraw.closed,svProfileDraw.idle,
        SV_ProfileThreadText(&svProfileDrawThread,fields));
}

static void SV_TickReport(uint64_t end,uint64_t publish) {
    char fields[96];
    uint64_t total, span;
    if(!svTickProbe.start || end<svTickProbe.start) {
        Com_Printf("[GSC_TICK_INVALID] incomplete clock segment\n");
        return;
    }
    SV_ProfileThreadEnd(&svProfileTickThread);
    SV_ProfileSegment(end,0);
    span=end-svTickProbe.start;
    total=svTickProbe.carried+span;
    if(!svTickProbe.due) {
        svTickProbe.idle+=total;
        ++svTickProbe.idleCalls;
        return;
    }
    Com_Printf("[GSC_TICK] map=%s active=%d time=%d step=%d n=%d due=%d split=%d total_us=%.3f publish_us=%.3f idle_us=%.3f idle_n=%d segments=%u max_segment_us=%.3f partial_calls=%d%s\n",
        sv_mapname->string,svs.clients && svs.clients[0].state==CS_ACTIVE,
        svTickProbe.time,svTickProbe.step,svTickProbe.ordinal,svTickProbe.due,
        svTickProbe.split,SV_TickUsec(total),SV_TickUsec(publish),
        SV_TickUsec(svTickProbe.idle),svTickProbe.idleCalls,(unsigned)svTickProbe.segments+1,
        SV_TickUsec(span>svTickProbe.longest?span:svTickProbe.longest), svTickProbe.partialCalls,
        SV_ProfileThreadText(&svProfileTickThread,fields));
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
    SV_ProfileThreadBegin(&svProfileTickThread,0);
    svTickProbe.start=SV_TickClock();
}

static void SV_TickYield(void) {
    uint64_t now;
    if(!svTickProbe.start)return;
    now=SV_TickClock();
    SV_ProfileThreadEnd(&svProfileTickThread);
    if(now<svTickProbe.start) {
        Com_Printf("[GSC_TICK_INVALID] clock at slice yield\n");
        svTickProbe.start=0;
        return;
    }
    if(now-svTickProbe.start>svTickProbe.longest)svTickProbe.longest=now-svTickProbe.start;
    SV_ProfileSegment(now,1);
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
