/* Empty external registries. Session and its two phases are live. */
#include "g_cod1_native_thread_frame_policy.h"
#include "cod1_dobj.h"
static int gscVehicleFramesSelected=1,gscTestStopRequested,gscTestCompleted;
static uint64_t gscVehicleBankEpoch=77,gscTestMapEpoch=77;
static int sequence,work,scans;
static int isEntered;
#define G_Cod1ScriptFrameEntered() isEntered
#define GscPlaybackAdvance(...) (abort(),0)
static int empty(unsigned first,GscEntityRef*ref){
 CHECK(first==4&&sequence==3&&ref&&++scans<=2);
 return 0;
}
#define G_Cod1ScriptPlayingNext empty
#include "vehicle-head.inc"
static GscVehicleSessionFrame observed;
static int GscVehicleFrames(int now,int(*current)(void*),void*ctx,
 int(*note)(void*,const GscEntityRef*,const char*),void*notifyctx){
 GscVehicleSessionFrame test=*(GscVehicleSessionFrame*)ctx;
 CHECK(current==GscVehicleSessionCurrent&&note==GscVehicleSessionNote&&ctx==notifyctx);
 CHECK(now==level.time&&!sequence&&current(ctx)&&current(&test));
 observed=test;
 ++test.generation;CHECK(!current(&test));test=observed;
 ++test.id;CHECK(!current(&test));test=observed;
 ++test.epoch;CHECK(!current(&test));test=observed;
 ++test.now;CHECK(!current(&test));
 sequence=1;work++;return current(ctx);
}
static int GscTurretFactoryFrames(int now,int(*current)(void*),void*ctx){
 CHECK(now==level.time&&current(ctx)&&sequence==1);sequence=2;return 1;
}
enum {GSC53_CURRENT=1,GSC53_EXCLUSIVE=2};
static int GscProfilePhase53(GscSession*s,uint64_t id,uint64_t generation,int exclusive,
 int(*expired)(void),char*error,size_t cap,unsigned lane){
 CHECK(!expired&&GscVehicleSessionCurrent(&observed)&&generation==observed.generation);
 if(exclusive)CHECK(sequence==3&&lane==GSC53_EXCLUSIVE&&scans==2);
 else CHECK(sequence==2&&lane==GSC53_CURRENT&&!scans);
 ++sequence;
 return gsc_session_r237_frame_phase_slice(s,id,generation,exclusive,expired,error,cap);
}
#include "vehicle-tail.inc"
void vehicle(void*session,uint64_t id){
 char err[512]={0};int now,advanced;
 GscR237FrameView v;
 gscTestSession=session;gscTestId=id;work=0;isEntered=1;
 C1GARecord*r=cod1GenericActors+1;C1FaceFrame*f=cod1FaceFrames+1;
 for(now=17050;now<=17200;now+=50){
  extern void clockstamp(int);clockstamp(now);
  level.time=now;level.previousTime=now-50;level.framenum=(now-17000)/50;
  if(now==17050){CHECK(!r->nodes);memset(r,0,sizeof(*r));memset(f,0,sizeof(*f));}
  if(now==17100){
   extern uint64_t runtimeStamp(void*);
   extern uint64_t graphStamp(void*);
   setup(66,runtimeStamp(session),graphStamp(session));
  }
  sequence=scans=0;advanced=1;
  int ok=GscVehicleSessionAdvance(now,&advanced,err,sizeof(err));
  if(!ok)fprintf(stderr,"vehicle error now=%d %s\n",now,err);
  CHECK(ok&&advanced==1&&sequence==4&&scans==2&&!GscVehicleSessionCurrent(&observed));
  CHECK(gsc_session_r237_frame_view(session,id,&v)&&!v.frame_open&&v.frame_generation==observed.generation);
  CHECK(GscVehicleSessionAdvance(now,&advanced,err,sizeof(err))&&advanced==0&&work==(now-17000)/50);
  CHECK(!f->frame&&!f->open&&!f->count);
  if(now>=17100)CHECK(cod1NormalRecords[1]&&ActorRecordClockState(r)==1&&r->revision==2&&r->tick==17100&&r->notify->generation[899]==1);
  printf("host=%d generation=%u phases=%d scans=%d duplicate=%d actorTick=%d actorFrame=%u revision=%u\n",
   now,(unsigned)observed.generation,sequence,scans,advanced,r->tick,(unsigned)f->frame,(unsigned)r->revision);
 }
 isEntered=0;
}
