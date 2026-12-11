#include "q_shared.h"
#include "bg_cod1_actor_runtime.h"
#include "../cgame/cg_public.h"
#include <windows.h>
#include <stdio.h>
#include <assert.h>

typedef void (*dllEntry_t)(int (QDECL *)(int,...));
typedef int (*vmMain_t)(int,int,int,int,int,int,int,int,int,int,int,int,int);
static unsigned systemCalls;
static int QDECL observe(int command,...) { (void)command; ++systemCalls; return 0; }

int main(int argc,char **argv) {
    HMODULE dll;
    dllEntry_t entry;
    vmMain_t vm;
    assert(argc==2);
    dll=LoadLibraryA(argv[1]);
    assert(dll);
    entry=(dllEntry_t)GetProcAddress(dll,"dllEntry");
    vm=(vmMain_t)GetProcAddress(dll,"vmMain");
    assert(entry&&vm);
    entry(observe);
    assert(vm(CG_COD1_STATE_ABI,sizeof(playerState_t),sizeof(usercmd_t),0,0,0,0,0,0,0,0,0,0)==COD1_ACTOR_CGAME_ABI);
    assert(vm(CG_COD1_STATE_ABI,sizeof(playerState_t)+1,sizeof(usercmd_t),0,0,0,0,0,0,0,0,0,0)==-1);
    assert(vm(CG_COD1_STATE_ABI,sizeof(playerState_t),sizeof(usercmd_t)+1,0,0,0,0,0,0,0,0,0,0)==-1);
    assert(!systemCalls && FreeLibrary(dll));
    printf("PASS configured CGAME ABI=%d calls=%u\n",COD1_ACTOR_CGAME_ABI,systemCalls);
    return 0;
}
