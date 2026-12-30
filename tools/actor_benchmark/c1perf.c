/* Single-thread timeline for native x86 profiling builds only.
 * One EXE-owned stack crosses GAME, CGAME and synchronous renderer calls.
 * A foreign worker cannot close or charge the foreground thread's scopes.
 */
#define WIN32_LEAN_AND_MEAN
#define _WIN32_WINNT 0x0601
#include <windows.h>
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include <share.h>
#include <fcntl.h>
#include <io.h>
#include <sys/stat.h>
#include "c1perf.h"

typedef unsigned __int64 U64;
typedef struct {
    unsigned size;
    void (*begin)(unsigned, int);
    void (*end)(void);
    void (*work)(unsigned, U64);
    void (*query)(unsigned, int, const void *, unsigned);
    unsigned (*bytes)(unsigned, unsigned);
    void *(*alloc)(void *);
} C1API;

#ifdef C1PERF_MODULE
/* Import once per caller thread. There is deliberately no new GAME or
 * CGAME trap. A mismatched non-profiled host can still load this module. */
static const C1API *api(void) {
    typedef const C1API *(__cdecl *entry_t)(void);
    static __declspec(thread) const C1API *bound;
    static __declspec(thread) int tried;
    if(!tried){
        HMODULE exe=GetModuleHandleA(NULL);
        entry_t entry=(entry_t)GetProcAddress(exe,"C1Perf_Link");
        if(!entry)entry=(entry_t)GetProcAddress(exe,"_C1Perf_Link");
        tried=1;
        if(entry){
            const C1API *p=entry();
            if(p && p->size==sizeof(*p))bound=p;
        }
    }
    return bound;
}
void C1Perf_Begin(unsigned s,int a){const C1API*p=api();if(p)p->begin(s,a);}
void C1Perf_End(void){const C1API*p=api();if(p)p->end();}
void C1Perf_Work(unsigned s,U64 v){const C1API*p=api();if(p)p->work(s,v);}
void C1Perf_Query(unsigned s,int a,const void*q,unsigned n){const C1API*p=api();if(p)p->query(s,a,q,n);}
unsigned C1Perf_Bytes(unsigned k,unsigned n){const C1API*p=api();return p?p->bytes(k,n):n;}
void *C1Perf_Alloc(void *v){const C1API*p=api();return p?p->alloc(v):v;}

#else
#include "table.h"

enum { STACK=512, ACTORS=2048, ROWS=C1_SITE_COUNT+ACTORS, BINS=3584,
       KEY_SLOTS=8192, DRAFT=65536, BLOCK_BYTES=4*1024*1024 };
enum { DEPTH=1, OVERFLOW=2, KEY_LIMIT=4, UNBALANCED=8, CLOCK=16, IOERR=32 };
/* Lines and headers are written with a fixed little-endian layout. */
typedef struct {
    unsigned site, calls, maximum, maxself;
    U64 total, self, cycles, ownCycles, cpu, ownCpu;
    U64 copied, cleared, compared, allocated, units, repeated;
} Stat;
typedef char stat_layout[(sizeof(Stat)==112)?1:-1];
typedef struct {
    unsigned kind, seq, time, count, flags, foreign, peak, reserved;
    U64 qpc, cycles, cpu;
} Header;
typedef char header_layout[(sizeof(Header)==56)?1:-1];
typedef struct {
    U64 time, cycles, cpu;
} Clock;
typedef struct {
    unsigned id;
    int actor;
    Clock start, child;
    U64 copied,cleared,compared,allocated;
} Scope;
typedef struct {
    Stat stats[ROWS];
    unsigned used[ROWS],n;
    Clock start;
} Segment;
typedef struct {
    unsigned epoch,site,bytes;
    int slot;
    unsigned char key[128];
} Last;
typedef struct { unsigned site,bin,count; } Histogram;
typedef struct { unsigned parent,child; U64 calls,time; } Edge;

static FILE *stream;
static char ioBuffer[1<<20];
static DWORD owner;
static volatile LONG recording, otherThread;
static int complete;
int C1Perf_Complete(void){int value=complete;complete=0;return value;}
static unsigned configured, mode, seq, fault, maxDepth, depth, peak, openSteps;
static unsigned frameEpoch, tickEpoch, stopped, offset, pending;
static int lastTime, activeTime, mature, previousTarget;
static Scope stack[STACK];
static Segment frame, step;
static Last previous[2][KEY_SLOTS];
static unsigned histogram[C1_SITE_COUNT][BINS], delta[C1_SITE_COUNT][BINS];
static unsigned touched[DRAFT];
static Edge edges[C1_SITE_COUNT][C1_SITE_COUNT];
static Edge provisional[C1_SITE_COUNT][C1_SITE_COUNT];
static unsigned paths[DRAFT],pairs;
static unsigned char batch[BLOCK_BYTES];

