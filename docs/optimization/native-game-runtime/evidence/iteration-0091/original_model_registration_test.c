/* Targeted original GAME44600 oracle. The DLL remains local and unchanged.
 * Configstrings, resource loading and script-error escape are authored leaves.
 * No actual ENGINE resource, VM recovery or GAME initialization is claimed. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <setjmp.h>
static char names[256][64];static uint32_t resources[256];
static uint32_t *models,*initializing,*dirty;static void*resolver;
static unsigned reads,loads,sets,errors,cases,good=1;static jmp_buf escaped;
#define REQUIRE(x) do{if(!(x)){fprintf(stderr,"registration line%d %s\n",__LINE__,#x);return 1;}}while(0)
static void __cdecl scriptError(const char*s){if(!s||!*s)good=0;errors++;longjmp(escaped,1);}
static intptr_t __cdecl syscallLeaf(int op,...){va_list a;uintptr_t x;va_start(a,op);x=va_arg(a,uintptr_t);
 if(op==0x2f){unsigned slot=(unsigned)x-31;reads++;if(slot<1||slot>255){good=0;va_end(a);return 0;}va_end(a);return(intptr_t)names[slot];}
 if(op==0x5b){const char*name=(const char*)x;unsigned i;loads++;if(!*initializing||sets||*dirty)good=0;for(i=1;i<256&&names[i][0];i++){}if(i>=256)good=0;va_end(a);return(intptr_t)(resources+i);}
 if(op==0x2d){const char*name=va_arg(a,const char*);unsigned slot=(unsigned)x-31;sets++;if(!*initializing||loads!=1||*dirty||slot<1||slot>255||models[slot]!=(uint32_t)(uintptr_t)(resources+slot))good=0;else strcpy(names[slot],name);va_end(a);return 0;}
 good=0;va_end(a);return 0;
}
static unsigned invoke(const char*name){unsigned result;
 __asm mov edi,name
 __asm call resolver
 __asm mov result,eax
 return result;
}
static void reset(void){memset(names,0,sizeof(names));memset(models,0,256*sizeof(*models));*initializing=*dirty=0;reads=loads=sets=errors=0;strcpy(names[1],"xmodel/Alpha");models[1]=(uint32_t)(uintptr_t)(resources+1);}
static int success(const char*name,unsigned initial,unsigned index,unsigned expectedReads,unsigned registrations){unsigned result;*initializing=initial;reads=loads=sets=errors=0;*dirty=0;result=invoke(name);REQUIRE(good&&result==index&&reads==expectedReads&&loads==registrations&&sets==registrations&&!errors&&*dirty==registrations);cases++;return 0;}
static int missing(const char*name,unsigned expectedReads){*initializing=0;*dirty=0;reads=loads=sets=errors=0;if(!setjmp(escaped)){invoke(name);REQUIRE(0);}REQUIRE(good&&errors==1&&reads==expectedReads&&!loads&&!sets&&!*dirty);cases++;return 0;}
int main(int argc,char**argv){HMODULE dll;unsigned char*base;uint32_t localAPI[102]={0};void*bind,*table;void(__cdecl*entry)(void*);unsigned i;
 REQUIRE(argc==2);dll=LoadLibraryExA(argv[1],NULL,LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR|LOAD_LIBRARY_SEARCH_SYSTEM32);REQUIRE(dll);base=(unsigned char*)dll;
 models=(uint32_t*)(base+0xbdc78);initializing=(uint32_t*)(base+0x2db248);dirty=initializing+1;resolver=base+0x44600;
 entry=(void(__cdecl*)(void*))GetProcAddress(dll,"dllEntry");REQUIRE(entry);entry((void*)syscallLeaf);localAPI[45]=(uint32_t)(uintptr_t)scriptError;table=localAPI;bind=base+0x4c010;
 __asm mov eax,table
 __asm call bind
 reset();REQUIRE(!success("",0,0,0,0));REQUIRE(!success("xmodel/Alpha",0,1,1,0));REQUIRE(!success("xmodel/aLPHA",0,1,1,0));REQUIRE(!success("XMODEL/ALPHA",0,1,1,0));
 REQUIRE(!missing("xmodel/New",2));REQUIRE(!success("xmodel/New",1,2,2,1));REQUIRE(!success("xmodel/new",0,2,2,0));REQUIRE(!missing("xmodel\\Alpha",3));
 reset();strcpy(names[3],"xmodel/Later");REQUIRE(!missing("xmodel/Later",2));REQUIRE(!success("xmodel/Later",1,2,2,1));
 reset();strcpy(names[1],"bare_model");REQUIRE(!success("BARE_MODEL",0,1,1,0));
 reset();for(i=1;i<256;i++){sprintf(names[i],"xmodel/Model%u",i);models[i]=(uint32_t)(uintptr_t)(resources+i);}REQUIRE(!success("xmodel/model255",0,255,255,0));REQUIRE(!missing("xmodel/absent",255));
 FreeLibrary(dll);printf("ORIGINAL_MODEL_REGISTRATION_RESULT cases=%u passed late_new_refused=1 case_insensitive=1 first_gap=1 authored_resources=1\n",cases);return 0;
}
