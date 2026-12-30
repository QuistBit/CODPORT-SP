/* Actual local MSS sample mixer -> registered builtin merge -> shared
 * software ring/DSP -> final PCM copy. Driver/allocation/time/PCM are
 * authored leaves; no original instructions or assets are embedded. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include "snd_local.h"
#include <limits.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include "snd_cod1_native_source.h"
#include "snd_cod1_native_2d.h"
#include "snd_cod1_native_levels.h"
static unsigned char *module,*driver,*sample;
static void *initEntry,*mixEntry,*beforeEntry,*processEntry;
static unsigned now;
static const char*trace="start";
static unsigned traceBlock;
static unsigned char *allocation;static unsigned allocationBytes;
static unsigned char*at(unsigned rva){return module+rva;}
static void u32(unsigned char*p,unsigned o,uint32_t v){memcpy(p+o,&v,4);}
static uint32_t rd(const unsigned char*p,unsigned o){uint32_t v;memcpy(&v,p+o,4);return v;}
static void flt(unsigned char*p,unsigned o,float v){memcpy(p+o,&v,4);}
static uint32_t __stdcall clock_leaf(void){return now;}
static void*__stdcall allocate_leaf(unsigned n){assert(!allocation&&n<16*1024*1024);allocation=VirtualAlloc(NULL,n+128,MEM_COMMIT|MEM_RESERVE,PAGE_READWRITE);assert(allocation);allocationBytes=n;memset(allocation,0xcd,64);memset(allocation+n+64,0xef,64);return allocation+64;}
static void __stdcall fill_leaf(void*p,unsigned n,unsigned value){assert(!value&&n<=PAINTBUFFER_SIZE*8);memset(p,0,n);}
static void guards(void){unsigned i;for(i=0;i<64;i++)assert(allocation[i]==0xcd&&allocation[64+allocationBytes+i]==0xef);}
static void patch(unsigned rva,void*target,unsigned char saved[5]){DWORD old,unused;unsigned char*p=at(rva);int32_t d=(int32_t)((uintptr_t)target-(uintptr_t)(p+5));memcpy(saved,p,5);assert(VirtualProtect(p,5,PAGE_EXECUTE_READWRITE,&old));p[0]=0xe9;memcpy(p+1,&d,4);assert(VirtualProtect(p,5,old,&unused));}
static void restore(unsigned rva,const unsigned char saved[5]){DWORD old,unused;assert(VirtualProtect(at(rva),5,PAGE_EXECUTE_READWRITE,&old));memcpy(at(rva),saved,5);assert(VirtualProtect(at(rva),5,old,&unused));}
__declspec(naked)static int original_init(void){__asm{push esi}__asm{mov esi,driver}__asm{call initEntry}__asm{pop esi}__asm{ret}}
__declspec(naked)static int original_mix(unsigned bytes,unsigned offset){__asm{mov eax,[esp+4]}__asm{mov ecx,[esp+8]}__asm{push esi}__asm{mov esi,sample}__asm{push ecx}__asm{push eax}__asm{call mixEntry}__asm{add esp,8}__asm{pop esi}__asm{ret}}
__declspec(naked)static void original_before(void){__asm{push edi}__asm{mov edi,driver}__asm{call beforeEntry}__asm{pop edi}__asm{ret}}
__declspec(naked)static void original_process(void){__asm{push esi}__asm{mov esi,driver}__asm{call processEntry}__asm{pop esi}__asm{ret}}
static uint64_t word(uint64_t h,uint32_t v){return(h^v)*1099511628211ull;}

static short sourcePCM[4096];
static void source_pattern(void){unsigned i;for(i=0;i<4096;i++)sourcePCM[i]=(short)((int)((i*331)%40000)-20000);}
static void*volumeEntry;
__declspec(naked)static void original_volume(float volume,float pan){__asm{push esi}__asm{mov esi,sample}__asm{mov eax,[esp+8]}__asm{mov ecx,[esp+12]}__asm{push ecx}__asm{push eax}__asm{call volumeEntry}__asm{pop esi}__asm{ret}}
static const float sourceVolumes[]={0,.01f,.25f,.5f,.8f,1,2,4};
static unsigned cases,mismatches,states;static unsigned char storage[sizeof(C1PCMOriginal)+sizeof(sourcePCM)];
static void compare_case(unsigned rate,unsigned output,unsigned bits,unsigned short control,unsigned frames,unsigned volume){
 unsigned char d[1024],s[0x2ac];int32_t out[544],candidate[512];C1PCMNativeCursor cursor={0};C1PCMOriginal*canonical=(void*)storage;unsigned block,i,bytes=4096*(bits/8);C1MSSSampleLevels levels;int left,right;
 __asm{fninit}__asm{fldcw control}
 source_pattern();if(bits==8)for(i=0;i<4096;i++)((unsigned char*)sourcePCM)[i]=(unsigned char)((i*91+(i%17)*3)&255);
 memset(storage,0,sizeof(storage));canonical->serial=1;canonical->source=(C1PCMSource){1,4096,44100,bits,1,bits/8,bytes};canonical->bytes=bytes;memcpy(canonical->data,sourcePCM,bytes);
 driver=d;sample=s;memset(d,0,sizeof(d));memset(s,0,sizeof(s));u32(d,0x14,output);u32(d,0x18,3);u32(d,0x20,2);u32(d,0x3c,frames*8);u32(d,0x40,(uint32_t)(uintptr_t)(out+16));u32(d,0x128,(uint32_t)(uintptr_t)fill_leaf);flt(d,0x10,1);assert(original_init());flt(d,0x108,1);
 u32(s,4,(uint32_t)(uintptr_t)d);u32(s,8,4);u32(s,0x0c,(uint32_t)(uintptr_t)sourcePCM);u32(s,0x14,bytes);u32(s,0x58,bits==16?1:0);u32(s,0x60,rate);u32(s,0x250,(uint32_t)(uintptr_t)at(0x40070));flt(s,0x78,1);original_volume(sourceVolumes[volume],.5f);assert(C1MSS_Levels(sourceVolumes[volume],&levels)&&C1MSS_Dry(&levels,&left,&right));
 for(block=0;block<4;block++){
  now=250+block*3;original_before();assert(original_mix(bytes-rd(s,0x1c),0)>=0);memset(candidate,0,sizeof(candidate));
  assert(C1PCMNativeMix(candidate,canonical,frames,&cursor,rate,output,0,left,right));
  for(i=0;i<frames*2;i++)if(candidate[i]!=out[16+i]){if(!mismatches)fprintf(stderr,"PCM rate=%u out=%u bits=%u cw=%x block=%u scalar=%u got=%d expected=%d\n",rate,output,bits,control,block,i,candidate[i],out[16+i]);mismatches++;}
  if(cursor.position*(bits/8)!=rd(s,0x1c)||cursor.fraction!=(rd(s,0x34)&65535)||(uint32_t)cursor.history!=rd(s,0x38)){fprintf(stderr,"STATE rate=%u out=%u bits=%u block=%u got=%u/%u/%d expected=%u/%u/%d\n",rate,output,bits,block,cursor.position*(bits/8),cursor.fraction,cursor.history,rd(s,0x1c),rd(s,0x34),rd(s,0x38));exit(81);}states++;
 }
 guards();assert(VirtualFree(allocation,0,MEM_RELEASE));allocation=NULL;cases++;
}
int main(int argc,char**argv){unsigned cw,o,r,b,f,v;unsigned short saved,control;unsigned rates[]={11025,22050,33075,44100,12345,22051},outputs[]={22050,44100},frames[]={1,3,64,127,256};unsigned char clockBytes[5],allocBytes[5];
 assert(argc==2);module=(void*)LoadLibraryExA(argv[1],NULL,LOAD_WITH_ALTERED_SEARCH_PATH);assert(module);initEntry=at(0x2aa70);mixEntry=at(0x2bd40);beforeEntry=at(0x2bcc0);processEntry=at(0x2b040);volumeEntry=at(0x2a930);
 patch(0x12150,clock_leaf,clockBytes);patch(0x128d0,allocate_leaf,allocBytes);*(unsigned short*)at(0x59294)=0;*(unsigned short*)at(0x5929c)=0;*(int*)at(0x56618)=1000;*(int*)at(0x56610)=131;*(int*)at(0x5668c)=1;assert(FlushInstructionCache(GetCurrentProcess(),NULL,0));__asm{fnstcw saved}
 for(cw=0;cw<12;cw++)for(o=0;o<2;o++)for(r=0;r<6;r++)for(b=0;b<2;b++)for(f=0;f<5;f++)for(v=0;v<8;v++){control=(unsigned short)(0x7f|(cw/4==1?0x200:cw/4==2?0x300:0)|((cw%4)<<10));compare_case(rates[r],outputs[o],b?16:8,control,frames[f],v);}
 __asm{fninit}__asm{fldcw saved}restore(0x12150,clockBytes);restore(0x128d0,allocBytes);assert(FreeLibrary((HMODULE)module));assert(!mismatches);printf("PASS NATIVE_DRY original_compare=%u cases/12CW scalar_mismatch=%u states=%u bits8/16 tolerance131/filter1; actual source/gain Q11 dry kernel, shared wet DSP not accepted\n",cases,mismatches,states);return 0;}
