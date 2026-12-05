/* Original GAME method32C70/common448F0, loaded from the user's unmodified
 * local DLL. Authored API/resource/DObj/link leaves establish call order and
 * model-byte prefix only, never actual engine topology/pose or GAME startup. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <setjmp.h>
static unsigned char*entity;static const char*argument;
static unsigned calls,events[8],bytesAt[8],oldAt[8],object,creates,errors,reads,trees;
static uint32_t resource[3]={0,0x11111111,0x22222222};static jmp_buf escaped;
static int good=1;
#define REQUIRE(x) do{if(!(x)){fprintf(stderr,"original model line%d %s\n",__LINE__,#x);good=0;goto done;}}while(0)
static const char*__cdecl stringArg(unsigned n){reads++;if(n)good=0;return argument;}
static void*__cdecl tree(unsigned ent,unsigned unused){trees++;if(ent!=128||unused)good=0;return NULL;}
static void __cdecl scriptError(const char*text){if(!text||!*text)good=0;errors++;longjmp(escaped,1);}
static intptr_t __cdecl syscallLeaf(int op,...){va_list a;uintptr_t x;va_start(a,op);x=va_arg(a,uintptr_t);
 if(op==0x2f){unsigned slot=(unsigned)x-31;va_end(a);return (intptr_t)(slot==1?"xmodel/model_a":slot==2?"xmodel/model_b":"");}
 if(calls>=8){good=0;va_end(a);return 0;}events[calls]=(unsigned)op;bytesAt[calls]=entity[0x12d];oldAt[calls]=object;calls++;
 if(op==0x5e){unsigned local=va_arg(a,unsigned);if(x!=128||local)good=0;object=0;}
 else if(op==0x5c){uint32_t*descriptor=(uint32_t*)x;if(!descriptor||descriptor[0]!=(uint32_t)(uintptr_t)(resource+entity[0x12d]))good=0;object=++creates;}
 else if(op==0x42){if((void*)x!=entity)good=0;}
 else good=0;
 va_end(a);return 0;
}
int main(int argc,char**argv){HMODULE dll=NULL;unsigned char*base,*saved=NULL;uint32_t*modelTable,*api;uint32_t oldModels[3],oldAPI[102],localAPI[102]={0};uintptr_t oldTrap;unsigned i,passed=0;void*bind;void*table;void(__cdecl*method)(unsigned);void(__cdecl*entry)(void*);
 REQUIRE(argc==2);dll=LoadLibraryExA(argv[1],NULL,LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR|LOAD_LIBRARY_SEARCH_SYSTEM32);REQUIRE(dll);base=(unsigned char*)dll;
 entity=base+0x12fa80+128*0x2c8;modelTable=(uint32_t*)(base+0xbdc78);api=(uint32_t*)(base+0xe9938);saved=malloc(0x2c8);REQUIRE(saved);memcpy(saved,entity,0x2c8);memcpy(oldModels,modelTable,sizeof(oldModels));memcpy(oldAPI,api,sizeof(oldAPI));oldTrap=*(uintptr_t*)(base+0xa4834);
 memset(entity,0,0x2c8);entity[0]=10;*(uint16_t*)(entity+6)=128;modelTable[1]=(uint32_t)(uintptr_t)(resource+1);modelTable[2]=(uint32_t)(uintptr_t)(resource+2);
 entry=(void(__cdecl*)(void*))GetProcAddress(dll,"dllEntry");REQUIRE(entry);entry((void*)syscallLeaf);
 localAPI[5]=(uint32_t)(uintptr_t)stringArg;localAPI[45]=(uint32_t)(uintptr_t)scriptError;localAPI[51]=(uint32_t)(uintptr_t)tree;table=localAPI;bind=base+0x4c010;
 __asm mov eax,table
 __asm call bind
 method=(void(__cdecl*)(unsigned))(base+0x32c70);
 for(i=0;i<4;i++){unsigned previous=object;argument=i==2?"xmodel/model_b":i==3?"":"xmodel/model_a";calls=reads=trees=0;method(128);REQUIRE(good&&reads==1&&!errors&&calls==(i==3?2u:3u));REQUIRE(events[0]==0x5e&&bytesAt[0]==(i==2?2u:i==3?0u:1u)&&oldAt[0]==previous);REQUIRE(events[calls-1]==0x42);if(i!=3){REQUIRE(events[1]==0x5c&&trees==1&&object>previous);}else REQUIRE(!object&&!trees);passed++;}
 /* Existing registered state, then missing name: error precedes model-byte
  * publication and the first DObj/free/link leaf. No original VM recovery is
  * claimed: this authored error leaf exits the isolated call with longjmp. */
 argument="xmodel/model_a";calls=reads=trees=0;method(128);REQUIRE(good&&object&&entity[0x12d]==1);passed++;
 {unsigned previous=object;argument="xmodel/not_registered";calls=reads=trees=0;
  if(!setjmp(escaped)){method(128);REQUIRE(0);}
  REQUIRE(good&&errors==1&&reads==1&&!calls&&object==previous&&entity[0x12d]==1);passed++;
 }
 memcpy(entity,saved,0x2c8);memcpy(modelTable,oldModels,sizeof(oldModels));memcpy(api,oldAPI,sizeof(oldAPI));*(uintptr_t*)(base+0xa4834)=oldTrap;free(saved);saved=NULL;FreeLibrary(dll);dll=NULL;
 printf("ORIGINAL_SETMODEL_RESULT cases=%u passed same_name_rebuild=1 empty_clear=1 missing_before_prefix=1 authored_DObj=1\n",passed);return 0;
done:if(saved)free(saved);if(dll)FreeLibrary(dll);return 1;
}
