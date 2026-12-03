/* Test-only same-thread sampled wall attribution. Generated production bodies
 * retain real authority and function identity checks. No Task pointers stored. */
#ifndef ACTOR_STANCE_NATIVE_PROFILE_H
#define ACTOR_STANCE_NATIVE_PROFILE_H
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
enum {NP_DISPATCH,NP_ARGS,NP_INVOKE,NP_GAME,NP_CURRENT,NP_OUTSIDE,NP_BOOKKEEPING,NP_CATEGORIES};
extern int np_active;
void NPEnter(unsigned);
void NPLeave(unsigned);
void NPLeaveGame(const uint32_t*,unsigned);
#ifdef STANCE_NATIVE_PROFILING
#define NP_ACTIVE() np_active
#define NP_ENTER(category) do{if(np_active)NPEnter(category);}while(0)
#define NP_LEAVE(category) do{if(np_active)NPLeave(category);}while(0)
#define NP_GAME_LEAVE(input,accepted) do{if(np_active)NPLeaveGame((accepted)==1?&(input)->entity.slot:NULL,MAX_CLIENTS);}while(0)
#else
#define NP_ACTIVE() 0
#define NP_ENTER(category) ((void)0)
#define NP_LEAVE(category) ((void)0)
#define NP_GAME_LEAVE(input,accepted) ((void)0)
#endif
#ifdef STANCE_NATIVE_PROFILE_IMPLEMENTATION
#include "stance_native_profile_build.inc"
#ifdef STANCE_NATIVE_PROFILING
#pragma push_macro("INFINITE")
#undef INFINITE
#include <windows.h>
#pragma pop_macro("INFINITE")
#endif
#define NP_CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL native profile line=%d: %s\n",__LINE__,#x);exit(1);}}while(0)
typedef struct {
    uint64_t ticks[NP_CATEGORIES],entries[NP_CATEGORIES],owners[32],reads,total,frequency,lastRead,start,stamp,priorSum;
    unsigned n,actors,period,offset,samples,batches[16384],depth,maxDepth,stack[32],failures;
    int monotonic,balanced;
} NPState;
static NPState np;
int np_active;
static const char*np_names[NP_CATEGORIES]={"dispatch","stack_arg_expand","invoke_self","game_self","current","outside_native","bookkeeping"};
static uint64_t NPSum(void){unsigned i;uint64_t total=0;for(i=0;i<NP_CATEGORIES;++i)total+=np.ticks[i];return total;}
static void NPConfigure(unsigned n,unsigned actors,unsigned period,unsigned offset){NP_CHECK(!np_active);memset(&np,0,sizeof(np));np.n=n;np.actors=actors;np.period=period;np.offset=offset;np.monotonic=np.balanced=1;
#ifdef STANCE_NATIVE_PROFILING
    {LARGE_INTEGER f;NP_CHECK(QueryPerformanceFrequency(&f)&&f.QuadPart>0);np.frequency=(uint64_t)f.QuadPart;}
#endif
}
#ifdef STANCE_NATIVE_PROFILING
static uint64_t NPObserveTime(int succeeded,int64_t value){uint64_t now;if(!succeeded||value<0){++np.failures;return np.lastRead;}
    now=(uint64_t)value;if(now<np.lastRead){np.monotonic=0;++np.failures;return np.lastRead;}np.lastRead=now;return now;}
static uint64_t NPClock(void){LARGE_INTEGER value;int succeeded;++np.reads;succeeded=QueryPerformanceCounter(&value);return NPObserveTime(succeeded,succeeded?value.QuadPart:0);}
static void NPBook(uint64_t delta){np.ticks[NP_BOOKKEEPING]+=delta;++np.entries[NP_BOOKKEEPING];}
static void NPRootBegin(unsigned batch){uint64_t after;NP_CHECK(!np_active&&!np.depth&&np.samples<16384);np.priorSum=NPSum();np.start=NPClock();
    np_active=1;np.depth=1;np.stack[0]=NP_OUTSIDE;++np.entries[NP_OUTSIDE];if(np.maxDepth<1)np.maxDepth=1;np.batches[np.samples]=batch;
    after=NPClock();NPBook(after-np.start);np.stamp=after;}
