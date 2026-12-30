#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
#include <assert.h>

typedef struct Mark { LARGE_INTEGER wall; ULARGE_INTEGER kernel,user; } Mark;
static Mark before;
static LARGE_INTEGER freq;
static Mark mark(void){
    Mark m={0};FILETIME c,e,k,u;
    assert(GetThreadTimes(GetCurrentThread(),&c,&e,&k,&u));
    m.kernel.LowPart=k.dwLowDateTime;m.kernel.HighPart=k.dwHighDateTime;
    m.user.LowPart=u.dwLowDateTime;m.user.HighPart=u.dwHighDateTime;
    assert(QueryPerformanceCounter(&m.wall));
    return m;
}
void startBench(void){assert(QueryPerformanceFrequency(&freq));before=mark();}
void finishBench(void){
    Mark after=mark();
    printf("user_100ns=%llu kernel_100ns=%llu qpc=%lld frequency=%lld\n",
       after.user.QuadPart-before.user.QuadPart,after.kernel.QuadPart-before.kernel.QuadPart,
       after.wall.QuadPart-before.wall.QuadPart,freq.QuadPart);
}