static int active(void){
    if(!recording)return 0;
    if(GetCurrentThreadId()==owner)return 1;
    return 0;
}
static U64 qpc(void){
    LARGE_INTEGER t;
    QueryPerformanceCounter(&t);
    return (U64)t.QuadPart;
}
static U64 threadTime(void){
    FILETIME c,e,k,u;
    if(!GetThreadTimes(GetCurrentThread(),&c,&e,&k,&u)){fault|=CLOCK;return 0;}
    return ((U64)k.dwHighDateTime<<32)+k.dwLowDateTime+
           ((U64)u.dwHighDateTime<<32)+u.dwLowDateTime;
}
static Clock now(int boundary){
    Clock value={0};
    value.time=qpc();
    if(mode>=2||boundary){
        if(!QueryThreadCycleTime(GetCurrentThread(),&value.cycles))fault|=CLOCK;
    }
    if(mode>=3||boundary)value.cpu=threadTime();
    return value;
}
static Clock sub(Clock a, Clock b){
    Clock d={0};
    if(a.time<b.time||a.cycles<b.cycles||a.cpu<b.cpu){fault|=CLOCK;return d;}
    d.time=a.time-b.time;d.cycles=a.cycles-b.cycles;d.cpu=a.cpu-b.cpu;
    return d;
}
static void plus(Clock *a,Clock b){
    a->time+=b.time;a->cycles+=b.cycles;a->cpu+=b.cpu;
}
static void clear(Segment *r){
    while(r->n)memset(&r->stats[r->used[--r->n]],0,sizeof(Stat));
}
static Stat *take(Segment *r,unsigned id){
    Stat *s=&r->stats[id];
    if(!s->calls){s->site=id;r->used[r->n++]=id;}
    s->calls++;
    return s;
}
static void charge(Stat *s,const Scope *v,Clock total,Clock own){
    if(total.time>0xffffffffu)fault|=OVERFLOW;
    if(s->maximum<total.time)s->maximum=(unsigned)total.time;
    if(s->maxself<own.time)s->maxself=(unsigned)own.time;
    s->total+=total.time;s->self+=own.time;
    s->cycles+=total.cycles;s->ownCycles+=own.cycles;
    s->cpu+=total.cpu;s->ownCpu+=own.cpu;
    s->copied+=v->copied;s->cleared+=v->cleared;
    s->compared+=v->compared;s->allocated+=v->allocated;
}
static void record(Segment *r,const Scope *v,Clock total,Clock own){
    charge(take(r,v->id),v,total,own);
    if((unsigned)v->actor<ACTORS){
        /* An entity row sums exclusively attributed work. Nested actor,
         * VM, path and pose scopes must not inflate the slot total. */
        charge(take(r,C1_SITE_COUNT+v->actor),v,own,own);
    }
}
/* Exact single-QPC buckets below 256. Above that the width is bounded
 * by 1/128 of the bucket's lower edge. The final bucket saturates. */
