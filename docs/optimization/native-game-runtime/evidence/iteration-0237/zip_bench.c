#include "game/q_shared.h"
#include "qcommon/qcommon.h"
#include "qcommon/unzip.h"
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"FAIL %u %s\n",__LINE__,#x);exit(2);}}while(0)
static size_t live_bytes,peak_bytes,allocations;
void*Z_Malloc(int n){unsigned char*p=calloc(1,(size_t)n+16);CHECK(p);*(size_t*)p=n;live_bytes+=n;if(live_bytes>peak_bytes)peak_bytes=live_bytes;allocations++;return p+16;}
void Z_Free(void*p){unsigned char*base=(unsigned char*)p-16;CHECK(p&&live_bytes>=*(size_t*)base);live_bytes-=*(size_t*)base;free(base);}
void Com_Memcpy(void*d,const void*s,const size_t n){memcpy(d,s,n);}
void QDECL Com_Printf(const char*fmt,...){CHECK(fmt);}
void QDECL Com_Error(int code,const char*fmt,...){(void)code;(void)fmt;CHECK(0);}
static double cpu_time(void){FILETIME a,b,k,u;ULARGE_INTEGER x,y;CHECK(GetProcessTimes(GetCurrentProcess(),&a,&b,&k,&u));x.LowPart=k.dwLowDateTime;x.HighPart=k.dwHighDateTime;y.LowPart=u.dwLowDateTime;y.HighPart=u.dwHighDateTime;return(double)(x.QuadPart+y.QuadPart)/10000000.;}
static void rounds(unzFile*f,unsigned char**expected,unsigned count){unsigned r,i,at[3],done;char data[3][8192];for(r=0;r<count;r++){for(i=0;i<3;i++){CHECK(!unzOpenCurrentFile(f[i]));at[i]=0;}do{done=1;for(i=0;i<3;i++){int n=unzReadCurrentFile(f[i],data[i],sizeof(data[i]));CHECK(n>=0&&at[i]+n<=1048576&&!memcmp(data[i],expected[i]+at[i],n));at[i]+=n;if(n)done=0;}}while(!done);for(i=0;i<3;i++)CHECK(at[i]==1048576&&!unzCloseCurrentFile(f[i]));}}
int main(int argc,char**argv){unzFile f[3];unsigned char*expected[3];unsigned i,n;char path[1024],name[32];FILE*p;LARGE_INTEGER freq,start,end;double cpu,wall;CHECK(argc==3);Swap_Init();n=(unsigned)atoi(argv[2]);CHECK(n>0&&n<=1000);for(i=0;i<3;i++){snprintf(path,sizeof(path),"%s/payload%u.bin",argv[1],i);p=fopen(path,"rb");expected[i]=malloc(1048576);CHECK(p&&expected[i]&&fread(expected[i],1,1048576,p)==1048576&&!fclose(p));snprintf(path,sizeof(path),"%s/bench.pk3",argv[1]);f[i]=unzOpen(path);snprintf(name,sizeof(name),"entry%u.dat",i);CHECK(f[i]&&!unzLocateFile(f[i],name,1));}rounds(f,expected,1);CHECK(QueryPerformanceFrequency(&freq)&&QueryPerformanceCounter(&start));cpu=cpu_time();rounds(f,expected,n);cpu=cpu_time()-cpu;CHECK(QueryPerformanceCounter(&end));wall=(double)(end.QuadPart-start.QuadPart)/freq.QuadPart;for(i=0;i<3;i++){CHECK(!unzClose(f[i]));free(expected[i]);}CHECK(!live_bytes);printf("{\"status\":\"PASS\",\"buffer\":%d,\"rounds\":%u,\"cpu_seconds\":%.7f,\"wall_seconds\":%.7f,\"processed_bytes\":%llu,\"peak_zone_bytes\":%llu,\"zone_allocations\":%llu,\"live\":0}\n",UNZ_BUFSIZE,n,cpu,wall,(unsigned long long)n*3*1048576,(unsigned long long)peak_bytes,(unsigned long long)allocations);return 0;}
