/* ABI-only adapter test. The wrapper's vmMain reference is explicitly aliased
 * to ObserverForwardSpy in this object alone; no actual GAME body is replaced.
 * Actual ENGINE/GAME bootstrap is a separate runtime proof. */
#include "g_local.h"
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "actor_engine_observer_build.h"
int QDECL ObserverVmMain(int,int,int,int,int,int,int,int);
void dllEntry(int(QDECL*)(int,...));
static int seen[8],calls,argcValue=1,argvReads,argcReads,cvarReads,prints;
static const char*name="status",*label="";
#define CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL forwarding%d: %s\n",__LINE__,#x);exit(1);}}while(0)
static uint32_t mix(const int words[8]){uint32_t h=UINT32_C(0x9e3779b9),w;unsigned k;for(k=0;k<8;++k){memcpy(&w,words+k,4);h=(h^w)*UINT32_C(16777619);}return h;}
int ObserverForwardSpy(int c,int a0,int a1,int a2,int a3,int a4,int a5,int a6){int words[8]={c,a0,a1,a2,a3,a4,a5,a6},result;uint32_t bits;memcpy(seen,words,sizeof(seen));++calls;bits=mix(words);memcpy(&result,&bits,4);return result;}
static int QDECL engine(int command,...){va_list v;va_start(v,command);
 if(command==G_ARGC){++argcReads;va_end(v);return argcValue;}
 if(command==G_ARGV){int index=va_arg(v,int);char*out=va_arg(v,char*);int cap=va_arg(v,int);++argvReads;CHECK(index==0||index==1);snprintf(out,(size_t)cap,"%s",index?label:name);}
 else if(command==G_CVAR_VARIABLE_STRING_BUFFER){const char*key=va_arg(v,const char*);char*out=va_arg(v,char*);int cap=va_arg(v,int);++cvarReads;CHECK(!strcmp(key,"mapname"));snprintf(out,(size_t)cap,"unit_map");}
 else if(command==G_PRINT){const char*text=va_arg(v,const char*);++prints;CHECK(strlen(text)<=3000);fputs(text,stdout);}
 else{fprintf(stderr,"FAIL unexpected forwarding ENGINE import%d\n",command);exit(1);}va_end(v);return 0;
}
static void packet(unsigned index,int command,int words[8]){unsigned k;words[0]=command;for(k=1;k<8;++k){uint32_t w=index*UINT32_C(0x01020304)^UINT32_C(0x80000000)^(UINT32_C(0x11111111)*k);memcpy(words+k,&w,4);}}
int main(int argc,char**argv){unsigned n;uint64_t checksum=0;int words[8],result;uint32_t bits;(void)argv;if(argc!=1)return 2;dllEntry(engine);
 for(n=0;n<65;++n){packet(n,n==64?GAME_CONSOLE_COMMAND:(int)n-2,words);if(n==64)name="ngr_observer_state_extra";result=ObserverVmMain(words[0],words[1],words[2],words[3],words[4],words[5],words[6],words[7]);memcpy(&bits,&result,4);CHECK(calls==(int)n+1&&!memcmp(seen,words,sizeof(seen))&&bits==mix(words));checksum=checksum*UINT64_C(1099511628211)^bits^n;}
 CHECK(argvReads==2&&!argcReads&&!cvarReads&&!prints);name="ngr_observer_state";
 argcValue=1;CHECK(ObserverVmMain(GAME_CONSOLE_COMMAND,0,0,0,0,0,0,0)==1);
 argcValue=3;CHECK(ObserverVmMain(GAME_CONSOLE_COMMAND,0,0,0,0,0,0,0)==1);
 argcValue=2;label="bad label";CHECK(ObserverVmMain(GAME_CONSOLE_COMMAND,0,0,0,0,0,0,0)==1);
 label="abcdefghijklmnopqrstuvwxyz1234567";CHECK(strlen(label)==33&&ObserverVmMain(GAME_CONSOLE_COMMAND,0,0,0,0,0,0,0)==1);
 label="";CHECK(ObserverVmMain(GAME_CONSOLE_COMMAND,0,0,0,0,0,0,0)==1);
 label="unit_state";CHECK(ObserverVmMain(GAME_CONSOLE_COMMAND,0,0,0,0,0,0,0)==1&&calls==65&&argvReads==12&&argcReads==6&&cvarReads==1&&prints==6);
 printf("NGR_OBSERVER_FORWARDING {\"schema\":1,\"build_id\":\"%s\",\"forward_calls\":65,\"argument_words\":8,\"checksum\":%llu,\"console_command\":%d,\"refusals\":5,\"cold_observations\":1,\"argv_reads\":12,\"argc_reads\":6,\"cvar_reads\":1,\"print_calls\":6,\"unit_wire_only\":true,\"actual_game_init_called\":false}\n",OBSERVER_BUILD_ID,(unsigned long long)checksum,GAME_CONSOLE_COMMAND);return 0;
}
