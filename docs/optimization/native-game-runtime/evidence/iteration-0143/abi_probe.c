/* Real port DLL exports/size-gated vmMain only; no GAME_INIT or resources. */
#include <windows.h>
#include <assert.h>
#include <stdio.h>
#include "game/q_shared.h"
#include "game/g_public.h"
#include "game/bg_cod1_native_sound_bank.h"
#include "game/bg_cod1_native_sound_entity.h"
static int calls;
static int __cdecl inert(int command,...){(void)command;++calls;return 0;}
typedef int (__cdecl *main_t)(int,int,int,int,int,int,int,int);
typedef void (__cdecl *entry_t)(int (__cdecl *)(int,...));
int main(int argc,char**argv){int i,result;HMODULE h;main_t main;entry_t entry;
    assert(argc==3&&C1NS_GAME_ABI!=COD1_STATE_ABI);
    for(i=1;i<3;i++){
        h=LoadLibraryA(argv[i]);assert(h);main=(main_t)GetProcAddress(h,"vmMain");entry=(entry_t)GetProcAddress(h,"dllEntry");assert(main&&entry);entry(inert);
        result=main(GAME_COD1_STATE_ABI,sizeof(playerState_t),sizeof(usercmd_t),0,0,0,0,0);
        assert(result==(i==1?(COD1_STATE_ABI+0x20000):C1NS_GAME_ABI));
        assert(main(GAME_COD1_STATE_ABI,sizeof(playerState_t)+1,sizeof(usercmd_t),0,0,0,0,0)==-1);
        assert(main(GAME_COD1_STATE_ABI,sizeof(playerState_t),sizeof(usercmd_t)+1,0,0,0,0,0)==-1);
        if(i==2){assert(main(C1NE_CURRENT_COMMAND,0,0,0,0,0,0,0)==0);assert(main(C1NE_CURRENT_COMMAND,1,sizeof(c1neRequest_t)+1,0,0,0,0,0)==0);}assert(!calls);assert(FreeLibrary(h));
    }
    printf("PASS old GAME ABI %d, candidate GAME ABI %d, ENGINE sizes %u/%u, wrong sizes/new query bounds refused, no syscalls\n",(COD1_STATE_ABI+0x20000),C1NS_GAME_ABI,(unsigned)sizeof(playerState_t),(unsigned)sizeof(usercmd_t));return 0;
}
