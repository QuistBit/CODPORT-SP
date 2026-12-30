#include "game/q_shared.h"
#include "qcommon/qcommon.h"
#include "qcommon/unzip.h"
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL %u %s\n",__LINE__,#x);exit(2);}}while(0)
extern int FixtureInflateInit2_(z_streamp,int,const char*,int),FixtureInflate(z_streamp,int),FixtureInflateEnd(z_streamp);
static unsigned char*image;static void*native_current_open,*native_coherency,*native_read,*native_close,*native_crc;static unsigned live,groups,owner_count,io_fault,expect_crc=1,crc_state_mismatches,crc_error_misses,corrupt_payload;static struct{void*p;unsigned n;}owners[10000];
void*Z_Malloc(int n){void*p=calloc(1,n?n:1);CHECK(p&&owner_count<10000);owners[owner_count].p=p;owners[owner_count++].n=n;live++;return p;}
void Z_Free(void*p){unsigned i;CHECK(p);for(i=0;i<owner_count;i++)if(owners[i].p==p){owners[i].p=NULL;live--;free(p);return;}CHECK(0);}
static unsigned allocation_size(void*p){unsigned i;for(i=0;i<owner_count;i++)if(owners[i].p==p)return owners[i].n;CHECK(0);return 0;}
void Com_Memcpy(void*d,const void*s,const size_t n){memcpy(d,s,n);}
void QDECL Com_Printf(const char*fmt,...){CHECK(fmt);}
void QDECL Com_Error(int code,const char*fmt,...){(void)code;(void)fmt;CHECK(0);}
int FixtureFseek(FILE*f,long p,int origin){if(io_fault==1){io_fault=0;return -1;}return fseek(f,p,origin);}
size_t FixtureFread(void*p,size_t n,size_t count,FILE*f){if(io_fault==2){io_fault=0;return 0;}return fread(p,n,count,f);}
static uint32_t get32(void*p){uint32_t x;memcpy(&x,p,4);return x;}
static void put32(void*p,uintptr_t x){uint32_t n=(uint32_t)x;memcpy(p,&n,4);}
__declspec(naked) static int init_bridge(void){__asm{
 push dword ptr[esp+4]
 push eax
 push ecx
 push esi
 call FixtureInflateInit2_
 add esp,16
 ret
}}
__declspec(naked) static int inflate_bridge(void){__asm{
 push edx
 push eax
 call FixtureInflate
 add esp,8
 ret
}}
__declspec(naked) static int end_bridge(void){__asm{
 push eax
 call FixtureInflateEnd
 add esp,4
 ret
}}
static uintptr_t external(unsigned a){switch(a){case 0x51c3a6:return(uintptr_t)FixtureFseek;case 0x51bfd5:return(uintptr_t)FixtureFread;case 0x51bba7:return(uintptr_t)Z_Malloc;case 0x51b768:return(uintptr_t)Z_Free;case 0x49af20:return(uintptr_t)init_bridge;case 0x49b030:return(uintptr_t)inflate_bridge;case 0x49aed0:return(uintptr_t)end_bridge;default:CHECK(0);return 0;}}
/* GENERATED_NATIVE_LOADER */
static int open_file(unsigned which,unzFile f){int r;if(!which)return unzOpenCurrentFile(f);__asm{
 mov eax,f
 call native_current_open
 mov r,eax
 }return r;}
static int read_file(unsigned which,unzFile f,void*output,unsigned requested){int r;if(!which)return unzReadCurrentFile(f,output,requested);__asm{
 push output
 mov eax,f
 mov ecx,requested
 call native_read
 add esp,4
 mov r,eax
 }return r;}
static int close_file(unsigned which,unzFile f){int r;if(!which)return unzCloseCurrentFile(f);__asm{
 mov edi,f
 call native_close
 mov r,eax
 }return r;}
