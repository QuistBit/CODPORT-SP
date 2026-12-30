/* Execute the original CG dynamic sound worker through an authored syscall
 * observer. Original DLL/assets remain private. Not full CG or audio output. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <assert.h>
#include <stdint.h>
#include <stdarg.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <float.h>
static void*entry;
static void*buildEntry;
static float captured[10];static int submissions,otherCalls;
static int __cdecl observe(int command,...){va_list ap;va_start(ap,command);
 if(command==213){const float*p=va_arg(ap,const float*);int ms=va_arg(ap,int);assert(!ms);memcpy(captured,p,sizeof(captured));submissions++;}
 else {assert(command==214||command==190||command==192||command==193);otherCalls++;}
 va_end(ap);return 0;
}
__declspec(naked) static void original(void*p,int elapsed,int duration){__asm{mov eax,[esp+4]}__asm{mov ecx,[esp+8]}__asm{mov edx,[esp+12]}__asm{push edx}__asm{push ecx}__asm{call entry}__asm{add esp,8}__asm{ret}}
__declspec(naked) static void build(void*p){__asm{push esi}__asm{mov esi,[esp+8]}__asm{call buildEntry}__asm{pop esi}__asm{ret}}
static void*vmvar(HMODULE module,const char*name){unsigned i;uintptr_t*table=(void*)((unsigned char*)module+0x66130);for(i=0;i<28;i++,table+=4)if(!strcmp((char*)table[1],name))return(void*)table[0];assert(0);return NULL;}
static float value(const unsigned char*r,unsigned offset){float f;memcpy(&f,r+offset,4);return f;}
static int integer(const unsigned char*r,unsigned offset){int n;memcpy(&n,r+offset,4);return n;}
static void setvalue(HMODULE module,const char*name,float f){memcpy((unsigned char*)vmvar(module,name)+8,&f,4);}
static int milliseconds(float seconds,int minimum){float thousand=1000,rounded;double bias;uint64_t bits=0x3e10000000000000ull;int result;memcpy(&bias,&bits,8);__asm{fld seconds}__asm{fmul thousand}__asm{fstp rounded}__asm{fld rounded}__asm{fadd bias}__asm{fistp result}return minimum&&result<1?1:result;}
static void expected(float*out,const float*targets,int enable,int elapsed,int duration,int fadeIn,int fadeOut,int delay){float factor,one=1,zero=0;int remaining=(int)((unsigned)fadeOut+(unsigned)delay-(unsigned)elapsed+(unsigned)duration),divisor,numerator,i;
 if(!enable){for(i=0;i<10;i++)out[i]=1;return;}
 if(remaining<fadeOut){numerator=remaining;divisor=fadeOut;}else if(elapsed<fadeIn){numerator=elapsed;divisor=fadeIn;}else{factor=1;goto values;}
 __asm{fild numerator}__asm{fidiv divisor}__asm{fstp factor}
 if(factor<0)factor=0;
values:for(i=0;i<10;i++){float target=targets[i],result;__asm{fld target}__asm{fsub one}__asm{fmul factor}__asm{fadd one}__asm{fstp result}out[i]=result;}(void)zero;
}
int main(int argc,char**argv){HMODULE module;void(__cdecl*link)(int(__cdecl*)(int,...));unsigned char resource[124];float targets[10],model[10];unsigned short saved,control,after;unsigned a,b,c,d,e,k,i,j,cases=0,builderChecks=0;uint64_t digest=1469598103934665603ull;const int fades[]={0,1,25,1000},delays[]={0,10,250},durations[]={0,20,1000},times[]={-1,0,1,10,19,20,21,250,1000,2000};
 assert(argc==2);module=LoadLibraryA(argv[1]);if(!module){printf("LOAD_FAILED error=%lu\n",GetLastError());return 2;}link=(void*)GetProcAddress(module,"dllEntry");assert(link);link(observe);entry=(unsigned char*)module+0x21960;buildEntry=(unsigned char*)module+0x21160;__asm{fnstcw saved}
 /* Registered table is vmCvar*,name,default,flags (not name-first). Populate
  * the actual private original VM variables, then run its real constructor. */
 {uintptr_t*t=(void*)((unsigned char*)module+0x66130);__asm{fninit}for(i=0;i<28;i++,t+=4){float f=(float)atof((char*)t[2]);int n=atoi((char*)t[2]);assert(t[3]==512);memcpy((unsigned char*)t[0]+8,&f,4);memcpy((unsigned char*)t[0]+12,&n,4);strcpy((char*)t[0]+16,(char*)t[2]);}
  memset(resource,0,sizeof(resource));build(resource);assert(integer(resource,0x14)==1&&integer(resource,0x18)==250&&integer(resource,0x1c)==2500&&integer(resource,0x60)==1500&&integer(resource,0x64)==-3000&&integer(resource,0x5c)==2000&&value(resource,0x20)==.5f&&!strcmp((char*)resource+0x24,"underwater"));
  {const float v[]={.1f,1,.1f,.1f,.5f,.2f,1,1,1,1};for(i=0;i<10;i++)if(value(resource,0x34+i*4)!=v[i])printf("BUILDER_TARGET index=%u actual=%.9g expected=%.9g\n",i,value(resource,0x34+i*4),v[i]);fflush(stdout);assert(!memcmp(resource+0x34,v,sizeof(v)));}builderChecks++;
  {const char*names[]={"auto","menu","body","item","weapon","voice","local","music","announcer","shellshock"};char name[80];float values[10];for(i=0;i<10;i++){sprintf(name,"cg_shock_volume_%s",names[i]);values[i]=(float)(i+1)/16;setvalue(module,name,values[i]);}build(resource);assert(!memcmp(resource+0x34,values,sizeof(values)));builderChecks++;}
 }
 for(i=0;i<3;i++)for(j=0;j<4;j++){
  control=(unsigned short)(0x7f|(i==1?0x200:i==2?0x300:0)|(j<<10));
  {const float inputs[]={-3,-.0015f,0,.0005f,.0015f,.025f,.1234567f,1,2.5f};const char*names[]={"cg_shock_soundFadeInTime","cg_shock_soundFadeOutTime","cg_shock_soundLoopFadeTime","cg_shock_soundLoopEndDelay","cg_shock_soundModEndDelay"};const unsigned offsets[]={0x18,0x1c,0x60,0x64,0x5c};for(a=0;a<9;a++){for(b=0;b<5;b++)setvalue(module,names[b],inputs[a]);__asm{fninit}__asm{fldcw control}build(resource);for(b=0;b<5;b++)assert(integer(resource,offsets[b])==milliseconds(inputs[a],b<3));__asm{fnstcw after}assert(after==control);builderChecks++;}}
  for(a=0;a<4;a++)for(b=0;b<4;b++)for(c=0;c<3;c++)for(d=0;d<3;d++)for(e=0;e<10;e++)for(k=0;k<8;k++){
   int enable=k/4,pattern=k%4,n;memset(resource,0,sizeof(resource));memcpy(resource+0x14,&enable,4);memcpy(resource+0x18,fades+a,4);memcpy(resource+0x1c,fades+b,4);memcpy(resource+0x5c,delays+c,4);
   for(n=0;n<10;n++)targets[n]=pattern==0?0:pattern==1?1:pattern==2?(float)(n+1)/10:(n&1?1.234567f:.1234567f);memcpy(resource+0x34,targets,sizeof(targets));submissions=0;
   __asm{fninit}__asm{fldcw control}original(resource,times[e],durations[d]);assert(submissions==1);expected(model,targets,enable,times[e],durations[d],fades[a],fades[b],delays[c]);
   if(memcmp(captured,model,sizeof(model))){printf("MISMATCH cw=%x in=%d out=%d delay=%d elapsed=%d duration=%d pattern=%d enable=%d\n",control,fades[a],fades[b],delays[c],times[e],durations[d],pattern,enable);return 3;}
   for(n=0;n<10;n++){uint32_t bits;assert(captured[n]==captured[n]&&captured[n]>=0&&captured[n]<=FLT_MAX);memcpy(&bits,captured+n,4);digest=(digest^bits)*1099511628211ull;}
   __asm{fnstcw after}assert(after==control);cases++;
  }
 }__asm{fninit}__asm{fldcw saved}assert(FreeLibrary(module));printf("PASS %u original dynamic CG vectors/12CW ten targets duration0 digest=%016llx other_observed_calls=%d builder_checks=%u; fade-out precedence/delay/tail/disabled neutral, full CG/provider not executed\n",cases,digest,otherCalls,builderChecks);return 0;
}
