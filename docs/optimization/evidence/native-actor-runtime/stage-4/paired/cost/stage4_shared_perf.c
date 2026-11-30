#pragma comment(linker,"/EXPORT:C1SPPerfEvent")
/* Isolated x86 observer, shared by Wolf and the diagnostic CGAME via one
 * named export. Record writes occur on the caller thread. The first sample
 * of each selected engine frame is a common timeline anchor. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdint.h>
#define SP_PERF_MAX (2u*1024u*1024u)
#pragma pack(push,4)
typedef struct { int64_t q; unsigned thread; int frame,code,edge,actor,wire; } SPPerfRow;
typedef struct { unsigned version; volatile LONG count; unsigned cap,stride; int64_t hz; SPPerfRow rows[SP_PERF_MAX]; } SPPerfBuffer;
#pragma pack(pop)
static SPPerfBuffer *spPerf;
static int spPerfFrame, spActive;
static INIT_ONCE spOnce=INIT_ONCE_STATIC_INIT;
static BOOL CALLBACK SPPerfStart(PINIT_ONCE once,void *unused,void **ctx) {
    char path[MAX_PATH];LARGE_INTEGER hz;
    DWORD n=GetEnvironmentVariableA("CODPORT_SHARED_COST",path,sizeof(path));
    HANDLE file,map;
    if(!n||n>=sizeof(path)||!QueryPerformanceFrequency(&hz))return TRUE;
    file=CreateFileA(path,GENERIC_READ|GENERIC_WRITE,FILE_SHARE_READ,NULL,CREATE_NEW,0,NULL);
    if(file==INVALID_HANDLE_VALUE)return TRUE;
    map=CreateFileMappingA(file,NULL,PAGE_READWRITE,0,sizeof(SPPerfBuffer),NULL);
    if(map){spPerf=MapViewOfFile(map,FILE_MAP_WRITE,0,0,sizeof(SPPerfBuffer));CloseHandle(map);}
    CloseHandle(file);
    if(spPerf){spPerf->hz=hz.QuadPart;spPerf->cap=SP_PERF_MAX;spPerf->stride=sizeof(SPPerfRow);spPerf->version=1;}
    return TRUE;
}
void __cdecl C1SPPerfEvent(int code,int edge,int actor,int wire) {
    LARGE_INTEGER q;LONG i;SPPerfRow *r;
    if(!spActive||!spPerf)return;
    QueryPerformanceCounter(&q);
    i=InterlockedIncrement(&spPerf->count)-1;
    if(i<0 || (unsigned)i>=SP_PERF_MAX)return;
    r=spPerf->rows+i;r->q=q.QuadPart;r->thread=GetCurrentThreadId();
    r->frame=spPerfFrame;r->code=code;r->edge=edge;r->actor=actor;r->wire=wire;
}
void C1SPPerfFrame(int frame) {
    InitOnceExecuteOnce(&spOnce,SPPerfStart,0,0);
    spPerfFrame=frame;spActive=(frame&7)==0;
    C1SPPerfEvent(0,0,-1,-1);
}
