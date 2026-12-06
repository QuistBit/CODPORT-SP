/* Original pause/resume/scale functions, relocated DATA operands only.
 * Loaded handles/status/provider calls are authored leaves; streams excluded.
 * Pure MSS PCM ms-position arithmetic uses authored sample fields, no driver. */
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
typedef struct {unsigned offset;uint32_t address;} Relocation;
#include "native_clock_relocations.h"
static uint32_t driver=1,paused,pauseAt,now,count2,count3,countStream;
static uint32_t bank[77][14],alias[77][16],handles2[77],handles3[77];
static int status[77],rates[77],stops[77],resumes[77],sets,gets;
static float scale=1,one=1,zero=0;static uint32_t cvar[16];static uintptr_t cvarPointer;
static unsigned slot(uintptr_t h){assert(h&&h<=77);return (unsigned)h-1;}
static int __stdcall sampleStatus(uintptr_t h){return status[slot(h)];}
static void __stdcall stopSample(uintptr_t h){++stops[slot(h)];}
static void __stdcall resumeSample(uintptr_t h){++resumes[slot(h)];}
static int __stdcall sampleRate(uintptr_t h){++gets;return rates[slot(h)];}
static void __stdcall setRate(uintptr_t h,int rate){++sets;rates[slot(h)]=rate;}
static void __stdcall forbiddenOne(uintptr_t h){(void)h;assert(0);}
static void __stdcall forbiddenTwo(uintptr_t h,int n){(void)h;(void)n;assert(0);}
static uintptr_t imports[16];
static void*target(uint32_t old){switch(old){
 case 0x8d4428:return &driver;case 0x8d4440:return &paused;case 0x8d4444:return &pauseAt;case 0x8d454c:return &now;
 case 0x8d5834:return &count2;case 0x8d5838:return &count3;case 0x8d583c:return &countStream;
 case 0x8d4f64:return &bank[45][13];case 0x8d458c:return &bank[0][13];case 0x8d4c8c:return &bank[32][13];
 case 0x8d557c:return handles2;case 0x8d56b0:return handles3;case 0x8d443c:return &scale;case 0x14e4414:return &cvarPointer;case 0x55b580:return &one;case 0x55b584:return &zero;
 case 0x5333ac:case 0x533350:imports[0]=(uintptr_t)sampleStatus;return imports;
 case 0x53335c:case 0x5333a8:imports[1]=(uintptr_t)stopSample;return imports+1;
 case 0x53334c:case 0x5333b4:imports[2]=(uintptr_t)resumeSample;return imports+2;
 case 0x5333ec:case 0x5333c0:imports[3]=(uintptr_t)sampleRate;return imports+3;
 case 0x53339c:case 0x53336c:imports[4]=(uintptr_t)setRate;return imports+4;
 case 0x533338:case 0x5333bc:case 0x5333f4:imports[5]=(uintptr_t)forbiddenOne;return imports+5;
 case 0x533418:case 0x533330:imports[6]=(uintptr_t)forbiddenTwo;return imports+6;
 default:printf("unknown data target %08x\n",old);assert(0);return NULL;}}
static void*copyFunction(const unsigned char*image,uint32_t start,uint32_t end,const Relocation*r,size_t count){size_t i;unsigned char*code=VirtualAlloc(NULL,end-start,MEM_COMMIT|MEM_RESERVE,PAGE_EXECUTE_READWRITE);assert(code);memcpy(code,image+start-0x400000,end-start);
 for(i=0;i<count;i++){uint32_t previous,value=(uint32_t)(uintptr_t)target(r[i].address);assert(r[i].offset+4<=end-start);memcpy(&previous,code+r[i].offset,4);assert(previous==r[i].address);memcpy(code+r[i].offset,&value,4);}assert(FlushInstructionCache(GetCurrentProcess(),code,end-start));return code;}
static void world(void){unsigned i;memset(bank,0,sizeof(bank));memset(alias,0,sizeof(alias));memset(stops,0,sizeof(stops));memset(resumes,0,sizeof(resumes));sets=gets=0;driver=1;paused=pauseAt=0;now=100;count2=count3=2;countStream=0;scale=1;cvarPointer=(uintptr_t)cvar;memset(cvar,0,sizeof(cvar));memcpy(cvar+7,&one,4);
 for(i=0;i<77;i++){bank[i][7]=(uint32_t)(uintptr_t)alias[i];bank[i][3]=1000+i;alias[i][11]=2;handles2[i]=handles3[i]=i+1;status[i]=4;rates[i]=100;}status[1]=status[46]=2;alias[45][11]=1;}