void NPEnter(unsigned category){uint64_t before,after;NP_CHECK(np_active&&np.depth&&np.depth<32&&category<NP_BOOKKEEPING);
    before=NPClock();np.ticks[np.stack[np.depth-1]]+=before-np.stamp;np.stack[np.depth++]=category;++np.entries[category];if(np.depth>np.maxDepth)np.maxDepth=np.depth;
    after=NPClock();NPBook(after-before);np.stamp=after;}
void NPLeave(unsigned category){uint64_t before,after;NP_CHECK(np_active&&np.depth>1&&np.stack[np.depth-1]==category);
    before=NPClock();np.ticks[category]+=before-np.stamp;--np.depth;after=NPClock();NPBook(after-before);np.stamp=after;}
void NPLeaveGame(const uint32_t*slot,unsigned first){uint64_t before,after;NP_CHECK(np_active&&np.depth>1&&np.stack[np.depth-1]==NP_GAME);
    before=NPClock();np.ticks[NP_GAME]+=before-np.stamp;--np.depth;
    /* Successful named Session input lives through provider return. Failed
     * admission never dereferences input. Histogram work is bookkeeping. */
    if(slot){uint32_t value=*slot;NP_CHECK(value>=first&&value-first<np.actors);++np.owners[value-first];}
    after=NPClock();NPBook(after-before);np.stamp=after;}
static void NPRootEnd(void){uint64_t before,after,elapsed;NP_CHECK(np_active&&np.depth);before=NPClock();np.ticks[np.stack[np.depth-1]]+=before-np.stamp;
    if(np.depth!=1||np.stack[0]!=NP_OUTSIDE)np.balanced=0;np.depth=0;np_active=0;after=NPClock();NPBook(after-before);elapsed=after-np.start;np.total+=elapsed;
    if(NPSum()-np.priorSum!=elapsed)np.balanced=0;++np.samples;}
#else
void NPEnter(unsigned category){(void)category;}
void NPLeave(unsigned category){(void)category;}
void NPLeaveGame(const uint32_t*slot,unsigned first){(void)slot;(void)first;}
#define NPRootBegin(batch) ((void)0)
#define NPRootEnd() ((void)0)
#endif
static void NPCheck(void){unsigned i;uint64_t entries=0;for(i=0;i<NP_BOOKKEEPING;++i)entries+=np.entries[i];
    NP_CHECK(!np_active&&!np.depth&&np.balanced&&np.monotonic&&!np.failures&&NPSum()==np.total&&np.reads==4*entries&&np.entries[NP_BOOKKEEPING]*2==np.reads);}
static void NPPrint(const char*mode,const char*vm){unsigned i;NPCheck();
    printf("STANCE_NATIVE_PROFILE {\"schema\":1,\"configuration\":\"%s\",\"enabled\":%s,\"build_id\":\"%s\",\"period\":%u,\"offset\":%u,\"iterations\":%u,\"mode\":\"%s\",\"actors\":%u,\"vm\":\"%s\",\"frequency\":%" PRIu64 ",\"samples\":%u,\"batch_ordinals\":[",STANCE_NATIVE_CONFIGURATION,
#ifdef STANCE_NATIVE_PROFILING
        "true",
#else
        "false",
#endif
        STANCE_NATIVE_BUILD_ID,np.period,np.offset,np.n,mode,np.actors,vm,np.frequency,np.samples);
    for(i=0;i<np.samples;++i)printf("%s%u",i?",":"",np.batches[i]);printf("],\"per_owner_counts\":[");for(i=0;i<np.actors;++i)printf("%s%" PRIu64,i?",":"",np.owners[i]);
    printf("],\"category_ticks\":{");for(i=0;i<NP_CATEGORIES;++i)printf("%s\"%s\":%" PRIu64,i?",":"",np_names[i],np.ticks[i]);printf("},\"entry_counts\":{");for(i=0;i<NP_CATEGORIES;++i)printf("%s\"%s\":%" PRIu64,i?",":"",np_names[i],np.entries[i]);
    printf("},\"total_ticks\":%" PRIu64 ",\"qpc_reads\":%" PRIu64 ",\"balanced\":true,\"monotonic\":true,\"final_depth\":%u,\"max_depth\":%u,\"clock_failures\":%u}\n",np.total,np.reads,np.depth,np.maxDepth,np.failures);
}
#endif
#endif
