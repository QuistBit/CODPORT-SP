/* SPDX-License-Identifier: GPL-3.0-or-later
 * Actual old/new CG DLL ABI entry with the ENGINE header group. No CG_INIT. */
#include <windows.h>
#include "client/client.h"
#include "game/bg_cod1_actor_runtime.h"
#include "game/bg_cod1_native_entity_source.h"
#include "game/bg_cod1_native_sound_bind.h"
#include "game/bg_cod1_native_sound_operation.h"
#include <stdio.h>
#include <stdlib.h>
static int calls;
static void require(int ok){if(!ok)exit(80);}
static int __cdecl inert(int command,...){(void)command;++calls;return 0;}
typedef int (__cdecl *main_t)(int,int,int,int,int,int,int,int,int,int,int,int,int);
typedef void (__cdecl *entry_t)(int (__cdecl *)(int,...));
int main(int argc,char**argv){int i,bad,result,sizes[7];HMODULE h;main_t main;entry_t entry;
 require(argc==3&&C1NR_CGAME_ABI==COD1_ACTOR_CGAME_ABI+0x70000);
 sizes[0]=sizeof(playerState_t);sizes[1]=sizeof(usercmd_t);sizes[2]=sizeof(c1nfQuery_t);sizes[3]=sizeof(c1nfSource_t);sizes[4]=sizeof(c1ncRequest_t);sizes[5]=sizeof(c1nbRequest_t);sizes[6]=sizeof(c1noRequest_t);
 for(i=1;i<3;i++){sizes[3]=sizeof(c1nfSource_t);h=LoadLibraryA(argv[i]);require(h!=NULL);main=(main_t)GetProcAddress(h,"vmMain");entry=(entry_t)GetProcAddress(h,"dllEntry");require(main&&entry);entry(inert);
  result=main(CG_COD1_STATE_ABI,sizes[0],sizes[1],sizes[2],sizes[3],sizes[4],sizes[5],sizes[6],0,0,0,0,0);require(result==(i==1?COD1_ACTOR_CGAME_ABI+0x60000:C1NR_CGAME_ABI));
  for(bad=0;bad<(i==1?6:7);bad++){sizes[bad]++;require(main(CG_COD1_STATE_ABI,sizes[0],sizes[1],sizes[2],sizes[3],sizes[4],sizes[5],sizes[6],0,0,0,0,0)==-1);sizes[bad]--;}
  require(!calls&&FreeLibrary(h));
 }
 printf("PASS old CG ABI %d new %d; ENGINE sizes %d/%d/%d/%d/%d/%d/%d; wrong seven sizes refused; no syscalls\n",COD1_ACTOR_CGAME_ABI+0x60000,C1NR_CGAME_ABI,sizes[0],sizes[1],sizes[2],sizes[3],sizes[4],sizes[5],sizes[6]);return 0;
}
