/* Synthetic clock. The animation TU reuses the A40 fixture object. */
#include <stdio.h>
#include <stdarg.h>
#include <stdlib.h>
#include <stdint.h>
#include <windows.h>
#define COD1_GSC_TEST_WIP 1
typedef struct {int time,framenum;} FakeLevel;
extern FakeLevel level;
extern int enabled,mode;
extern unsigned samples,work;
uint64_t G_Cod1EntityMapEpoch(void);
int trap_Cvar_VariableIntegerValue(const char*);
void G_Printf(const char*,...);
static int Clock42(LARGE_INTEGER*q){q->QuadPart=++samples+work;return 1;}
#define QueryPerformanceCounter Clock42
#include PROFILE
#ifdef A40_MAIN_UNIT
FakeLevel level;
uint64_t cod1EntityEpoch=3;
int enabled=1,mode;
unsigned samples,work;
uint64_t G_Cod1EntityMapEpoch(void){return cod1EntityEpoch;}
int trap_Cvar_VariableIntegerValue(const char*k){(void)k;return enabled;}
void G_Printf(const char*fmt,...){va_list ap;va_start(ap,fmt);vprintf(fmt,ap);va_end(ap);}
void anim1(int,unsigned);
void closeTest(void);
unsigned simulate(int,int);
int main(int argc,char**argv){
 int i,j,n=12,t=50;
 unsigned calls=0;
 mode=argc>1?atoi(argv[1]):0;
 if(mode==3||mode==5){n=1536+(mode==3);t=250;}
 for(i=0;i<n;i++){
  int now=1000+i*t;
  level.time=now;level.framenum=i;
  enabled=mode!=4&&!(mode==1&&i==7);
  for(j=0;j<5;j++){
   c1fp35Token b=C1FP35_Begin(now);C1FP35_End(j,b,1);calls+=enabled;
  }
  calls+=simulate(now,i);
  anim1(now,11);anim1(now,12);
 }
 closeTest();closeTest();
 fprintf(stderr,"calls=%u qpc=%u\n",calls,samples);
 return samples!=2*calls;
}
#else
#include "enum42.inc"
static void dispatch(int now,int stageAtStart,int result){
 c1fp35Token profilePart=C1FP35_Begin(now);
 work+=(unsigned)stageAtStart;
#include "end42.inc"
}
unsigned simulate(int now,int i){
 unsigned j,events=0;
 c1fp35Token parent=C1FP35_Begin(now);
 for(j=1;j<=10;j++){
  if(mode==6&&j!=6&&j<=8)continue;
  if(mode==7&&j==1)continue;
  if(j==7&&i==3){dispatch(now,7,2);events++;}
  dispatch(now,mode==2&&j==1&&i==0?11:j,mode==8&&j==2&&i==5?0:1);
  events++;
 }
 C1FP35_End(C1FP35_NATIVE,parent,1);
 C1FP35_End(C1FP35_ACTORS,C1FP35_Begin(now),1);
 return enabled?events+2:0;
}
#endif
