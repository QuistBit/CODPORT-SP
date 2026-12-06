#define main UnusedOriginalClockMain
#include "../iteration-0135/native_clock_duration_probe.c"
#undef main
#include "snd_cod1_native_fresh_math.h"
static void*rate2D,*rate3D;
static int originalRate(unsigned spatial,uint32_t sourceRateInput,float pitchInput,float scaleInput,unsigned short control){uint32_t info[16]={0};int result;void*block=spatial?rate3D:rate2D;info[3]=sourceRateInput;nativeFactor=scaleInput;
 __asm{
  fninit
  fldcw control
  push ebx
  push esi
  push edi
  sub esp,100h
  lea ebx,info
  mov eax,sourceRateInput
  mov edx,pitchInput
  mov [esp+38h],edx
  mov [esp+50h],edx
  call block
  cmp spatial,0
  jne fresh3D
  mov eax,[esp+14h]
  jmp freshRateDone
fresh3D:
  mov eax,[esp+18h]
freshRateDone:
  mov result,eax
  add esp,100h
  pop edi
  pop esi
  pop ebx
 }
 return result;
}
int main(int argc,char**argv){FILE*f;unsigned char*image;long n;HMODULE mss;typedef void(__stdcall*position_t)(void*,int*,int*);position_t position;unsigned i,j,k,spatial,cases=0;uint64_t digest=1469598103934665603ull;unsigned short saved;
 assert(argc==3);f=fopen(argv[1],"rb");assert(f&&!fseek(f,0,SEEK_END));n=ftell(f);assert(n==21393408);rewind(f);image=malloc(n);assert(image&&fread(image,1,n,f)==(size_t)n&&!fclose(f));nativeUnsignedAdjust=0x4f800000u;
 rate2D=span(image,0x4427c5,0x4427ff);relocate(rate2D,0x4427c5,0x4427d1,0x55b6a8,&nativeUnsignedAdjust);relocate(rate2D,0x4427c5,0x4427d7,0x8d443c,&nativeFactor);
 rate3D=span(image,0x442aa7,0x442ae1);relocate(rate3D,0x442aa7,0x442ac9,0x8d443c,&nativeFactor);
 durationBlock=(void(__cdecl*)(void))span(image,0x442b24,0x442b78);relocate((void*)durationBlock,0x442b24,0x442b3b,0x55b6a8,&nativeUnsignedAdjust);relocate((void*)durationBlock,0x442b24,0x442b50,0x8d443c,&nativeFactor);assert(FlushInstructionCache(GetCurrentProcess(),NULL,0));
 mss=LoadLibraryA(argv[2]);assert(mss);position=(position_t)GetProcAddress(mss,"_AIL_sample_ms_position@12");assert(position);
 __asm{fnstcw saved}
 for(i=0;i<3;i++)for(j=0;j<4;j++)for(k=0;k<7;k++)for(spatial=0;spatial<2;spatial++){
  const uint32_t samples[]={1,5,22050,4294968,137,12345,1000},rates[]={2000,2000,44100,1000,16777217,8000,44100};const float scales[]={1,1,1,1,.75f,1.001f,2},pitches[]={1,1,1,1,1.001f,.5f,1.5f};
  unsigned short control=(unsigned short)(0x7f|(i==1?0x200:i==2?0x300:0)|(j<<10));C1PCMSource source={1,samples[k],rates[k],k&1?8:16,1,k&1?1:2,samples[k]*(k&1?1:2)};C1NFMath m;int rate,total;uint32_t bits;uint32_t sample[256]={0};
  rate=originalRate(spatial,source.rate,pitches[k],scales[k],control);assert(rate>0);assert(C1NF_Derive(&source,spatial,0,scales[k],pitches[k],0xfffffff0u,7,0,&m)&&m.rate==rate&&m.offset==7);
  if(spatial)total=duration_run(source.samples,rate,scales[k],control,&bits);
  else{sample[0x58/4]=source.bits==8?0:1;sample[0x60/4]=rate;sample[0x14/4]=source.data_bytes;total=-1;position(sample,&total,NULL);}
  assert(m.duration==(uint32_t)total&&m.stamp==0xfffffff0u-7+(uint32_t)total);digest^=m.duration;digest*=1099511628211ull;digest^=(uint32_t)m.rate;digest*=1099511628211ull;++cases;
 }
 __asm{fninit}
 __asm{fldcw saved}
 assert(FreeLibrary(mss)&&VirtualFree(rate2D,0,MEM_RELEASE)&&VirtualFree(rate3D,0,MEM_RELEASE)&&VirtualFree((void*)durationBlock,0,MEM_RELEASE));free(image);printf("PASS %u candidate fresh rate/duration comparisons against original ENGINE/MSS, digest=%016llx\n",cases,(unsigned long long)digest);return 0;
}
