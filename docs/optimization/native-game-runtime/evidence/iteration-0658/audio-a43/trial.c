/* Synthetic session only. Uses the real trigger queue, host callbacks and VM observer. */
#include <windows.h>
#include <stdio.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#define COD1_GSC_TEST_WIP 1
typedef struct {int time,framenum,restarted;} FakeLevel;
extern FakeLevel level;
extern int enabled,mode;
extern uint64_t cod1EntityEpoch;
uint64_t G_Cod1EntityMapEpoch(void);
int trap_Cvar_VariableIntegerValue(const char *);
void G_Printf(const char*,...);
#ifdef A40_MAIN_UNIT
FakeLevel level;
int enabled=1,mode;
uint64_t cod1EntityEpoch=3;
uint64_t G_Cod1EntityMapEpoch(void){return cod1EntityEpoch;}
int trap_Cvar_VariableIntegerValue(const char*k){
 if(!strcmp(k,"g_cod1VmProfile"))return enabled&&mode!=1;
 if(!strcmp(k,"g_cod1QueueShadow"))return mode==2;
 return enabled&&(!strcmp(k,"g_cod1FrameProfile")||!strcmp(k,"g_cod1AnimProfile"));
}
void G_Printf(const char*fmt,...){va_list ap;va_start(ap,fmt);vprintf(fmt,ap);va_end(ap);}
#endif
#ifdef HOST_UNIT
static int tickClock(LARGE_INTEGER*q){static LONGLONG t=0;q->QuadPart=(t+=100);return 1;}
#define QueryPerformanceCounter tickClock
#endif
#include PROFILE
#ifdef A40_MAIN_UNIT
void simulate(int);
void anim1(int,unsigned);
void closeTest(void);
int main(int argc,char**argv){
 mode=argc>1?atoi(argv[1]):0;
 for(int i=0;i<12;i++){
  int now=1000+i*50;level.time=now;level.framenum=i;
  enabled=mode!=4;
  for(unsigned j=0;j<5;j++)C1FP35_End(j,C1FP35_Begin(now),1);
  simulate(i);
  anim1(now,11);anim1(now,12);
 }
 closeTest();closeTest();return 0;
}
#else
#include SESSION
#include VMOBS
#include TQUEUE
#include "enum42.inc"
static C1TQ gscTriggerQueue;
static GscSession *gscTestSession=(GscSession*)&gscTriggerQueue;
static uint64_t gscTestId=4;
static int gscTestEntityMode=43,gscVehicleFramesSelected,gscTestStopRequested,gscTestCompleted,gscTestBusy;
static struct {int nativeThreads;} gscTestTurret={1};
static int stale,late,pass,notified,completed;
static int GscTestEarlyCurrent(void){return 1;}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){return r&&r->epoch==3&&!stale;}
int gsc_session_snapshot(const GscSession*s,GscSessionSnapshot*out){
 memset(out,0,sizeof(*out));out->session_id=gscTestId;out->has_runtime=1;
 out->state=completed?GSC_SESSION_COMPLETED:GSC_SESSION_RUNNING;return s==gscTestSession;
}
int gsc_session_notify_entity_with_payload(GscSession*s,uint64_t id,const GscEntityRef*owner,const char*event,
 const GscEventValue*values,size_t count,int*woken,char*error,size_t size){
 (void)s;(void)id;(void)owner;(void)values;(void)count;(void)error;(void)size;
 if(strcmp(event,"trigger"))abort();
 ++notified;*woken=mode==6?0:1;return 1;
}
static int mock(GscR237Profile53 *p){
 int i=level.framenum;
 int pause=((i==5&&!late)||(i==6&&late))&&!pass;
 unsigned jobs=(unsigned)(!pass&&((late&&i%2==0)||(!late&&(i==1||i==7))||pause||notified));
 notified=0;pass++;
 if(p){
  p->scans=p->calls[GSC53_SCAN]=jobs+!pause;p->examined=11*p->scans;p->max_tasks=11;
  p->dispatches=p->calls[GSC53_DISPATCH]=jobs;p->calls[GSC53_SOURCE]=(i==7&&!late)?0:jobs;
  p->ticks[GSC53_SCAN]=2*p->scans;p->ticks[GSC53_DISPATCH]=4*jobs;p->ticks[GSC53_SOURCE]=3*p->calls[GSC53_SOURCE];
  if(mode==3)p->clock_failures=1;
 }
 return pause?2:1;
}
#define ARGS GscSession*s,uint64_t id,uint64_t gen,int exclusive,int(*expired)(void),char*error,size_t cap
#define UNUSED (void)s;(void)id;(void)gen;(void)exclusive;(void)expired;(void)error;(void)cap
int gsc_session_r237_frame_phase_slice(ARGS){UNUSED;return mock(NULL);}
int gsc_session_r237_frame_phase_profile53(ARGS,GscR237Profile53 *p){UNUSED;return mock(p);}
#include TRIGGER
void simulate(int i){
 int now=level.time,result;uint64_t generation=1+(uint64_t)i;
 GscEntityRef ref={3,141,1};char error[256]={0};
 c1fp35Token parent=C1FP35_Begin(now);
 stale=completed=late=pass=notified=0;
 int offers=(i==2?2:(i==3||i==4||i==5?1:0));
 if(i==9&&mode==5)offers=257;
 for(int k=0;k<offers;k++){
  ref.slot=mode==5&&i==9?1u+(unsigned)k:141u;
  if(!G_Cod1NativeTriggerQueueOffer(&ref,&ref))abort();
 }
 if(i==3)stale=1;
 if(i==4)completed=1;
 for(int stageAtStart=1;stageAtStart<=10;stageAtStart++){
  if(stageAtStart==9){late=1;pass=0;}
  do{
   c1fp35Token profilePart=C1FP35_Begin(now);
   if(stageAtStart==1)result=GscTestTriggerQueueFrame(now,generation,NULL,error,sizeof(error));
   else if(stageAtStart==9)result=GscProfilePhase53(gscTestSession,gscTestId,generation,0,NULL,error,sizeof(error),GSC53_CURRENT);
   else result=1;
#include "end42.inc"
   if(!result)abort();
  }while(result==2);
 }
 C1FP35_End(C1FP35_NATIVE,parent,1);
 C1FP35_End(C1FP35_ACTORS,C1FP35_Begin(now),1);
}
#endif
