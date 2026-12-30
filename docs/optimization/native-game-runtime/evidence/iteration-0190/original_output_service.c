/* New outer digital service/quantum boundary. Original code is loaded only
 * from a privately installed checksum-pinned DLL; inputs/device are authored. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "snd_cod1_source_pcm.h"
#include "snd_cod1_native_source.h"
#include "snd_cod1_software_core.h"
static unsigned char*mss,*driver;static void*initEntry,*serviceEntry;
static unsigned char state[1024],sample[0x2ac],*allocation;static unsigned allocationBytes,clockNow,copyCalls,fillCalls,wetFills,buildBytes;
static int build[1024],copied[1024];static short source[4096],pcm[1024];
static unsigned totalCases,differingCases,scalarDiff,phaseDiff,copyBytes,sourceStopped;static uint64_t digest=1469598103934665603ull;static unsigned scalarChecks,phaseChecks;
static void u32(unsigned char*p,unsigned o,uint32_t v){memcpy(p+o,&v,4);}static uint32_t rd(const unsigned char*p,unsigned o){uint32_t v;memcpy(&v,p+o,4);return v;}
static void flt(unsigned char*p,unsigned o,float v){memcpy(p+o,&v,4);}static float rf(const unsigned char*p,unsigned o){float v;memcpy(&v,p+o,4);return v;}
static unsigned __stdcall clock_leaf(void){return clockNow;}
static void*__stdcall allocate_leaf(unsigned n){assert(!allocation&&n<16*1024*1024);allocation=VirtualAlloc(NULL,n+128,MEM_COMMIT|MEM_RESERVE,PAGE_READWRITE);assert(allocation);allocationBytes=n;memset(allocation,0xa5,64);memset(allocation+64+n,0x5a,64);return allocation+64;}
static void __stdcall fill_leaf(void*p,unsigned n,unsigned value){assert(!value);if(p==build){assert(n==buildBytes);fillCalls++;}else{assert((unsigned char*)p>=allocation+64&&(unsigned char*)p+n<=allocation+64+allocationBytes&&n==buildBytes/2);wetFills++;}memset(p,0,n);}
static void __stdcall copy_leaf(const int*p,unsigned n,short*out,unsigned format,unsigned simd){void(__stdcall*real)(const int*,unsigned,short*,unsigned,unsigned)=(void*)(mss+0x401da);assert(p==build&&n==buildBytes&&out==pcm&&format==3&&!simd);copyCalls++;copyBytes=n;memcpy(copied,p,n);real(p,n,out,format,simd);}
static void patch(unsigned rva,void*target,unsigned char saved[5]){DWORD old,unused;unsigned char*p=mss+rva;int32_t d=(int32_t)((uintptr_t)target-(uintptr_t)(p+5));memcpy(saved,p,5);assert(VirtualProtect(p,5,PAGE_EXECUTE_READWRITE,&old));p[0]=0xe9;memcpy(p+1,&d,4);assert(VirtualProtect(p,5,old,&unused));}
static void unpatch(unsigned rva,unsigned char saved[5]){DWORD old,unused;assert(VirtualProtect(mss+rva,5,PAGE_EXECUTE_READWRITE,&old));memcpy(mss+rva,saved,5);assert(VirtualProtect(mss+rva,5,old,&unused));}
__declspec(naked)static int original_init(void){__asm{push esi}__asm{mov esi,driver}__asm{call initEntry}__asm{pop esi}__asm{ret}}
__declspec(naked)static void original_service(void){__asm{mov eax,driver}__asm{push offset pcm}__asm{call serviceEntry}__asm{add esp,4}__asm{ret}}
static void run(unsigned output,unsigned input,unsigned frames,unsigned length,unsigned room,unsigned short control,int silence,unsigned bits){
 C1SWCore core;C1SWRoom params;C1PCMOriginal*canonical;C1PCMNativeCursor cursor={0};unsigned i,block,caseDiff=0,calls=0,stopped=0;void(__stdcall*masterRoom)(void*,int)=(void*)GetProcAddress((HMODULE)mss,"_AIL_set_digital_master_room_type@8");void(__stdcall*sampleReverb)(void*,float,float)=(void*)GetProcAddress((HMODULE)mss,"_AIL_set_sample_reverb_levels@12");
 __asm{fninit}__asm{fldcw control}
 memset(state,0,sizeof(state));memset(sample,0,sizeof(sample));driver=state;clockNow=250;buildBytes=frames*8;u32(driver,0x14,output);u32(driver,0x18,3);u32(driver,0x20,2);u32(driver,0x3c,buildBytes);u32(driver,0x40,(uint32_t)(uintptr_t)build);u32(driver,0x128,(uint32_t)(uintptr_t)fill_leaf);u32(driver,0x268,(uint32_t)(uintptr_t)copy_leaf);flt(driver,0x10,1);assert(original_init());assert(C1SW_Init(&core,output,frames));
 assert(rd(driver,0x340)==frames*4&&rd(driver,0x344)==core.ring*4);memcpy(&params,mss+0x55838+room*16,16);assert(masterRoom&&sampleReverb);masterRoom(driver,room);C1SW_Room(&core,&params,room,clockNow);
 for(i=0;i<4096;i++)source[i]=(short)((int)(i*331%40000)-20000);canonical=calloc(1,sizeof(*canonical)+length*(bits/8));assert(canonical);canonical->serial=1;canonical->source=(C1PCMSource){1,length,input,bits,1,bits/8,length*(bits/8)};canonical->bytes=length*(bits/8);memcpy(canonical->data,source,length*(bits/8));
 u32(sample,4,(uint32_t)(uintptr_t)driver);u32(sample,8,4);u32(sample,0xc,(uint32_t)(uintptr_t)source);u32(sample,0x14,length*(bits/8));u32(sample,0x4c,1);u32(sample,0xb0,1);u32(sample,0x58,bits==16?1:0);u32(sample,0x60,input);u32(sample,0x250,(uint32_t)(uintptr_t)(mss+0x40070));flt(sample,0x64,1);flt(sample,0x6c,1);flt(sample,0x70,1);sampleReverb(sample,1,.5f);u32(driver,0x34,(uint32_t)(uintptr_t)sample);u32(driver,0x38,1);
 for(block=0;block<32;block++){
  int native[1024]={0},wet[512]={0};C1PCMNativeCursor w=cursor;unsigned beforeCopy=copyCalls,beforeFill=fillCalls;int coefficient=(int)(params.wet*1024),level=silence&&(block==1||block==2)?0:2048;flt(sample,0x6c,(float)level/2048);flt(sample,0x70,(float)level/2048);
  C1SW_Before(&core,clockNow,frames);if(rd(sample,8)==4&&cursor.position<length){
#ifdef CONTROL
   if(core.active&&coefficient){assert(C1PCMNativeWetMix(wet,canonical,frames,&w,input,output,0,coefficient));C1SW_Send(&core,wet,frames,clockNow);}assert(C1PCMNativeMix(native,canonical,frames,&cursor,input,output,0,level,level));
#else
   assert(C1PCMNativeService(native,core.active&&coefficient?wet:NULL,canonical,frames,&cursor,input,output,0,level,level,coefficient));if(core.active&&coefficient)C1SW_Send(&core,wet,frames,clockNow);
#endif
  }
  memset(pcm,0x77,sizeof(pcm));original_service();calls++;assert(copyCalls==beforeCopy+1&&fillCalls==beforeFill+1&&copyBytes==buildBytes&&rd(driver,0x3c)==buildBytes&&rd(driver,0x340)==frames*4);
  C1SW_Process(&core,native,frames);
  for(i=0;i<frames*2;i++){digest=(digest^(uint16_t)pcm[i])*1099511628211ull;scalarChecks++;if(native[i]!=copied[i]){scalarDiff++;caseDiff++;if(caseDiff==1)printf("DIFF output=%u input=%u frames=%u length=%u room=%u cw=%04x block=%u scalar=%u native=%d original=%d\n",output,input,frames,length,room,control,block,i,native[i],copied[i]);}}
  phaseChecks++;if(cursor.position!=rd(sample,0x1c)/(bits/8)||cursor.fraction!=(rd(sample,0x34)&65535)||cursor.history!=(int32_t)rd(sample,0x38)){phaseDiff++;if(!caseDiff){printf("PHASE input=%u out=%u frames=%u length=%u silence=%d block=%u native=%u/%u/%d original=%u/%u/%d\n",input,output,frames,length,silence,block,cursor.position,cursor.fraction,cursor.history,rd(sample,0x1c)/(bits/8),rd(sample,0x34)&65535,(int32_t)rd(sample,0x38));caseDiff++;}}
  if(rd(sample,8)==2)stopped=1;clockNow+=frames*1000/output+1;
 }
 assert(calls==32);if(stopped)sourceStopped++;for(i=0;i<64;i++)assert(allocation[i]==0xa5&&allocation[64+allocationBytes+i]==0x5a);free(core.data);free(canonical);assert(VirtualFree(allocation,0,MEM_RELEASE));allocation=NULL;totalCases++;differingCases+=caseDiff!=0;
}
static int work(int argc,char**argv){unsigned char clockBytes[5],allocBytes[5];unsigned cw;unsigned short saved,control;assert(argc==2);mss=(void*)LoadLibraryExA(argv[1],NULL,LOAD_WITH_ALTERED_SEARCH_PATH);assert(mss);initEntry=mss+0x2aa70;serviceEntry=mss+0x2df90;assert(!rd(mss,0x592fc)&&rd(mss,0x56618)==500&&rd(mss,0x56610)==131&&rd(mss,0x5668c)==1);*(unsigned short*)(mss+0x59294)=0;patch(0x12150,clock_leaf,clockBytes);patch(0x128d0,allocate_leaf,allocBytes);__asm{fnstcw saved}
 for(cw=0;cw<12;cw++){control=(unsigned short)(0x7f|(cw/4==1?0x200:cw/4==2?0x300:0)|((cw%4)<<10));run(22050,22050,64,4096,0,control,0,16);run(22050,12345,64,4096,0,control,0,16);run(22050,12345,127,4096,22,control,0,16);run(44100,22050,256,5,22,control,0,16);run(22050,12345,127,4096,22,control,1,16);run(22050,44100,127,5,22,control,0,16);run(22050,12345,64,4096,22,control,1,8);run(22050,44100,127,5,22,control,0,8);}
 __asm{fninit}__asm{fldcw saved}unpatch(0x12150,clockBytes);unpatch(0x128d0,allocBytes);assert(FreeLibrary((HMODULE)mss));printf("PASS OUTER_SERVICE cases=%u different_cases=%u source_or_DSP_scalar_differences=%u phase_differences=%u stopped=%u copies=%u\n",totalCases,differingCases,scalarDiff,phaseDiff,sourceStopped,copyCalls);printf("checks=%u phase_checks=%u PCM_digest=%016llx\n",scalarChecks,phaseChecks,digest);return 0;}
static int exception(EXCEPTION_POINTERS*p){fprintf(stderr,"EXCEPTION EIP=%08lx code=%08lx op=%lu address=%08lx\n",p->ContextRecord->Eip,p->ExceptionRecord->ExceptionCode,(unsigned long)p->ExceptionRecord->ExceptionInformation[0],(unsigned long)p->ExceptionRecord->ExceptionInformation[1]);return EXCEPTION_EXECUTE_HANDLER;}
int main(int argc,char**argv){_set_abort_behavior(0,_WRITE_ABORT_MSG|_CALL_REPORTFAULT);SetErrorMode(SEM_NOGPFAULTERRORBOX);setvbuf(stdout,NULL,_IONBF,0);__try{return work(argc,argv);}__except(exception(GetExceptionInformation())){return 99;}}
