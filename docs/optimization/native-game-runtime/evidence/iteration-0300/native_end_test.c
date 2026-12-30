/* Actual end entries/native dispatch loop; authored GAME/VM/clock leaves. */
#include "end_support.inc"
static int moodyRoleOK=1,jumperRoleOK=1,jumperIndex=2,carbineCurrentOK=1;
static unsigned latePhases,nativeCases;
static struct {int moodyCharacter;uint64_t epoch;GscEntityRef moodyRef;}gscTestCarbine;
static struct {int nativeStage;union {int coursePaused,actorClockPaused;};uint64_t generation;}gscFrameCursor;
static void*gscTestSession;static uint64_t gscTestId=9;
typedef struct {uint64_t session_id;int busy,state;char error[32];} GscSessionSnapshot;
static int TrainingJumperRead(GscEntityRef*out){if(!jumperRoleOK)return 0;*out=cod1GenericActors[jumperIndex].lease.entity;return 1;}
static int GscTestTurretCurrent(void*u){CHECK(u==NULL);return Current(&contextValue);}
static int GscTestCarbineCurrent(void*u){CHECK(u==NULL);return carbineCurrentOK;}
#include "end_entries_actual.inc"
static int FoleyPrivateBeforeVm(int n,uint64_t g,int resume,int(*expired)(void)){(void)n;(void)g;(void)resume;(void)expired;CHECK(0);return 0;}
static int GscTestTurretGoal;
static int G_Cod1TrainingStationaryGoals(int n,...){(void)n;CHECK(0);return 0;}
static int TrainingRigNote;
static int TrainingRigFrame(int n,...){(void)n;CHECK(0);return 0;}
static int GscTestTriggerQueueFrame(int n,...){(void)n;CHECK(0);return 0;}
static int GscTestTriggerQueueSelected(void){CHECK(0);return 0;}
static int gsc_session_snapshot(void*p,GscSessionSnapshot*s){(void)p;(void)s;CHECK(0);return 0;}
static int GscTestNativeFrameError(char*e,size_t c,const char*t){(void)e;(void)c;(void)t;return 0;}
enum {GSC53_CURRENT=1,GSC53_EXCLUSIVE,GSC_SESSION_COMPLETED=7};
static int GscProfilePhase53(void*p,uint64_t id,uint64_t gen,int exclusive,int(*expired)(void),char*error,size_t cap,int phase){(void)expired;(void)error;(void)cap;CHECK(p==gscTestSession&&id==gscTestId&&gen==3&&phase==(exclusive?GSC53_EXCLUSIVE:GSC53_CURRENT));++latePhases;return 1;}
typedef int c1fp35Token;
enum{C1FP35_COURSE=1,C1FP35_VM_CURRENT,C1FP35_VM_EXCLUSIVE,C1FP35_NATIVE_OTHER};
static c1fp35Token C1FP35_Begin(int n){CHECK(n==1000);return 0;}
static void C1FP35_End(int stage,c1fp35Token t,int result){(void)stage;(void)t;CHECK(result>=0&&result<=2);}
#include "native_end_dispatch.inc"
static void NativeReset(void){Reset();moodyRoleOK=jumperRoleOK=carbineCurrentOK=1;jumperIndex=2;latePhases=0;gscTestCarbine.moodyCharacter=1;gscTestCarbine.epoch=77;gscTestCarbine.moodyRef=cod1GenericActors[1].lease.entity;gscTestSession=&contextValue;memset(&gscFrameCursor,0,sizeof(gscFrameCursor));gscFrameCursor.nativeStage=NATIVE_MOODY_END;gscFrameCursor.generation=3;parts[2]=2;CHECK(TrainingMoodyFrame(&gscTestCarbine.moodyRef,1000,3,1,Current,&contextValue)&&TrainingJumperClock(1000,3,1,Current,&contextValue));}
static int Pump(void){char error[128]={0};return NativeEndPump(1000,Expired,error,sizeof(error));}
int main(void){unsigned initialVM;NativeReset();CHECK(Pump()==2);initialVM=totalVM;
#if END_CANDIDATE
 CHECK(initialVM==1&&gscFrameCursor.nativeStage==NATIVE_MOODY_END&&gscFrameCursor.actorClockPaused&&steps[1]==1&&begins[1]==1&&begins[2]==1);budgetTarget=2;CHECK(Pump()==2&&gscFrameCursor.nativeStage==NATIVE_MOODY_END&&totalVM==2);CHECK(Pump()==2&&gscFrameCursor.nativeStage==NATIVE_JUMPER_END&&!gscFrameCursor.actorClockPaused&&!steps[2]);budgetTarget=3;CHECK(Pump()==2&&gscFrameCursor.nativeStage==NATIVE_JUMPER_END&&gscFrameCursor.actorClockPaused&&totalVM==3);budgetTarget=100;CHECK(Pump()==1&&totalVM==4&&latePhases==2&&begins[1]==1&&begins[2]==1&&steps[1]==3&&steps[2]==3);++nativeCases;
 NativeReset();CHECK(!TrainingMoodyEndSlice(&gscTestCarbine.moodyRef,1000,3,1,Current,&contextValue,Expired)&&!steps[1]);CHECK(!TrainingJumperClockEndSlice(1000,3,1,Current,&contextValue,Expired)&&!steps[2]);++nativeCases;
 NativeReset();CHECK(TrainingMoodyEndBeforeVm(1000,3,0,Expired)==2);gscTestCarbine.moodyCharacter=0;CHECK(!TrainingMoodyEndBeforeVm(1000,3,1,Expired)&&steps[1]==1);gscTestCarbine.moodyCharacter=1;CHECK(!TrainingMoodyEndBeforeVm(1000,3,1,Expired)&&steps[1]==1);++nativeCases;
 NativeReset();CHECK(TrainingMoodyEndBeforeVm(1000,3,0,Expired)==2);gscTestCarbine.epoch++;CHECK(!TrainingMoodyEndBeforeVm(1000,3,1,Expired));gscTestCarbine.epoch--;CHECK(!TrainingMoodyEndBeforeVm(1000,3,1,Expired)&&steps[1]==1);++nativeCases;
 NativeReset();CHECK(TrainingMoodyEndBeforeVm(1000,3,0,Expired)==2);carbineCurrentOK=0;CHECK(!TrainingMoodyEndBeforeVm(1000,3,1,Expired));carbineCurrentOK=1;CHECK(!TrainingMoodyEndBeforeVm(1000,3,1,Expired)&&steps[1]==1);++nativeCases;
 NativeReset();CHECK(TrainingMoodyEndBeforeVm(1000,3,0,Expired)==2);cod1GenericActors[1].lease.entity.generation++;CHECK(!TrainingMoodyEndBeforeVm(1000,3,1,Expired)&&steps[1]==1);++nativeCases;
 NativeReset();gscTestCarbine.moodyCharacter=0;CHECK(TrainingMoodyEndBeforeVm(1000,3,0,Expired)==1&&!steps[1]);CHECK(!TrainingMoodyEndBeforeVm(1000,3,1,Expired));++nativeCases;
 NativeReset();CHECK(TrainingJumperClockEndSlice(1000,3,0,Current,&contextValue,Expired)==2);jumperRoleOK=0;CHECK(!TrainingJumperClockEndSlice(1000,3,1,Current,&contextValue,Expired)&&steps[2]==1);jumperRoleOK=1;CHECK(!TrainingJumperClockEndSlice(1000,3,1,Current,&contextValue,Expired)&&steps[2]==1);++nativeCases;
 NativeReset();CHECK(TrainingJumperClockEndSlice(1000,3,0,Current,&contextValue,Expired)==2);jumperIndex=1;CHECK(!TrainingJumperClockEndSlice(1000,3,1,Current,&contextValue,Expired)&&steps[1]==0&&steps[2]==1);++nativeCases;
 NativeReset();CHECK(TrainingJumperClockEndSlice(1000,3,0,Current,&contextValue,Expired)==2);cod1FaceFrames[2].frame=0;cod1FaceFrames[2].open=0;CHECK(!TrainingJumperClockEndSlice(1000,3,1,Current,&contextValue,Expired)&&steps[2]==1);++nativeCases;
 NativeReset();jumperRoleOK=0;CHECK(TrainingJumperClockEndSlice(1000,3,0,Current,&contextValue,Expired)==1&&!steps[2]);CHECK(!TrainingJumperClockEndSlice(1000,3,1,Current,&contextValue,Expired));++nativeCases;
 NativeReset();CHECK(TrainingJumperClockEndSlice(1000,3,0,Current,&contextValue,Expired)==2);budgetTarget=100;CHECK(TrainingJumperClockEndSlice(1000,3,1,Current,&contextValue,Expired)==1&&vms[2]==2&&begins[2]==1);CHECK(!TrainingJumperClockEndSlice(1000,3,1,Current,&contextValue,Expired));++nativeCases;
#else
 CHECK(initialVM==2&&gscFrameCursor.nativeStage==NATIVE_JUMPER_END&&!gscFrameCursor.coursePaused&&cod1FaceFrames[1].done&&!cod1FaceFrames[1].open);++nativeCases;
#endif
 NativeReset();CHECK(NativeEndPump(1000,NULL,NULL,0)==1&&totalVM==4&&latePhases==2&&begins[1]==1&&begins[2]==1);++nativeCases;
 NativeReset();CHECK(TrainingMoodyFrame(&gscTestCarbine.moodyRef,1000,3,0,Current,&contextValue)==1&&TrainingJumperClock(1000,3,0,Current,&contextValue)==1&&totalVM==4);++nativeCases;
 printf("NATIVE_END_RESULT candidate=%d cases=%u initial_vm=%u numeric_yield=%d no_repeat_begin=1\n",END_CANDIDATE,nativeCases,initialVM,END_CANDIDATE);return 0;
}
