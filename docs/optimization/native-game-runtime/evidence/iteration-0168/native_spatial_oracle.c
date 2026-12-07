/* Authored observer executes a pinned ORIGINAL scalar source-parameter span.
 * Caller supplies already-computed float distance, not original CRT sqrt or
 * a whole scene. Only seven explicit absolute operands and RET are patched.
 * Original bytes stay in the local private image, never in this source. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "snd_cod1_native_spatial.h"
static void*entry;
static float originalAttenuation,originalGain,originalMax,originalMin;
static float channels[30],master,one=1,zero;
static int volumeCalls,distanceCalls;
static unsigned char alias[64];
static void __stdcall volume(void*sample,float gain){assert(sample==(void*)0x1234);originalGain=gain;volumeCalls++;}
static void __stdcall distances(void*sample,float maximum,float minimum){assert(sample==(void*)0x1234);originalMax=maximum;originalMin=minimum;distanceCalls++;}
static void(__stdcall*volumeCall)(void*,float)=volume;
static void(__stdcall*distanceCall)(void*,float,float)=distances;
__declspec(naked) static void original(const float*values){__asm{
 push ebp
 push ebx
 push esi
 push edi
 mov ebx,[esp+20]
 sub esp,100h
 lea edi,alias
 mov eax,[ebx]
 mov [esp+10h],eax
 mov eax,[ebx+4]
 mov [esp+18h],eax
 mov eax,[ebx+8]
 mov [esp+14h],eax
 mov eax,[ebx+12]
 mov [esp+4ch],eax
 mov ebp,1234h
 call entry
 mov eax,[esp+10h]
 mov originalAttenuation,eax
 add esp,100h
 pop edi
 pop esi
 pop ebx
 pop ebp
 ret
}}
int main(int argc,char**argv){FILE*f;unsigned char*image,*code;long size;unsigned i,j,k,m,n,cases=0,finite=0,held=0,fixes=0;unsigned short control,after,saved;float input[4],a,g;uint64_t digest=1469598103934665603ull;
 const float ranges[][2]={{0,0},{100,100},{100,300},{0,1250},{200,1000},{.0000001f,.000001f},{0,1000000000.f}};
 const float d[]={0,.1f,99.99999f,100,100.00001f,200,299.99997f,300,300.00003f,1000,1234567.25f};
 const float levels[][3]={{1,.8f,.8f},{.5f,.3f,1},{1.25f,1.2f,.7f},{4,1.8f,.8f},{0,.8f,1}};
 assert(argc==2);f=fopen(argv[1],"rb");assert(f&&!fseek(f,0,SEEK_END));size=ftell(f);assert(size==21393408);rewind(f);image=malloc(size);assert(image&&fread(image,1,size,f)==(size_t)size&&!fclose(f));
 code=VirtualAlloc(NULL,0x442aa0-0x4429fd+1,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);assert(code);memcpy(code,image+0x4429fd-0x400000,0x442aa0-0x4429fd);code[0x442aa0-0x4429fd]=0xc3;entry=code;
 for(i=0;i+4<=0x442aa0-0x4429fd;i++){uint32_t*p=(uint32_t*)(code+i);void*target=NULL;
  if(*p==0x55b580)target=&one;else if(*p==0x55b584)target=&zero;else if(*p==0x8d4464)target=channels;else if(*p==0x8d4454)target=&master;else if(*p==0x5333a4)target=&volumeCall;else if(*p==0x533438)target=&distanceCall;
  if(target){*p=(uint32_t)(uintptr_t)target;fixes++;}
 }
 assert(fixes==7&&FlushInstructionCache(GetCurrentProcess(),NULL,0));*(unsigned*)(alias+0x2c)=2;
 __asm{fnstcw saved}
 for(i=0;i<3;i++)for(j=0;j<4;j++)for(k=0;k<sizeof(ranges)/sizeof(*ranges);k++)for(m=0;m<sizeof(d)/sizeof(*d);m++)for(n=0;n<sizeof(levels)/sizeof(*levels);n++){
  control=(unsigned short)(0x7f|(i==1?0x200:i==2?0x300:0)|(j<<10));input[0]=d[m];input[1]=ranges[k][0];input[2]=ranges[k][1];input[3]=levels[n][1];channels[2*3]=levels[n][0];master=levels[n][2];volumeCalls=distanceCalls=0;
  __asm{fninit}
  __asm{fldcw control}
  original(input);
  __asm{fnstcw after}
  assert(after==control&&volumeCalls==1&&distanceCalls==1&&originalMax==input[2]&&originalMin==input[2]);
  a=123;g=456;
  {int valid=C1NP_Source(input[0],input[1],input[2],channels[2*3],input[3],master,&a,&g);
   __asm{fnstcw after}
   assert(after==control);
   if(!C1NP_Finite(originalAttenuation)||!C1NP_Finite(originalGain)){assert(!valid&&a==123&&g==456);held++;}
   else{
    if(!valid||memcmp(&a,&originalAttenuation,4)||memcmp(&g,&originalGain,4))fprintf(stderr,"mismatch CW=%04x range=%g..%g d=%g class=%g voice=%g master=%g envelope=%.9g/%.9g gain=%.9g/%.9g\n",control,input[1],input[2],input[0],channels[2*3],input[3],master,a,originalAttenuation,g,originalGain);
    assert(valid&&!memcmp(&a,&originalAttenuation,4)&&!memcmp(&g,&originalGain,4));finite++;
   }
  }
  {uint32_t bits;memcpy(&bits,&originalAttenuation,4);digest^=bits;digest*=1099511628211ull;memcpy(&bits,&originalGain,4);digest^=bits;digest*=1099511628211ull;}cases++;
 }
 __asm{fninit}
 __asm{fldcw saved}
 assert(cases==4620&&finite==4365&&held==255&&VirtualFree(code,0,MEM_RELEASE));free(image);printf("PASS %u original scalar native3D envelope/source-volume/distance-argument cases across12CW; finite=%u held_nonfinite=%u digest=%016llx\n",cases,finite,held,(unsigned long long)digest);return 0;
}
