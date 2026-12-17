/* Call the exports of the configured production GAME DLL. */
#include "g_local.h"
#undef INFINITE
#include <windows.h>
#include <assert.h>

typedef void (*dllEntry_t)(int (QDECL *)(int,...));
typedef int (*vmMain_t)(int,int,int,int,int,int,int);
static unsigned systemCalls;
static int QDECL observe(int command,...) { (void)command; ++systemCalls; return 0; }

int main(int argc,char **argv) {
    HMODULE dll;
    dllEntry_t entry;
    vmMain_t vm;
    assert(argc==2);
    dll=LoadLibraryA(argv[1]); assert(dll);
    entry=(dllEntry_t)GetProcAddress(dll,"dllEntry");
    vm=(vmMain_t)GetProcAddress(dll,"vmMain");
    assert(entry && vm && sizeof(cod1LocationTraceRequest_t)==64 && sizeof(cod1LocationTraceResult_t)==112);
    entry(observe);
    assert(vm(GAME_COD1_STATE_ABI,sizeof(playerState_t),sizeof(usercmd_t),0,0,0,0)==COD1_STATE_ABI);
    assert(vm(GAME_COD1_STATE_ABI,sizeof(playerState_t)+1,sizeof(usercmd_t),0,0,0,0)==-1);
    assert(vm(GAME_COD1_STATE_ABI,sizeof(playerState_t),sizeof(usercmd_t)+1,0,0,0,0)==-1);
    assert(vm(GAME_FRAME_SLICE_API,0,0,0,0,0,0)==COD1_FRAME_SLICE_API);
    assert(vm(GAME_COD1_DOBJ_PHYSICAL_POSE,0,0,0,0,0,0)==COD1_DOBJ_POSE_API);
    assert(vm(GAME_COD1_LOCATION_TRACE_API,COD1_LOCATION_API,64,112,28,0,0)==COD1_LOCATION_API);
    assert(vm(GAME_COD1_LOCATION_TRACE_API,COD1_LOCATION_API,63,112,28,0,0)==-1);
    assert(vm(GAME_COD1_LOCATION_TRACE_API,COD1_LOCATION_API,64,111,28,0,0)==-1);
    assert(vm(GAME_COD1_LOCATION_TRACE_API,0,60,112,0,0,0)==-1);
    assert(vm(GAME_COD1_LOCATION_TRACE_API,COD1_LOCATION_API,64,112,27,0,0)==-1);
    assert(vm(GAME_COD1_LOCATION_TRACE_API,0x4c540102,60,112,28,0,0)==-1);
    assert(!systemCalls && FreeLibrary(dll));
    printf("PASS configured GAME ABI=%d paired location request=64 result=112 point=28 calls=%u\n",COD1_STATE_ABI,systemCalls);
    return 0;
}
