/* New production sound projection versus the actual pinned CG constructor.
 * Local original resources/DLL remain private; this is not full CFG parsing. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include "q_shared.h"
#include "bg_public.h"
#include "cod1_shock_parse.h"
static void*buildEntry;
static int __cdecl observe(int command,...){(void)command;assert(!"unexpected constructor syscall");return 0;}
__declspec(naked) static void originalBuild(void*p){__asm{push esi}__asm{mov esi,[esp+8]}__asm{call buildEntry}__asm{pop esi}__asm{ret}}
static void*variable(HMODULE module,const char*name){unsigned i;uintptr_t*t=(void*)((unsigned char*)module+0x66130);for(i=0;i<28;i++,t+=4)if(!strcmp((char*)t[1],name))return(void*)t[0];return NULL;}
static void assign(HMODULE module,const char*name,const char*value){void*p=variable(module,name);float f=(float)atof(value);int n=atoi(value);assert(p&&strlen(value)<256);memcpy((unsigned char*)p+8,&f,4);memcpy((unsigned char*)p+12,&n,4);strcpy((char*)p+16,value);}
static void source(HMODULE module,const char*data){const char*p=data;char line[1024],name[128],value[256];unsigned fields=0;while(*p){const char*e=strchr(p,'\n');size_t n=e?(size_t)(e-p):strlen(p);assert(n<sizeof(line));memcpy(line,p,n);line[n]=0;if(sscanf(line," %127s \"%255[^\"]\"",name,value)==2&&!strncmp(name,"cg_shock_",9)){assign(module,name,value);fields++;}p+=n;if(*p=='\n')p++;}assert(fields>=28);}
int main(int argc,char**argv){HMODULE module;void(__cdecl*link)(int(__cdecl*)(int,...));unsigned char raw[124];c1swResource_t result,expected;unsigned i,j,file,variation,cases=0;unsigned short saved,control,after;uint64_t digest=1469598103934665603ull;const char*values[]={"-3","-.0015","0",".0005",".0015",".025",".1234567","1","2.5"};
 assert(argc==8);module=LoadLibraryA(argv[1]);assert(module);link=(void*)GetProcAddress(module,"dllEntry");assert(link);link(observe);buildEntry=(unsigned char*)module+0x21160;__asm{fnstcw saved}
 for(file=2;file<8;file++){FILE*f=fopen(argv[file],"rb");long bytes;char*data,*text;assert(f&&!fseek(f,0,SEEK_END));bytes=ftell(f);assert(bytes>0&&bytes<60000);rewind(f);data=malloc(bytes+1);text=malloc(bytes+2048);assert(data&&text&&fread(data,1,bytes,f)==(size_t)bytes&&!fclose(f));data[bytes]=0;
  for(i=0;i<3;i++)for(j=0;j<4;j++)for(variation=0;variation<10;variation++){
   control=(unsigned short)(0x7f|(i==1?0x200:i==2?0x300:0)|(j<<10));__asm{fninit}__asm{fldcw control}
   strcpy(text,data);if(variation){const char*v=values[variation-1];sprintf(text+bytes,"\ncg_shock_soundFadeInTime \"%s\"\ncg_shock_soundFadeOutTime \"%s\"\ncg_shock_soundLoopFadeTime \"%s\"\ncg_shock_soundLoopEndDelay \"%s\"\ncg_shock_soundModEndDelay \"%s\"\n",v,v,v,v,v);}
   assert(C1SW_Parse(text,strlen(text),&result));source(module,text);memset(raw,0,sizeof(raw));originalBuild(raw);memset(&expected,0,sizeof(expected));
   memcpy(&expected.sound_enabled,raw+0x14,4);memcpy(&expected.fade_in,raw+0x18,4);memcpy(&expected.fade_out,raw+0x1c,4);memcpy(&expected.loop_fade,raw+0x60,4);memcpy(&expected.loop_end,raw+0x64,4);memcpy(&expected.mod_end,raw+0x5c,4);memcpy(expected.targets,raw+0x34,40);memcpy(&expected.wet,raw+0x20,4);memcpy(expected.room,raw+0x24,16);
   if(memcmp(&result,&expected,sizeof(result))){unsigned n;for(n=0;n<sizeof(result);n++)if(((unsigned char*)&result)[n]!=((unsigned char*)&expected)[n])printf("FIELD_MISMATCH file=%u variant=%u cw=%x offset=%u got=%u expected=%u\n",file-2,variation,control,n,((unsigned char*)&result)[n],((unsigned char*)&expected)[n]);fflush(stdout);}assert(!memcmp(&result,&expected,sizeof(result)));{unsigned n;for(n=0;n<sizeof(result);n++)digest=(digest^((unsigned char*)&result)[n])*1099511628211ull;}
   __asm{fnstcw after}assert(after==control);cases++;
  }free(text);free(data);
 }__asm{fninit}__asm{fldcw saved}assert(FreeLibrary(module));printf("PASS %u production shock projections /6local resources/12CW baseline+9time vectors digest=%016llx; original constructor executed, CFG/frame/player/audio authority not accepted\n",cases,digest);return 0;
}
