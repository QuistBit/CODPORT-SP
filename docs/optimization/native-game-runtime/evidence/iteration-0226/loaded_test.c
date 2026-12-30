#include "game/q_shared.h"
#include "qcommon/qcommon.h"
#include <windows.h>
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <stdarg.h>
#include <limits.h>
#include <stddef.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL %u %s\n",__LINE__,#x);exit(2);}}while(0)
typedef void*unzFile;
/* GENERATED_OWNER_TYPES */
static searchpath_t*fs_searchpaths;
/* GENERATED_PRODUCTION_QUERIES */
static unsigned char*image;static void*native_checksums,*native_names,*native_pure;
static uint32_t get32(void*p){uint32_t x;memcpy(&x,p,4);return x;}
static void put32(void*p,uintptr_t x){uint32_t n=(uint32_t)x;memcpy(p,&n,4);}
void QDECL Com_Error(int code,const char*fmt,...){(void)code;(void)fmt;CHECK(0);}
void QDECL Com_Printf(const char*fmt,...){(void)fmt;}
static uintptr_t external(unsigned a){switch(a){case 0x440940:return(uintptr_t)va;case 0x51aa00:return(uintptr_t)strncpy;case 0x42e660:return(uintptr_t)Com_Error;default:CHECK(0);return 0;}}
/* GENERATED_NATIVE_LOADER */
static pack_t packs[8];static searchpath_t nodes[10];static unsigned groups,control_mismatches;
static void compare(void){const char*a,*b;put32(image+0xff9e3c,(uintptr_t)fs_searchpaths);a=((const char*(__cdecl*)(void))native_checksums)();b=FS_LoadedPakChecksums();CHECK(!strcmp(a,b));control_mismatches+=strcmp(a,Control_FS_LoadedPakChecksums())!=0;a=((const char*(__cdecl*)(void))native_names)();b=FS_LoadedPakNames();CHECK(!strcmp(a,b));control_mismatches+=strcmp(a,Control_FS_LoadedPakNames())!=0;a=((const char*(__cdecl*)(void))native_pure)();b=FS_LoadedPakPureChecksums();CHECK(!strcmp(a,b));control_mismatches+=strcmp(a,Control_FS_LoadedPakPureChecksums())!=0;groups++;}
int main(int argc,char**argv){unsigned i;CHECK(argc==2);CHECK(sizeof(searchpath_t)==20&&offsetof(pack_t,checksum)==0x304&&offsetof(pack_t,pure_checksum)==0x308&&offsetof(pack_t,pakBasename)==0x100);load_original(argv[1]);fs_searchpaths=NULL;compare();for(i=0;i<8;i++){snprintf(packs[i].pakBasename,sizeof(packs[i].pakBasename),"pak%u",i);packs[i].checksum=(int)(i*137u+1u);packs[i].pure_checksum=(int)(i*41u+2u);nodes[i].pack=&packs[i];nodes[i].next=i==7?NULL:&nodes[i+1];nodes[i].language=(int)i;}fs_searchpaths=nodes;compare();for(i=0;i<8;i++){nodes[i].localized=1;compare();}CHECK(!*FS_LoadedPakNames()&&!*FS_LoadedPakChecksums()&&!*FS_LoadedPakPureChecksums());nodes[0].localized=0;nodes[0].language=13;nodes[3].localized=0;nodes[3].language=7;nodes[7].localized=0;compare();CHECK(!strcmp(FS_LoadedPakNames(),"pak0 pak3 pak7"));nodes[2].pack=NULL;nodes[2].dir=(directory_t*)&packs[2];nodes[3].pack=NULL;compare();packs[0].checksum=INT_MIN;packs[7].checksum=INT_MAX;packs[0].pure_checksum=-1;packs[7].pure_checksum=0;compare();CHECK(!strcmp(FS_LoadedPakChecksums(),"-2147483648 2147483647 "));nodes[0].pack=NULL;compare();fs_searchpaths=NULL;compare();for(i=0;i<8;i++)memset(&packs[i],0,sizeof(packs[i]));CHECK(control_mismatches>0);printf("PASS loaded_query_groups=%u functions=3 localized_excluded=1 native_instructions_unchanged=1 control_mismatches=%u\n",groups,control_mismatches);return 0;}
