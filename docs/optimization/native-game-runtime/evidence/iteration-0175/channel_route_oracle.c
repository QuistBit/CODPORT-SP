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
/* Authored observer executes a pinned ORIGINAL scalar source-parameter span.
 * Caller supplies already-computed float distance, not original3D CRT sqrt or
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
static void*spatialEntry;
static float attenuation3D,gain3D,max3D,min3D;
static float one=1,zero;
static int volumeCalls,distanceCalls;

static void __stdcall volume(void*sample,float gain){assert(sample==(void*)0x1234);gain3D=gain;volumeCalls++;}
static void __stdcall distances(void*sample,float maximum,float minimum){assert(sample==(void*)0x1234);max3D=maximum;min3D=minimum;distanceCalls++;}
static void(__stdcall*volumeCall)(void*,float)=volume;
static void(__stdcall*distanceCall)(void*,float,float)=distances;
__declspec(naked) static void original3D(const float*values){__asm{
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
 call spatialEntry
 mov eax,[esp+10h]
 mov attenuation3D,eax
 add esp,100h
 pop edi
 pop esi
 pop ebx
 pop ebp
 ret
}}
#include "bg_cod1_sound_channel.h"
static void*routeEntry,*copyEntry,*setEntry,*stepEntry;
static int spatialRoute;static void*routeAlias;static unsigned char temporary[0x1100];
__declspec(naked) static void route3D(void){__asm{mov spatialRoute,1}__asm{mov routeAlias,edx}__asm{mov eax,1}__asm{ret}}
__declspec(naked) static void route2D(void){__asm{mov spatialRoute,0}__asm{mov routeAlias,ecx}__asm{mov eax,1}__asm{ret}}
static void impossible(void){assert(!"unexpected original error branch");}
__declspec(naked) static void route(void){__asm{push esi}__asm{push edi}__asm{sub esp,40h}__asm{lea edx,alias}__asm{xor esi,esi}__asm{xor edi,edi}__asm{call routeEntry}__asm{add esp,40h}__asm{pop edi}__asm{pop esi}__asm{ret}}
__declspec(naked) static void copyOrdinal(void){__asm{push esi}__asm{lea ecx,temporary}__asm{lea esi,alias}__asm{call copyEntry}__asm{pop esi}__asm{ret}}
__declspec(naked) static void originalSet(const float*p){__asm{mov eax,[esp+4]}__asm{push 0}__asm{call setEntry}__asm{add esp,4}__asm{ret}}
int main(int argc,char**argv){FILE*f;unsigned char*raw,*code[6];long size;unsigned i,j,k,z,cases=0;unsigned short saved,control,after;float targets[10],voice=1,inputs[4]={0,100,300,1};const char*names[]={"auto","menu","weapon","voice","item","body","local","music","announcer","shellshock"};const unsigned begin[]={0x44280b,0x4429fd,0x442c80,0x42beca,0x443f10,0x444660},end[]={0x442832,0x442aa0,0x442d02,0x42bed3,0x4440b7,0x4449f8};unsigned fixes[6]={0};
 assert(argc==2);f=fopen(argv[1],"rb");assert(f&&!fseek(f,0,SEEK_END));size=ftell(f);rewind(f);assert(size==21393408);raw=malloc(size);assert(raw&&fread(raw,1,size,f)==(size_t)size&&!fclose(f));
 for(i=0;i<6;i++){unsigned n=end[i]-begin[i];code[i]=VirtualAlloc(NULL,n+4,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);assert(code[i]);memcpy(code[i],raw+begin[i]-0x400000,n);if(i==5){code[i][n]=0xdd;code[i][n+1]=0xd8;code[i][n+2]=0xc3;}else code[i][n]=0xc3;
  if(i==2){const unsigned calls[]={0x442c94,0x442cd6,0x442cf8};void*dest[]={impossible,route3D,route2D};for(k=0;k<3;k++){unsigned at=calls[k]-begin[i];assert(code[i][at]==0xe8);*(uint32_t*)(code[i]+at+1)=(uint32_t)((unsigned char*)dest[k]-(code[i]+at+5));fixes[i]++;}continue;}
  for(z=0;z+4<=n;z++){uint32_t*p=(uint32_t*)(code[i]+z);void*target=NULL;if(i>=4&&*p>=0x8d4464&&*p<=0x8d44d8&&(*p&3)==0)target=classes+(*p-0x8d4464)/4;else if(*p==0x8d4464)target=classes;else if(*p==0x8d4454)target=&master;else if(*p==0x55b580)target=&one;else if(*p==0x55b584)target=&zero;else if(*p==0x53333c)target=&sampleCall;else if(*p==0x5333a4)target=&volumeCall;else if(*p==0x533438)target=&distanceCall;if(target){*p=(uint32_t)(uintptr_t)target;fixes[i]++;}}
 }assert(fixes[0]==3&&fixes[1]==7&&fixes[2]==3&&!fixes[3]&&fixes[4]==40&&fixes[5]==110);startEntry=code[0];spatialEntry=code[1];routeEntry=code[2];copyEntry=code[3];setEntry=code[4];stepEntry=code[5];assert(FlushInstructionCache(GetCurrentProcess(),NULL,0));__asm{fnstcw saved}
 for(i=0;i<3;i++)for(j=0;j<4;j++){
  control=(unsigned short)(0x7f|(i==1?0x200:i==2?0x300:0)|(j<<10));__asm{fninit}__asm{fldcw control}
  for(k=0;k<10;k++){classes[k*3]=classes[k*3+1]=1;classes[k*3+2]=0;targets[k]=(float)(k+1)/16;}
  originalSet(targets);for(k=0;k<10;k++)assert(classes[k*3+1]==targets[k]);((void(__cdecl*)(int))stepEntry)(2);
  for(k=0;k<10;k++){unsigned ordinal;const char*originalName;memcpy(&ordinal,raw+0x56da1c-0x400000+k*4,4);originalName=(const char*)raw+ordinal-0x400000;assert(!strcmp(originalName,names[k])&&C1SC_Index(names[k])==(int)k);*(unsigned*)(temporary+0x10e0)=k;copyOrdinal();assert(*(unsigned*)(alias+0x2c)==k&&classes[k*3]==targets[k]);*(unsigned*)(alias+0x0c)=1;spatialRoute=-1;routeAlias=NULL;route();assert(routeAlias==alias&&spatialRoute==C1SC_Spatial(k)&&spatialRoute==(k!=1&&k<=5));master=1;
   if(spatialRoute){volumeCalls=distanceCalls=0;original3D(inputs);assert(volumeCalls==1&&distanceCalls==1&&gain3D==targets[k]);}else{calls=0;originalStart(&voice);assert(calls==1&&observed==targets[k]&&pan==.5f);}__asm{fnstcw after}assert(after==control);cases++;
  }
 }__asm{fninit}__asm{fldcw saved}for(i=0;i<6;i++)VirtualFree(code[i],0,MEM_RELEASE);free(raw);printf("PASS %u original alias/class/route cases /12CW: lookup ordinal -> exact record copy -> direct target/slot -> selected 2D/3D gain; body5 spatial, no CG semantic permutation\n",cases);return 0;
}
