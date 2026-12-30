#include "game/q_shared.h"
#include "qcommon/qcommon.h"
#include "qcommon/unzip.h"
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL %u %s\n",__LINE__,#x);exit(2);}}while(0)
extern int FixtureInflateInit2_(z_streamp,int,const char*,int);
static unsigned char*image;static void*native_current_open,*native_coherency;static unsigned live,groups,fail_call,alloc_call,owner_count;static struct{void*p;unsigned n;}owners[10000];
void*Z_Malloc(int n){void*p;if(fail_call&&++alloc_call==fail_call)return NULL;p=calloc(1,n?n:1);CHECK(p&&owner_count<10000);owners[owner_count].p=p;owners[owner_count++].n=n;live++;return p;}
void Z_Free(void*p){unsigned i;CHECK(p);for(i=0;i<owner_count;i++)if(owners[i].p==p){owners[i].p=NULL;live--;free(p);return;}CHECK(0);}
static unsigned allocation_size(void*p){unsigned i;for(i=0;i<owner_count;i++)if(owners[i].p==p)return owners[i].n;CHECK(0);return 0;}
void Com_Memcpy(void*d,const void*s,const size_t n){memcpy(d,s,n);}
void QDECL Com_Printf(const char*fmt,...){CHECK(fmt);}
void QDECL Com_Error(int code,const char*fmt,...){(void)code;(void)fmt;CHECK(0);}
static uint32_t get32(void*p){uint32_t x;memcpy(&x,p,4);return x;}
static void put32(void*p,uintptr_t x){uint32_t n=(uint32_t)x;memcpy(p,&n,4);}
__declspec(naked) static int close_bridge(void){__asm{
 push edi
 call unzCloseCurrentFile
 add esp,4
 ret
}}
__declspec(naked) static int init_bridge(void){__asm{
 push dword ptr[esp+4]
 push eax
 push ecx
 push esi
 call FixtureInflateInit2_
 add esp,16
 ret
}}
static uintptr_t external(unsigned a){switch(a){case 0x51c3a6:return(uintptr_t)fseek;case 0x51bfd5:return(uintptr_t)fread;case 0x51bba7:return(uintptr_t)Z_Malloc;case 0x51b768:return(uintptr_t)Z_Free;case 0x49eaa0:return(uintptr_t)close_bridge;case 0x49af20:return(uintptr_t)init_bridge;default:CHECK(0);return 0;}}
/* GENERATED_NATIVE_LOADER */
static int invoke(unsigned which,unzFile f){int result;if(!which)return unzOpenCurrentFile(f);__asm{
 mov eax,f
 call native_current_open
 mov result,eax
 }return result;}
static void check_bytes(unzFile f){char data[4096];unsigned at=0,i;int n;do{n=unzReadCurrentFile(f,data,sizeof(data));CHECK(n>=0);for(i=0;i<(unsigned)n;i++)CHECK((unsigned char)data[i]==(unsigned char)(65+(at+i)%23));at+=n;}while(n);CHECK(at>=22000);}
int main(int argc,char**argv){unsigned which,entry,kind,before;unzFile f;CHECK(argc==3);Swap_Init();load_original(argv[1]);put32(image+0x4c49a0,(uintptr_t)LittleLong);put32(image+0x4cc718,(uintptr_t)LittleShort);for(which=0;which<2;which++){
CHECK(invoke(which,NULL)==UNZ_PARAMERROR);groups++;f=unzOpen(argv[2]);CHECK(f);for(entry=0;entry<2;entry++){CHECK(!unzGoToFirstFile(f));if(entry)CHECK(!unzGoToNextFile(f));before=live;CHECK(!invoke(which,f));CHECK(allocation_size(((unz_s*)f)->pfile_in_zip_read)==108&&allocation_size(((unz_s*)f)->pfile_in_zip_read->read_buffer)==16384);check_bytes(f);CHECK(!unzCloseCurrentFile(f)&&live==before);groups++;CHECK(!invoke(which,f));CHECK(!invoke(which,f));check_bytes(f);CHECK(!unzCloseCurrentFile(f)&&live==before);groups++;}
for(kind=0;kind<5;kind++){unz_s saved;int expected;CHECK(!unzGoToFirstFile(f));saved=*(unz_s*)f;before=live;if(kind==0){((unz_s*)f)->current_file_ok=0;expected=UNZ_PARAMERROR;}else if(kind==1){((unz_s*)f)->cur_file_info.compression_method=12;expected=UNZ_BADZIPFILE;}else if(kind==2){((unz_s*)f)->cur_file_info.crc^=1;expected=UNZ_BADZIPFILE;}else{alloc_call=0;fail_call=kind-2;expected=UNZ_INTERNALERROR;}CHECK(invoke(which,f)==expected);fail_call=0;CHECK(!((unz_s*)f)->pfile_in_zip_read&&live==before);*(unz_s*)f=saved;groups++;}CHECK(!unzClose(f));}CHECK(!live);printf("PASS current_open_groups=%u native_functions=2 native_bytes=800 state=108 buffer=16384 actual_stored_deflate_read=1 replacement_cleanup=1 allocator_failure_cleanup=1 live=0\n",groups);return 0;}