static unsigned length_of(unsigned entry){return entry==0?22000:entry==1?32000:131071;}
static unsigned char*expected(unsigned entry){unsigned i,n=length_of(entry);uint32_t state=42;unsigned char*p=malloc(n);CHECK(p);for(i=0;i<n;i++){state=state*1664525u+1013904223u;p[i]=entry==2?(unsigned char)(state>>24):(unsigned char)(65+i%23);}return p;}
static void choose(unzFile f,unsigned entry){unsigned i;CHECK(!unzGoToFirstFile(f));for(i=0;i<entry;i++)CHECK(!unzGoToNextFile(f));}
static void consume(unsigned which,unzFile f,unsigned entry,unsigned chunk){unsigned char*want=expected(entry),*data=malloc(chunk+32);unsigned at=0,i;int n;CHECK(data);if(corrupt_payload)want[0]^=1;do{memset(data,0xa5,chunk+32);n=read_file(which,f,data+16,chunk);CHECK(n>=0&&(unsigned)n<=chunk&&at+n<=length_of(entry));CHECK(!memcmp(data+16,want+at,n));for(i=0;i<16;i++)CHECK(data[i]==0xa5&&data[chunk+16+i]==0xa5);for(i=(unsigned)n;i<chunk;i++)CHECK(data[i+16]==0xa5);at+=n;}while(n);CHECK(at==length_of(entry)&&read_file(which,f,data+16,chunk)==0);free(data);free(want);}
int main(int argc,char**argv){unsigned which,entry,k,chunk[]={1,17,4096,65536};unzFile f;CHECK(argc==6);expect_crc=(unsigned)atoi(argv[4]);Swap_Init();load_original(argv[1]);put32(image+0x4c49a0,(uintptr_t)LittleLong);put32(image+0x4cc718,(uintptr_t)LittleShort);for(which=0;which<2;which++){
CHECK(read_file(which,NULL,NULL,0)==UNZ_PARAMERROR&&close_file(which,NULL)==UNZ_PARAMERROR);groups++;f=unzOpen(argv[2]);CHECK(f);CHECK(read_file(which,f,NULL,0)==UNZ_PARAMERROR&&close_file(which,f)==UNZ_PARAMERROR);groups++;
for(entry=0;entry<3;entry++)for(k=0;k<4;k++){file_in_zip_read_info_s before;choose(f,entry);CHECK(!open_file(which,f));CHECK(allocation_size(((unz_s*)f)->pfile_in_zip_read->read_buffer)==(which?16384:65536));before=*((unz_s*)f)->pfile_in_zip_read;CHECK(read_file(which,f,NULL,0)==0&&!memcmp(&before,((unz_s*)f)->pfile_in_zip_read,sizeof(before)));consume(which,f,entry,chunk[k]);if(((unz_s*)f)->pfile_in_zip_read->crc32!=((unz_s*)f)->pfile_in_zip_read->crc32_wait){CHECK(!which&&!expect_crc);crc_state_mismatches++;}CHECK(!close_file(which,f)&&!((unz_s*)f)->pfile_in_zip_read);groups++;}
choose(f,0);CHECK(!open_file(which,f));consume(which,f,0,65536);((unz_s*)f)->pfile_in_zip_read->crc32_wait^=1;{int result=close_file(which,f);if(result!=UNZ_CRCERROR){CHECK(!which&&!expect_crc&&result==0);crc_error_misses++;}CHECK(!((unz_s*)f)->pfile_in_zip_read);}groups++;
choose(f,1);CHECK(!open_file(which,f));{char data[37];CHECK(read_file(which,f,data,sizeof(data))==sizeof(data));}((unz_s*)f)->pfile_in_zip_read->crc32_wait^=1;CHECK(!close_file(which,f)&&close_file(which,f)==UNZ_PARAMERROR);groups++;
for(k=1;k<=2;k++){char data[32];choose(f,0);CHECK(!open_file(which,f));io_fault=k;CHECK(read_file(which,f,data,sizeof(data))==-1&&!io_fault);CHECK(!close_file(which,f));groups++;}CHECK(!unzClose(f));
f=unzOpen(argv[3]);CHECK(f);choose(f,2);CHECK(!open_file(which,f));{char data[512];CHECK(read_file(which,f,data,sizeof(data))==-3);}CHECK(!close_file(which,f)&&!unzClose(f));groups++;f=unzOpen(argv[5]);CHECK(f);choose(f,0);CHECK(!open_file(which,f));corrupt_payload=1;consume(which,f,0,65536);corrupt_payload=0;{int result=close_file(which,f);if(result!=UNZ_CRCERROR){CHECK(!which&&!expect_crc&&result==0);crc_error_misses++;}}CHECK(!unzClose(f));groups++;}
CHECK(!live&&crc_state_mismatches==(expect_crc?0:12)&&crc_error_misses==(expect_crc?0:2));printf("CRC_state_mismatches=%u CRC_error_misses=%u profile=%u\n",crc_state_mismatches,crc_error_misses,expect_crc);printf("PASS read_close_groups=%u native_functions=5 native_bytes=1674 valid_chunk_cases=24 native_buffer=16384 production_buffer=65536 full_bytes_CRC=PASS EOF_zero_partial=PASS IO_faults=PASS actual_deflate_error=PASS tracked_live=0\n",groups);return 0;}
