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
static searchpath_t*fs_searchpaths;static int fs_numServerPaks,fs_serverPaks[4096],fs_numServerReferencedPaks,fs_serverReferencedPaks[4096];static char*fs_serverReferencedPakNames[4096];
static char log_text[4096],exist_text[256];static unsigned exists_calls,print_calls;
void QDECL Com_Error(int code,const char*fmt,...){(void)code;(void)fmt;CHECK(0);}
void QDECL Com_Printf(const char*fmt,...){va_list a;va_start(a,fmt);vsnprintf(log_text,sizeof(log_text),fmt,a);va_end(a);print_calls++;}
qboolean FS_SV_FileExists(const char*name){CHECK(name);exists_calls++;return !strcmp(name,exist_text);}
/* GENERATED_PRODUCTION_QUERIES */
static unsigned char*image;static void*native_purity,*native_filename,*native_idpak,*native_compare;
static uint32_t get32(void*p){uint32_t x;memcpy(&x,p,4);return x;}
static void put32(void*p,uintptr_t x){uint32_t n=(uint32_t)x;memcpy(p,&n,4);}
static void verify_cookie(unsigned c){CHECK(c==get32(image+0x163940));}
__declspec(naked)static void cookie_call(void){__asm{push eax
 push ecx
 call verify_cookie
 add esp,4
 pop eax
 ret}}
__declspec(naked)static void strcat_call(void){__asm{push dword ptr[esp+4]
 push eax
 push ebx
 call Q_strcat
 add esp,12
 ret}}
__declspec(naked)static void format_call(void){__asm{push dword ptr[esp+12]
 push dword ptr[esp+12]
 push dword ptr[esp+12]
 push esi
 push edi
 call Com_sprintf
 add esp,20
 ret}}
__declspec(naked)static void exists_call(void){__asm{push ecx
 call FS_SV_FileExists
 add esp,4
 ret}}
static uintptr_t external(unsigned a){switch(a){case 0x440940:return(uintptr_t)va;case 0x440810:return(uintptr_t)strcat_call;case 0x4408c0:return(uintptr_t)format_call;case 0x432d20:return(uintptr_t)exists_call;case 0x42e300:return(uintptr_t)Com_Printf;case 0x523cd9:return(uintptr_t)cookie_call;default:CHECK(0);return 0;}}
/* GENERATED_NATIVE_LOADER */
__declspec(naked)static int purity_call(pack_t*p){__asm{mov edx,dword ptr[esp+4]
 jmp native_purity}}
__declspec(naked)static int id_call(char*p,char*b){__asm{push ebx
 push edi
 mov ebx,dword ptr[esp+12]
 mov edi,dword ptr[esp+16]
 call native_idpak
 pop edi
 pop ebx
 ret}}
