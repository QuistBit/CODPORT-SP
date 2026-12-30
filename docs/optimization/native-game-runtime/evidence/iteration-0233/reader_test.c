#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <setjmp.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL %u %s\n",__LINE__,#x);exit(2);}}while(0)
static unsigned char*image;static void*native_reader,*native_main_wrapper,*native_other_wrapper,*native_allocator,*native_builder,*native_length;
static jmp_buf error_env;static int error_active,error_code;static unsigned groups,opens,closes,cookie_checks,prints;static char opened[256];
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
static uintptr_t external(unsigned a){switch(a){case 0x42e300:return(uintptr_t)print_boundary;case 0x42e660:return(uintptr_t)error_boundary;case 0x51bdfd:return(uintptr_t)open_boundary;case 0x51c43b:return(uintptr_t)close_boundary;case 0x523cd9:return(uintptr_t)checked_cookie;case 0x51ac60:return(uintptr_t)strstr;case 0x51aa00:return(uintptr_t)strncpy;case 0x51c2d6:return(uintptr_t)ftell;case 0x51c3a6:return(uintptr_t)fseek;case 0x440790:return(uintptr_t)native_stricmp;case 0x4406f0:return(uintptr_t)native_strnicmp;case 0x51b5ec:return(uintptr_t)rand;default:return(uintptr_t)unexpected;}}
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
static void read_case(const char*file,int exists,int unique,int policy,int wrapper,int expected){int h=-1,result;unsigned before=opens,old_close=closes;reset_table();result=invoke(file,exists?NULL:&h,unique,policy,wrapper);CHECK(result==expected);CHECK(opens==before+1);if(exists){CHECK(closes==old_close+(expected==1));}else if(expected>=0){unsigned wanted=policy?51:1;FILE*f;CHECK(h==(int)wanted&&get32(slot(h)+24)==0);f=(FILE*)(uintptr_t)get32(slot(h));CHECK(f);CHECK(!close_boundary(f));put32(slot(h),0);CHECK(strstr(opened,"\\main\\probe.cfg")&&(!strstr(opened,"\\\\probe.cfg")));}else CHECK(!h);if(wrapper==1)CHECK(get32(image+0x10db960)==1);if(wrapper==2)CHECK(!get32(image+0x10db960));groups++;}
static void long_case(int policy,int exists){char file[280];int h=0,failed=0,result=0;unsigned before=opens;memset(file,'q',260);memcpy(file+256,".cfg",5);reset_table();error_active=1;error_code=-1;if(!setjmp(error_env))result=invoke(file,exists?NULL:&h,1,policy,0);else failed=1;error_active=0;if(!policy)CHECK(failed&&error_code==0&&opens==before);else CHECK(!failed&&result==(exists?0:-1)&&opens==before+1&&!opened[0]&&(!h));groups++;}
static int allocate(int policy){int result;__asm{
 mov eax,policy
 call native_allocator
 mov result,eax
 }return result;}
static void allocation_case(int policy,unsigned occupied,int expected){unsigned i;int result=0,failed=0;reset_table();for(i=0;i<occupied;i++)put32(slot((policy?51:1)+i),1);error_active=1;error_code=-1;if(!setjmp(error_env))result=allocate(policy);else failed=1;error_active=0;if(expected<0)CHECK(failed&&error_code==1);else CHECK(!failed&&result==expected);groups++;}
int main(int argc,char**argv){char disk[256];FILE*f;unsigned i,p,u;const char*names[]={"probe.cfg","/probe.cfg","\\probe.cfg","//probe.cfg","\\/\\/probe.cfg"};CHECK(argc==3);load_original(argv[1]);CHECK(strlen(argv[2])<180);strcpy(directory.path,argv[2]);strcpy(directory.game,"main");node.dir=&directory;put32(image+0xff9e3c,(uintptr_t)&node);put32(image+0x163940,0x3175a911u);strcpy((char*)image+0x10d3840,"main");for(i=0;i<5;i++){unsigned offsets[]={0x10dba84,0x10bd624,0x10d7940,0x10db964,0x10cf80c};put32(image+offsets[i],(uintptr_t)zero_cvar);}put32(image+0x10d7944,0);put32(image+0x10e43e4,0);snprintf(disk,sizeof(disk),"%s/main",argv[2]);CHECK(CreateDirectoryA(disk,NULL));snprintf(disk,sizeof(disk),"%s/main/probe.cfg",argv[2]);f=fopen(disk,"wb");CHECK(f&&fwrite("native\n",1,7,f)==7&&!fclose(f));
 for(p=0;p<2;p++)for(u=0;u<2;u++)for(i=0;i<5;i++)read_case(names[i],0,(int)u,(int)p,0,7);
 read_case("probe.cfg",0,1,0,1,7);read_case("probe.cfg",0,0,1,2,7);read_case("probe.cfg",1,0,0,0,1);read_case("missing.cfg",1,1,1,0,0);read_case("missing.cfg",0,1,0,0,-1);
 long_case(0,0);long_case(1,0);long_case(0,1);long_case(1,1);allocation_case(0,0,1);allocation_case(0,1,2);allocation_case(1,0,51);allocation_case(2,1,52);allocation_case(0,50,-1);allocation_case(1,13,-1);CHECK(!remove(disk));printf("PASS reader_groups=%u normal_reads=22 mode_checks=3 bounds=4 allocator=6 prefix_normalization=all policy_slot_ranges=1to50_or51to63 unique_independent=1 native_functions=6 actual_CRT=1 cookie_checks=%u opens=%u closes=%u\n",groups,cookie_checks,opens,closes);return 0;}
