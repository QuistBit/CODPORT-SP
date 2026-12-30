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
int main(int argc,char**argv){FILE*f;long bytes;unsigned char*code;unsigned i,j,k,cw,fixes=0,calls=0,cases=0,mappings=0;unsigned short saved,control,after;uint64_t digest=1469598103934665603ull;const int durations[]={-1,0,1,5,50},deltas[]={0,1,2,7,-1};const float initial[]={0,.25f,.75f},targets[]={0,.1f,.5f,1};
 assert(argc==2);f=fopen(argv[1],"rb");assert(f&&!fseek(f,0,SEEK_END));bytes=ftell(f);assert(bytes==21393408);rewind(f);image=malloc(bytes);assert(image&&fread(image,1,bytes,f)==(size_t)bytes&&!fclose(f));for(i=0;i<26;i++){uint32_t va;memcpy(&va,image+0x568a10-0x400000+i*4,4);roomNames[i]=(char*)image+va-0x400000;assert(strlen(roomNames[i])<64);}
 code=VirtualAlloc(NULL,0x40f,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);assert(code);memcpy(code,image+0x445110-0x400000,0x40f);lookupEntry=code;setEntry=code+0x80;stepEntry=code+0x1d0;
 for(i=0;i+4<=0x40f;i++){uint32_t*p=(uint32_t*)(code+i);void*target=NULL;
  switch(*p){case 0x14f47f0:target=&mode;break;case 0x13f9e00:target=&blocked;break;case 0x8d4428:target=&digital;break;case 0x8d442c:target=&provider;break;case 0x8d4508:target=&roomId;break;case 0x8d450c:target=&wetCurrent;break;case 0x8d4510:target=&wetTarget;break;case 0x8d4514:target=&wetSlope;break;case 0x14f47e4:target=&roomCvar;break;case 0x14f47e8:target=&wetCvar;break;case 0x8d5838:target=&n3;break;case 0x8d5834:target=&n2;break;case 0x8d583c:target=&ns;break;case 0x8d458c:target=records;break;case 0x8d4f64:target=records[45];break;case 0x8d4c8c:target=records[32];break;case 0x8d56b0:target=handles;break;case 0x8d557c:target=samples;break;case 0x568a10:target=roomNames;break;case 0x5538a0:case 0x553838:case 0x55401c:target=image+*p-0x400000;break;case 0x55b580:target=&one;break;case 0x55b584:target=&zero;break;
  case 0x533450:target=&digitalRoom;break;case 0x533364:target=&providerRoom;break;case 0x533350:target=&status3Call;break;case 0x5333ac:target=&status2Call;break;case 0x5333bc:target=&statusSCall;break;case 0x533448:target=&effectsCall;break;case 0x533348:target=&sampleCall;break;case 0x533434:target=&streamCall;break;case 0x533338:target=&closeCall;break;}
  if(target){*p=(uint32_t)(uintptr_t)target;fixes++;}
 }
 for(i=0;i+5<=0x40f;i++)if(code[i]==0xe8){int32_t displacement;uint32_t va;void*target=NULL;memcpy(&displacement,code+i+1,4);va=0x445110+i+5+displacement;if(va==0x51a945)target=atoi;else if(va==0x52ab6f)target=_stricmp;else if(va==0x42e300)target=print_observer;if(target){displacement=(int32_t)((uintptr_t)target-(uintptr_t)(code+i+5));memcpy(code+i+1,&displacement,4);calls++;}}
 assert(fixes&&calls==4&&FlushInstructionCache(GetCurrentProcess(),NULL,0));__asm{fnstcw saved}
 for(i=0;i<26;i++){char numeric[20],upper[64];reset(.25f);assert(original_lookup(roomNames[i])==(int)i&&!printed);sprintf(numeric,"%ux",i);assert(original_lookup(numeric)==(int)i&&!printed);strcpy(upper,roomNames[i]);_strupr(upper);assert(original_lookup(upper)==(int)i&&!printed);mappings+=3;}
 reset(.25f);assert(original_lookup("26")==0&&printed==27);reset(.25f);assert(original_lookup(" 22")==0&&printed==27);mappings+=2;
 for(cw=0;cw<12;cw++){control=(unsigned short)(0x7f|(cw/4==1?0x200:cw/4==2?0x300:0)|((cw%4)<<10));
  for(i=0;i<3;i++)for(j=0;j<4;j++)for(k=0;k<25;k++){float model[3],actual[3];unsigned b;__asm{fninit}__asm{fldcw control}reset(initial[i]);model[0]=wetCurrent;model[1]=wetTarget;model[2]=wetSlope;roomExpected=original_lookup("underwater");original_set("underwater",targets[j],durations[k/5]);assert(roomCalls==2&&roomId==roomExpected&&wetCurrent==initial[i]&&!blocked);set_model(model,targets[j],durations[k/5]);step_model(model,deltas[k%5]);expectedWet=model[0];original_step(deltas[k%5]);actual[0]=wetCurrent;actual[1]=wetTarget;actual[2]=wetSlope;if(memcmp(actual,model,sizeof(model))){printf("MISMATCH cw=%x initial=%g target=%g duration=%d delta=%d actual=%g/%g/%g model=%g/%g/%g\n",control,initial[i],targets[j],durations[k/5],deltas[k%5],actual[0],actual[1],actual[2],model[0],model[1],model[2]);return 3;}for(b=0;b<3;b++){uint32_t bits;memcpy(&bits,actual+b,4);digest=(digest^bits)*1099511628211ull;}__asm{fnstcw after}assert(after==control);cases++;}
 }
 __asm{fninit}__asm{fldcw saved}
 /* Routing and exact literal override: semantic room ID alone is insufficient. */
 reset(.25f);mode=1;roomExpected=original_lookup("underwater");original_set("underwater",.5f,0);assert(blocked&&roomCalls==2&&wetTarget==.5f);mode=1;n3=2;n2=2;ns=2;*(int*)records[0]=1;statuses[1]=2;*(int*)records[45]=1;sampleStatuses[46]=2;statuses[32]=2;expectedWet=1;original_set("UNDERWATER",0,0);assert(!blocked&&fxCalls==1&&!sampleCalls&&!streamCalls&&!closed&&wetTarget==.5f&&wetSlope==.25f);expectedWet=.5f;original_step(2);assert(fxCalls==2&&sampleCalls==1&&streamCalls==1&&closed==1&&!handles[32]&&wetCurrent==.5f);cases++;
 reset(.25f);mode=1;original_set("generic",.9f,100);assert(!roomCalls&&roomId==7&&wetTarget==.6f&&wetSlope==.125f);cases++;
 reset(.25f);mode=1;blocked=1;n3=2;expectedWet=1;statuses[1]=2;original_set("22",0,0);assert(!blocked&&!roomCalls&&fxCalls==1&&wetTarget==.6f);cases++;
 reset(.25f);digital=NULL;original_set("underwater",.9f,10);assert(!roomCalls&&roomId==7&&wetTarget==.6f);cases++;
 reset(.25f);n3=n2=ns=2;wetSlope=0;statuses[32]=2;original_step(1);assert(!fxCalls&&!sampleCalls&&!streamCalls&&!closed&&handles[32]);cases++;
 assert(VirtualFree(code,0,MEM_RELEASE));free(image);printf("PASS %u original room214 setter/frame cases/12CW mappings=%u absolute_fixups=%u external_call_fixups=%u digest=%016llx; original lookup/min1/stored wet crossing/driver routes/literal override/sample gates/stream close; authored CRT/provider/status leaves\n",cases,mappings,fixes,calls,digest);return 0;
}