static void desired(float value){memcpy(cvar+7,&value,4);}
typedef void(__stdcall*msPosition_t)(void*,int*,int*);
static void setCW(unsigned short controlWord){
 __asm{
  fninit
  fldcw controlWord
 }
}
int main(int argc,char**argv){FILE*f;unsigned char*image;long n;void(__cdecl*pauseFn)(void),(__cdecl*resumeFn)(void),(__cdecl*scaleFn)(void);HMODULE mss;msPosition_t msPosition;unsigned i,j,k,w,groups=0,scaleCases=0,mssCases=0;unsigned short savedCW;uint64_t digest=1469598103934665603ull;
 assert(argc==3);f=fopen(argv[1],"rb");assert(f);assert(!fseek(f,0,SEEK_END));n=ftell(f);assert(n==21393408);rewind(f);image=malloc(n);assert(image&&fread(image,1,n,f)==(size_t)n&&!fclose(f));
 pauseFn=copyFunction(image,0x4440c0,0x444239,pauseRelocations,sizeof(pauseRelocations)/sizeof(*pauseRelocations));resumeFn=copyFunction(image,0x444240,0x4443c3,resumeRelocations,sizeof(resumeRelocations)/sizeof(*resumeRelocations));scaleFn=copyFunction(image,0x445520,0x445746,scaleRelocations,sizeof(scaleRelocations)/sizeof(*scaleRelocations));
 __asm{fnstcw savedCW}
 world();driver=0;pauseFn();resumeFn();assert(!paused&&!pauseAt&&!stops[0]&&!resumes[0]);++groups;
 world();pauseFn();assert(paused&&pauseAt==100&&stops[0]==1&&bank[0][13]==1&&!stops[1]&&!stops[45]&&!bank[45][13]);++groups;
 now=200;pauseFn();assert(pauseAt==100&&stops[0]==1);++groups;
 now=650;resumeFn();assert(!paused&&!pauseAt&&resumes[0]==1&&!resumes[45]&&!resumes[1]&&!resumes[46]&&bank[0][3]==1550&&bank[45][3]==1045&&!bank[0][13]);++groups;
 now=700;resumeFn();assert(resumes[0]==1&&bank[0][3]==1550);++groups;
 world();now=0xfffffff0u;bank[0][3]=0xfffffff8u;pauseFn();now=0x20;resumeFn();assert(bank[0][3]==0x28);++groups;
 world();alias[45][11]=2;pauseFn();assert(stops[45]==1&&bank[45][13]);now=150;resumeFn();assert(resumes[45]==1&&!bank[45][13]&&bank[45][3]==1095);++groups;
 world();count2=count3=32;pauseFn();assert(stops[31]==1&&stops[76]==1&&!stops[45]&&!stops[46]);now=200;resumeFn();assert(resumes[31]==1&&resumes[76]==1&&bank[76][3]==1176);for(k=32;k<45;k++)assert(!stops[k]&&!resumes[k]&&!bank[k][13]&&bank[k][3]==1000+k);++groups;
 for(i=0;i<3;i++)for(j=0;j<4;j++){unsigned short cw=(unsigned short)(0x7f|(i==1?0x200:i==2?0x300:0)|(j<<10));float values[]={-1,0,.5f,1,2};
  setCW(cw);
  for(k=0;k<5;k++){world();desired(values[k]);scaleFn();assert(scale==(values[k]>0?values[k]:1));if(values[k]==.5f||values[k]==2){assert(sets==2&&gets==2&&rates[0]==(int)(100*values[k])+(j==2?1:0)&&rates[45]==rates[0]&&rates[1]==100&&bank[0][3]==1000);scaleFn();assert(sets==2);}else assert(!sets&&!gets);++scaleCases;}}
 mss=LoadLibraryA(argv[2]);assert(mss);msPosition=(msPosition_t)GetProcAddress(mss,"_AIL_sample_ms_position@12");assert(msPosition);
 for(i=0;i<3;i++)for(j=0;j<4;j++)for(w=1;w<=2;w++)for(k=0;k<6;k++){unsigned short cw=(unsigned short)(0x7f|(i==1?0x200:i==2?0x300:0)|(j<<10));const unsigned frames[]={1,5,22050,137,12345,3},hz[]={2000,2000,44100,11025,8000,4000};uint32_t sample[256]={0};int total=-1,current=-1;
  sample[0x58/4]=w==1?0:1;sample[0x60/4]=hz[k];sample[0x14/4]=frames[k]*w;sample[0x1c/4]=(frames[k]/2)*w;
  setCW(cw);
  msPosition(sample,&total,&current);assert(total>=0&&current>=0);if(i==1&&j==0){if(k==0)assert(total==0);if(k==1)assert(total==2);if(k==2)assert(total==500);}digest^=(uint32_t)total;digest*=1099511628211ull;digest^=(uint32_t)current;digest*=1099511628211ull;++mssCases;
 }
 setCW(savedCW);
 assert(FreeLibrary(mss));assert(VirtualFree(pauseFn,0,MEM_RELEASE)&&VirtualFree(resumeFn,0,MEM_RELEASE)&&VirtualFree(scaleFn,0,MEM_RELEASE));free(image);
 printf("PASS %u original pause/resume groups, %u original scale cases, %u actual MSS PCM ms-position cases, digest=%016llx\n",groups,scaleCases,mssCases,(unsigned long long)digest);return 0;}