static unsigned bucket(U64 n){
    unsigned shift=0,bin;
    if(n<256)return (unsigned)n;
    while(n>=256){n>>=1;shift++;}
    bin=256+128*(shift-1)+(unsigned)n-128;
    return bin<BINS?bin:BINS-1;
}
static void sample(unsigned id,U64 duration){
    unsigned b=bucket(duration);
    if(!delta[id][b]){
        if(pending>=DRAFT){fault|=OVERFLOW;return;}
        touched[pending++]=id*BINS+b;
    }
    delta[id][b]++;
}
static void settle(int commit){
    while(pairs){
        unsigned index=paths[--pairs],p=index/C1_SITE_COUNT,c=index%C1_SITE_COUNT;
        Edge *from=&provisional[p][c],*to=&edges[p][c];
        if(commit){to->calls+=from->calls;to->time+=from->time;}
        from->calls=from->time=0;
    }
    while(pending){
        unsigned index=touched[--pending],id=index/BINS,b=index%BINS;
        if(commit)histogram[id][b]+=delta[id][b];
        delta[id][b]=0;
    }
}
void C1Perf_Begin(unsigned id,int actor){
    Scope *v;
    if(!recording)return;
    if(GetCurrentThreadId()!=owner){InterlockedIncrement(&otherThread);return;}
    if(depth>=STACK||id>=C1_SITE_COUNT){fault|=DEPTH;depth++;return;}
    v=&stack[depth];
    v->id=id;
    v->actor=actor<0&&depth?stack[depth-1].actor:actor;
    memset(&v->child,0,sizeof(v->child));
    v->copied=v->cleared=v->compared=v->allocated=0;
    if(++depth>peak)peak=depth;
    v->start=now(0);
}
static U64 endSpan(void){
    Scope *v;
    Clock duration,own;
    if(!active())return 0;
    if(!depth){fault|=UNBALANCED;return 0;}
    if(--depth>=STACK)return 0;
    v=&stack[depth];
    duration=sub(now(0),v->start);
    own=sub(duration,v->child);
    if(depth){
        Scope *p=&stack[depth-1];
        Edge *e=&provisional[p->id][v->id];
        plus(&p->child,duration);
        if(!e->calls){
            if(pairs==DRAFT)fault|=OVERFLOW;
            else paths[pairs++]=p->id*C1_SITE_COUNT+v->id;
        }
        e->calls++;e->time+=duration.time;
    }
    record(&frame,v,duration,own);
    if(openSteps)record(&step,v,duration,own);
    sample(v->id,duration.time);
    return duration.time;
}
void C1Perf_End(void){ (void)endSpan(); }
#ifdef C1PERF_DRAW_HOT
#include "c1draw_hot.inc"
#endif
void C1Perf_Work(unsigned site,U64 n){
    if(!active())return;
    if(site>=C1_SITE_COUNT){fault|=OVERFLOW;return;}
    take(&frame,site)->units+=n;
    if(openSteps)take(&step,site)->units+=n;
}
static unsigned identical(unsigned site,int slot,const void *key,unsigned n){
    unsigned epoch=openSteps?tickEpoch:frameEpoch;
    unsigned a=(site*127u+(unsigned)slot)&(KEY_SLOTS-1),k;
    if(!key||!n||n>128){fault|=KEY_LIMIT;return 0;}
    for(k=0;k<64;k++){
        Last *l=&previous[!!openSteps][(a+k)&(KEY_SLOTS-1)];
        if(l->epoch==epoch){
            if(l->site!=site||l->slot!=slot)continue;
            if(l->bytes==n&&!memcmp(l->key,key,n))return 1;
        }
        l->epoch=epoch;l->slot=slot;l->site=site;l->bytes=n;
        memcpy(l->key,key,n);
        return 0;
    }
    fault|=KEY_LIMIT;return 0;
}
void C1Perf_Query(unsigned site,int slot,const void *key,unsigned n){
    unsigned same;
    if(!active())return;
    if(site>=C1_SITE_COUNT){fault|=OVERFLOW;return;}
    same=identical(site,slot,key,n);
    take(&frame,site)->repeated+=same;
    if(openSteps)take(&step,site)->repeated+=same;
}
unsigned C1Perf_Bytes(unsigned kind,unsigned n){
    if(active()&&depth&&depth<=STACK){
        Scope *v=&stack[depth-1];
        if(kind==0)v->copied+=n;
        if(kind==1)v->cleared+=n;
        if(kind==2)v->compared+=n;
    }
    return n;
}
void *C1Perf_Alloc(void *p){
    if(p&&active()&&depth&&depth<=STACK)stack[depth-1].allocated++;
    return p;
}
__declspec(dllexport) const C1API * __cdecl C1Perf_Link(void){
    static const C1API api={sizeof(C1API),C1Perf_Begin,C1Perf_End,C1Perf_Work,
                            C1Perf_Query,C1Perf_Bytes,C1Perf_Alloc};
    return &api;
}

