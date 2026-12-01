/* Private x86 observer, loaded once into the application. The marked pointer
 * is borrowed only for the duration of the synchronous native CGAME syscall. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdint.h>
#include <string.h>
#define LIMIT 524288
#pragma pack(push,4)
typedef struct { int64_t q; unsigned id,thread,phase,wire,slot,generation,tick,handle,bones,scene,hash; int renderTime,detail; float axes[13]; } PresentEvent;
typedef struct { unsigned version; volatile LONG count; unsigned capacity,stride; int64_t hz; PresentEvent rows[LIMIT]; } PresentBuffer;
#pragma pack(pop)
static INIT_ONCE once=INIT_ONCE_STATIC_INIT;
static PresentBuffer *trace;
static volatile LONG serial;
typedef struct { const void *address; unsigned size,id,wire,slot,generation,tick,handle,bones,hash; int renderTime; } PresentArm;
static __declspec(thread) PresentArm marked;
static __declspec(thread) float markedAxes[13];
static unsigned digest(const unsigned char *p,unsigned size) {
    unsigned h=2166136261u;
    while(size--)h=(h^*p++)*16777619u;
    return h;
}
static BOOL CALLBACK open_capture(PINIT_ONCE o,void *arg,void **ctx) {
    char path[MAX_PATH];LARGE_INTEGER hz;
    DWORD length=GetEnvironmentVariableA("CODPORT_PRESENT_TRACE",path,sizeof(path));
    HANDLE file,map;
    if(!length||length>=sizeof(path)||!QueryPerformanceFrequency(&hz))return TRUE;
    file=CreateFileA(path,GENERIC_READ|GENERIC_WRITE,FILE_SHARE_READ,NULL,CREATE_NEW,0,NULL);
    if(file==INVALID_HANDLE_VALUE)return TRUE;
    map=CreateFileMappingA(file,NULL,PAGE_READWRITE,0,sizeof(PresentBuffer),NULL);
    if(map){trace=MapViewOfFile(map,FILE_MAP_WRITE,0,0,sizeof(PresentBuffer));CloseHandle(map);}
    CloseHandle(file);
    if(trace){trace->version=1;trace->capacity=LIMIT;trace->stride=sizeof(PresentEvent);trace->hz=hz.QuadPart;}
    return TRUE;
}
static void record(unsigned id,unsigned phase,unsigned wire,unsigned actor,unsigned generation,unsigned tick,
                   unsigned handle,unsigned bones,const void *scene,unsigned hash,int time,int detail,const float *axes) {
    LONG index;LARGE_INTEGER stamp;PresentEvent *e;
    if(!trace)return;
    QueryPerformanceCounter(&stamp);index=InterlockedIncrement(&trace->count)-1;
    if(index<0||index>=LIMIT)return;
    e=&trace->rows[index];e->q=stamp.QuadPart;e->id=id;e->thread=GetCurrentThreadId();e->phase=phase;
    e->wire=wire;e->slot=actor;e->generation=generation;e->tick=tick;e->handle=handle;e->bones=bones;
    e->scene=(unsigned)(uintptr_t)scene;e->hash=hash;e->renderTime=time;e->detail=detail;
    memcpy(e->axes,axes,sizeof(e->axes));
}
static void active_record(unsigned step,const void *scene,int detail) {
    record(marked.id,step,marked.wire,marked.slot,marked.generation,marked.tick,marked.handle,marked.bones,
           scene,marked.hash,marked.renderTime,detail,markedAxes);
}
__declspec(dllexport) void __cdecl C1PresentArm(const void *address,unsigned size,int wire,int actor,unsigned generation,int tick,
                         int handle,int bones,int renderTime,const float *origin,const float *angles,
                         const float *rootPosition,const float *rootQuaternion) {
    InitOnceExecuteOnce(&once,open_capture,0,0);
    if(!trace)return;
    if(marked.id)active_record(9,0,-1);
    marked.address=address;marked.size=size;marked.id=(unsigned)InterlockedIncrement(&serial);
    marked.wire=wire;marked.slot=actor;marked.generation=generation;marked.tick=tick;
    marked.handle=handle;marked.bones=bones;marked.renderTime=renderTime;
    memcpy(markedAxes,origin,12);memcpy(markedAxes+3,angles,12);
    memcpy(markedAxes+6,rootPosition,12);memcpy(markedAxes+9,rootQuaternion,16);
    marked.hash=digest(address,size);active_record(1,0,0);
}
__declspec(dllexport) void __cdecl C1PresentReturn(int accepted) {
    if(!marked.id)return;
    active_record(4,0,accepted);memset(&marked,0,sizeof(marked));
}
unsigned C1PresentQueued(const void *input,const void *copied,unsigned size,const void *scene,unsigned *wire,int *time) {
    if(!marked.id)return 0;
    if(marked.address!=input||marked.size!=size||memcmp(input,copied,size)||digest(copied,size)!=marked.hash){
        active_record(9,scene,-2);return 0;
    }
    *wire=marked.wire;*time=marked.renderTime;active_record(2,scene,1);return marked.id;
}
void C1PresentSurfaces(unsigned id,unsigned wire,unsigned actor,unsigned generation,unsigned tick,unsigned handle,
                       unsigned bones,const void *scene,const void *pose,unsigned size,int renderTime,int count,
                       const float *origin,const float *angles,const float *rootPosition,const float *rootQuaternion) {
    float axes[13];
    if(!id)return;
    memcpy(axes,origin,12);memcpy(axes+3,angles,12);memcpy(axes+6,rootPosition,12);memcpy(axes+9,rootQuaternion,16);
    record(id,3,wire,actor,generation,tick,handle,bones,scene,digest(pose,size),renderTime,count,axes);
}
