/* SPDX-License-Identifier: GPL-3.0-or-later
 * Compile with CL_InitCGame's actual ENGINE header group. No CG_INIT. */
#include <windows.h>
#include "client/client.h"
#include "game/bg_cod1_actor_runtime.h"
#include "game/bg_cod1_native_sound_resource.h"
#include "game/bg_cod1_native_entity_source.h"
#include <stdio.h>
#include <stdlib.h>
static int calls;
static void require(int ok){if(!ok)exit(80);}
static int __cdecl inert(int command,...){(void)command;++calls;return 0;}
typedef int (__cdecl *main_t)(int,int,int,int,int,int,int,int,int,int,int,int,int);
typedef void (__cdecl *entry_t)(int (__cdecl *)(int,...));
int main(int argc,char**argv){int i,result;HMODULE h;main_t main;entry_t entry;
 require(argc==3&&C1NR_CGAME_ABI==COD1_ACTOR_CGAME_ABI+0x40000);
 for(i=1;i<3;i++){h=LoadLibraryA(argv[i]);require(h!=NULL);main=(main_t)GetProcAddress(h,"vmMain");entry=(entry_t)GetProcAddress(h,"dllEntry");require(main&&entry);entry(inert);
  result=main(CG_COD1_STATE_ABI,sizeof(playerState_t),sizeof(usercmd_t),sizeof(c1nfQuery_t),sizeof(c1nfSource_t),0,0,0,0,0,0,0,0);
  require(result==(i==1?COD1_ACTOR_CGAME_ABI+0x30000:C1NR_CGAME_ABI));
  require(main(CG_COD1_STATE_ABI,sizeof(playerState_t)+1,sizeof(usercmd_t),sizeof(c1nfQuery_t),sizeof(c1nfSource_t),0,0,0,0,0,0,0,0)==-1);
  require(main(CG_COD1_STATE_ABI,sizeof(playerState_t),sizeof(usercmd_t)+1,sizeof(c1nfQuery_t),sizeof(c1nfSource_t),0,0,0,0,0,0,0,0)==-1);
  if(i==2){require(main(CG_COD1_STATE_ABI,sizeof(playerState_t),sizeof(usercmd_t),sizeof(c1nfQuery_t)+1,sizeof(c1nfSource_t),0,0,0,0,0,0,0,0)==-1);require(main(CG_COD1_STATE_ABI,sizeof(playerState_t),sizeof(usercmd_t),sizeof(c1nfQuery_t),sizeof(c1nfSource_t)+1,0,0,0,0,0,0,0,0)==-1);}
  require(!calls&&FreeLibrary(h));
 }
 printf("PASS old CG ABI %d new %d; ENGINE sizes %u/%u/%u/%u; wrong sizes refused; no syscalls\n",COD1_ACTOR_CGAME_ABI+0x30000,C1NR_CGAME_ABI,(unsigned)sizeof(playerState_t),(unsigned)sizeof(usercmd_t),(unsigned)sizeof(c1nfQuery_t),(unsigned)sizeof(c1nfSource_t));return 0;
}
