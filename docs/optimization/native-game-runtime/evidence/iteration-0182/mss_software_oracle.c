/* Local original MSS software bus: actual setters, coefficient generation,
 * delay allocation/layout and DSP. Timer/allocation and pre-mixed send input
 * are authored leaves. No original instructions/presets are embedded. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static unsigned char*module;
static void*initEntry,*processEntry,*gainEntry,*tailEntry,*volumeEntry;
static unsigned char*driver,*sample;
static int32_t gains[3];
static uint32_t now;static unsigned timerCalls,fillCalls;
typedef struct {unsigned char*base,*data;unsigned size;}Allocation;
static Allocation allocations[2];static unsigned allocated,failAllocation;
static uint32_t __stdcall clock_leaf(void){timerCalls++;return now;}
static void*__stdcall allocate_leaf(unsigned bytes){Allocation*a;assert(bytes&&bytes<16*1024*1024);if(failAllocation)return NULL;assert(allocated<2);a=allocations+allocated++;a->base=VirtualAlloc(NULL,bytes+128,MEM_COMMIT|MEM_RESERVE,PAGE_READWRITE);assert(a->base);a->data=a->base+64;a->size=bytes;memset(a->base,0xcd,64);memset(a->data+bytes,0xef,64);return a->data;}
static void allocation_guards(void){unsigned i,j;for(i=0;i<allocated;i++)for(j=0;j<64;j++)assert(allocations[i].base[j]==0xcd&&allocations[i].data[allocations[i].size+j]==0xef);}
static void release_allocations(void){unsigned i;allocation_guards();for(i=0;i<allocated;i++)assert(VirtualFree(allocations[i].base,0,MEM_RELEASE));allocated=0;}
static void __stdcall fill_leaf(void*p,unsigned bytes,unsigned value){assert(!value&&bytes<=4096);fillCalls++;memset(p,0,bytes);}
static unsigned char*at(unsigned rva){return module+rva;}
static void patch(unsigned rva,void*target,unsigned char saved[5]){DWORD old,unused;unsigned char*p=at(rva);int32_t d=(int32_t)((uintptr_t)target-(uintptr_t)(p+5));memcpy(saved,p,5);assert(VirtualProtect(p,5,PAGE_EXECUTE_READWRITE,&old));p[0]=0xe9;memcpy(p+1,&d,4);assert(VirtualProtect(p,5,old,&unused));}
static void restore(unsigned rva,const unsigned char saved[5]){DWORD old,unused;assert(VirtualProtect(at(rva),5,PAGE_EXECUTE_READWRITE,&old));memcpy(at(rva),saved,5);assert(VirtualProtect(at(rva),5,old,&unused));}
__declspec(naked)static int original_init(void){__asm{push esi}__asm{mov esi,driver}__asm{call initEntry}__asm{pop esi}__asm{ret}}
__declspec(naked)static void original_process(void){__asm{push esi}__asm{mov esi,driver}__asm{call processEntry}__asm{pop esi}__asm{ret}}
__declspec(naked)static void original_tail(void){__asm{push edi}__asm{mov edi,driver}__asm{call tailEntry}__asm{pop edi}__asm{ret}}
__declspec(naked)static void original_volume(float volume,float pan){__asm{push esi}__asm{mov esi,sample}__asm{mov eax,[esp+8]}__asm{mov ecx,[esp+12]}__asm{push ecx}__asm{push eax}__asm{call volumeEntry}__asm{pop esi}__asm{ret}}
__declspec(naked)static void original_gains(void){
 __asm{push ebx}__asm{push ebp}__asm{push esi}__asm{push edi}__asm{sub esp,128}__asm{mov esi,sample}__asm{mov eax,driver}__asm{call gainEntry}
 __asm{mov edx,[esp+50h]}__asm{mov gains,edx}__asm{mov edx,[esp+3ch]}__asm{mov gains+4,edx}__asm{mov edx,[esp+28h]}__asm{mov gains+8,edx}
 __asm{add esp,128}__asm{pop edi}__asm{pop esi}__asm{pop ebp}__asm{pop ebx}__asm{ret}
}
static void u32(unsigned char*p,unsigned offset,uint32_t v){memcpy(p+offset,&v,4);}
static uint32_t read32(const unsigned char*p,unsigned offset){uint32_t v;memcpy(&v,p+offset,4);return v;}
static void flt(unsigned char*p,unsigned offset,float v){memcpy(p+offset,&v,4);}
static float readf(const unsigned char*p,unsigned offset){float v;memcpy(&v,p+offset,4);return v;}
static uint64_t word(uint64_t hash,uint32_t value){return(hash^value)*1099511628211ull;}
static void base_driver(unsigned char*d,int channels,int rate,int frames,int32_t*out){memset(d,0,1024);u32(d,0x14,rate);u32(d,0x18,channels==2?3:1);u32(d,0x20,channels);u32(d,0x3c,frames*channels*4);u32(d,0x40,(uint32_t)(uintptr_t)out);u32(d,0x128,(uint32_t)(uintptr_t)fill_leaf);flt(d,0x10,1);}
int main(int argc,char**argv){unsigned char d[1024],s[0x2ac],stream[16],savedClock[5],savedAlloc[5];unsigned i,j,k,cw,channels,rateIndex,blockIndex,sequence,repeat;unsigned short saved,control,after;unsigned properties=0,streams=0,masters=0,rooms=0,gainCases=0,tailCases=0,dspCases=0,totalNonzero=0;uint64_t stateDigest=1469598103934665603ull,gainDigest=1469598103934665603ull,dspDigest=1469598103934665603ull;const float wets[]={0,-0.0f,.0001f,.00010001f,.5f,1,2,-1},dry[]={0,1,2},levels[]={0,.5f,1,2};void(__stdcall*setSample)(void*,float,float);void(__stdcall*setMaster)(void*,float,float);void(__stdcall*setRoom)(void*,int);void(__stdcall*setStream)(void*,float,float);
 assert(argc==2);module=(void*)LoadLibraryExA(argv[1],NULL,LOAD_WITH_ALTERED_SEARCH_PATH);assert(module);setSample=(void*)at(0x150a0);setMaster=(void*)at(0x158b0);setRoom=(void*)at(0x15930);setStream=(void*)at(0x1ac60);initEntry=at(0x2aa70);processEntry=at(0x2b040);volumeEntry=at(0x2a930);
 patch(0x12150,clock_leaf,savedClock);patch(0x128d0,allocate_leaf,savedAlloc);*(unsigned short*)at(0x59294)=0;*(unsigned short*)at(0x5929c)=0;*(int*)at(0x56618)=1000;assert(FlushInstructionCache(GetCurrentProcess(),NULL,0));
 /* Two bounded original mixer basic blocks. Local branches stay intact;
  * the single tail timer call is relocated, and terminal fallthrough returns
  * to the authored caller rather than entering the unqualified device loop. */
 gainEntry=VirtualAlloc(NULL,0x84,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);assert(gainEntry);memcpy(gainEntry,at(0x2bdb8),0x83);((unsigned char*)gainEntry)[0x83]=0xc3;
 tailEntry=VirtualAlloc(NULL,0x45,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);assert(tailEntry);memcpy(tailEntry,at(0x2bcd5),0x44);((unsigned char*)tailEntry)[0x44]=0xc3;{unsigned fixes=0;for(i=0;i+5<=0x44;i++)if(((unsigned char*)tailEntry)[i]==0xe8){int32_t delta;memcpy(&delta,(unsigned char*)tailEntry+i+1,4);assert(at(0x2bcd5)+i+5+delta==at(0x12150));delta=(int32_t)((uintptr_t)clock_leaf-(uintptr_t)((unsigned char*)tailEntry+i+5));memcpy((unsigned char*)tailEntry+i+1,&delta,4);fixes++;}assert(fixes==1);}
 assert(FlushInstructionCache(GetCurrentProcess(),NULL,0));driver=d;sample=s;__asm{fnstcw saved}
 for(cw=0;cw<12;cw++){control=(unsigned short)(0x7f|(cw/4==1?0x200:cw/4==2?0x300:0)|((cw%4)<<10));__asm{fninit}__asm{fldcw control}
  for(i=0;i<8;i++)for(j=0;j<3;j++)for(k=0;k<8;k++){int status=k&1?4:2,active;memset(d,0,sizeof(d));memset(s,0,sizeof(s));memset(stream,0,sizeof(stream));u32(s,4,(uint32_t)(uintptr_t)d);u32(s,8,status);flt(d,0x104,k&2?.5f:0);flt(d,0x354,k&4?1.5f:0);u32(d,0x350,37);now=0xfffffff0u;timerCalls=0;active=status==4&&wets[i]>.0001f&&readf(d,0x104)>.0001f&&readf(d,0x354)>.0001f;
   setSample(s,dry[j],wets[i]);assert(!memcmp(s+0x78,dry+j,4)&&!memcmp(s+0x74,wets+i,4)&&read32(d,0x348)==(unsigned)active&&timerCalls==(unsigned)active);if(active)assert(read32(d,0x34c)==now+137);stateDigest=word(stateDigest,read32(s,0x74));stateDigest=word(stateDigest,read32(s,0x78));stateDigest=word(stateDigest,read32(d,0x348));properties++;
   u32(stream,12,(uint32_t)(uintptr_t)s);setStream(stream,dry[j],wets[i]);assert(!memcmp(s+0x78,dry+j,4)&&!memcmp(s+0x74,wets+i,4));streams++;
  }
  for(i=0;i<8;i++)for(j=0;j<3;j++)for(k=0;k<2;k++){memset(d,0,sizeof(d));flt(d,0x354,k?1.5f:0);u32(d,0x350,37);now=123;timerCalls=0;setMaster(d,dry[j],wets[i]);assert(!memcmp(d+0x108,dry+j,4)&&!memcmp(d+0x104,wets+i,4));assert(read32(d,0x348)==(unsigned)(k&&wets[i]>.0001f));masters++;}
  for(i=0;i<26;i++)for(j=0;j<2;j++){const unsigned char*row=at(0x55838+i*16);base_driver(d,1,22050,64,NULL);flt(d,0x104,(float)j);u32(d,0x360,5000);u32(d,0x344,1000000);u32(d,0x364,1234);now=10;setRoom(d,(int)i);assert(!memcmp(d+0x354,row+4,4)&&!memcmp(d+0x358,row+8,4)&&!memcmp(d+0x35c,row+12,4)&&!memcmp(d+0x104,row,4)&&readf(d,0x108)==1);if(!j)assert(read32(d,0x364)==1234);stateDigest=word(stateDigest,read32(d,0x350));stateDigest=word(stateDigest,read32(d,0x364));rooms++;}
  for(i=0;i<4;i++)for(j=0;j<4;j++)for(k=0;k<36;k++){unsigned w=k%4,dr=(k/4)%3,mw=(k/12)%3;float masterWet=levels[mw],vol=levels[j],master=levels[i];int expected[3],n;memset(d,0,sizeof(d));memset(s,0,sizeof(s));flt(d,0x10,master);flt(d,0x108,1);flt(d,0x104,masterWet);flt(s,0x64,vol);flt(s,0x6c,vol*.25f);flt(s,0x70,vol*.75f);flt(s,0x74,levels[w]);flt(s,0x78,dry[dr]);original_gains();expected[0]=(int)(2048.0*master*vol*.25*dry[dr]);expected[1]=(int)(2048.0*master*vol*.75*dry[dr]);expected[2]=(int)(2048.0*master*vol*masterWet*levels[w]);for(n=0;n<3;n++){if(expected[n]>2048)expected[n]=2048;assert(gains[n]==expected[n]);gainDigest=word(gainDigest,(uint32_t)gains[n]);}gainCases++;}
  __asm{fnstcw after}assert(after==control);
 }
 {const float volumes[]={0,.25f,.5f,1,2},pans[]={0,.25f,.5f,.75f,1};unsigned cases=0;uint64_t hash=1469598103934665603ull;sample=s;for(cw=0;cw<12;cw++)for(i=0;i<5;i++)for(j=0;j<5;j++){unsigned n;control=(unsigned short)(0x7f|(cw/4==1?0x200:cw/4==2?0x300:0)|((cw%4)<<10));__asm{fninit}__asm{fldcw control}memset(s,0,sizeof(s));original_volume(volumes[i],pans[j]);assert(!memcmp(s+0x68,pans+j,4));if(!j)assert(readf(s,0x6c)==readf(s,0x64)&&readf(s,0x70)==0);if(j==4)assert(readf(s,0x70)==readf(s,0x64)&&readf(s,0x6c)==0);if(j==2)assert(readf(s,0x6c)==readf(s,0x70));for(n=0;n<4;n++)hash=word(hash,read32(s,0x64+n*4));__asm{fnstcw after}assert(after==control);cases++;}printf("VOLUME original MSS internal volume/pan cases=%u/12CW digest=%016llx; stored volume^double5/3, pan powers double(float.3); original CRT, no modern-pow equivalence claim\n",cases,hash);}
 /* Exact unsigned tail lifetime boundary, including deadline equality/wrap. */
 {int32_t out[64],ring[64];const uint32_t deadlines[]={100,0,0xfffffff0u};for(i=0;i<3;i++)for(j=0;j<3;j++){base_driver(d,1,22050,64,out);u32(d,0x33c,(uint32_t)(uintptr_t)ring);u32(d,0x340,sizeof(ring));u32(d,0x360,0);u32(d,0x348,1);u32(d,0x34c,deadlines[i]);now=deadlines[i]+j-1;fillCalls=0;memset(ring,1,sizeof(ring));original_tail();assert(read32(d,0x348)==(unsigned)(deadlines[i]>=now)&&fillCalls==(unsigned)(deadlines[i]>=now));tailCases++;}}
 for(cw=0;cw<12;cw++)for(channels=1;channels<=2;channels++)for(rateIndex=0;rateIndex<2;rateIndex++)for(blockIndex=0;blockIndex<2;blockIndex++)for(sequence=0;sequence<3;sequence++){
  const int rates[]={22050,44100},blocks[]={64,127};int rate=rates[rateIndex],frames=blocks[blockIndex],time=0,changed=0,wraps=0,nonzero=0;uint64_t hashes[2];uint32_t finalState[2][10];
  for(repeat=0;repeat<2;repeat++){unsigned char local[1024];int32_t out[2*127+32];unsigned block,steps=(unsigned)(rate*3/frames+1);uint64_t h=1469598103934665603ull;driver=local;time=changed=wraps=nonzero=0;control=(unsigned short)(0x7f|(cw/4==1?0x200:cw/4==2?0x300:0)|((cw%4)<<10));__asm{fninit}__asm{fldcw control}base_driver(local,channels,rate,frames,out+16);assert(original_init());assert(read32(local,0x340)==(unsigned)frames*4&&read32(local,0x344)>(unsigned)frames*4&&read32(local,0x344)%(frames*4)==0);flt(local,0x104,1);now=250;setRoom(local,22);
   for(block=0;block<steps;block++){uint32_t write=read32(local,0x360);int n;int32_t*send=(int32_t*)(uintptr_t)(read32(local,0x33c)+write);now=250+(uint32_t)((uint64_t)block*frames*1000/rate);
    if(sequence&&!changed&&now>=750){setRoom(local,sequence==1?22:0);changed=1;}
    for(n=0;n<2*127+32;n++)out[n]=0x123456;for(n=0;n<(int)frames*(int)channels;n++)out[16+n]=(n&1)?-1000:1000;
    original_tail();if(read32(local,0x348)){if(!block)send[0]=1<<22;original_process();if(read32(local,0x360)<write)wraps++;}
    for(n=0;n<16;n++)assert(out[n]==0x123456&&out[16+frames*channels+n]==0x123456);
    for(n=0;n<(int)frames*(int)channels;n++){int32_t baseValue=(n&1)?-1000:1000;if(out[16+n]!=baseValue)nonzero++;h=word(h,(uint32_t)out[16+n]);}allocation_guards();
   }
   assert(nonzero&&wraps&&!read32(local,0x348));__asm{fnstcw after}assert(after==control);hashes[repeat]=h;for(i=0;i<10;i++)finalState[repeat][i]=read32(local,0x340+i*4);totalNonzero+=(unsigned)nonzero;
  }
  assert(allocated==2&&allocations[0].data!=allocations[1].data&&hashes[0]==hashes[1]&&!memcmp(finalState[0],finalState[1],sizeof(finalState[0])));dspDigest=(dspDigest^hashes[0])*1099511628211ull;release_allocations();dspCases++;
 }
 driver=d;base_driver(d,1,22050,64,NULL);failAllocation=1;assert(!original_init()&&!read32(d,0x33c));failAllocation=0;setSample(NULL,1,.5f);setMaster(NULL,1,.5f);setRoom(NULL,22);setStream(NULL,1,.5f);memset(stream,0,sizeof(stream));setStream(stream,1,.5f);assert(!*(unsigned short*)at(0x5929c));
 __asm{fninit}__asm{fldcw saved}restore(0x12150,savedClock);restore(0x128d0,savedAlloc);assert(VirtualFree(gainEntry,0,MEM_RELEASE)&&VirtualFree(tailEntry,0,MEM_RELEASE)&&FreeLibrary((HMODULE)module));
 printf("PASS original MSS software sample=%u stream=%u master=%u room=%u gain=%u tail=%u DSP=%u x2alloc/12CW nonzero=%u digests=%016llx/%016llx/%016llx; genuine shared comb/allpass/lowpass bus, raw setters/Q11/tail/wrap; authored timer/allocator/post-send input, no device/full mixer/stream lifecycle or ASan claim\n",properties,streams,masters,rooms,gainCases,tailCases,dspCases,totalNonzero,stateDigest,gainDigest,dspDigest);return 0;
}
