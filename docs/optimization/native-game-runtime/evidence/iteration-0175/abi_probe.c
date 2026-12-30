/* Actual paired DLL export/ABI validation. No CG_INIT or game launch. */
#include <windows.h>
#include "client/client.h"
#include "game/bg_cod1_actor_runtime.h"
#include "game/bg_cod1_native_entity_source.h"
#include "game/bg_cod1_native_sound_bind.h"
#include "game/bg_cod1_native_sound_operation.h"
#include "game/bg_cod1_native_sound_class.h"
#include <stdio.h>
#include <stdlib.h>
static int calls;
static void require(int ok){if(!ok)exit(80);}
static int __cdecl inert(int command,...){(void)command;++calls;return 0;}
typedef int (__cdecl *main_t)(int,int,int,int,int,int,int,int,int,int,int,int,int);
typedef void (__cdecl *entry_t)(int (__cdecl *)(int,...));
int main(int argc,char**argv){int i,bad,result,s[8];HMODULE h;main_t main;entry_t entry;
 require(argc==3&&C1NV_CGAME_ABI==C1NR_CGAME_ABI+1);
 s[0]=sizeof(playerState_t);s[1]=sizeof(usercmd_t);s[2]=sizeof(c1nfQuery_t);s[3]=sizeof(c1nfSource_t);s[4]=sizeof(c1ncRequest_t);s[5]=sizeof(c1nbRequest_t);s[6]=sizeof(c1noRequest_t);s[7]=sizeof(c1nvRequest_t);
 for(i=1;i<3;i++){h=LoadLibraryA(argv[i]);require(h!=NULL);main=(main_t)GetProcAddress(h,"vmMain");entry=(entry_t)GetProcAddress(h,"dllEntry");require(main&&entry);entry(inert);
  result=main(CG_COD1_STATE_ABI,s[0],s[1],s[2],s[3],s[4],s[5],s[6],s[7],0,0,0,0);require(result==(i==1?C1NR_CGAME_ABI:C1NV_CGAME_ABI));
  for(bad=0;bad<(i==1?7:8);bad++){s[bad]++;require(main(CG_COD1_STATE_ABI,s[0],s[1],s[2],s[3],s[4],s[5],s[6],s[7],0,0,0,0)==-1);s[bad]--;}
  result=main(CG_COD1_STATE_ABI,s[0],s[1],s[2],s[3],s[4],s[5],s[6],0,0,0,0,0);require(result==(i==1?C1NR_CGAME_ABI:-1));require(!calls&&FreeLibrary(h));
 }
 printf("PASS old CG ABI %d new %d; ENGINE sizes %d/%d/%d/%d/%d/%d/%d/%d; wrong eight sizes/old call refused by new CG; zero syscalls\n",C1NR_CGAME_ABI,C1NV_CGAME_ABI,s[0],s[1],s[2],s[3],s[4],s[5],s[6],s[7]);return 0;
}
