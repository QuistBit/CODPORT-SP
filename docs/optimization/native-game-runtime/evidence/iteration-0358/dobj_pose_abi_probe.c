/* Load the actual candidate GAME and verify old ABI plus the new optional export. */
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
    cod1DObjPoseRequest_t request={0};
    assert(argc==2);
    dll=LoadLibraryA(argv[1]); assert(dll);
    entry=(dllEntry_t)GetProcAddress(dll,"dllEntry");
    vm=(vmMain_t)GetProcAddress(dll,"vmMain");
    assert(entry && vm && sizeof(request)==72);
    assert(COD1_DOBJ_POSE_API==0x44500101 && (int)GAME_COD1_DOBJ_PHYSICAL_POSE>(int)GAME_OPEN_FRAME);
    entry(observe);
    assert(vm(GAME_COD1_STATE_ABI,sizeof(playerState_t),sizeof(usercmd_t),0,0,0,0)==COD1_STATE_ABI);
    assert(vm(GAME_COD1_STATE_ABI,sizeof(playerState_t)+1,sizeof(usercmd_t),0,0,0,0)==-1);
    assert(vm(GAME_COD1_STATE_ABI,sizeof(playerState_t),sizeof(usercmd_t)+1,0,0,0,0)==-1);
    assert(vm(GAME_FRAME_SLICE_API,0,0,0,0,0,0)==COD1_FRAME_SLICE_API);
    assert(vm(GAME_COD1_DOBJ_PHYSICAL_POSE,0,0,0,0,0,0)==COD1_DOBJ_POSE_API);
    assert(vm(GAME_COD1_DOBJ_PHYSICAL_POSE,1,1,0,0,0,0)==0);
    assert(vm(GAME_COD1_DOBJ_PHYSICAL_POSE,(int)(uintptr_t)&request,0,0,0,0,0)==0);
    assert(!systemCalls && FreeLibrary(dll));
    printf("GAME negotiated DObj pose=%08x, established ABI=%d, request=%u, syscalls=0\n",
           COD1_DOBJ_POSE_API,COD1_STATE_ABI,(unsigned)sizeof(request));
    return 0;
}
