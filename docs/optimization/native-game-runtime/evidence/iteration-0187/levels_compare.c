#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "snd_cod1_native_2d.h"
#include "snd_cod1_native_levels.h"
static unsigned char*sample;static void*volumeEntry;
__declspec(naked)static void original_volume(float volume,float pan){__asm{push esi}__asm{mov esi,sample}__asm{mov eax,[esp+8]}__asm{mov ecx,[esp+12]}__asm{push ecx}__asm{push eax}__asm{call volumeEntry}__asm{pop esi}__asm{ret}}
int main(int argc,char**argv){unsigned char s[0x2ac];HMODULE module;unsigned cw,i,cases=0,mismatches=0;unsigned short control,saved;C1MSSSampleLevels actual,expected;float input[5126];uint32_t random=0x1870a9u;
 assert(argc==2);module=LoadLibraryExA(argv[1],NULL,LOAD_WITH_ALTERED_SEARCH_PATH);assert(module);volumeEntry=(char*)module+0x2a930;sample=s;*(unsigned short*)((char*)module+0x59294)=0;__asm{fnstcw saved}
 for(i=0;i<1030;i++)input[i]=(float)i/257;input[0]=0;input[1]=.0001f;input[2]=.01f;input[3]=.25f;input[4]=.5f;input[5]=.75f;input[6]=.8f;input[7]=1;input[8]=2;input[9]=4;
 for(i=1030;i<5126;i++){uint32_t bits;random=random*1664525u+1013904223u;bits=random%0x40800001u;memcpy(input+i,&bits,4);}
 for(cw=0;cw<12;cw++)for(i=0;i<5126;i++){
  control=(unsigned short)(0x7f|(cw/4==1?0x200:cw/4==2?0x300:0)|((cw%4)<<10));__asm{fninit}__asm{fldcw control}
  memset(s,0,sizeof(s));original_volume(input[i],.5f);memcpy(&expected.volume,s+0x64,4);memcpy(&expected.left,s+0x6c,4);memcpy(&expected.right,s+0x70,4);
  assert(C1MSS_Levels(input[i],&actual));if(memcmp(&actual,&expected,sizeof(actual))){if(mismatches<5)printf("MISMATCH cw=%x raw=%.9g actual=%08x/%08x original=%08x/%08x\n",control,(double)input[i],*(unsigned*)&actual.volume,*(unsigned*)&actual.left,*(unsigned*)&expected.volume,*(unsigned*)&expected.left);mismatches++;}cases++;
 }
 __asm{fninit}__asm{fldcw saved}assert(FreeLibrary(module));printf("LEVELS cases=%u mismatches=%u modernCRT+explicit-x87-stores\n",cases,mismatches);return mismatches?2:0;
}
