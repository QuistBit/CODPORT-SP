#include "game/q_shared.h"
#include "qcommon/qcommon.h"
#include <windows.h>
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <limits.h>
#include <stddef.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL %u %s\n",__LINE__,#x);exit(2);}}while(0)
typedef void*unzFile;
/* GENERATED_OWNER_TYPES */
static searchpath_t*fs_searchpaths;static int fs_checksumFeed,fs_fakeChkSum;
/* GENERATED_PRODUCTION_QUERIES */
static unsigned char*image;static void*native_checksums,*native_names,*native_pure,*native_clear,*native_refchecksums,*native_refnames,*native_refpure,*native_mark;
static uint32_t get32(void*p){uint32_t x;memcpy(&x,p,4);return x;}
static void put32(void*p,uintptr_t x){uint32_t n=(uint32_t)x;memcpy(p,&n,4);}
void QDECL Com_Error(int code,const char*fmt,...){(void)code;(void)fmt;CHECK(0);}
void QDECL Com_Printf(const char*fmt,...){(void)fmt;}
__declspec(naked)static void compare_n(void){__asm{push eax
 push edx
 push ecx
 call Q_stricmpn
 add esp,12
 ret}}
__declspec(naked)static void compare_all(void){__asm{push edx
 push ecx
 call Q_stricmp
 add esp,8
 ret}}
static uintptr_t external(unsigned a){switch(a){case 0x440940:return(uintptr_t)va;case 0x51aa00:return(uintptr_t)strncpy;case 0x42e660:return(uintptr_t)Com_Error;case 0x4406f0:return(uintptr_t)compare_n;case 0x440790:return(uintptr_t)compare_all;case 0x51ac60:return(uintptr_t)strstr;default:CHECK(0);return 0;}}
/* GENERATED_NATIVE_LOADER */
__declspec(naked)static void mark_call(pack_t*p,const char*n){__asm{push ebp
 push esi
 push edi
 mov edi,dword ptr[esp+16]
 mov ebp,dword ptr[esp+20]
 call native_mark
 pop edi
 pop esi
 pop ebp
 ret}}
__declspec(naked)static void clear_call(int flags){__asm{push esi
 mov esi,dword ptr[esp+8]
 call native_clear
 pop esi
 ret}}
