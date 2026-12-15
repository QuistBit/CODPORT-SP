/* Observations from the measuring thread. No clock read in the inner loop. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <psapi.h>
#include <stdint.h>
#include <assert.h>
#include <stdio.h>
typedef struct {
    uint64_t qpc, user, kernel, process_user, process_kernel;
} SampleTime;
static SampleTime start,stop;
static LARGE_INTEGER hz;
static uint64_t ticks(FILETIME t){
    return ((uint64_t)t.dwHighDateTime<<32)|t.dwLowDateTime;
}
static void capture(SampleTime*s){
    FILETIME creation,exitTime,user,kernel;
    LARGE_INTEGER qpc;
    assert(QueryPerformanceCounter(&qpc));s->qpc=(uint64_t)qpc.QuadPart;
    assert(GetThreadTimes(GetCurrentThread(),&creation,&exitTime,&kernel,&user));
    s->user=ticks(user);s->kernel=ticks(kernel);
    assert(GetProcessTimes(GetCurrentProcess(),&creation,&exitTime,&kernel,&user));
    s->process_user=ticks(user);s->process_kernel=ticks(kernel);
}
void start_cost(void){assert(QueryPerformanceFrequency(&hz));capture(&start);}
void stop_cost(void){capture(&stop);}
void report_cost(unsigned actors,unsigned calls){
    PROCESS_MEMORY_COUNTERS memory={0};
    memory.cb=sizeof(memory);
    assert(GetProcessMemoryInfo(GetCurrentProcess(),&memory,sizeof(memory)));
    assert(stop.qpc>start.qpc&&stop.user>=start.user&&stop.kernel>=start.kernel);
    printf("cost actors=%u calls=%u ticks=%llu hz=%llu user=%llu kernel=%llu process_user=%llu process_kernel=%llu peak=%u\n",
        actors,calls,stop.qpc-start.qpc,(uint64_t)hz.QuadPart,stop.user-start.user,stop.kernel-start.kernel,
        stop.process_user-start.process_user,stop.process_kernel-start.process_kernel,(unsigned)memory.PeakWorkingSetSize);
}
