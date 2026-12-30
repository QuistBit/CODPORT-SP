#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "bg_cod1_turret_initial_pose14.h"
#define CHECK(x) do{if(!(x)){fprintf(stderr,"lazy-ray:%d %s\n",__LINE__,#x);exit(1);}}while(0)
static volatile uint32_t sink;
static uint64_t ticks(FILETIME t){return ((uint64_t)t.dwHighDateTime<<32)|t.dwLowDateTime;}
static uint64_t cpu(void){FILETIME c,e,k,u;CHECK(GetProcessTimes(GetCurrentProcess(),&c,&e,&k,&u));return ticks(k)+ticks(u);}
static void consume(const float *p,unsigned n){unsigned i;uint32_t v;for(i=0;i<n;i++){memcpy(&v,p+i,4);sink+=v;}}
static int verify(void){
 unsigned scene,round,precision,index,cases=0;unsigned short oldCW,cw,afterCW;
 uint32_t oldMx,mx,afterMx;C1TI14Plan full;C1TI14RayState state,prior;C1TI14Ray ray,before;
 static const float angles[8][3]={{0,0,0},{17.625f,-112.5f,35},{90,-90,180},{-179.99f,270,360},{3600,-3600,720},{-.0f,-.0f,-.0f},{.03125f,.125f,-.0625f},{-45,89.5f,-270}};
 static const unsigned pc[3]={0,2,3};
 for(scene=0;scene<8;scene++){
  float origin[3]={11,-13,17},aim[3]={1.25f,-2.5f,3.75f},butt[3]={-17,9,5.25f};
  origin[0]+=(float)scene*1024;butt[2]-=(float)scene*.0625f;
  for(round=0;round<4;round++)for(precision=0;precision<3;precision++){
   __asm fnstcw oldCW
   __asm stmxcsr oldMx
   cw=(unsigned short)((oldCW&~0x0f00u)|(pc[precision]<<8)|(round<<10));mx=(oldMx&~0x6000u)|(round<<13);
   __asm fldcw cw
   __asm ldmxcsr mx
   CHECK(C1TI14_Prepare(origin,angles[scene],aim,butt,&full));
   CHECK(C1TI14_Begin(origin,angles[scene],aim,butt,&state));CHECK(!memcmp(state.start,full.start,12));prior=state;
   for(index=0;index<31;index++){
    CHECK(C1TI14_Ray(&state,index,&ray));CHECK(!memcmp(ray.end,full.end[index],12)&&!memcmp(&ray.pitch,full.pitch+index,4));
    __asm fnstcw afterCW
    __asm stmxcsr afterMx
    CHECK(afterCW==cw&&afterMx==mx);cases++;
   }
   CHECK(!memcmp(&state,&prior,sizeof(state)));memset(&ray,0xa5,sizeof(ray));before=ray;
   CHECK(!C1TI14_Ray(&state,31,&ray)&&!memcmp(&ray,&before,sizeof(ray)));
   CHECK(!C1TI14_Ray(&state,0,(C1TI14Ray*)&state)&&!memcmp(&state,&prior,sizeof(state)));
   __asm fldcw oldCW
   __asm ldmxcsr oldMx
  }
 }
 printf("LAZY_RAY_VERIFY cases=%u scenes=8 rounding=4 precision=3 state_bytes=%u old_plan_bytes=%u passed\n",cases,(unsigned)sizeof(state),(unsigned)sizeof(full));return 0;
}
int main(int argc,char**argv){
 const float origin[3]={11,-13,17},angles[3]={17.625f,-112.5f,35},aim[3]={1.25f,-2.5f,3.75f},butt[3]={-17,9,5.25f};
 C1TI14Plan full;C1TI14RayState state;C1TI14Ray ray;unsigned i,j,n,loops;int candidate;
 LARGE_INTEGER start,end,hz;uint64_t before,after;
 if(argc==2&&!strcmp(argv[1],"verify"))return verify();
 CHECK(argc==4);candidate=!strcmp(argv[1],"candidate");CHECK(candidate||!strcmp(argv[1],"control"));n=(unsigned)strtoul(argv[2],0,10);loops=(unsigned)strtoul(argv[3],0,10);CHECK(n&&n<=31&&loops);
 CHECK(QueryPerformanceFrequency(&hz));before=cpu();CHECK(QueryPerformanceCounter(&start));
 for(i=0;i<loops;i++){
  if(candidate){CHECK(C1TI14_Begin(origin,angles,aim,butt,&state));consume(state.start,3);for(j=0;j<n;j++){CHECK(C1TI14_Ray(&state,j,&ray));consume(ray.end,3);consume(&ray.pitch,1);}}
  else{CHECK(C1TI14_Prepare(origin,angles,aim,butt,&full));consume(full.start,3);for(j=0;j<n;j++){consume(full.end[j],3);consume(full.pitch+j,1);}}
 }
 CHECK(QueryPerformanceCounter(&end));after=cpu();
 printf("{\"variant\":\"%s\",\"rays\":%u,\"iterations\":%u,\"cpu_ns\":%llu,\"wall_ns\":%.0f,\"checksum\":%u}\n",argv[1],n,loops,(unsigned long long)((after-before)*100),(double)(end.QuadPart-start.QuadPart)*1e9/hz.QuadPart,sink);return 0;
}
