/* Original closed native numeric handler, authored GetFloat/PushFloat and
 * explicit PC53/nearest. No original payload or genuine GAME authority. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <xmmintrin.h>
#include "gsc_r232_random_range_payload.inc"
#include "random_range_original_build.h"
#define CHECK(x) do{if(!(x)){fprintf(stderr,"range oracle line%d: %s\n",__LINE__,#x);goto done;}}while(0)
static uint32_t arguments[2],result;static unsigned reads,pushes;static int order;
static float __cdecl getter(unsigned index){float x;if(index!=reads||index>1)order=0;reads++;memcpy(&x,&arguments[index<2?index:0],4);return x;}
static void __cdecl publish(float x){pushes++;memcpy(&result,&x,4);}
static uint64_t hash_bytes(const void*p,size_t n){const unsigned char*b=p;uint64_t h=UINT64_C(14695981039346656037);while(n--)h=(h^*b++)*UINT64_C(1099511628211);return h;}
int main(int argc,char**argv){FILE*f=NULL;unsigned char*raw=NULL,*mapped=NULL,*before=NULL;long bytes;unsigned i,j,calls=0;uint32_t seed=0x9e3779b9u,expected,*rng,*api;uint32_t oldRng,oldGet,oldPush;int modified=0,ok=0;DWORD old;uint64_t digest=0;
 static const uint32_t seeds[]={0,1,7,0x12345678,0x80000000u,0xffffffffu,0x123u,0x77777777u};
 static const uint32_t pairs[][2]={{0,0x3f800000},{0xbf800000,0x3f800000},{0x3e4ccccd,0x3f4ccccd},{0xcb800000,0x4b800000},{0x80000000u,1},{0x80000001u,0},{1,2},{0xc4004000,0x44004000}};
 CHECK(argc==2);f=fopen(argv[1],"rb");CHECK(f&&!fseek(f,0,SEEK_END)&&(bytes=ftell(f))==ORIGINAL_GAME_BYTES&&!fseek(f,0,SEEK_SET));raw=malloc((size_t)bytes);CHECK(raw&&fread(raw,1,(size_t)bytes,f)==(size_t)bytes);{int closed=fclose(f);f=NULL;CHECK(closed==0);}CHECK(hash_bytes(raw,(size_t)bytes)==ORIGINAL_GAME_FNV);
 {IMAGE_DOS_HEADER*dos=(IMAGE_DOS_HEADER*)raw;IMAGE_NT_HEADERS32*nt=(IMAGE_NT_HEADERS32*)(raw+dos->e_lfanew);IMAGE_SECTION_HEADER*s=IMAGE_FIRST_SECTION(nt);CHECK(nt->OptionalHeader.ImageBase==0x20000000u&&nt->OptionalHeader.SizeOfImage==0x2ec000u);
 mapped=VirtualAlloc((void*)0x20000000u,nt->OptionalHeader.SizeOfImage,MEM_RESERVE|MEM_COMMIT,PAGE_READWRITE);CHECK(mapped==(void*)0x20000000u);memcpy(mapped,raw,nt->OptionalHeader.SizeOfHeaders);
 for(i=0;i<nt->FileHeader.NumberOfSections;i++){CHECK((size_t)s[i].PointerToRawData+s[i].SizeOfRawData<=(size_t)bytes);memcpy(mapped+s[i].VirtualAddress,raw+s[i].PointerToRawData,s[i].SizeOfRawData);}
 before=malloc(nt->OptionalHeader.SizeOfImage);CHECK(before);memcpy(before,mapped,nt->OptionalHeader.SizeOfImage);CHECK(VirtualProtect(mapped,nt->OptionalHeader.SizeOfImage,PAGE_READONLY,&old));
 CHECK(VirtualProtect(mapped+0x34000,0x1000,PAGE_EXECUTE_READ,&old));CHECK(VirtualProtect(mapped+0xa6000,0x1000,PAGE_READWRITE,&old));CHECK(VirtualProtect(mapped+0xe9000,0x1000,PAGE_READWRITE,&old));CHECK(FlushInstructionCache(GetCurrentProcess(),mapped+0x34b50,0xae));}
 rng=(uint32_t*)(mapped+0xa6330);api=(uint32_t*)(mapped+0xe9938);oldRng=*rng;oldGet=api[4];oldPush=api[18];api[4]=(uint32_t)(uintptr_t)getter;api[18]=(uint32_t)(uintptr_t)publish;modified=1;
 for(i=0;i<520;i++)for(j=0;j<8;j++){
  void*handler=mapped+0x34b50;unsigned char saved[108];unsigned short after,cw=0x027f;unsigned mx=_mm_getcsr();uint32_t next=seeds[j]*214013u+2531011u;
  if(i<8){arguments[0]=pairs[i][0];arguments[1]=pairs[i][1];}else{uint32_t a,b;seed=seed*1664525u+1013904223u;a=seed&0x4b7fffffu;seed=seed*1664525u+1013904223u;b=seed&0x4b7fffffu;arguments[0]=a|0x80000000u;arguments[1]=b;}
  CHECK(r232_range_project(arguments[0],arguments[1],next>>17,&expected));*rng=seeds[j];reads=pushes=0;order=1;
  __asm fnsave saved
  __asm fldcw cw
  __asm call handler
  __asm fnstcw after
  __asm frstor saved
  CHECK(after==cw&&_mm_getcsr()==mx&&*rng==next&&reads==2&&order&&pushes==1&&result==expected);digest=digest*UINT64_C(1099511628211)^result;calls++;
 }
 api[4]=oldGet;api[18]=oldPush;*rng=oldRng;modified=0;CHECK(!memcmp(mapped,before,0x2ec000));printf("RANGE_ORACLE passed calls=%u digest=%llu PC=53 RC=nearest actual_handler_rng=true authored_GetFloat_push=true\n",calls,(unsigned long long)digest);ok=1;
done:if(modified){api[4]=oldGet;api[18]=oldPush;*rng=oldRng;}if(f)fclose(f);if(mapped)VirtualFree(mapped,0,MEM_RELEASE);free(before);free(raw);return ok?0:1;
}
