/* Local pinned original ENGINE214 lookup/setter/frame consumer, relocated
 * only at absolute operands/external call displacements. CRT, driver handles,
 * voice rows/status and Miles providers are authored observer leaves.
 * No original instructions/strings are embedded in this source. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <float.h>
static void*setEntry,*stepEntry,*lookupEntry;
static unsigned char*image;static const char*roomNames[26];
static int mode,blocked,roomId,n3,n2,ns,printed,roomCalls,fxCalls,sampleCalls,streamCalls,closed;
static float wetCurrent,wetTarget,wetSlope,expectedWet;
static unsigned char records[77][56],cvarRoom[64],cvarWet[64];
static void*roomCvar=cvarRoom,*wetCvar=cvarWet,*digital=(void*)0x111,*provider=(void*)0x222;
static void*handles[77],*samples[77];static unsigned statuses[77];static unsigned sampleStatuses[77];
static float one=1,zero=0;
static int roomExpected;
static void __stdcall digital_room(void*h,int id){assert(h==digital&&id==roomExpected);roomCalls++;}
static void __stdcall provider_room(void*h,int id){assert(h==provider&&id==roomExpected);roomCalls++;}
static unsigned slot(void*h,unsigned base){unsigned i=(unsigned)(uintptr_t)h-base;assert(i<77);return i;}
static unsigned __stdcall status3(void*h){return statuses[slot(h,0x1000)];}
static unsigned __stdcall status2(void*h){return sampleStatuses[slot(h,0x2000)];}
static unsigned __stdcall statusS(void*h){return statuses[slot(h,0x1000)];}
static void __stdcall effects(void*h,float wet){assert(slot(h,0x1000)<32&&wet==expectedWet);fxCalls++;}
static void __stdcall sample_reverb(void*h,float dry,float wet){assert(slot(h,0x2000)>=45&&dry==1&&wet==expectedWet);sampleCalls++;}
static void __stdcall stream_reverb(void*h,float dry,float wet){unsigned i=slot(h,0x1000);assert(i>=32&&i<45&&dry==1&&wet==expectedWet);streamCalls++;}
static void __stdcall close_stream(void*h){unsigned i=slot(h,0x1000);assert(i>=32&&i<45&&statuses[i]==2);closed++;}
static void(__stdcall*digitalRoom)(void*,int)=digital_room;
static void(__stdcall*providerRoom)(void*,int)=provider_room;
static unsigned(__stdcall*status3Call)(void*)=status3;
static unsigned(__stdcall*status2Call)(void*)=status2;
static unsigned(__stdcall*statusSCall)(void*)=statusS;
static void(__stdcall*effectsCall)(void*,float)=effects;
static void(__stdcall*sampleCall)(void*,float,float)=sample_reverb;
static void(__stdcall*streamCall)(void*,float,float)=stream_reverb;
static void(__stdcall*closeCall)(void*)=close_stream;
static void print_observer(const char*format,...){assert(format);printed++;}
__declspec(naked) static void original_set(const char*room,float wet,int ms){__asm{mov eax,[esp+4]}__asm{mov ecx,[esp+8]}__asm{mov edx,[esp+12]}__asm{push edx}__asm{push ecx}__asm{call setEntry}__asm{add esp,8}__asm{ret}}
__declspec(naked) static int original_lookup(const char*room){__asm{push edi}__asm{mov edi,[esp+8]}__asm{call lookupEntry}__asm{pop edi}__asm{ret}}
static void original_step(int delta){((void(__cdecl*)(int))stepEntry)(delta);}
static void reset(float current){unsigned i;mode=blocked=0;roomId=7;n3=n2=ns=0;printed=roomCalls=fxCalls=sampleCalls=streamCalls=closed=0;wetCurrent=current;wetTarget=.6f;wetSlope=.125f;memset(records,0,sizeof(records));memset(cvarRoom,0,sizeof(cvarRoom));memset(cvarWet,0,sizeof(cvarWet));digital=(void*)0x111;provider=(void*)0x222;for(i=0;i<77;i++){handles[i]=(void*)(uintptr_t)(0x1000+i);samples[i]=(void*)(uintptr_t)(0x2000+i);statuses[i]=sampleStatuses[i]=4;}expectedWet=0;roomExpected=0;}
static void set_model(float state[3],float target,int ms){float slope,current=state[0];if(ms<1)ms=1;__asm{fld target}__asm{fsub current}__asm{fidiv ms}__asm{fstp slope}state[1]=target;state[2]=slope;}
static void step_model(float state[3],int delta){float current=state[0],slope=state[2],next;if(slope==0)return;__asm{fild delta}__asm{fmul slope}__asm{fadd current}__asm{fstp next}if((slope>0&&next>=state[1])||(slope<0&&next<=state[1])){next=state[1];state[2]=0;}state[0]=next;}

static const char*trace="start";static unsigned char*mss,*driver;static void*initEntry,*mixEntry,*beforeEntry,*processEntry,*freshEntry,*restoreEntry;
static unsigned clockNow,allocationBytes;static unsigned char*allocation;
static unsigned char realSamples[3][0x2ac],digitalDriver[1024],bank[0x90];static int32_t build[128];static short sourcePCM[4096];
static void(__stdcall*realSampleCall)(void*,float,float);static void(__stdcall*realRoomCall)(void*,int);static unsigned(__stdcall*realStatusCall)(void*);
#include "snd_cod1_software_core.h"
#include "snd_cod1_source_pcm.h"
#include "snd_cod1_native_source.h"
#include "snd_cod1_native_2d.h"
#include "snd_cod1_native_levels.h"
static C1PCMOriginal*nativeSource;static C1PCMNativeCursor nativeCursor;static unsigned nativeSourceChecks;
static C1SWCore nativeCore;static unsigned compared,coreMismatches;
static unsigned sourceBits,sourceBytes;
static unsigned sourceWrites,sourceReads,digitalPrograms,tailNonzero;
static void u32(unsigned char*p,unsigned off,uint32_t v){memcpy(p+off,&v,4);}static uint32_t rd(const unsigned char*p,unsigned off){uint32_t v;memcpy(&v,p+off,4);return v;}
static void flt(unsigned char*p,unsigned off,float v){memcpy(p+off,&v,4);}static float rf(const unsigned char*p,unsigned off){float v;memcpy(&v,p+off,4);return v;}
static unsigned __stdcall clock_leaf(void){return clockNow;}
static void*__stdcall allocate_leaf(unsigned n){assert(!allocation&&n<16*1024*1024);allocation=VirtualAlloc(NULL,n+128,MEM_COMMIT|MEM_RESERVE,PAGE_READWRITE);assert(allocation);allocationBytes=n;memset(allocation,0xcd,64);memset(allocation+n+64,0xef,64);return allocation+64;}
static void __stdcall fill_leaf(void*p,unsigned n,unsigned value){assert(!value&&n<=sizeof(build));memset(p,0,n);}
static void patch(unsigned rva,void*target,unsigned char saved[5]){DWORD old,unused;unsigned char*p=mss+rva;int32_t d=(int32_t)((uintptr_t)target-(uintptr_t)(p+5));memcpy(saved,p,5);assert(VirtualProtect(p,5,PAGE_EXECUTE_READWRITE,&old));p[0]=0xe9;memcpy(p+1,&d,4);assert(VirtualProtect(p,5,old,&unused));}
static void unpatch(unsigned rva,unsigned char saved[5]){DWORD old,unused;assert(VirtualProtect(mss+rva,5,PAGE_EXECUTE_READWRITE,&old));memcpy(mss+rva,saved,5);assert(VirtualProtect(mss+rva,5,old,&unused));}
__declspec(naked)static int original_init(void){__asm{push esi}__asm{mov esi,driver}__asm{call initEntry}__asm{pop esi}__asm{ret}}
__declspec(naked)static void original_before(void){__asm{push edi}__asm{mov edi,driver}__asm{call beforeEntry}__asm{pop edi}__asm{ret}}
static unsigned char*playing;
__declspec(naked)static int original_mix(unsigned remaining,unsigned offset){__asm{push esi}__asm{mov esi,playing}__asm{push [esp+12]}__asm{push [esp+12]}__asm{call mixEntry}__asm{add esp,8}__asm{pop esi}__asm{ret}}
__declspec(naked)static void original_process(void){__asm{push esi}__asm{mov esi,driver}__asm{call processEntry}__asm{pop esi}__asm{ret}}
__declspec(naked)static void original_fresh(void*s){__asm{push esi}__asm{mov esi,[esp+8]}__asm{call freshEntry}__asm{pop esi}__asm{ret}}
__declspec(naked)static void original_restore(void*b){__asm{push ebx}__asm{push esi}__asm{push edi}__asm{mov ebx,[esp+16]}__asm{call restoreEntry}__asm{pop edi}__asm{pop esi}__asm{pop ebx}__asm{ret}}
static void __stdcall sample_real(void*h,float dry,float wet){assert(h==realSamples[0]||h==realSamples[1]||h==realSamples[2]);assert(dry==1);sourceWrites++;realSampleCall(h,dry,wet);}
static unsigned __stdcall status_real(void*h){sourceReads++;return realStatusCall(h);}
static void __stdcall room_real(void*h,int id){C1SWRoom params;unsigned i;assert(h==digitalDriver);digitalPrograms++;realRoomCall(h,id);memcpy(&params,mss+0x55838+id*16,16);C1SW_Room(&nativeCore,&params,id,clockNow);
 for(i=0;i<6;i++)if(memcmp(nativeCore.gain+i,driver+0x318+i*4,4)){fprintf(stderr,"GAIN room=%d slot=%u native=%08x original=%08x\n",id,i,*(unsigned*)(nativeCore.gain+i),rd(driver,0x318+i*4));exit(91);}
 for(i=0;i<3;i++)if(memcmp(nativeCore.filter+i,driver+0x330+i*4,4)){fprintf(stderr,"FILTER room=%d slot=%u native=%08x original=%08x\n",id,i,*(unsigned*)(nativeCore.filter+i),rd(driver,0x330+i*4));exit(92);}
}
static unsigned char*span(unsigned a,unsigned b){unsigned char*p=VirtualAlloc(NULL,b-a+1,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);unsigned i;assert(p);memcpy(p,image+a-0x400000,b-a);p[b-a]=0xc3;
 for(i=0;i+4<=b-a;i++){uint32_t*word=(uint32_t*)(p+i);void*target=NULL;switch(*word){case 0x8d4508:target=&roomId;break;case 0x8d450c:target=&wetCurrent;break;case 0x8d4510:target=&wetTarget;break;case 0x8d4514:target=&wetSlope;break;case 0x8d4428:target=&digital;break;case 0x8d442c:target=&provider;break;case 0x533348:target=&sampleCall;break;case 0x533450:target=&digitalRoom;break;case 0x533364:target=&providerRoom;break;}if(target)*word=(uint32_t)(uintptr_t)target;}
 assert(FlushInstructionCache(GetCurrentProcess(),NULL,0));return p;
}
static uint64_t word64(uint64_t h,uint32_t v){return(h^v)*1099511628211ull;}
static uint64_t pcm_block(int mix,unsigned rate){unsigned i;short pcm[128];int candidate[128],wet[64];uint64_t hash=1469598103934665603ull;void(__stdcall*copy)(const int32_t*,unsigned,short*,unsigned,unsigned)=(void*)(mss+0x401da);
 trace="MSS-before";original_before();C1SW_Before(&nativeCore,clockNow,64);if(mix){playing=realSamples[0];trace="MSS-source";assert(original_mix(sourceBytes-rd(playing,0x1c),0)>=0);}memcpy(candidate,build,sizeof(candidate));for(i=0;i<64;i++){unsigned index=(rd(driver,0x360)/4+i)%(rd(driver,0x344)/4);wet[i]=((int*)(uintptr_t)rd(driver,0x33c))[index];}

 if(mix){int ownWet[64]={0},dry[128]={0},coefficient;C1MSSSampleLevels levels={1,1,1};C1PCMNativeCursor cursor=nativeCursor;
  assert(C1MSS_Wet(&levels,nativeCore.wet,rf(realSamples[0],0x74),&coefficient));
  if(nativeCore.active&&coefficient){assert(C1PCMNativeWetMix(ownWet,nativeSource,64,&cursor,rd(realSamples[0],0x60),rate,0,coefficient));for(i=0;i<64;i++){nativeSourceChecks++;if(ownWet[i]!=wet[i]){fprintf(stderr,"WET room=%d rate=%u out=%u at=%u clock=%u coef=%d master=%g sample=%g native=%d original=%d cursor=%u/%u/%d\n",nativeCore.room,rd(realSamples[0],0x60),rate,i,clockNow,coefficient,nativeCore.wet,rf(realSamples[0],0x74),ownWet[i],wet[i],nativeCursor.position,nativeCursor.fraction,nativeCursor.history);exit(95);}}C1SW_Send(&nativeCore,ownWet,64,clockNow);}
  assert(C1PCMNativeMix(dry,nativeSource,64,&nativeCursor,rd(realSamples[0],0x60),rate,0,2048,2048));
  for(i=0;i<128;i++){nativeSourceChecks++;assert(dry[i]==candidate[i]);}
  assert(nativeCursor.position==rd(realSamples[0],0x1c)/(sourceBits/8)&&nativeCursor.fraction==(rd(realSamples[0],0x34)&65535)&&nativeCursor.history==(int)rd(realSamples[0],0x38));
 }

 if(rd(driver,0x348)){trace="MSS-shared-DSP";original_process();}C1SW_Process(&nativeCore,candidate,64);
 for(i=0;i<128;i++){compared++;if(candidate[i]!=build[i]){if(!coreMismatches)fprintf(stderr,"DSP cw/block clock=%u scalar=%u native=%d original=%d\n",clockNow,i,candidate[i],build[i]);coreMismatches++;}}
 assert(!coreMismatches);trace="MSS-copy";copy(build,sizeof(build),pcm,1,0);
 for(i=0;i<128;i++){hash=word64(hash,(uint16_t)pcm[i]);if(!mix&&pcm[i])tailNonzero++;}clockNow+=64*1000/rate+1;return hash;
}
static uint64_t protocol(unsigned output,unsigned input,unsigned initialRoom,unsigned short control,unsigned bits){sourceBits=bits;sourceBytes=4096*(bits/8);unsigned i,j,beforeWrites,beforeReads,beforePrograms;unsigned char snapshot[1024];uint64_t hash=1469598103934665603ull;
 __asm{fninit}__asm{fldcw control}
 reset(.25f);memset(digitalDriver,0,sizeof(digitalDriver));driver=digitalDriver;digital=driver;provider=(void*)0x222;clockNow=250;u32(driver,0x14,output);u32(driver,0x18,3);u32(driver,0x20,2);u32(driver,0x3c,sizeof(build));u32(driver,0x40,(uint32_t)(uintptr_t)build);u32(driver,0x128,(uint32_t)(uintptr_t)fill_leaf);flt(driver,0x10,1);trace="DSP-init";assert(original_init());assert(C1SW_Init(&nativeCore,output,64)&&nativeCore.ring==rd(driver,0x344)/4);
 sourceWrites=sourceReads=digitalPrograms=tailNonzero=0;n2=2;sampleCall=sample_real;status2Call=status_real;digitalRoom=room_real;
 memset(bank,0,sizeof(bank));u32(bank,0x7c,initialRoom);flt(bank,0x80,.25f);flt(bank,0x84,.75f);flt(bank,0x88,.01f);roomExpected=initialRoom;trace="ENGINE-restore";original_restore(bank);assert(roomId==(int)initialRoom&&wetCurrent==.25f&&wetTarget==.75f&&wetSlope==.01f&&digitalPrograms==1&&rf(driver,0x108)==1);
 for(i=0;i<4096;i++)sourcePCM[i]=(short)((int)((i*331)%40000)-20000);nativeSource=calloc(1,sizeof(*nativeSource)+sizeof(sourcePCM));assert(nativeSource);nativeSource->serial=1;nativeSource->source=(C1PCMSource){1,4096,input,bits,1,bits/8,sourceBytes};nativeSource->bytes=sourceBytes;memcpy(nativeSource->data,sourcePCM,sourceBytes);memset(&nativeCursor,0,sizeof(nativeCursor));memset(realSamples,0,sizeof(realSamples));
 for(i=0;i<3;i++){unsigned char*s=realSamples[i];u32(s,4,(uint32_t)(uintptr_t)driver);u32(s,8,i==1?2:4);u32(s,0xc,(uint32_t)(uintptr_t)sourcePCM);u32(s,0x14,sourceBytes);u32(s,0x58,bits==16?1:0);u32(s,0x60,input);u32(s,0x250,(uint32_t)(uintptr_t)(mss+0x40070));flt(s,0x64,1);flt(s,0x6c,1);flt(s,0x70,1);samples[45+i]=s;}
 trace="ENGINE-fresh";original_fresh(realSamples[0]);original_fresh(realSamples[1]);assert(sourceWrites==2&&rf(realSamples[0],0x74)==.25f&&rf(realSamples[0],0x78)==1&&rf(realSamples[1],0x74)==.25f);
 original_set(roomNames[initialRoom],.75f,2);trace="ENGINE-wet-frame";original_step(1);assert(wetCurrent==.5f&&rf(realSamples[0],0x74)==.5f&&rf(realSamples[1],0x74)==.25f);assert(sourceReads==2&&sourceWrites==3);
 for(i=0;i<14;i++)hash=word64(hash,(uint32_t)pcm_block(1,output));trace="ENGINE-wet-frame";original_step(1);assert(wetCurrent==.75f&&!wetSlope&&rf(realSamples[0],0x74)==.75f&&rf(realSamples[1],0x74)==.25f);
 beforeWrites=sourceWrites;beforeReads=sourceReads;original_step(50);assert(sourceWrites==beforeWrites&&sourceReads==beforeReads);
 mode=1;roomExpected=22;original_set("underwater",1,1);assert(blocked&&roomId==22);*(unsigned*)records[46]=1;trace="ENGINE-wet-frame";original_step(1);assert(wetCurrent==1&&!wetSlope&&rf(realSamples[0],0x74)==1&&rf(realSamples[1],0x74)==1);
 original_fresh(realSamples[2]);assert(rf(realSamples[2],0x74)==1&&rf(realSamples[2],0x78)==1);memcpy(snapshot,driver,sizeof(snapshot));beforePrograms=digitalPrograms;beforeWrites=sourceWrites;
 roomExpected=0;original_set("generic",0,0);assert(!blocked&&roomId==22&&wetCurrent==1&&wetTarget==1&&!wetSlope&&sourceWrites==beforeWrites&&digitalPrograms==beforePrograms&&!memcmp(snapshot,driver,sizeof(snapshot)));
 original_fresh(realSamples[2]);assert(rf(realSamples[2],0x74)==1);for(i=0;i<8;i++)hash=word64(hash,(uint32_t)pcm_block(1,output));
 /* No source-prefix memory is reachable by the invoked original driver-only
  * before/DSP/copy chain. This is not a public release-sample API claim. */
 n2=0;memset(records,0,sizeof(records));memset(realSamples,0xcd,sizeof(realSamples));playing=NULL;
 for(i=0;i<80;i++)hash=word64(hash,(uint32_t)pcm_block(0,output));if(initialRoom==7||initialRoom==22)assert(tailNonzero);
 clockNow=rd(driver,0x34c);original_before();assert(rd(driver,0x348));clockNow++;original_before();assert(!rd(driver,0x348));
 for(j=0;j<64;j++)assert(allocation[j]==0xcd&&allocation[64+allocationBytes+j]==0xef);assert(VirtualFree(allocation,0,MEM_RELEASE));allocation=NULL;free(nativeCore.data);nativeCore.data=NULL;free(nativeSource);nativeSource=NULL;
 {unsigned short after;__asm{fnstcw after}assert(after==control);}return hash;
}
static int work(int argc,char**argv){FILE*f;long bytes;unsigned char*code;unsigned i,fixes=0,calls=0,cw,o,r,room,bits,cases=0;unsigned short saved,control;uint64_t hash=1469598103934665603ull;unsigned char clockBytes[5],allocBytes[5];unsigned outputs[]={22050,44100},inputs[]={11025,12345,22050,33075,44100},rooms[]={0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25};
 assert(argc==3);f=fopen(argv[1],"rb");assert(f&&!fseek(f,0,SEEK_END));bytes=ftell(f);assert(bytes==21393408);rewind(f);image=malloc(bytes);assert(image&&fread(image,1,bytes,f)==(size_t)bytes&&!fclose(f));for(i=0;i<26;i++){uint32_t va;memcpy(&va,image+0x568a10-0x400000+i*4,4);roomNames[i]=(char*)image+va-0x400000;assert(strlen(roomNames[i])<64);}
 code=VirtualAlloc(NULL,0x40f,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);assert(code);memcpy(code,image+0x445110-0x400000,0x40f);lookupEntry=code;setEntry=code+0x80;stepEntry=code+0x1d0;
 for(i=0;i+4<=0x40f;i++){uint32_t*p=(uint32_t*)(code+i);void*target=NULL;
  switch(*p){case 0x14f47f0:target=&mode;break;case 0x13f9e00:target=&blocked;break;case 0x8d4428:target=&digital;break;case 0x8d442c:target=&provider;break;case 0x8d4508:target=&roomId;break;case 0x8d450c:target=&wetCurrent;break;case 0x8d4510:target=&wetTarget;break;case 0x8d4514:target=&wetSlope;break;case 0x14f47e4:target=&roomCvar;break;case 0x14f47e8:target=&wetCvar;break;case 0x8d5838:target=&n3;break;case 0x8d5834:target=&n2;break;case 0x8d583c:target=&ns;break;case 0x8d458c:target=records;break;case 0x8d4f64:target=records[45];break;case 0x8d4c8c:target=records[32];break;case 0x8d56b0:target=handles;break;case 0x8d557c:target=samples;break;case 0x568a10:target=roomNames;break;case 0x5538a0:case 0x553838:case 0x55401c:target=image+*p-0x400000;break;case 0x55b580:target=&one;break;case 0x55b584:target=&zero;break;
  case 0x533450:target=&digitalRoom;break;case 0x533364:target=&providerRoom;break;case 0x533350:target=&status3Call;break;case 0x5333ac:target=&status2Call;break;case 0x5333bc:target=&statusSCall;break;case 0x533448:target=&effectsCall;break;case 0x533348:target=&sampleCall;break;case 0x533434:target=&streamCall;break;case 0x533338:target=&closeCall;break;}
  if(target){*p=(uint32_t)(uintptr_t)target;fixes++;}
 }
 for(i=0;i+5<=0x40f;i++)if(code[i]==0xe8){int32_t displacement;uint32_t va;void*target=NULL;memcpy(&displacement,code+i+1,4);va=0x445110+i+5+displacement;if(va==0x51a945)target=atoi;else if(va==0x52ab6f)target=_stricmp;else if(va==0x42e300)target=print_observer;if(target){displacement=(int32_t)((uintptr_t)target-(uintptr_t)(code+i+5));memcpy(code+i+1,&displacement,4);calls++;}}
 assert(fixes&&calls==4&&FlushInstructionCache(GetCurrentProcess(),NULL,0));__asm{fnstcw saved}
mss=(void*)LoadLibraryExA(argv[2],NULL,LOAD_WITH_ALTERED_SEARCH_PATH);assert(mss);initEntry=mss+0x2aa70;mixEntry=mss+0x2bd40;beforeEntry=mss+0x2bcc0;processEntry=mss+0x2b040;realSampleCall=(void*)GetProcAddress((HMODULE)mss,"_AIL_set_sample_reverb_levels@12");realRoomCall=(void*)GetProcAddress((HMODULE)mss,"_AIL_set_digital_master_room_type@8");realStatusCall=(void*)GetProcAddress((HMODULE)mss,"_AIL_sample_status@4");assert(realSampleCall&&realRoomCall&&realStatusCall);
 *(unsigned short*)(mss+0x59294)=0;assert(*(unsigned*)(mss+0x56618)==500&&*(unsigned*)(mss+0x56610)==131&&*(unsigned*)(mss+0x5668c)==1);patch(0x12150,clock_leaf,clockBytes);patch(0x128d0,allocate_leaf,allocBytes);freshEntry=span(0x442844,0x442856);restoreEntry=span(0x4471f2,0x44723a);
 for(cw=0;cw<12;cw++)for(o=0;o<2;o++)for(r=0;r<5;r++)for(bits=8;bits<=16;bits+=8)for(room=0;room<26;room++){control=(unsigned short)(0x7f|(cw/4==1?0x200:cw/4==2?0x300:0)|((cw%4)<<10));hash=word64(hash,(uint32_t)protocol(outputs[o],inputs[r],rooms[room],control,bits));cases++;}
 __asm{fninit}__asm{fldcw saved}unpatch(0x12150,clockBytes);unpatch(0x128d0,allocBytes);assert(FreeLibrary((HMODULE)mss)&&VirtualFree(freshEntry,0,MEM_RELEASE)&&VirtualFree(restoreEntry,0,MEM_RELEASE)&&VirtualFree(code,0,MEM_RELEASE));free(image);
 printf("PASS NATIVE_DSP cases=%u/12CW restore/fresh/status/flag/completion/release/current-inheritance/shared-driver-tail source-detached; digest=%016llx, actual ENGINE+MSS source/DSP/PCM, authored prefixes/ready service; no full handle-release/save/device/campaign acceptance\n",cases,hash);printf("native_source_scalars=%u\n",nativeSourceChecks);printf("native_compared=%u mismatches=%u\n",compared,coreMismatches);return 0;}

static int exception(EXCEPTION_POINTERS*p){fprintf(stderr,"EXCEPTION stage=%s EIP=%08lx code=%08lx op=%lu address=%08lx\n",trace,p->ContextRecord->Eip,p->ExceptionRecord->ExceptionCode,(unsigned long)p->ExceptionRecord->ExceptionInformation[0],(unsigned long)p->ExceptionRecord->ExceptionInformation[1]);return EXCEPTION_EXECUTE_HANDLER;}
int main(int argc,char**argv){_set_abort_behavior(0,_WRITE_ABORT_MSG|_CALL_REPORTFAULT);SetErrorMode(SEM_NOGPFAULTERRORBOX);__try{return work(argc,argv);}__except(exception(GetExceptionInformation())){return 99;}}
