#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <setjmp.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL %u %s\n",__LINE__,#x);exit(2);}}while(0)
static unsigned char*image;static void*native_reader,*native_main_wrapper,*native_other_wrapper,*native_allocator,*native_builder,*native_length;
static jmp_buf error_env;static int error_active,error_code;static unsigned random_calls;static unsigned groups,opens,closes,cookie_checks,prints;static char opened[256];
static uint32_t get32(void*p){uint32_t x;memcpy(&x,p,4);return x;}
static void put32(void*p,uintptr_t x){uint32_t n=(uint32_t)x;memcpy(p,&n,4);}
static unsigned char*slot(unsigned n){CHECK(n<64);return image+0x10dfbe0+n*288;}
static void __cdecl print_boundary(const char*fmt,...){CHECK(fmt);prints++;}
static void __cdecl error_boundary(int code,const char*fmt,...){CHECK(fmt&&error_active);error_code=code;longjmp(error_env,1);}
static FILE*__cdecl open_boundary(const char*path,const char*mode){CHECK(!strcmp(mode,"rb")&&strlen(path)<256);strcpy(opened,path);opens++;return fopen(path,mode);}
static int __cdecl close_boundary(FILE*f){CHECK(f);closes++;return fclose(f);}
static void __fastcall checked_cookie(unsigned cookie){CHECK(cookie==0x3175a911u);cookie_checks++;}
static void unexpected(void){CHECK(0);}
__declspec(naked) static int native_stricmp(void){__asm{
 push edx
 push ecx
 call _stricmp
 add esp,8
 ret
}}
__declspec(naked) static int native_strnicmp(void){__asm{
 push eax
 push edx
 push ecx
 call _strnicmp
 add esp,12
 ret
}}
static int __cdecl random_boundary(void){random_calls++;return rand();}
static uintptr_t external(unsigned a){switch(a){case 0x42e300:return(uintptr_t)print_boundary;case 0x42e660:return(uintptr_t)error_boundary;case 0x51bdfd:return(uintptr_t)open_boundary;case 0x51c43b:return(uintptr_t)close_boundary;case 0x523cd9:return(uintptr_t)checked_cookie;case 0x51ac60:return(uintptr_t)strstr;case 0x51aa00:return(uintptr_t)strncpy;case 0x51c2d6:return(uintptr_t)ftell;case 0x51c3a6:return(uintptr_t)fseek;case 0x440790:return(uintptr_t)native_stricmp;case 0x4406f0:return(uintptr_t)native_strnicmp;case 0x51b5ec:return(uintptr_t)random_boundary;default:return(uintptr_t)unexpected;}}
/* GENERATED_NATIVE_LOADER */
typedef struct{char path[256],game[256];}Directory;
typedef struct Node{struct Node*next;void*pack;Directory*dir;int localized,language;}Node;
static Directory directory;static Node node;static unsigned char zero_cvar[64];
static void reset_table(void){memset(slot(0),0,64*288);opened[0]=0;put32(image+0x10db960,0);}
static int invoke(const char*file,int*handle,int unique,int policy,int wrapper){int result;
 if(!wrapper)return((int(__cdecl*)(const char*,int*,int,int))native_reader)(file,handle,unique,policy);
 if(wrapper==1){__asm{
  mov eax,unique
  mov ecx,handle
  mov edx,file
  call native_main_wrapper
  mov result,eax
 }}else{__asm{
  mov eax,unique
  mov ecx,handle
  mov edx,file
  call native_other_wrapper
  mov result,eax
 }}return result;
}
static int allowed(unsigned i){return i<7;}
static int exempt(unsigned i){return i<4||i==5||i==6;}
int main(int argc,char**argv){const char*names[]={"x.cfg","x.CFG","x.menu","x.MENU","x.svg","x.game","x.dat","x.dm_58","x.txt","b","bb","bbb","bbbb","x.cfg.tail"};unsigned char restrict_cvar[64]={0};char disk[256];unsigned mode,i,admitted=0,rejected=0;FILE*f;CHECK(argc==3);load_original(argv[1]);CHECK(strlen(argv[2])<180);strcpy(directory.path,argv[2]);strcpy(directory.game,"main");node.dir=&directory;put32(image+0xff9e3c,(uintptr_t)&node);put32(image+0x163940,0x3175a911u);strcpy((char*)image+0x10d3840,"main");for(i=0;i<5;i++){unsigned offsets[]={0x10dba84,0x10bd624,0x10d7940,0x10db964,0x10cf80c};put32(image+offsets[i],(uintptr_t)zero_cvar);}put32(image+0x10d7940,(uintptr_t)restrict_cvar);put32(image+0x10e43e4,0);snprintf(disk,sizeof(disk),"%s/main",argv[2]);CHECK(CreateDirectoryA(disk,NULL));
for(i=0;i<14;i++){snprintf(disk,sizeof(disk),"%s/main/%s",argv[2],names[i]);f=fopen(disk,"wb");CHECK(f&&fwrite("native\n",1,7,f)==7&&!fclose(f));}
for(mode=0;mode<4;mode++)for(i=0;i<14;i++){char padded[128]={0};int h=-1,n,wanted=!mode||allowed(i);unsigned before=opens,draws=random_calls;reset_table();put32(restrict_cvar+32,mode&1);put32(image+0x10d7944,mode>>1);strcpy(padded+64,names[i]);n=invoke(padded+64,&h,1,0,0);CHECK(n==(wanted?7:-1)&&opens==before+(unsigned)wanted);if(wanted){CHECK(h==1&&get32(slot(h)));CHECK(!close_boundary((FILE*)(uintptr_t)get32(slot(h))));admitted++;CHECK(random_calls==draws+(unsigned)!exempt(i));}else{CHECK(!h&&random_calls==draws);rejected++;}groups++;}
CHECK(admitted==35&&rejected==21&&random_calls==11&&cookie_checks==56&&opens==35&&closes==35);printf("PASS admission_groups=%u admitted=%u rejected=%u random_calls=%u cookie_checks=%u native_functions=6 actual_CRT=1 short_inputs=padded_reference restriction=0_1_server_both\n",groups,admitted,rejected,random_calls,cookie_checks);return 0;}