static pack_t packs[3];static searchpath_t nodes[3];static unsigned pure_groups,id_groups,compare_groups,control_id_mismatches,control_compare_mismatches;
static void sync(void){unsigned i;put32(image+0x10d7944,(uintptr_t)fs_numServerPaks);for(i=0;i<4096;i++)put32(image+0x10dbaa0+i*4,(uintptr_t)fs_serverPaks[i]);put32(image+0xff9e3c,(uintptr_t)fs_searchpaths);put32(image+0x10dfaa4,(uintptr_t)fs_numServerReferencedPaks);for(i=0;i<32;i++){put32(image+0x10d3940+i*4,(uintptr_t)fs_serverReferencedPaks[i]);put32(image+0x10d7960+i*4,(uintptr_t)fs_serverReferencedPakNames[i]);}}
static void compare(int mode,int len){char a[2048],b[2048],c[2048],logged[4096];unsigned ec,pc;int ar,br;memset(a,0x55,sizeof(a));memcpy(a,"unchanged",10);memcpy(b,a,sizeof(a));memcpy(c,a,sizeof(a));sync();exists_calls=print_calls=0;log_text[0]=0;ar=((int(__cdecl*)(char*,int,int))native_compare)(a,len,mode);ec=exists_calls;pc=print_calls;strcpy(logged,log_text);exists_calls=print_calls=0;log_text[0]=0;br=FS_ComparePaks(b,len,mode);if(ar!=br||memcmp(a,b,sizeof(a))||ec!=exists_calls||pc!=print_calls||strcmp(logged,log_text)){fprintf(stderr,"native=%d [%s] candidate=%d [%s]\n",ar,a,br,b);CHECK(0);}exists_calls=print_calls=0;log_text[0]=0;{int cr=Control_FS_ComparePaks(c,len,mode);control_compare_mismatches+=ar!=cr||memcmp(a,c,sizeof(a))||ec!=exists_calls||pc!=print_calls||strcmp(logged,log_text);}compare_groups++;}
static void reset(void){unsigned i;memset(packs,0,sizeof(packs));memset(nodes,0,sizeof(nodes));memset(fs_serverPaks,0,sizeof(fs_serverPaks));memset(fs_serverReferencedPaks,0,sizeof(fs_serverReferencedPaks));memset(fs_serverReferencedPakNames,0,sizeof(fs_serverReferencedPakNames));for(i=0;i<3;i++){nodes[i].pack=&packs[i];nodes[i].next=i==2?NULL:&nodes[i+1];packs[i].checksum=(int)i+101;}fs_searchpaths=nodes;fs_numServerPaks=fs_numServerReferencedPaks=0;exist_text[0]=0;}
int main(int argc,char**argv){unsigned i,j;const char*bases[]={"main","mod","baseq3"};const char*names[]={"main/pak0","main/pak8","main/pak9","MAIN\\MP_PAK8","main:sp_pak0","main/mp_bin","main/mp_bin.pk3","mod/mp_bin","baseq3/pak0","missionpack/pak0","main/pak01","main/sp_pak9","main/mp_pak7","main/pak0.extra",""};int sums[]={0,101,-1,INT_MIN,INT_MAX};CHECK(argc==2);CHECK(sizeof(searchpath_t)==20&&offsetof(pack_t,checksum)==0x304);load_original(argv[1]);for(i=0;i<sizeof(sums)/sizeof(sums[0]);i++)for(j=0;j<5;j++){reset();packs[0].checksum=sums[i];fs_numServerPaks=(int)j;fs_serverPaks[0]=123;fs_serverPaks[1]=-7;fs_serverPaks[2]=sums[i];fs_serverPaks[3]=INT_MAX;sync();CHECK(purity_call(&packs[0])==FS_PakIsPure(&packs[0]));pure_groups++;}for(i=0;i<sizeof(names)/sizeof(names[0]);i++)for(j=0;j<3;j++){CHECK(id_call((char*)names[i],(char*)bases[j])==FS_idPak((char*)names[i],(char*)bases[j]));control_id_mismatches+=id_call((char*)names[i],(char*)bases[j])!=Control_FS_idPak((char*)names[i],(char*)bases[j]);id_groups++;}reset();compare(0,1024);compare(1,1024);for(i=0;i<sizeof(names)/sizeof(names[0]);i++){reset();fs_numServerReferencedPaks=1;fs_serverReferencedPakNames[0]=(char*)names[i];fs_serverReferencedPaks[0]=101;compare(0,1024);compare(1,1024);fs_serverReferencedPaks[0]=-17;compare(0,1024);compare(1,1024);snprintf(exist_text,sizeof(exist_text),"%s.pk3",names[i]);compare(0,1024);compare(1,1024);}reset();fs_numServerReferencedPaks=3;fs_serverReferencedPakNames[0]="mod/a";fs_serverReferencedPakNames[1]="mod/b";fs_serverReferencedPakNames[2]="main/pak0";fs_serverReferencedPaks[0]=INT_MIN;fs_serverReferencedPaks[1]=-1;fs_serverReferencedPaks[2]=105;strcpy(exist_text,"mod/b.pk3");compare(0,1024);compare(1,1024);compare(0,16);compare(1,16);nodes[1].localized=1;nodes[1].language=13;fs_serverReferencedPaks[0]=102;compare(0,1024);compare(1,1024);nodes[1].pack=NULL;compare(0,1024);compare(1,1024);CHECK(control_id_mismatches&&control_compare_mismatches);printf("PASS pure_groups=%u id_groups=%u compare_groups=%u native_functions=4 candidate_mismatches=0 cookie_verified=1 control_id_mismatches=%u control_compare_mismatches=%u\n",pure_groups,id_groups,compare_groups,control_id_mismatches,control_compare_mismatches);return 0;}
