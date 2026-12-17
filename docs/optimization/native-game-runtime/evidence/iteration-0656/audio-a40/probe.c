/* Synthetic GAME producer test. No module loader, DLL, assets or filesystem requests. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <stdarg.h>
#include <windows.h>
#include <string.h>
#define COD1_GSC_TEST_WIP 1
typedef struct {int time,framenum;} FakeLevel;
typedef struct {unsigned slot;} GscEntityRef;
extern FakeLevel level;
extern uint64_t cod1EntityEpoch;
extern int enabled,mode;
void G_Printf(const char*,...);
uint64_t G_Cod1EntityMapEpoch(void);
int trap_Cvar_VariableIntegerValue(const char*);
#ifdef FRAME_UNIT
#include PROFILE
void RUN(int now,unsigned i){
 c1fp35Token t=C1FP35_Begin(now);
 if(mode==5&&i==0&&now==1250)t.stamp=0;
 C1FP35_End(i,t,1);
}
#elif defined(ANIM_UNIT)
#include PROFILE
#include PHASE
void RUN(int now,unsigned i){
 GscEntityRef owner={141};
 C1PhaseProfile46 tok=ActorPhaseProfileStart46(&owner,now);
 if(mode==4&&now==1250)tok.frame++;
 ActorPhaseProfileEnd46(i,tok,1);
}
#ifdef RECEIPT
void closeTest(void){A40Close();}
unsigned ledgerSize(void){return (unsigned)sizeof(a40);}
#endif
#else
FakeLevel level;
uint64_t cod1EntityEpoch=3;
int enabled=1,mode;
static int quiet;
static volatile unsigned serial;
uint64_t G_Cod1EntityMapEpoch(void){return cod1EntityEpoch;}
int trap_Cvar_VariableIntegerValue(const char*key){(void)key;return enabled;}
void G_Printf(const char*fmt,...){
 va_list ap;serial++;
 if(quiet)return;
 va_start(ap,fmt);vprintf(fmt,ap);va_end(ap);
}
void frame0(int,unsigned);
void frame1(int,unsigned);
void host1(int,unsigned);
void anim0(int,unsigned);
void anim1(int,unsigned);
void closeTest(void);
unsigned ledgerSize(void);
static long long batch(int on,int many){
 static int t[2];
 LARGE_INTEGER a,b;
 void (*frame)(int,unsigned)=on?frame1:frame0;
 void (*anim)(int,unsigned)=on?anim1:anim0;
 QueryPerformanceCounter(&a);
 for(int j=0;j<many;j++){
  level.time=level.framenum=1000+(++t[on]);
  frame(level.time,0);
  anim(level.time,16);
 }
 QueryPerformanceCounter(&b);
 return b.QuadPart-a.QuadPart;
}
int main(int argc,char**argv){
 int i,j;LARGE_INTEGER hz;
 mode=argc>1?atoi(argv[1]):0;
 if(mode==9){
  quiet=1;QueryPerformanceFrequency(&hz);
  printf("%lld %u 60000\n",hz.QuadPart,ledgerSize());
  batch(0,1000);batch(1,1000);
  for(i=0;i<12;i++){
   long long x=batch(i&1,60000),y=batch(1-(i&1),60000);
   printf("%lld %lld\n",i&1?y:x,i&1?x:y);
  }
  return 0;
 }
 for(i=0;i<12;i++){
  int now=1000+50*i;
  if(mode==2&&i==7)now=1100;
  if(mode==3&&i==7)cod1EntityEpoch++;
  enabled=mode!=6&&!(mode==1&&i==4);
  level.time=now;level.framenum=i;
  for(j=0;j<5;j++)frame1(now,j);
  for(j=5;j<14;j++)host1(now,j);
  for(j=0;j<18;j++)if(j!=16||(mode!=7&&(i==1||i==6||i==11)))anim1(now,j);
 }
 closeTest();
 closeTest();
 return 0;
}
#endif
