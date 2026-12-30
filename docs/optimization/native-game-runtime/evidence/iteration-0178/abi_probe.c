#include <windows.h>
#include "client/client.h"
#include "game/g_public.h"
#include "game/bg_cod1_actor_runtime.h"
#include "game/bg_cod1_native_entity_source.h"
#include "game/bg_cod1_native_sound_bind.h"
#include "game/bg_cod1_native_sound_operation.h"
#include "game/bg_cod1_shock_source.h"
#include <stdio.h>
#include <stdlib.h>
static int calls;static void require(int ok){if(!ok)exit(80);}
static int __cdecl inert(int command,...){(void)command;calls++;return 0;}
typedef int(__cdecl*main_t)(int,int,int,int,int,int,int,int,int,int,int,int,int);
typedef void(__cdecl*entry_t)(int(__cdecl*)(int,...));
#define CGCALL() main(CG_COD1_STATE_ABI,s[0],s[1],s[2],s[3],s[4],s[5],s[6],s[7],s[8],s[9],s[10],s[11])
int main(int argc,char**argv){int i,bad,s[12];HMODULE h;main_t main;entry_t entry;require(argc==5);
 s[0]=sizeof(playerState_t);s[1]=sizeof(usercmd_t);s[2]=sizeof(c1nfQuery_t);s[3]=sizeof(c1nfSource_t);s[4]=sizeof(c1ncRequest_t);s[5]=sizeof(c1nbRequest_t);s[6]=sizeof(c1noRequest_t);s[7]=sizeof(c1nvRequest_t);s[8]=sizeof(c1swRequest_t);s[9]=sizeof(c1swResource_t);s[10]=sizeof(c1sxSource_t);s[11]=sizeof(c1sxRequest_t);
 for(i=1;i<=4;i++){h=LoadLibraryA(argv[i]);require(h!=NULL);main=(main_t)GetProcAddress(h,"vmMain");entry=(entry_t)GetProcAddress(h,"dllEntry");require(main&&entry);entry(inert);
  if(i<=2){require(CGCALL()==(i==1?C1SW_CGAME_ABI:C1SX_CGAME_ABI));for(bad=0;bad<(i==1?10:12);bad++){s[bad]++;require(CGCALL()==-1);s[bad]--;}s[10]=s[11]=0;require(CGCALL()==(i==1?C1SW_CGAME_ABI:-1));s[10]=sizeof(c1sxSource_t);s[11]=sizeof(c1sxRequest_t);}
  else{require(main(GAME_COD1_STATE_ABI,s[0],s[1],s[10],0,0,0,0,0,0,0,0,0)==(i==3?C1NS_GAME_ABI:C1SX_GAME_ABI));require(main(GAME_COD1_STATE_ABI,s[0],s[1],0,0,0,0,0,0,0,0,0,0)==(i==3?C1NS_GAME_ABI:-1));if(i==4)require(main(GAME_COD1_STATE_ABI,s[0],s[1],s[10]+1,0,0,0,0,0,0,0,0,0)==-1);}
  require(!calls&&FreeLibrary(h));
 }
 printf("PASS CG ABI %d->%d GAME %d->%d source=%d command=%d; twelve CG sizes/old calls and wrong GAME source size refused; zero syscalls/no init\n",C1SW_CGAME_ABI,C1SX_CGAME_ABI,C1NS_GAME_ABI,C1SX_GAME_ABI,s[10],s[11]);return 0;}
