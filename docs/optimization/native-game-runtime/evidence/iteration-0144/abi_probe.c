/* Actual port CGAME DLL ABI/export command only, no CG_INIT/resources. */
#include <windows.h>
#include <assert.h>
#include <stdio.h>
#include "game/q_shared.h"
#include "game/bg_cod1_actor_runtime.h"
#include "game/bg_cod1_native_sound_resource.h"
#include "cgame/cg_public.h"
static int calls;
static int __cdecl inert(int command,...){(void)command;++calls;return 0;}
typedef int (__cdecl *main_t)(int,int,int,int,int,int,int,int,int,int,int,int,int);
typedef void (__cdecl *entry_t)(int (__cdecl *)(int,...));
int main(int argc,char**argv){int i,result;HMODULE h;main_t main;entry_t entry;
 assert(argc==3&&C1NR_CGAME_ABI!=COD1_ACTOR_CGAME_ABI);
 for(i=1;i<3;i++){h=LoadLibraryA(argv[i]);assert(h);main=(main_t)GetProcAddress(h,"vmMain");entry=(entry_t)GetProcAddress(h,"dllEntry");assert(main&&entry);entry(inert);
  result=main(CG_COD1_STATE_ABI,sizeof(playerState_t),sizeof(usercmd_t),0,0,0,0,0,0,0,0,0,0);assert(result==(i==1?(COD1_ACTOR_CGAME_ABI+0x10000):C1NR_CGAME_ABI));
  assert(main(CG_COD1_STATE_ABI,sizeof(playerState_t)+1,sizeof(usercmd_t),0,0,0,0,0,0,0,0,0,0)==-1);
  assert(main(CG_COD1_STATE_ABI,sizeof(playerState_t),sizeof(usercmd_t)+1,0,0,0,0,0,0,0,0,0,0)==-1);assert(!calls);assert(FreeLibrary(h));
 }
 printf("PASS old CGAME ABI %d, candidate CGAME ABI %d, ENGINE sizes %u/%u, wrong sizes refused, no syscalls\n",(COD1_ACTOR_CGAME_ABI+0x10000),C1NR_CGAME_ABI,(unsigned)sizeof(playerState_t),(unsigned)sizeof(usercmd_t));return 0;
}
