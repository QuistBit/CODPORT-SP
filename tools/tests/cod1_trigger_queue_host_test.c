/* Actual GAME adapter include with observable owner/Session services.
 * This is an adapter component, not a genuine map/Session execution test. */
#include "../../src/game/g_cod1_trigger_queue.h"
#include "../../src/game/cod1_gsc/gsc_session.h"
#include <stdio.h>
#include <stdlib.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"line %d: %s\n",__LINE__,#x);exit(1);}}while(0)
static C1TQ gscTriggerQueue;
static GscSession *gscTestSession;
static uint64_t gscTestId,epoch;
static int gscTestEntityMode,gscVehicleFramesSelected,gscTestStopRequested,gscTestCompleted;
static struct {int nativeThreads;} gscTestTurret;
static struct {int time,restarted;} level;
static GscSessionSnapshot view;
static int early,retire,notifications,runs,pause,deadline;
enum {GSC53_CURRENT=1};
static uint64_t G_Cod1EntityMapEpoch(void){return epoch;}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){return r&&r->epoch==epoch&&r->generation==1&&r->slot<16;}
static int GscTestEarlyCurrent(void){if(retire){retire=0;++gscTestId;}return early;}
int gsc_session_snapshot(const GscSession*s,GscSessionSnapshot*out){CHECK(s==gscTestSession);*out=view;return 1;}
int gsc_session_notify_entity_with_payload(GscSession*s,uint64_t id,const GscEntityRef*owner,const char*event,const GscEventValue*values,size_t count,int*woken,char*error,size_t cap){
 (void)error;(void)cap;CHECK(s==gscTestSession&&id==gscTestId&&G_Cod1EntitySameAllocation(owner));CHECK(!strcmp(event,"trigger")&&count==1&&values[0].kind==GSC_EVENT_ENTITY&&G_Cod1EntitySameAllocation(&values[0].entity));++notifications;*woken=1;return 1;
}
static int GscProfilePhase53(GscSession*s,uint64_t id,uint64_t generation,int exclusive,int(*expired)(void),char*error,size_t cap,unsigned lane){
 (void)expired;(void)error;(void)cap;CHECK(s==gscTestSession&&id==gscTestId&&generation==1&&!exclusive&&lane==GSC53_CURRENT);++runs;if(pause){pause=0;return 2;}return 1;
}
static int expired(void){int v=deadline;deadline=0;return v;}
#include "../../src/game/gsc_host/g_cod1_trigger_queue_host.inc"
static void reset(void){
 C1TQ_Clear(&gscTriggerQueue);gscTestSession=(GscSession*)(uintptr_t)1;gscTestId=epoch=1;gscTestEntityMode=43;gscTestTurret.nativeThreads=1;gscVehicleFramesSelected=gscTestStopRequested=gscTestCompleted=0;level.time=50;level.restarted=0;early=1;retire=notifications=runs=pause=deadline=0;memset(&view,0,sizeof(view));view.session_id=1;view.state=GSC_SESSION_RUNNING;view.has_runtime=1;
}
static int offer(void){GscEntityRef a={1,3,1},b={1,4,1};char error[128];return GscTestTriggerQueueOffer(&a,&b,error,sizeof(error));}
static int frame(void){char error[128];return GscTestTriggerQueueFrame(50,1,expired,error,sizeof(error));}
int main(void){
 unsigned i;
 reset();CHECK(GscTestTriggerQueueSelected());gscTestEntityMode=42;CHECK(!GscTestTriggerQueueSelected());gscTestEntityMode=43;gscVehicleFramesSelected=1;CHECK(!GscTestTriggerQueueSelected());gscVehicleFramesSelected=0;gscTestTurret.nativeThreads=0;CHECK(!GscTestTriggerQueueSelected());
 reset();CHECK(offer()&&offer()&&!notifications);CHECK(frame()==1&&notifications==2&&runs==2);CHECK(frame()==1&&notifications==2&&runs==2);
 reset();CHECK(offer()&&offer());pause=1;CHECK(frame()==2&&notifications==1);CHECK(frame()==1&&notifications==2&&runs==3);
 reset();CHECK(offer()&&offer());deadline=1;CHECK(frame()==2&&notifications==1);CHECK(frame()==1&&notifications==2&&runs==2);
 reset();for(i=0;i<256;i++)CHECK(offer());view.busy=1;CHECK(!offer()&&!notifications&&gscTriggerQueue.count==256);
 reset();CHECK(offer());view.busy=1;CHECK(!frame()&&!notifications);
 reset();CHECK(offer());view.state=GSC_SESSION_COMPLETED;CHECK(frame()==1&&!notifications&&runs==1);
 reset();CHECK(offer());view.state=GSC_SESSION_COMPLETED;view.active_threads=1;CHECK(!frame()&&!notifications);
 reset();retire=1;CHECK(!offer()&&!gscTriggerQueue.epoch&&!gscTriggerQueue.count);
 reset();CHECK(offer());gscTestStopRequested=1;CHECK(!frame()&&!notifications);
 reset();CHECK(offer());++epoch;CHECK(!frame()&&!notifications);
 reset();CHECK(offer());level.time++;CHECK(!frame()&&!notifications);
 puts("PASS actual trigger queue GAME adapter selection/Session/lifetime/resume");return 0;
}
