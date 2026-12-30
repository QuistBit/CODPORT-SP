#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <mmsystem.h>
#include <assert.h>
#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>
/* Authored original-Cvar input records; actual44B Cvar producer was qualified
 * by E0197/E0199. No original code/assets are embedded here. */
typedef struct{unsigned char prefix[32];int integer;unsigned char tail[8];}cvar_t;
#include "original_bootstrap.inc"
typedef struct{int left,right;}portable_samplepair_t;
#include "actual_add_software.inc"
static unsigned char*mss;static unsigned waveCalls,engineCases,directCases,copyCases,copyChecks,wireChecks,depthDistinctions,expectedDepth,expectedChannels;static uint64_t digest=1469598103934665603ull;
static void protect_patch(void*p,void*target,unsigned char saved[5]){DWORD old,unused;int32_t displacement=(int32_t)((uintptr_t)target-(uintptr_t)p-5);memcpy(saved,p,5);assert(VirtualProtect(p,5,PAGE_EXECUTE_READWRITE,&old));((unsigned char*)p)[0]=0xe9;memcpy((unsigned char*)p+1,&displacement,4);assert(VirtualProtect(p,5,old,&unused)&&FlushInstructionCache(GetCurrentProcess(),p,5));}
static void restore(void*p,const unsigned char saved[5]){DWORD old,unused;assert(VirtualProtect(p,5,PAGE_EXECUTE_READWRITE,&old));memcpy(p,saved,5);assert(VirtualProtect(p,5,old,&unused)&&FlushInstructionCache(GetCurrentProcess(),p,5));}
/* Stop at the public wave-open boundary: no physical wave/DS device call. */
static int __stdcall wave_probe(void**out,void**wave,unsigned device,const WAVEFORMATEX*f){assert(out&&!wave&&device==UINT_MAX&&f);assert(f->wFormatTag==WAVE_FORMAT_PCM&&f->nSamplesPerSec==44100&&f->nChannels==expectedChannels&&f->wBitsPerSample==expectedDepth&&f->nBlockAlign==expectedChannels*(expectedDepth/8)&&f->nAvgBytesPerSec==44100*f->nBlockAlign);*out=NULL;waveCalls++;return 1;}
static void qualify_open(void){unsigned i,j,before;int bits[]={8,16,24},stereo[]={0,1,-1};void*(__stdcall*actual)(unsigned,unsigned,unsigned,unsigned)=(void*)GetProcAddress((HMODULE)mss,"_AIL_open_digital_driver@16");assert((unsigned char*)actual==mss+0x13550);openCall=actual;preferenceCall=(void*)GetProcAddress((HMODULE)mss,"_AIL_set_preference@8");assert(preferenceCall);originalBits.integer=16;originalStereo.integer=1;static cvar_t rate;rate.integer=44;originalRatePtr=&rate;
 for(i=0;i<3;i++)for(j=0;j<3;j++){originalBits.integer=bits[i];originalStereo.integer=stereo[j];expectedDepth=16;expectedChannels=stereo[j]?2:1;before=waveCalls;assert(!((int(__cdecl*)(void))originalCode)()&&!originalDriver&&waveCalls>before&&waveCalls-before<=2);printf("ENGINE request_bits=%d stereo=%d effective_WFX_bits=%u channels=%u intercepted_wave_calls=%u\n",bits[i],stereo[j],expectedDepth,expectedChannels,waveCalls-before);engineCases++;}
 {unsigned direct[]={1,2,8,16};for(i=0;i<4;i++)for(j=1;j<=2;j++){expectedDepth=direct[i]==8?8:16;expectedChannels=j;before=waveCalls;assert(!actual(44100,direct[i],j,0)&&waveCalls>before&&waveCalls-before<=2);printf("MSS direct_bits=%u effective_WFX_bits=%u channels=%u intercepted_wave_calls=%u\n",direct[i],expectedDepth,j,waveCalls-before);directCases++;}}
}
static void qualify_copy(void){int source[514],saved[514];unsigned char eight[1100],sixteen[1100],out[1100];portable_samplepair_t native[512];unsigned lengths[]={0,1,2,3,4,5,7,8,15,16,17,31,32,63,64,127,128,255,256,511},fmt,simd,k,n,i,align;unsigned cw;unsigned short control,after;uint32_t seed=0x5ca19b72;int32_t edge[]={INT_MIN,INT_MIN+1,-67110912,-67108865,-67108864,-67106817,-524289,-524288,-524287,-2049,-2048,-2047,-1,0,1,2047,2048,2049,524287,524288,524289,66584575,66584576,67108863,67108864,INT_MAX};void(__stdcall*copy)(const int*,unsigned,void*,unsigned,unsigned)=(void*)(mss+0x401da);
 for(i=0;i<514;i++){seed=seed*1664525u+1013904223u;memcpy(source+i,&seed,4);if(i<sizeof(edge)/sizeof(edge[0]))source[i]=edge[i];}memcpy(saved,source,sizeof(source));
 for(cw=0;cw<4;cw++){control=(unsigned short)(0x37f|(cw<<10));__asm{fninit}__asm{fldcw control}
 for(simd=0;simd<2;simd++)for(fmt=0;fmt<4;fmt++)for(align=0;align<2;align++)for(k=0;k<sizeof(lengths)/sizeof(lengths[0]);k++){
  const int*src=source+align;n=lengths[k];memset(eight,0x55,sizeof(eight));memset(sixteen,0x66,sizeof(sixteen));memset(out,0xa5,sizeof(out));copy(src,n*4,eight+3,fmt&2,simd);copy(src,n*4,sixteen+3,fmt|1,simd);copy(src,n*4,out+3,fmt,simd);__asm{fnstcw after}assert(after==control&&!memcmp(source,saved,sizeof(source)));
  for(i=0;i<3;i++)assert(out[i]==0xa5);for(i=3+n*((fmt&1)?2:1);i<sizeof(out);i++)assert(out[i]==0xa5);
  memset(native,0,sizeof(native));assert(SNV_AddSoftware(native,src,(int)(n/((fmt&2)?2:1)),(fmt&2)?2:1));
  for(i=0;i<n;i++){short value;unsigned byte;int physical;memcpy(&value,sixteen+3+i*2,2);byte=(unsigned char)((value>>8)^0x80);assert(eight[3+i]==byte);if(fmt&1){short got;memcpy(&got,out+3+i*2,2);assert(got==value);digest=(digest^(uint16_t)got)*1099511628211ull;}else{assert(out[3+i]==byte);digest=(digest^byte)*1099511628211ull;}copyChecks++;
   if(i<(n/((fmt&2)?2:1))*((fmt&2)?2:1)){int nativeQ8=(fmt&2)?((i&1)?native[i/2].right:native[i/2].left):native[i].left;assert(nativeQ8==(src[i]>>3));physical=nativeQ8>>8;if(physical<-32768)physical=-32768;if(physical>32767)physical=32767;assert(physical==value);wireChecks++;depthDistinctions+=physical!=((int)byte-128)*256;}
  }copyCases++;
 }}__asm{fninit}
}
static int work(int argc,char**argv){unsigned char saved[5];assert(argc==3);mss=(void*)LoadLibraryExA(argv[2],NULL,LOAD_WITH_ALTERED_SEARCH_PATH);assert(mss);*(unsigned short*)(mss+0x59294)=0;original_load(argv[1]);protect_patch(mss+0x13810,wave_probe,saved);qualify_open();restore(mss+0x13810,saved);qualify_copy();original_close();assert(FreeLibrary((HMODULE)mss));assert(engineCases==9&&directCases==8&&copyCases==1280&&depthDistinctions);printf("PASS BITS_CONTRACT engine_cases=%u direct_MSS_cases=%u intercepted_wave_calls=%u actual_device_calls=0 copy_cases=%u copy_scalars=%u current_native16_wire_checks=%u forced8_distinctions=%u digest=%016llx\n",engineCases,directCases,waveCalls,copyCases,copyChecks,wireChecks,depthDistinctions,digest);return 0;}
int main(int argc,char**argv){_set_abort_behavior(0,_WRITE_ABORT_MSG|_CALL_REPORTFAULT);SetErrorMode(SEM_NOGPFAULTERRORBOX);setvbuf(stdout,NULL,_IONBF,0);return work(argc,argv);}
