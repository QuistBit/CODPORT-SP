#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "snd_cod1_native_2d.h"
static void*startEntry,*updateEntry;static float master,classes[30],observed,pan;static int calls;static unsigned char alias[64];
static void __stdcall sample(void*p,float gain,float position){assert(p==(void*)0x1234);observed=gain;pan=position;calls++;}
static void(__stdcall*sampleCall)(void*,float,float)=sample;
__declspec(naked) static void originalStart(const float*p){__asm{
 push esi
 push edi
 mov ecx,[esp+12]
 sub esp,80h
 mov eax,[ecx]
 mov [esp+34h],eax
 lea edi,alias
 mov esi,1234h
 call startEntry
 add esp,80h
 pop edi
 pop esi
 ret
}}
__declspec(naked) static void originalUpdate(const float*p){__asm{mov eax,[esp+4]}__asm{fld dword ptr[eax]}__asm{lea ecx,alias}__asm{mov edx,1234h}__asm{call updateEntry}__asm{ret}}
int main(int argc,char**argv){FILE*f;long bytes;unsigned char*image,*code[2];unsigned i,j,k,m,n,phase,z,cases=0,finite=0,held=0;unsigned short control,after,saved;float out;uint64_t digest=1469598103934665603ull;
 const float voices[]={0,1e-38f,1e-20f,.3f,.8f,1,4,1e10f,FLT_MAX},masters[]={0,.3f,.8f,1,4,1e10f,FLT_MAX},mixes[]={0,.2f,1,1.25f,4,FLT_MAX};const unsigned begin[]={0x44280b,0x444ea9},end[]={0x442832,0x444ecc};
 assert(argc==2);f=fopen(argv[1],"rb");assert(f&&!fseek(f,0,SEEK_END));bytes=ftell(f);assert(bytes==21393408);rewind(f);image=malloc(bytes);assert(image&&fread(image,1,bytes,f)==(size_t)bytes&&!fclose(f));*(unsigned*)(alias+0x2c)=5;
 for(phase=0;phase<2;phase++){unsigned size=end[phase]-begin[phase],fixes=0;code[phase]=VirtualAlloc(NULL,size+1,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);assert(code[phase]);memcpy(code[phase],image+begin[phase]-0x400000,size);code[phase][size]=0xc3;
  for(z=0;z+4<=size;z++){uint32_t*p=(uint32_t*)(code[phase]+z);void*target=NULL;if(*p==0x8d4454)target=&master;else if(*p==0x8d4464)target=classes;else if(*p==0x53333c)target=&sampleCall;if(target){*p=(uint32_t)(uintptr_t)target;fixes++;}}assert(fixes==3);
 }startEntry=code[0];updateEntry=code[1];assert(FlushInstructionCache(GetCurrentProcess(),NULL,0));__asm{fnstcw saved}
 for(i=0;i<3;i++)for(j=0;j<4;j++)for(k=0;k<9;k++)for(m=0;m<7;m++)for(n=0;n<6;n++)for(phase=0;phase<2;phase++){
  control=(unsigned short)(0x7f|(i==1?0x200:i==2?0x300:0)|(j<<10));master=masters[m];classes[5*3]=mixes[n];calls=0;__asm{fninit}__asm{fldcw control}
  if(phase)originalUpdate(voices+k);else originalStart(voices+k);__asm{fnstcw after}assert(after==control&&calls==1&&pan==.5f);out=123;
  if(C1N2_Finite(observed)){assert(C1N2_Source(voices[k],mixes[n],master,!phase,&out)&&!memcmp(&out,&observed,4));finite++;{uint32_t bits;memcpy(&bits,&observed,4);digest=(digest^bits)*1099511628211ull;}}
  else{assert(!C1N2_Source(voices[k],mixes[n],master,!phase,&out)&&out==123);held++;}__asm{fnstcw after}assert(after==control);cases++;
 }
 __asm{fninit}__asm{fldcw saved}for(phase=0;phase<2;phase++)VirtualFree(code[phase],0,MEM_RELEASE);free(image);printf("PASS %u original loaded2D scalar cases finite=%u held_nonfinite=%u digest=%016llx pan=.5 startup+ongoing/12CW; ducking/provider PCM not executed\n",cases,finite,held,digest);return 0;
}
