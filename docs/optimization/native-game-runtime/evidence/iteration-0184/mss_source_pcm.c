/* Actual local MSS sample mixer -> registered builtin merge -> shared
 * software ring/DSP -> final PCM copy. Driver/allocation/time/PCM are
 * authored leaves; no original instructions or assets are embedded. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include "snd_local.h"
#include "snd_cod1_alias.h"
#include "snd_cod1_pcm_cursor.inc"
#include <limits.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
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

static sndBuffer chunks[4],cachePool[8];static unsigned cacheUsed;static short sourcePCM[4*SND_CHUNK_SIZE];
dma_t dma;
sndBuffer*SND_malloc(void){assert(cacheUsed<8);memset(cachePool+cacheUsed,0,sizeof(*cachePool));return cachePool+cacheUsed++;}
short LittleShort(short value){return value;}
#include "actual_resample.inc"
static uint64_t cacheDigest[2],cachePaintDigest[2];static unsigned totalCompared,totalDifferences,unitCases,unitMismatches,wetOutputCases,tailCases,ratioCases;
static uint64_t totalDigest=1469598103934665603ull,phaseDigest=1469598103934665603ull;
static void source_pattern(unsigned variant){unsigned i;for(i=0;i<4*SND_CHUNK_SIZE;i++){
 int value=(int)((i*331)%40000)-20000;if(variant&&i%2)value+=1234;
 sourcePCM[i]=(short)value;chunks[i/SND_CHUNK_SIZE].sndChunk[i%SND_CHUNK_SIZE]=sourcePCM[i];
 }for(i=0;i<3;i++)chunks[i].next=chunks+i+1;
}
static void cache_case(unsigned variant){sfx_t cached={0};sndBuffer*part;unsigned i=0;uint64_t hash=1469598103934665603ull,paintHash=hash;portable_samplepair_t painted[128];double cursor=0;
 source_pattern(variant);dma.speed=22050;cacheUsed=0;cached.soundLength=4*SND_CHUNK_SIZE;
 ResampleSfx(&cached,44100,2,(byte*)sourcePCM,qfalse);assert(cached.soundLength==2*SND_CHUNK_SIZE&&cacheUsed==2);
 for(part=cached.soundData;part;part=part->next){unsigned k;for(k=0;k<SND_CHUNK_SIZE;k++)hash=word(hash,(uint16_t)part->sndChunk[k]);i+=SND_CHUNK_SIZE;}assert(i==(unsigned)cached.soundLength);
 memset(painted,0,sizeof(painted));assert(S_Cod1PaintCursor(painted,&cached,128,&cursor,.5,0,65536,65536)&&cursor==64);
 for(i=0;i<128;i++){paintHash=word(paintHash,(uint32_t)painted[i].left);paintHash=word(paintHash,(uint32_t)painted[i].right);}
 cacheDigest[variant]=hash;cachePaintDigest[variant]=paintHash;
}
static uint64_t source_case(unsigned rate,unsigned outputRate,unsigned filtered,unsigned short control,unsigned variant,int compare){
 unsigned char d[1024],s[0x2ac];int32_t out[2*64+32],dry[128];short finalPCM[2*64+32];portable_samplepair_t port[64];sfx_t sfx={0};
 unsigned i,block,steps=outputRate*3/64+1,wetChanged=0;double cursor=0;uint64_t digest=1469598103934665603ull;
 void(__stdcall*setRoom)(void*,int)=(void*)at(0x15930);void(__stdcall*copy)(const int32_t*,unsigned,short*,unsigned,unsigned)=(void*)at(0x401da);
 __asm{fninit}__asm{fldcw control}
 source_pattern(variant);sfx.soundData=chunks;sfx.soundLength=4*SND_CHUNK_SIZE;
 *(int*)at(0x5668c)=filtered;driver=d;sample=s;memset(d,0,sizeof(d));memset(s,0,sizeof(s));
 u32(d,0x14,outputRate);u32(d,0x18,3);u32(d,0x20,2);u32(d,0x3c,64*8);u32(d,0x40,(uint32_t)(uintptr_t)(out+16));u32(d,0x128,(uint32_t)(uintptr_t)fill_leaf);flt(d,0x10,1);assert(original_init());flt(d,0x104,1);now=250;setRoom(d,22);
 u32(s,4,(uint32_t)(uintptr_t)d);u32(s,8,4);u32(s,0x0c,(uint32_t)(uintptr_t)sourcePCM);u32(s,0x14,sizeof(sourcePCM));u32(s,0x58,1);u32(s,0x60,rate);u32(s,0x250,(uint32_t)(uintptr_t)at(0x40070));flt(s,0x64,1);flt(s,0x6c,1);flt(s,0x70,1);flt(s,0x74,1);flt(s,0x78,1);
 for(block=0;block<steps;block++){
  unsigned active,consumed=rd(s,0x1c),remaining;int result;assert(consumed<=sizeof(sourcePCM));remaining=sizeof(sourcePCM)-consumed;traceBlock=block;
  now=250+(unsigned)((uint64_t)block*64*1000/outputRate);for(i=0;i<160;i++)out[i]=0x123456;trace="before";original_before();trace="mix";
  /* The real outer driver chooses ready source buffers. This observer
   * authors that boundary and does not infer EOF/status/loop callbacks. */
  result=remaining?original_mix(remaining,0):0;trace="after-mix";assert(result>=0&&result<=64*8);memcpy(dry,out+16,sizeof(dry));
  if(compare&&block<4){unsigned differences=0;
   memset(port,0,sizeof(port));assert(S_Cod1PaintCursor(port,&sfx,64,&cursor,(double)rate/outputRate,0,65536,65536));
   for(i=0;i<64;i++){if(port[i].left!=(dry[2*i]>>3))differences++;if(port[i].right!=(dry[2*i+1]>>3))differences++;}
   totalCompared+=128;totalDifferences+=differences;if(rate==outputRate){unitCases++;unitMismatches+=differences;}
   phaseDigest=word(phaseDigest,rd(s,0x1c));phaseDigest=word(phaseDigest,rd(s,0x34));phaseDigest=word(phaseDigest,rd(s,0x38));phaseDigest=word(phaseDigest,rd(s,0x3c));
  }
  active=rd(d,0x348);if(active)original_process();for(i=0;i<16;i++)assert(out[i]==0x123456&&out[16+128+i]==0x123456);guards();
  for(i=0;i<160;i++)finalPCM[i]=0x1234;trace="copy";copy(out+16,64*8,finalPCM+16,1,0);trace="after-copy";
  for(i=0;i<16;i++)assert(finalPCM[i]==0x1234&&finalPCM[16+128+i]==0x1234);
  for(i=0;i<128;i++){int v=out[16+i]>>11;if(v>32767)v=32767;if(v< -32768)v=-32768;assert(finalPCM[16+i]==v);if(active&&out[16+i]!=dry[i])wetChanged++;digest=word(digest,(uint16_t)finalPCM[16+i]);}
 }
 assert(wetChanged&&!rd(d,0x348)&&rd(s,0x1c)==sizeof(sourcePCM));wetOutputCases++;tailCases++;
 {unsigned short after;__asm{fnstcw after}assert(after==control);}guards();assert(VirtualFree(allocation,0,MEM_RELEASE));allocation=NULL;ratioCases++;return digest;
}
static int exception(EXCEPTION_POINTERS*p){fprintf(stderr,"EXCEPTION stage=%s block=%u EIP=%08lx code=%08lx op=%lu address=%08lx\n",trace,traceBlock,p->ContextRecord->Eip,p->ExceptionRecord->ExceptionCode,(unsigned long)p->ExceptionRecord->ExceptionInformation[0],(unsigned long)p->ExceptionRecord->ExceptionInformation[1]);return EXCEPTION_EXECUTE_HANDLER;}
static int work(int argc,char**argv){unsigned char savedClock[5],savedAlloc[5];unsigned cw,rate,output,filtered;unsigned short saved,control;const unsigned rates[]={11025,22050,33075,44100,12345,22051},outputs[]={22050,44100};uint64_t originalPair[2];
 assert(argc==2);cache_case(0);cache_case(1);assert(cacheDigest[0]==cacheDigest[1]&&cachePaintDigest[0]==cachePaintDigest[1]);
 if(!strcmp(argv[1],"--cache-only")){printf("PASS actual ResampleSfx coalescence caches=%016llx paints=%016llx source44100->DMA22050/pitch.5; original bytes differ on every odd sample\n",cacheDigest[0],cachePaintDigest[0]);return 0;}
 module=(void*)LoadLibraryExA(argv[1],NULL,LOAD_WITH_ALTERED_SEARCH_PATH);assert(module);initEntry=at(0x2aa70);mixEntry=at(0x2bd40);beforeEntry=at(0x2bcc0);processEntry=at(0x2b040);
 patch(0x12150,clock_leaf,savedClock);patch(0x128d0,allocate_leaf,savedAlloc);*(unsigned short*)at(0x59294)=0;*(unsigned short*)at(0x5929c)=0;*(int*)at(0x56618)=1000;*(int*)at(0x56610)=0;assert(!*(void**)at(0x592fc));assert(FlushInstructionCache(GetCurrentProcess(),NULL,0));__asm{fnstcw saved}
 for(cw=0;cw<12;cw++)for(output=0;output<2;output++)for(rate=0;rate<6;rate++)for(filtered=0;filtered<2;filtered++){
  control=(unsigned short)(0x7f|(cw/4==1?0x200:cw/4==2?0x300:0)|((cw%4)<<10));
  totalDigest=(totalDigest^source_case(rates[rate],outputs[output],filtered,control,0,1))*1099511628211ull;
 }
 /* Same original44.1kHz resource/pitch.5 gives an effective22.05kHz sample
  * rate. Device-cache decimation erased odd samples before that command. */
 originalPair[0]=source_case(22050,22050,0,0x027f,0,0);originalPair[1]=source_case(22050,22050,0,0x027f,1,0);
 assert(originalPair[0]!=originalPair[1]&&unitCases&&unitMismatches==0&&totalDifferences&&wetOutputCases==ratioCases);
 __asm{fninit}__asm{fldcw saved}
 assert(*(unsigned short*)at(0x5929c)==0);restore(0x12150,savedClock);restore(0x128d0,savedAlloc);assert(FreeLibrary((HMODULE)module));
 printf("PASS original sample->MIXER_merge->sharedDSP->MIXER_copy cases=%u/12CW wet=%u tail=%u compared=%u differences=%u unit_cases=%u unit_mismatch=%u digests=%016llx/%016llx; REJECT lossy device cache as original source cache=%016llx paint=%016llx originalPair=%016llx/%016llx; authored timer/allocator/ready-source/parameters, no stream/lifecycle/device/engine-policy or DLL-ASan claim\n",ratioCases,wetOutputCases,tailCases,totalCompared,totalDifferences,unitCases,unitMismatches,totalDigest,phaseDigest,cacheDigest[0],cachePaintDigest[0],originalPair[0],originalPair[1]);return 0;
}
int main(int argc,char**argv){__try{return work(argc,argv);}__except(exception(GetExceptionInformation())){return 99;}}
