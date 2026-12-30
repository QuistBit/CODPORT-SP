/* New quantum-selection boundary. Actual local ENGINE bootstrap and MSS
 * sizing execute; authored configuration and hardware latency/PCM-size inputs.
 * No original instructions/strings/table data embedded in this source. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
static unsigned char*image,*module,*code;static void*sizingEntry;static unsigned char driver[1024],rateCvar[64],bitsCvar[64],stereoCvar[64];static void*ratePtr=rateCvar,*bitsPtr=bitsCvar,*stereoPtr=stereoCvar,*driverHandle;static struct{int integer;}nativeRateCvar;static struct{int integer;}*s_khz=(void*)&nativeRateCvar;static struct{int speed;}dma;static unsigned rateDifferences;
static void native_rate(void){
#include "native_rate_selection.inc"
}
static unsigned selectedRate,selectedBits,selectedChannels,preferenceCalls,openCalls,prints,cases,waveCases,dsCases;static uint64_t digest=1469598103934665603ull;
static unsigned rd(const unsigned char*p,unsigned o){unsigned n;memcpy(&n,p+o,4);return n;}static void wr(unsigned char*p,unsigned o,unsigned n){memcpy(p+o,&n,4);}
static int __stdcall preference_leaf(unsigned n,int value){assert(n==1&&value==77);preferenceCalls++;return 64;}
static void*__stdcall open_leaf(unsigned rate,unsigned bits,unsigned channels,unsigned flags){assert(!flags);selectedRate=rate;selectedBits=bits;selectedChannels=channels;openCalls++;return NULL;}
static const char*__stdcall error_leaf(void){return "authored unavailable device";}
static int print_leaf(const char*f,...){assert(f>=(const char*)image&&f<(const char*)image+21393408);prints++;return 0;}
static int(__stdcall*preferenceCall)(unsigned,int)=preference_leaf;static void*(__stdcall*openCall)(unsigned,unsigned,unsigned,unsigned)=open_leaf;static const char*(__stdcall*errorCall)(void)=error_leaf;
__declspec(naked)static void sizing_done(void){__asm{add esp,4}__asm{add esp,24h}__asm{pop edi}__asm{pop esi}__asm{pop ebx}__asm{pop ebp}__asm{ret}}
__declspec(naked)static void original_sizing(void*state,unsigned latency){__asm{push ebp}__asm{push ebx}__asm{push esi}__asm{push edi}__asm{sub esp,24h}__asm{mov esi,[esp+38h]}__asm{mov eax,[esp+3ch]}__asm{mov[esp+20h],eax}__asm{mov ecx,[esi+20h]}__asm{jmp sizingEntry}}
static void program(unsigned output,unsigned channels,unsigned width){memset(driver,0,sizeof(driver));wr(driver,0x14,output);wr(driver,0x20,channels);wr(driver,0x24,width);wr(driver,0x90,output);wr(driver,0x94,output*channels*width);}
static void inspect(unsigned frames){unsigned i;assert(rd(driver,0x2c)==frames&&rd(driver,0x28)==frames*rd(driver,0x20)&&rd(driver,0x64)==rd(driver,0x28)*rd(driver,0x24)&&rd(driver,0x3c)==rd(driver,0x28)*4);for(i=0;i<4;i++){unsigned n=rd(driver,(unsigned[]){0x2c,0x28,0x64,0x3c}[i]);digest=(digest^n)*1099511628211ull;}}
int main(int argc,char**argv){FILE*f;unsigned i,j,k,channels,width,latency,old;unsigned rates[]={11025,22050,44100},latencies[]={20,21,35,75},buffers[]={256,1024,4096};int khz[]={11,22,44,48},bits[]={8,16,24},stereo[]={0,1,-1};unsigned char saved[5];DWORD protection,unused;int32_t displacement;int(__stdcall*preference)(unsigned,int);
 _set_abort_behavior(0,_WRITE_ABORT_MSG|_CALL_REPORTFAULT);SetErrorMode(SEM_NOGPFAULTERRORBOX);setvbuf(stdout,NULL,_IONBF,0);assert(argc==3);f=fopen(argv[1],"rb");assert(f);image=malloc(21393408);assert(image&&fread(image,1,21393408,f)==21393408&&fgetc(f)==EOF&&!fclose(f));code=VirtualAlloc(NULL,0xea,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);assert(code);memcpy(code,image+0x416b0,0xea);
 for(i=0;i+4<=0xea;i++){unsigned va;void*target=NULL;memcpy(&va,code+i,4);switch(va){case 0x14f47c8:target=&ratePtr;break;case 0x14f47c4:target=&bitsPtr;break;case 0x14f47bc:target=&stereoPtr;break;case 0x533374:target=&preferenceCall;break;case 0x53343c:target=&openCall;break;case 0x533408:target=&errorCall;break;case 0x8d4428:target=&driverHandle;break;}if(va>=0x554000&&va<0x554200)target=image+va-0x400000;if(target){va=(unsigned)(uintptr_t)target;memcpy(code+i,&va,4);}}
 for(j=0;j<4;j++){unsigned target;i=(unsigned[]){0x21,0x55,0xa9,0xdb}[j];assert(code[i]==0xe8);memcpy(&displacement,code+i+1,4);target=0x4416b0+i+5+displacement;assert(target==0x42e300);displacement=(int32_t)((uintptr_t)print_leaf-(uintptr_t)(code+i+5));memcpy(code+i+1,&displacement,4);}
 assert(FlushInstructionCache(GetCurrentProcess(),code,0xea));for(i=0;i<4;i++)for(j=0;j<3;j++)for(k=0;k<3;k++){wr(rateCvar,0x20,khz[i]);wr(bitsCvar,0x20,bits[j]);wr(stereoCvar,0x20,stereo[k]);assert(!((int(__cdecl*)(void))code)());assert(selectedRate==(unsigned)(khz[i]==11?11025:khz[i]==44?44100:22050)&&selectedBits==(unsigned)(bits[j]==8?1:2)&&selectedChannels==(unsigned)(stereo[k]?2:1)&&!driverHandle);nativeRateCvar.integer=khz[i];native_rate();rateDifferences+=(unsigned)(dma.speed!=(int)selectedRate);cases++;}
 assert(preferenceCalls==36&&openCalls==36);
#ifdef CONTROL
 assert(rateDifferences==9);
#else
 assert(!rateDifferences);
#endif
 printf("NATIVE_RATE different_cases=%u cases=36 actual_SNDDMA_InitDS_selection_vs_original_ENGINE\n",rateDifferences);printf("PASS ENGINE_BOOTSTRAP cases=%u pref1_77=%u open_calls=%u width_argument1or2 flags0 unavailable_branch_original\n",cases,preferenceCalls,openCalls);
 module=(void*)LoadLibraryExA(argv[2],NULL,LOAD_WITH_ALTERED_SEARCH_PATH);assert(module);*(unsigned short*)(module+0x59294)=0;preference=(void*)GetProcAddress((HMODULE)module,"_AIL_set_preference@8");assert(preference);old=preference(14,8192);assert(old==8192);old=preference(45,100);assert(old==100);
 /* The original sizing reaches its allocation call only after recording all
  * quantum fields. Redirect that import boundary to restore this owned frame. */
 memcpy(saved,module+0x2eb2e,5);assert(VirtualProtect(module+0x2eb2e,5,PAGE_EXECUTE_READWRITE,&protection));module[0x2eb2e]=0xe9;displacement=(int32_t)((uintptr_t)sizing_done-(uintptr_t)(module+0x2eb33));memcpy(module+0x2eb2f,&displacement,4);assert(VirtualProtect(module+0x2eb2e,5,protection,&unused));assert(FlushInstructionCache(GetCurrentProcess(),module+0x2eb2e,5));
 for(i=0;i<3;i++)for(channels=1;channels<=2;channels++)for(width=1;width<=2;width++)for(j=0;j<4;j++){unsigned target,frames,time;program(rates[i],channels,width);latency=latencies[j];target=((rates[i]*channels*width*100/1000)&~1023u);if(target>8192)target=8192;time=latency;do{time+=5;frames=((rates[i]*time/1000)+3)&~3u;}while(frames*channels*width<target);sizingEntry=module+0x2ea9c;original_sizing(driver,latency);inspect(frames);waveCases++;if(width==2&&channels==2)printf("WAVE rate=%u measured_ms=%u frames=%u build_bytes=%u pcm_bytes=%u\n",rates[i],latency,rd(driver,0x2c),rd(driver,0x3c),rd(driver,0x64));}
 for(i=0;i<3;i++)for(channels=1;channels<=2;channels++)for(width=1;width<=2;width++)for(j=0;j<3;j++){program(rates[i],channels,width);wr(driver,0xec,buffers[j]*channels*width);sizingEntry=module+0x2eb0e;original_sizing(driver,0);inspect(buffers[j]);dsCases++;}
 assert(VirtualProtect(module+0x2eb2e,5,PAGE_EXECUTE_READWRITE,&protection));memcpy(module+0x2eb2e,saved,5);assert(VirtualProtect(module+0x2eb2e,5,protection,&unused));assert(FreeLibrary((HMODULE)module));assert(VirtualFree(code,0,MEM_RELEASE));free(image);printf("PASS QUANTUM_SIZING wave_cases=%u DS_cases=%u original_integer_sizing digest=%016llx hardware_inputs_authored_no_local_device_selection_claim\n",waveCases,dsCases,digest);return 0;}