static void append(const void *p,size_t n){
    if(n>BLOCK_BYTES-offset){fault|=OVERFLOW;return;}
    memcpy(batch+offset,p,n);offset+=(unsigned)n;
}
static void encode(Segment*r,unsigned kind,int time){
    Header h={0};
    unsigned i;
    const Clock d=sub(now(1),r->start);
    h.kind=kind;h.seq=seq;h.time=(unsigned)time;h.count=r->n;
    h.qpc=d.time;h.cycles=d.cycles;h.cpu=d.cpu;
    h.flags=fault;h.foreign=(unsigned)otherThread;h.peak=peak;
    append(&h,sizeof(h));
    for(i=0;i<r->n;i++)append(&r->stats[r->used[i]],sizeof(Stat));
    clear(r);
}
static int writeBytes(const void *p,size_t n){
    if(!stream||fwrite(p,1,n,stream)!=n){fault|=IOERR;return 0;}
    return 1;
}
static int openTrace(const char*home){
    int fd=-1;
    char path[1024];
    unsigned pre[4];
    LARGE_INTEGER hz;
    if(!home||!*home||strlen(home)>sizeof(path)-32)return 0;
    sprintf_s(path,sizeof(path),"%s/main/actor_profile.bin",home);
    if(_sopen_s(&fd,path,_O_CREAT|_O_EXCL|_O_WRONLY|_O_BINARY,_SH_DENYWR,_S_IWRITE|_S_IREAD))return 0;
    stream=_fdopen(fd,"wb");if(!stream){_close(fd);return 0;}
    setvbuf(stream,ioBuffer,_IOFBF,sizeof(ioBuffer));
    QueryPerformanceFrequency(&hz);
#ifdef C1PERF_DRAW_HOT
    drawOpen(home,(U64)hz.QuadPart);
#endif
    pre[0]=0x31504241;pre[1]=mode;pre[2]=sizeof(c1Metadata)-1;pre[3]=BINS;
    return writeBytes(pre,sizeof(pre))&&writeBytes(&hz.QuadPart,sizeof(hz.QuadPart))&&
           writeBytes(c1Metadata,sizeof(c1Metadata)-1);
}
void C1Perf_Close(void){
    unsigned i,j;
    Header end={0};
    if(stopped)return;
    stopped=1;
    InterlockedExchange(&recording,0);
    if(!stream)return;
    /* Quit can occur inside the next command frame. Only previously
     * sealed display frames contribute samples to the distributions. */
    settle(0);
#ifdef C1PERF_DRAW_HOT
    drawClose();
#endif
    end.kind=4;end.flags=fault;end.peak=maxDepth;end.seq=seq;
    for(i=0;i<C1_SITE_COUNT;i++){
        for(j=0;j<BINS;j++)if(histogram[i][j])end.count++;
        for(j=0;j<C1_SITE_COUNT;j++)if(edges[i][j].calls)end.reserved++;
    }
    writeBytes(&end,sizeof(end));
    for(i=0;i<C1_SITE_COUNT;i++)for(j=0;j<BINS;j++)if(histogram[i][j]){
        Histogram h={i,j,histogram[i][j]};
        writeBytes(&h,sizeof(h));
    }
    for(i=0;i<C1_SITE_COUNT;i++)for(j=0;j<C1_SITE_COUNT;j++)if(edges[i][j].calls){
        Edge *e=&edges[i][j];
        e->parent=i;e->child=j;writeBytes(e,sizeof(*e));
    }
    writeBytes("ABP1END\n",8);
    fclose(stream);stream=NULL;
}
void C1Perf_Abort(void){
    if(recording)fault|=UNBALANCED;
    C1Perf_Close();
}
void C1Perf_Frame(int number,int requested,const char*home,int from,int until){
    if(stopped)return;
    if(requested<1||requested>3||lastTime<from){
        if(configured)C1Perf_Close();
        return;
    }
    if(until>0&&lastTime>=until){C1Perf_Close();complete=configured&&!fault;return;}
    if(!configured){
        configured=1;mode=(unsigned)requested;owner=GetCurrentThreadId();
        if(!openTrace(home)){C1Perf_Close();return;}
    }
    if(depth||openSteps||fault){C1Perf_Abort();return;}
    seq=(unsigned)number;
    peak=offset=0;
    otherThread=0;
    frameEpoch++;
    frame.start=now(1);
    InterlockedExchange(&recording,1);
    C1Perf_Begin(0,-1);
}
void C1Perf_Step(int time,int matured){
    if(matured)lastTime=time;
    if(!active())return;
    if(openSteps++){
        if(time!=activeTime||matured)fault|=UNBALANCED;
        return;
    }
    if(!tickEpoch||time!=previousTarget){tickEpoch++;previousTarget=time;}
    activeTime=time;mature=matured;
    step.start=now(1);
    C1Perf_Begin(matured?1:2,-1);
}
void C1Perf_StepEnd(void){
    if(!active())return;
    if(!openSteps){fault|=UNBALANCED;return;}
    if(openSteps>1){openSteps--;return;}
    C1Perf_End();
    openSteps=0;
    encode(&step,mature?2:3,activeTime);
}
void C1Perf_Finish(void){
    if(!active())return;
    if(depth!=1||openSteps||fault){C1Perf_Abort();return;}
    C1Perf_End();
    InterlockedExchange(&recording,0);
    if(peak>maxDepth)maxDepth=peak;
    encode(&frame,1,lastTime);
    if(fault||!writeBytes(batch,offset)){C1Perf_Abort();return;}
    settle(1);
#ifdef C1PERF_DRAW_HOT
    drawCommit();
#endif
}
#endif
