/* Local pinned original axis writer and complete source-position bridge.
 * Authored imported setter/EAL continuation observe arguments only. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "snd_cod1_native_position.h"
static void*entry,*writer;
static float basis[9],origin[3],observed[3];
static const float*forwarded;
static int positions,ealCalls;
static void __stdcall position(void*sample,float x,float y,float z){assert(sample==(void*)0x1234);observed[0]=x;observed[1]=y;observed[2]=z;positions++;}
static void(__stdcall*positionCall)(void*,float,float,float)=position;
__declspec(naked) static void ealLeaf(void){__asm{mov forwarded,eax}__asm{inc ealCalls}__asm{ret}}
__declspec(naked) static void original(const float*p){__asm{push esi}__asm{mov esi,[esp+8]}__asm{mov eax,1234h}__asm{call entry}__asm{pop esi}__asm{ret}}
__declspec(naked) static void originalWriter(const float*p){__asm{push ebp}__asm{mov ebp,[esp+8]}__asm{call writer}__asm{pop ebp}__asm{ret}}
int main(int argc,char**argv){FILE*f;long bytes;unsigned char*image,*code,*writeCode;unsigned i,j,k,m,n,fixes=0,writes=0,cases=0,finite=0,held=0;unsigned short saved,control,after;float candidate[3];uint64_t digest=1469598103934665603ull;
 const float points[][3]={{1,2,3},{-200,17,100},{0,0,0},{.25f,-.5f,1024},{1e-20f,-1e-20f,1e-37f},{16777216,16777215,-16777216},{FLT_MAX,FLT_MAX,FLT_MAX},{-FLT_MAX,FLT_MAX,-FLT_MAX}};
 const float origins[][3]={{0,0,0},{1,2,3},{16777215,2,-16777215},{-FLT_MAX,FLT_MAX,0}};
 const float axes[][9]={{1,0,0,0,1,0,0,0,1},{0,1,0,-1,0,0,0,0,1},{.3f,.4f,.5f,1.2f,-2.3f,.4f,-.2f,.7f,1.3f},{-0.f,0.f,-0.f,-0.f,-0.f,0.f,0.f,-0.f,-0.f},{0},{1e10f,-1e10f,1e10f,-1e10f,1e10f,-1e10f,1e10f,1e10f,1e10f}};
 assert(argc==2);f=fopen(argv[1],"rb");assert(f&&!fseek(f,0,SEEK_END));bytes=ftell(f);assert(bytes==21393408);rewind(f);image=malloc(bytes);assert(image&&fread(image,1,bytes,f)==(size_t)bytes&&!fclose(f));
 code=VirtualAlloc(NULL,0xad,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);writeCode=VirtualAlloc(NULL,0x4f,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);assert(code&&writeCode);
 memcpy(code,image+0x441d10-0x400000,0xad);memcpy(writeCode,image+0x441b01-0x400000,0x4e);writeCode[0x4e]=0xc3;entry=code;writer=writeCode;
 for(i=0;i+4<=0xad;i++){uint32_t*p=(uint32_t*)(code+i);void*target=NULL;if(*p>=0x8d4518&&*p<=0x8d4520&&(*p&3)==0)target=origin+(*p-0x8d4518)/4;else if(*p>=0x8d4524&&*p<=0x8d4544&&(*p&3)==0)target=basis+(*p-0x8d4524)/4;else if(*p==0x53338c)target=&positionCall;if(target){*p=(uint32_t)(uintptr_t)target;fixes++;}}
 for(i=0;i+4<=0x4e;i++){uint32_t*p=(uint32_t*)(writeCode+i);if(*p>=0x8d4524&&*p<=0x8d4544&&(*p&3)==0){*p=(uint32_t)(uintptr_t)(basis+(*p-0x8d4524)/4);writes++;}}
 assert(fixes==13&&writes==9&&code[0xa3]==0xe8);*(uint32_t*)(code+0xa4)=(uint32_t)(uintptr_t)ealLeaf-((uint32_t)(uintptr_t)code+0xa8);assert(FlushInstructionCache(GetCurrentProcess(),NULL,0));
 __asm{fnstcw saved}
 for(i=0;i<3;i++)for(j=0;j<4;j++)for(k=0;k<6;k++)for(m=0;m<8;m++)for(n=0;n<4;n++){
  control=(unsigned short)(0x7f|(i==1?0x200:i==2?0x300:0)|(j<<10));memcpy(origin,origins[n],12);originalWriter(axes[k]);assert(!memcmp(basis,axes[k],sizeof(basis)));positions=ealCalls=0;forwarded=NULL;
  __asm{fninit}__asm{fldcw control}
  original(points[m]);__asm{fnstcw after}assert(after==control&&positions==1&&ealCalls==1&&forwarded==points[m]);
  candidate[0]=123;candidate[1]=456;candidate[2]=789;
  if(C1NX_Finite(observed[0])&&C1NX_Finite(observed[1])&&C1NX_Finite(observed[2])){
   assert(C1NX_Project(points[m],origin,basis,candidate)&&!memcmp(candidate,observed,sizeof(candidate)));finite++;
   {unsigned z;for(z=0;z<3;z++){uint32_t bits;memcpy(&bits,observed+z,4);digest=(digest^bits)*1099511628211ull;}}
  }else{assert(!C1NX_Project(points[m],origin,basis,candidate)&&candidate[0]==123&&candidate[1]==456&&candidate[2]==789);held++;}
  __asm{fnstcw after}assert(after==control);cases++;
 }
 __asm{fninit}__asm{fldcw saved}
 VirtualFree(code,0,MEM_RELEASE);VirtualFree(writeCode,0,MEM_RELEASE);free(image);printf("PASS %u original native3D projection cases finite=%u held_nonfinite=%u digest=%016llx;9raw axis stores/12CW/setter/EAL world continuation\n",cases,finite,held,digest);return 0;
}