static pack_t packs[8],original[8];static searchpath_t nodes[8],original_nodes[8];static unsigned groups,mark_groups,clear_groups;
static void owners(void){unsigned i;for(i=0;i<8;i++)CHECK(!memcmp(packs[i].referenced,original[i].referenced,4));}
static void compare(void){unsigned i;void*entries[]={native_checksums,native_names,native_pure,native_refchecksums,native_refnames,native_refpure};const char*(*queries[])(void)={FS_LoadedPakChecksums,FS_LoadedPakNames,FS_LoadedPakPureChecksums,FS_ReferencedPakChecksums,FS_ReferencedPakNames,FS_ReferencedPakPureChecksums};put32(image+0xff9e3c,(uintptr_t)(fs_searchpaths?original_nodes:NULL));put32(image+0x10d7948,(uintptr_t)fs_checksumFeed);put32(image+0x10db968,(uintptr_t)fs_fakeChkSum);for(i=0;i<6;i++){const char*a=((const char*(__cdecl*)(void))entries[i])();const char*b=queries[i]();if(strcmp(a,b)){fprintf(stderr,"query%u native=[%s] candidate=[%s]\n",i,a,b);CHECK(0);}}owners();groups++;}
static void reset(void){unsigned i;memset(packs,0,sizeof(packs));memset(nodes,0,sizeof(nodes));for(i=0;i<8;i++){snprintf(packs[i].pakBasename,sizeof(packs[i].pakBasename),"pak%u",i);strcpy(packs[i].pakGamename,i&1?"main":"mod");packs[i].checksum=(int)(i*137u+1u);packs[i].pure_checksum=(int)(i*41u+2u);original[i]=packs[i];nodes[i].pack=&packs[i];nodes[i].next=i==7?NULL:&nodes[i+1];nodes[i].language=(int)i;original_nodes[i]=nodes[i];original_nodes[i].pack=&original[i];original_nodes[i].next=i==7?NULL:&original_nodes[i+1];}fs_searchpaths=nodes;fs_checksumFeed=91;fs_fakeChkSum=0;}
int main(int argc,char**argv){unsigned i,j,k;int flags[]={0,6,1,2,-1,8};const char*names[]={"textures/a.shader","readme.txt","DEFAULT.CFG","main/a.config","levelshots/map.tga","LEVELSHOTS/map.tga","scripts/a.bot","scripts/a.arena","ui/a.menu","qagame.qvm","vm/cgame.qvm","vm/ui.qvm","script/test.gsc","sound/test.wav","a","a.x","","config.cfg.extra",".cfg","foo.shaderX","levelshots.cfg","levelshotsx","levels/shots","maps/foo.bsp",".menu"};CHECK(argc==2);CHECK(sizeof(searchpath_t)==20&&offsetof(pack_t,checksum)==0x304&&offsetof(pack_t,pure_checksum)==0x308&&offsetof(pack_t,pakBasename)==0x100&&offsetof(pack_t,referenced)==0x310&&sizeof(packs[0].referenced)==4);load_original(argv[1]);reset();fs_searchpaths=NULL;compare();reset();compare();CHECK(strstr(FS_ReferencedPakNames(),"main/pak1")&&strstr(FS_ReferencedPakNames(),"mod/pak0"));CHECK(!strcmp(FS_ReferencedPakPureChecksums(),"@ 91 "));
for(i=0;i<sizeof(names)/sizeof(names[0]);i++)for(j=0;j<3;j++){char padded[256]={0};reset();strcpy(padded+16,names[i]);packs[0].referenced[0]=original[0].referenced[0]=(unsigned char)(j==0?0:j==1?1:7);packs[0].referenced[1]=original[0].referenced[1]=9;packs[0].referenced[2]=original[0].referenced[2]=13;packs[0].referenced[3]=original[0].referenced[3]=17;mark_call(&original[0],padded+16);FS_MarkPakReference(&packs[0],padded+16);compare();mark_groups++;}
for(k=0;k<sizeof(flags)/sizeof(flags[0]);k++){reset();for(i=0;i<8;i++){for(j=0;j<4;j++)packs[i].referenced[j]=original[i].referenced[j]=(unsigned char)(i*4+j+1);nodes[i].localized=original_nodes[i].localized=(i&1)!=0;}nodes[3].pack=original_nodes[3].pack=NULL;put32(image+0xff9e3c,(uintptr_t)original_nodes);clear_call(flags[k]);FS_ClearPakReferences(flags[k]);compare();clear_groups++;}
reset();for(i=0;i<8;i++){nodes[i].localized=original_nodes[i].localized=1;for(j=0;j<4;j++)packs[i].referenced[j]=original[i].referenced[j]=1;}compare();CHECK(!strcmp(FS_ReferencedPakPureChecksums(),"@ 91 "));nodes[2].localized=original_nodes[2].localized=0;nodes[5].localized=original_nodes[5].localized=0;compare();fs_fakeChkSum=-123;compare();fs_fakeChkSum=0;fs_checksumFeed=INT_MIN;packs[2].pure_checksum=original[2].pure_checksum=INT_MAX;packs[5].pure_checksum=original[5].pure_checksum=-1;compare();for(i=0;i<8;i++){nodes[i].localized=original_nodes[i].localized=0;for(j=0;j<4;j++)packs[i].referenced[j]=original[i].referenced[j]=0;}packs[2].referenced[1]=original[2].referenced[1]=1;packs[5].referenced[1]=original[5].referenced[1]=255;packs[1].referenced[2]=original[1].referenced[2]=1;packs[6].referenced[2]=original[6].referenced[2]=1;compare();packs[0].referenced[0]=original[0].referenced[0]=1;packs[7].referenced[0]=original[7].referenced[0]=1;compare();fs_searchpaths=NULL;fs_fakeChkSum=7;compare();printf("PASS reference_groups=%u mark_groups=%u clear_groups=%u native_complete_functions=7 marking_region=187bytes queries=6 candidate_mismatches=0\n",groups,mark_groups,clear_groups);return 0;}
