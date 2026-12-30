/* Synthetic SetWeight pairs only. No instrumentation inside either kernel. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <windows.h>
#include <psapi.h>
#include "cod1_actor_aim_weight14.h"
#undef COD1_ACTOR_AIM_WEIGHT14_H
#define C1AAW14_SetWeightInner NewInner
#define C1AAW14_SetWeight NewWeight
#include "select.inc"
#undef C1AAW14_SetWeightInner
#undef C1AAW14_SetWeight
#define CHECK(c) do { if(!(c)){ fprintf(stderr,"line %d\n",__LINE__);return 3; } } while(0)
enum {COUNT=2078, OWNERS=7, ITER=8};
typedef c1atl14Node_t Node;
typedef c1agt14Definition_t Def;
typedef int (*Proc)(const Def*,Node*,unsigned,unsigned,float,float,float);
static Def d[COUNT];
static Node initNodes[OWNERS][COUNT],workNodes[OWNERS][COUNT],first[OWNERS][COUNT];
typedef struct { long long qpc; ULONGLONG cpu,cycles; } Times;
static ULONGLONG ft(FILETIME f){return ((ULONGLONG)f.dwHighDateTime<<32)|f.dwLowDateTime;}
static int timed(Proc p,unsigned owners,unsigned rounds,Times *out) {
    HANDLE thread=GetCurrentThread();
    FILETIME x,y,k0,k1,u0,u1;
    ULONGLONG c0,c1;
    LARGE_INTEGER q0,q1;
    unsigned i,j;
    memcpy(workNodes,initNodes,sizeof(workNodes));
    CHECK(GetThreadTimes(thread,&x,&y,&k0,&u0));
    CHECK(QueryThreadCycleTime(thread,&c0)&&QueryPerformanceCounter(&q0));
    for(i=0;i<rounds;i++)for(j=0;j<owners;j++){
        Node *n=workNodes[j];
        const float w=((i+j)&1)?.6f:.4f;
        CHECK(p(d,n,COUNT,283,w,.05f,1));
        CHECK(p(d,n,COUNT,255,1-w,.05f,1));
        CHECK(p(d,n,COUNT,281,w,.05f,1));
    }
    CHECK(QueryPerformanceCounter(&q1)&&QueryThreadCycleTime(thread,&c1));
    CHECK(GetThreadTimes(thread,&x,&y,&k1,&u1));
    out->qpc=q1.QuadPart-q0.QuadPart;
    out->cpu=ft(k1)+ft(u1)-ft(k0)-ft(u0);
    out->cycles=c1-c0;
    return 0;
}
static void setup(unsigned sync) {
    unsigned i,j;
    memset(d,0,sizeof d);
    memset(initNodes,0,sizeof initNodes);
    for(i=0;i<COUNT;i++){
        if(i){d[i].parent=(i-1)/2;d[d[i].parent].children++;}
        for(j=0;j<OWNERS;j++){
            Node *n=initNodes[j]+i;
            n->rate=1;
            if(i<11||i==COUNT-1){
                n->currentWeight=n->goalWeight=(float)((i+j)%3)*.25f;
                n->phase=.875f;n->oldPhase=.625f;n->cycle=i;n->oldCycle=i+1;
            }
        }
    }
    if(sync)d[1].flags=4;
}
int main(void){
    LARGE_INTEGER hz;
    Times a[2];
    Proc procs[2]={C1AAW14_SetWeight,NewWeight};
    unsigned workload,i;
    PROCESS_MEMORY_COUNTERS_EX mem={0};
    CHECK(QueryPerformanceFrequency(&hz));
    CHECK(sizeof(Node)==32);
    printf("hz %lld\n",hz.QuadPart);
    for(workload=0;workload<3;workload++){
        unsigned sync=workload==2,owners=workload?7:1,rounds=(sync?191:573)*7/owners;
        setup(sync);
        for(i=0;i<=ITER;i++){
            unsigned side=i&1;
            CHECK(!timed(procs[side],owners,rounds,a+side));
            memcpy(first,workNodes,sizeof(first));
            CHECK(!timed(procs[1-side],owners,rounds,a+1-side));
            CHECK(!memcmp(first,workNodes,sizeof(first)));
            if(i)printf("%u %u %u %u %u %lld %llu %llu %lld %llu %llu\n",
                  owners,sync,rounds,i,side,a[0].qpc,a[0].cpu,a[0].cycles,a[1].qpc,a[1].cpu,a[1].cycles);
        }
    }
    mem.cb=sizeof(mem);
    CHECK(GetProcessMemoryInfo(GetCurrentProcess(),(PROCESS_MEMORY_COUNTERS*)&mem,sizeof(mem)));
    printf("peak %u %u\n",(unsigned)mem.PeakWorkingSetSize,(unsigned)mem.PeakPagefileUsage);
    return 0;
}
