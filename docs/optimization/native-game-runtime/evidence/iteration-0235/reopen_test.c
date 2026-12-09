#include "game/q_shared.h"
#include "qcommon/qcommon.h"
#include "qcommon/unzip.h"
#include <windows.h>
#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL %u %s\n",__LINE__,#x);exit(2);}}while(0)
static unsigned char*image;static void*native_reopen;static unsigned groups,live;static void*owners[10000];static unsigned owner_count;
void*Z_Malloc(int n){void*p=calloc(1,n?n:1);CHECK(p&&owner_count<10000);owners[owner_count++]=p;live++;return p;}
void Z_Free(void*p){unsigned i;CHECK(p);for(i=0;i<owner_count;i++)if(owners[i]==p){owners[i]=NULL;live--;free(p);return;}CHECK(0);}
void Com_Memcpy(void*d,const void*s,const size_t n){memcpy(d,s,n);}
void QDECL Com_Printf(const char*fmt,...){CHECK(fmt);}
void QDECL Com_Error(int code,const char*fmt,...){(void)code;(void)fmt;CHECK(0);}
static uint32_t get32(void*p){uint32_t x;memcpy(&x,p,4);return x;}
static void put32(void*p,uintptr_t x){uint32_t n=(uint32_t)x;memcpy(p,&n,4);}
static uintptr_t external(unsigned a){switch(a){case 0x51bdfd:return(uintptr_t)fopen;case 0x51bba7:return(uintptr_t)Z_Malloc;case 0x42b0a0:return(uintptr_t)Com_Memcpy;default:CHECK(0);return 0;}}
/* GENERATED_NATIVE_LOADER */
static unzFile reopen(unsigned which,const char*path,unzFile source){unzFile result;if(!which)return unzReOpen(path,source);__asm{
 push source
 mov eax,path
 call native_reopen
 add esp,4
 mov result,eax
 }return result;}
static void payload(unzFile f,unsigned start,unsigned n){unsigned i;char data[512];CHECK(n<=sizeof(data)&&unzReadCurrentFile(f,data,n)==(int)n);for(i=0;i<n;i++)CHECK(data[i]=='A'+(start+i)%23);}
int main(int argc,char**argv){unzFile source,clone,a,b;unz_s saved;unsigned entry,active,which,before;unsigned long pos;CHECK(argc==3);Swap_Init();CHECK(sizeof(unz_s)==128&&sizeof(unz_file_info)==80&&sizeof(file_in_zip_read_info_s)==108);CHECK(offsetof(unz_s,file)==0&&offsetof(unz_s,cur_file_info)==40&&offsetof(unz_s,cur_file_info.uncompressed_size)==68&&offsetof(unz_s,cur_file_info_internal)==120&&offsetof(unz_s,pfile_in_zip_read)==124);load_original(argv[1]);source=unzOpen(argv[2]);CHECK(source);
for(entry=0;entry<2;entry++)for(active=0;active<2;active++)for(which=0;which<2;which++){CHECK(unzGoToFirstFile(source)==0);if(entry)CHECK(unzGoToNextFile(source)==0);CHECK(unzGetCurrentFileInfoPosition(source,&pos)==0);if(active){CHECK(unzOpenCurrentFile(source)==0);payload(source,0,7);}saved=*(unz_s*)source;before=live;clone=reopen(which,argv[2],source);CHECK(clone&&live==before+1);CHECK(!memcmp(source,&saved,sizeof(saved)));{unz_s expected=saved;expected.file=((unz_s*)clone)->file;expected.pfile_in_zip_read=NULL;CHECK(expected.file&&expected.file!=saved.file&&!memcmp(clone,&expected,sizeof(expected)));}CHECK(unzOpenCurrentFile(clone)==0);payload(clone,0,129);CHECK(unzSetCurrentFileInfoPosition(clone,pos)==0&&unzOpenCurrentFile(clone)==0);payload(clone,0,37);CHECK(!unzClose(clone)&&live==before);if(active){CHECK(((unz_s*)source)->pfile_in_zip_read==saved.pfile_in_zip_read);payload(source,7,23);CHECK(!unzCloseCurrentFile(source));}groups++;}
for(which=0;which<2;which++){before=live;saved=*(unz_s*)source;CHECK(!reopen(which,"missing-owned-zip-file.pk3",source));CHECK(live==before&&!memcmp(source,&saved,sizeof(saved)));groups++;}
CHECK(unzGoToFirstFile(source)==0);a=reopen(0,argv[2],source);b=reopen(1,argv[2],source);CHECK(a&&b&&((unz_s*)a)->file!=((unz_s*)b)->file);CHECK(!unzOpenCurrentFile(a)&&!unzOpenCurrentFile(b));payload(a,0,13);payload(b,0,41);payload(a,13,31);CHECK(!unzClose(b)&&!unzClose(a));groups++;CHECK(!unzClose(source)&&!live);printf("PASS reopen_groups=%u full_native_functions=1 native_bytes=69 layout=128 file_info=80 read_state=108 source_unchanged=1 clone_stream_cleared=1 actual_ZIP_read_rewind=1 live=0\n",groups);return 0;}
