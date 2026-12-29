/* The main thread writes batches directly to the existing log. The GL
 * owner only publishes completed SwapBuffers observations to an SPSC
 * queue. No console call, allocation or wait in the GL callback.
 * A swap return interval is a host observation, not GPU execution time. */
#include <limits.h>
#include <stdio.h>
enum { C1AT_RING=64, C1AT_STEPS=8 };
typedef struct {uint64_t begin,end; LONG epoch; int ok;} c1atSwap_t;
static struct {
    volatile LONG epoch, read, write, lost;
    c1atSwap_t entry[C1AT_RING];
} c1atQueue;
static struct {
    uint64_t frequency, previous, batchTime, overhead;
    int id;
    LONG serial,epoch;
    char buffer[8192];
    unsigned bytes;
} c1atRun;
static struct {
    c1atServer_t start;
    uint64_t begin,elapsed[C1AT_COUNT],step[C1AT_STEPS];
    unsigned count[C1AT_COUNT];
    unsigned swaps,intervals,failed,dropped;
    uint64_t swap,swapMax,interval,intervalMax;
    int invalid,cap,smp,log;
} c1atFrame;
static __declspec(thread) int c1atActive;
static cvar_t *com_actorTelemetry;

static uint64_t C1AT_Now(void){
    LARGE_INTEGER t;
    return QueryPerformanceCounter(&t)&&t.QuadPart>0?(uint64_t)t.QuadPart:0;
}
static unsigned C1AT_Us(uint64_t ticks){
    uint64_t us;
    if(!c1atRun.frequency||ticks>UINT64_MAX/1000000u)return UINT_MAX;
    us=ticks*1000000u/c1atRun.frequency;
    return us<UINT_MAX?(unsigned)us:UINT_MAX;
}
uint64_t C1AT_Clock(void){
    return c1atActive?C1AT_Now():0;
}
void C1AT_Span(int kind,uint64_t begin){
    uint64_t end;
    unsigned n;
    if(!c1atActive)return;
    end=C1AT_Now();
    if(!begin||end<begin){c1atFrame.invalid=1;return;}
    n=c1atFrame.count[kind]++;
    c1atFrame.elapsed[kind]+=end-begin;
    if(kind==C1AT_STEP&&n<C1AT_STEPS)c1atFrame.step[n]=end-begin;
}
c1atFlip_t C1AT_FlipBegin(void){
    c1atFlip_t f={0};
    f.epoch=InterlockedCompareExchange(&c1atQueue.epoch,0,0);
    if(f.epoch)f.start=C1AT_Now();
    return f;
}
void C1AT_FlipEnd(c1atFlip_t stamp,int ok){
    LONG w,next;
    c1atSwap_t s;
    if(!stamp.epoch)return;
    s.end=C1AT_Now();
    if(stamp.epoch!=InterlockedCompareExchange(&c1atQueue.epoch,0,0))return;
    s.begin=stamp.start;s.ok=ok;s.epoch=stamp.epoch;
    w=InterlockedCompareExchange(&c1atQueue.write,0,0);
    next=(w+1)%C1AT_RING;
    if(next==InterlockedCompareExchange(&c1atQueue.read,0,0)){
        InterlockedIncrement(&c1atQueue.lost);
        return;
    }
    c1atQueue.entry[w]=s;
    InterlockedExchange(&c1atQueue.write,next);
}
static void C1AT_Collect(void){
    LONG w=InterlockedCompareExchange(&c1atQueue.write,0,0);
    LONG r=InterlockedCompareExchange(&c1atQueue.read,0,0);
    c1atFrame.dropped=(unsigned)InterlockedExchange(&c1atQueue.lost,0);
    if(c1atFrame.dropped)c1atRun.previous=0;
    while(r!=w){
        c1atSwap_t s=c1atQueue.entry[r];
        uint64_t elapsed;
        r=(r+1)%C1AT_RING;
        if(s.epoch!=c1atRun.epoch)continue;
        if(!s.ok||!s.begin||s.end<s.begin||s.end<c1atRun.previous){
            c1atFrame.failed++;c1atRun.previous=0;continue;
        }
        elapsed=s.end-s.begin;
        c1atFrame.swaps++;c1atFrame.swap+=elapsed;
        if(elapsed>c1atFrame.swapMax)c1atFrame.swapMax=elapsed;
        if(c1atRun.previous){
            elapsed=s.end-c1atRun.previous;
            c1atFrame.intervals++;c1atFrame.interval+=elapsed;
            if(elapsed>c1atFrame.intervalMax)c1atFrame.intervalMax=elapsed;
        }
        c1atRun.previous=s.end;
    }
    InterlockedExchange(&c1atQueue.read,r);
    if(c1atFrame.dropped)c1atRun.previous=0;
}
static void C1AT_NextBatch(void){
    uint64_t a,b;
    unsigned n=c1atRun.bytes;
    c1atRun.bytes=0;c1atRun.batchTime=0;
    if(!n||!logfile||!com_logfile||!com_logfile->integer||!FS_Initialized())return;
    a=C1AT_Now();
    c1atRun.buffer[n]=0;
    Com_WriteLog(c1atRun.buffer);
    b=C1AT_Now();
    if(a&&b>=a)c1atRun.overhead+=b-a;
}
static void C1AT_Close(void){
    c1atActive=0;
    if(c1atRun.epoch){
        InterlockedExchange(&c1atQueue.epoch,0);
        c1atRun.epoch=0;
        c1atRun.previous=0;
        C1AT_Collect();
    }
    C1AT_NextBatch();
    c1atRun.overhead=0;
}
static void C1AT_Open(void){
    LARGE_INTEGER hz;
    c1atServer_t info={0};
    if(!com_actorTelemetry||com_actorTelemetry->integer<=0||!com_logfile||!com_logfile->integer||
       !logfile||(com_speeds->integer&&com_actorTelemetry->integer<2)||
       !SV_ReadActorTiming(&info)){C1AT_Close();return;}
    if(!c1atRun.frequency){
        if(!QueryPerformanceFrequency(&hz)||hz.QuadPart<=0)return;
        c1atRun.frequency=(uint64_t)hz.QuadPart;
    }
    if(!c1atRun.epoch||c1atRun.id!=info.id){
        C1AT_Close();
        if(c1atRun.serial==LONG_MAX)return;
        c1atRun.id=info.id;
        c1atRun.epoch=++c1atRun.serial;
        InterlockedExchange(&c1atQueue.epoch,c1atRun.epoch);
    }
    memset(&c1atFrame,0,sizeof(c1atFrame));
    c1atFrame.start=info;
    c1atFrame.cap=com_maxfps->integer;
    c1atFrame.smp=R241TraceRendererSmpActive();
    c1atFrame.log=com_logfile->integer;
    c1atFrame.begin=C1AT_Now();
    c1atActive=1;
}
static void C1AT_End(int number,int raw,int input,int budget){
    uint64_t end;
    c1atServer_t last;
    char msg[1024];
    int n;
    unsigned i;
    if(!c1atActive)return;
    end=C1AT_Now();
    c1atActive=0;
    if(!c1atFrame.begin||end<c1atFrame.begin||!SV_ReadActorTiming(&last)||
       c1atFrame.start.id!=last.id||strcmp(c1atFrame.start.map,last.map)){
        C1AT_Close();return;
    }
    C1AT_Collect();
#define C1AT_TIME(k) C1AT_Us(c1atFrame.elapsed[k])
    n=snprintf(msg,sizeof(msg),
        "[ACTOR_FRAME] v=1 map=%s epoch=%ld frame=%d t=%d,%d delta=%d,%d residual=%d,%d "
        "config=%d,%d,%d,%d,%d us=%u,%u,%u,%u,%u,%u,%u,%u input=%u,%u,%u log=%u,%u,%u,%u,%u "
        "swap=%u,%u,%u,%u,%u,%u,%u,%u bad=%d due=%u",
        last.map,c1atRun.epoch,number,c1atFrame.start.time,last.time,raw,input,
        c1atFrame.start.residual,last.residual,c1atFrame.cap,c1atFrame.start.smooth,
        c1atFrame.smp,c1atFrame.log,budget,C1AT_Us(end-c1atFrame.begin),
        C1AT_TIME(C1AT_SERVER),C1AT_TIME(C1AT_CLIENT),C1AT_TIME(C1AT_CAP),
        C1AT_TIME(C1AT_STEP),C1AT_TIME(C1AT_PUBLISH),C1AT_TIME(C1AT_SLICE),C1AT_TIME(C1AT_BARRIER),
        C1AT_TIME(C1AT_EVENT),c1atFrame.count[C1AT_THINK],C1AT_TIME(C1AT_THINK),
        c1atFrame.count[C1AT_WRITE],C1AT_TIME(C1AT_WRITE),C1AT_TIME(C1AT_FLUSH),
        C1AT_TIME(C1AT_POLL),C1AT_Us(c1atRun.overhead),
        c1atFrame.swaps,C1AT_Us(c1atFrame.swap),C1AT_Us(c1atFrame.swapMax),
        c1atFrame.intervals,C1AT_Us(c1atFrame.interval),C1AT_Us(c1atFrame.intervalMax),
        c1atFrame.failed,c1atFrame.dropped,c1atFrame.invalid,c1atFrame.count[C1AT_STEP]);
#undef C1AT_TIME
    c1atRun.overhead=0;
    if(n<=0||(size_t)n>=sizeof(msg))return;
    for(i=0;i<c1atFrame.count[C1AT_STEP]&&i<C1AT_STEPS;i++){
        int add=snprintf(msg+n,sizeof(msg)-n,",%u",C1AT_Us(c1atFrame.step[i]));
        if(add<1||(size_t)add>=sizeof(msg)-n)return;
        n+=add;
    }
    msg[n++]='\n';
    if(c1atRun.bytes+n>=sizeof(c1atRun.buffer))C1AT_NextBatch();
    memcpy(c1atRun.buffer+c1atRun.bytes,msg,n);
    c1atRun.bytes+=n;
    c1atRun.batchTime+=end-c1atFrame.begin;
    if(c1atRun.batchTime>=c1atRun.frequency/2||c1atRun.bytes+sizeof(msg)>=sizeof(c1atRun.buffer))
        C1AT_NextBatch();
}
