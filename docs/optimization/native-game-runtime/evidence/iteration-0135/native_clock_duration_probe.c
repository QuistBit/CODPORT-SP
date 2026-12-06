/* Authored driver: executes two hash-pinned original ENGINE instruction spans
 * from a local private capture, plus local MSS WAV_info on authored WAV data.
 * No original bytes/resources are compiled into or published with this file.
 * Counter callback and input records are authored leaves, not whole SND. */
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <assert.h>
static void(*clockBlock)(void),(*durationBlock)(void);
static uint32_t nativeFlag,nativeBase,nativeClock,nativeUnused,nativeUnsignedAdjust;
static float nativeFactor;static uintptr_t nativeCounter;
static uint32_t ticks[4];static unsigned tickIndex,tickCount;
static uint32_t __stdcall counter(void){assert(tickIndex<tickCount);return ticks[tickIndex++];}
static void*span(const unsigned char*image,unsigned a,unsigned b){unsigned char*p=VirtualAlloc(NULL,b-a+1,MEM_RESERVE|MEM_COMMIT,PAGE_EXECUTE_READWRITE);assert(p);memcpy(p,image+a-0x400000,b-a);p[b-a]=0xc3;assert(FlushInstructionCache(GetCurrentProcess(),p,b-a+1));return p;}
static void relocate(void*block,unsigned start,unsigned operand,uint32_t original,void*target){uint32_t*p=(uint32_t*)((unsigned char*)block+operand-start);assert(*p==original);*p=(uint32_t)(uintptr_t)target;}
static uint32_t clock_run(uint32_t*delta){uint32_t d;
 __asm{
  push ebx
  push esi
  push edi
  call clockBlock
  mov d,esi
  pop edi
  pop esi
  pop ebx
 }
 *delta=d;return nativeClock;
}
static int duration_run(uint32_t samples,int rate,float factor,unsigned short cw,uint32_t*bits){uint32_t info[16]={0},value;int result;info[6]=samples;nativeFactor=factor;
 __asm{
  fninit
  fldcw cw
  push ebx
  push esi
  push edi
  sub esp,80h
  lea ebx,info
  mov eax,rate
  mov [esp+18h],eax
  call durationBlock
  mov eax,[esp+18h]
  mov result,eax
  mov eax,[esp+14h]
  mov value,eax
  add esp,80h
  pop edi
  pop esi
  pop ebx
 }
 *bits=value;return result;
}
static void le16(unsigned char*p,unsigned v){p[0]=(unsigned char)v;p[1]=(unsigned char)(v>>8);}
static void le32(unsigned char*p,uint32_t v){p[0]=(unsigned char)v;p[1]=(unsigned char)(v>>8);p[2]=(unsigned char)(v>>16);p[3]=(unsigned char)(v>>24);}
typedef int(__stdcall*wavInfo_t)(const void*,void*);
int main(int argc,char**argv){FILE*f;long n;unsigned char*image;HMODULE mss;wavInfo_t wavInfo;unsigned short savedCW;uint32_t d,clock;unsigned i,j,k,infoCases=0,durationCases=0;uint64_t digest=1469598103934665603ull;
 assert(argc==3);setvbuf(stdout,NULL,_IONBF,0);__asm fnstcw savedCW
 f=fopen(argv[1],"rb");assert(f);assert(!fseek(f,0,SEEK_END));n=ftell(f);assert(n==21393408);rewind(f);image=malloc(n);assert(image);assert(fread(image,1,n,f)==(size_t)n);assert(!fclose(f));
 clockBlock=(void(__cdecl*)(void))span(image,0x4457c5,0x445807);durationBlock=(void(__cdecl*)(void))span(image,0x442b24,0x442b78);nativeCounter=(uintptr_t)counter;
 /* Relocate only the ten validated absolute data operands into authored
  * driver storage. Arithmetic/control-flow bytes remain original. */
 relocate((void*)clockBlock,0x4457c5,0x4457c6,0x13f9db0,&nativeFlag);
 relocate((void*)clockBlock,0x4457c5,0x4457ce,0x53331c,&nativeCounter);
 relocate((void*)clockBlock,0x4457c5,0x4457d7,0x15342a0,&nativeBase);
 relocate((void*)clockBlock,0x4457c5,0x4457dd,0x13f9db0,&nativeFlag);
 relocate((void*)clockBlock,0x4457c5,0x4457e9,0x15342a0,&nativeBase);
 relocate((void*)clockBlock,0x4457c5,0x4457ef,0x8d454c,&nativeClock);
 relocate((void*)clockBlock,0x4457c5,0x4457f5,0x14e440c,&nativeUnused);
 relocate((void*)clockBlock,0x4457c5,0x445803,0x8d454c,&nativeClock);
 nativeUnsignedAdjust=*(uint32_t*)(image+0x55b6a8-0x400000);assert(nativeUnsignedAdjust==0x4f800000u);
 relocate((void*)durationBlock,0x442b24,0x442b3b,0x55b6a8,&nativeUnsignedAdjust);
 relocate((void*)durationBlock,0x442b24,0x442b50,0x8d443c,&nativeFactor);
 assert(FlushInstructionCache(GetCurrentProcess(),NULL,0));
 nativeFlag=nativeBase=nativeClock=0;ticks[0]=1000;ticks[1]=1005;tickCount=2;tickIndex=0;clock=clock_run(&d);assert(clock==5&&d==5&&tickIndex==2&&nativeBase==1000);puts("CLOCK lazy_base=1000 now=5 delta=5 calls=2");
 ticks[0]=1015;tickCount=1;tickIndex=0;clock=clock_run(&d);assert(clock==15&&d==10&&tickIndex==1);puts("CLOCK retained_base=1000 now=15 delta=10 calls=1");
 nativeBase=0;nativeClock=0xfffffff0u;ticks[0]=0x10;tickIndex=0;clock=clock_run(&d);assert(clock==16&&d==32&&tickIndex==1);puts("CLOCK uint32_wrap now=16 delta=32 calls=1");
 mss=LoadLibraryA(argv[2]);assert(mss);wavInfo=(wavInfo_t)GetProcAddress(mss,"_AIL_WAV_info@8");assert(wavInfo);
 for(i=0;i<2;i++)for(j=0;j<2;j++)for(k=0;k<3;k++){
  const unsigned rates[3]={11025,22050,44100};unsigned width=i+1,channels=j+1,frames=137+k*101,bytes=frames*width*channels,size=44+bytes+(bytes&1);unsigned char*wave=calloc(1,size);uint32_t info[64]={0};assert(wave);
  memcpy(wave,"RIFF",4);le32(wave+4,size-8);memcpy(wave+8,"WAVEfmt ",8);le32(wave+16,16);le16(wave+20,1);le16(wave+22,channels);le32(wave+24,rates[k]);le32(wave+28,rates[k]*width*channels);le16(wave+32,width*channels);le16(wave+34,width*8);memcpy(wave+36,"data",4);le32(wave+40,bytes);
  assert(wavInfo(wave,info));assert(info[2]==bytes&&info[3]==rates[k]&&info[4]==width*8&&info[5]==channels&&info[6]==frames*channels&&info[7]==width*channels);
  printf("WAV bytes=%u rate=%u bits=%u channels=%u source_samples=%u block_align=%u frames=%u\n",info[2],info[3],info[4],info[5],info[6],info[7],info[6]/info[5]);++infoCases;free(wave);
 }assert(FreeLibrary(mss));
 {const uint32_t samples[]={1,1,5,22050,4294968,16777217,12345};const int rates[]={4000,2000,2000,44100,1000,44100,8000};const float factors[]={1,1,1,1,1,.75f,1.001f};const unsigned precisions[]={0,0x200,0x300};
  for(i=0;i<3;i++)for(j=0;j<4;j++)for(k=0;k<7;k++){
   unsigned short cw=(unsigned short)(0x7f|precisions[i]|(j<<10));uint32_t bits;int result=duration_run(samples[k],rates[k],factors[k],cw,&bits);
   digest^=bits;digest*=1099511628211ull;digest^=(uint32_t)result;digest*=1099511628211ull;++durationCases;
   printf("DURATION cw=%04x samples=%u rate=%d factor_case=%u float_bits=%08x int=%d\n",cw,samples[k],rates[k],k,bits,result);
   if(i==1&&j==0){if(k==0)assert(result==0&&bits==0x3e800000);if(k==1)assert(result==1&&bits==0x3f000000);if(k==2)assert(result==3&&bits==0x40200000);if(k==3)assert(result==500);if(k==4)assert(result==1);}
  }
 }
 __asm{
  fninit
  fldcw savedCW
 }
 assert(VirtualFree((void*)clockBlock,0,MEM_RELEASE));assert(VirtualFree((void*)durationBlock,0,MEM_RELEASE));free(image);
 printf("PASS 3 original clock groups, %u actual MSS WAV-info cases, %u original duration cases, digest=%016llx\n",infoCases,durationCases,(unsigned long long)digest);return 0;
}
