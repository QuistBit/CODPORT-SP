#include "../g_cod1_native_thread_frame_policy.h"
/* Same Session selected EMPTY before link; never patch an active runtime.
 * Native4695B0 drains current cursor;46ACA0 drains [old,target), preserving
 * target for the next real frame. Actor/turret work remains once per GAME
 * frame after these phases; full combatAI/phase6 owner is separate work. */
static int GscTestNativeFrameError(char*error,size_t cap,const char*text){
 if(error&&cap)snprintf(error,cap,"%s",text);return 0;
}
int TrainingCourseClocksBeforeVm(const GscEntityRef*,int,uint64_t,int(*)(void*),void*);
int TrainingCourseClocksBeforeVmSlice(const GscEntityRef*,int,uint64_t,int(*)(void*),void*,int,int(*)(void));
/* Queue deadlines use Session-relative time. The actor host reads the
 * physical level clock. Confirm both views of the same open frame. */
int G_Cod1MapDisarmedRunFrame(const GscEntityRef*ref,uint64_t serial,uint64_t runtime,uint64_t catalog,
 uint64_t selection,uint64_t frame,int logical){
 extern int G_Cod1MapDisarmedRun(const GscEntityRef*,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,int);
 GscSessionTiming s;
 GscR237FrameView v;
 return gscTestSession&&gscTestId&&gsc_session_timing(gscTestSession,&s)&&
    s.session_id==gscTestId&&s.busy&&!s.has_error&&s.state==GSC_SESSION_RUNNING&&
    s.origin_host_ms>=0&&s.last_host_ms==level.time&&s.logical_ms==logical&&
    s.last_host_ms-s.origin_host_ms==logical&&
    gsc_session_r237_frame_view(gscTestSession,gscTestId,&v)&&v.frame_open&&
    v.frame_generation==frame&&v.host_now_ms==logical&&v.vm_bucket_ms<logical&&
    G_Cod1MapDisarmedRun(ref,serial,runtime,catalog,selection,frame,level.time)==1;
}
static int FoleyPrivateBeforeVm(int now,uint64_t generation,int resume,int (*expired)(void)){
 GscR237FrameView view;
 GscSessionTiming session;
 const GscEntityRef *actor=&gscTestTurret.instructor;
 if(!gscTestTurret.programSelected || gscTestTurret.instructorStopped)return !resume;
 const int resolved=resume||gscTestTurret.instructorDeleteTransaction||GscTestResolveInstructor();
 if(!actor->epoch)return resolved&&!resume;
 if(!gsc_session_timing(gscTestSession,&session) || session.session_id!=gscTestId || session.busy ||
    session.has_error || session.last_host_ms!=now || session.origin_host_ms<0 ||
    !gsc_session_r237_frame_view(gscTestSession,gscTestId,&view) || !view.frame_open ||
    view.frame_generation!=generation || view.host_now_ms!=session.logical_ms ||
    now-session.origin_host_ms!=session.logical_ms || actor->epoch!=gscTestTurret.epoch)return 0;
 if(!resolved){
  cod1ActorDeleteReceipt_t receipt;
  if(!gscTestTurret.instructorResolved||!GscTestTurretCurrent(NULL)||
     !GscTestReadPlacedRetirement(actor,&receipt))return 0;
  gscTestTurret.instructorDeleteTransaction=receipt.transaction;
  if(g_debugMove.integer)G_Printf("[course] original actor retired entity=%u/%u tick=%d transaction=%llu\n",
    actor->slot,actor->generation,now,(unsigned long long)receipt.transaction);
 }
 return TrainingCourseClocksBeforeVmSlice(gscTestTurret.instructorDeleteTransaction?NULL:actor,
                                         now,generation,GscTestTurretCurrent,NULL,resume,expired);
}
int TrainingMoodyFrame(const GscEntityRef*,int,uint64_t,int,int(*)(void*),void*);
int TrainingJumperClock(int,uint64_t,int,int(*)(void*),void*);
int TrainingJumperClockEndSlice(int,uint64_t,int,int(*)(void*),void*,int(*)(void));
int TrainingMoodyEndSlice(const GscEntityRef*,int,uint64_t,int,int(*)(void*),void*,int(*)(void));
static int TrainingMoodyBeforeVm(int now,uint64_t generation,int prepare){
 const GscEntityRef *actor=&gscTestCarbine.moodyRef;
 if(!gscTestCarbine.moodyCharacter||!actor->epoch)return 1;
 return actor->epoch==gscTestCarbine.epoch && GscTestCarbineCurrent(NULL) &&
    G_Cod1EntitySameAllocation(actor) &&
    TrainingMoodyFrame(actor,now,generation,prepare,GscTestTurretCurrent,NULL);
}
/* Keep the selector's admission separate from numeric DONE/YIELD results. */
static int TrainingMoodyEndBeforeVm(int now,uint64_t generation,int resume,int(*expired)(void)){
 const GscEntityRef*actor=&gscTestCarbine.moodyRef;
 if(!gscTestCarbine.moodyCharacter||!actor->epoch){
  (void)TrainingMoodyEndSlice(NULL,now,generation,resume,GscTestTurretCurrent,NULL,expired);
  return !resume;
 }
 if(actor->epoch!=gscTestCarbine.epoch||!GscTestCarbineCurrent(NULL)||!G_Cod1EntitySameAllocation(actor)){
  (void)TrainingMoodyEndSlice(NULL,now,generation,resume,GscTestTurretCurrent,NULL,expired);
  return 0;
 }
 return TrainingMoodyEndSlice(actor,now,generation,resume,GscTestTurretCurrent,NULL,expired);
}
int TrainingRigFrame(int,int(*)(const GscEntityRef*,const char*,const char*));
static int TrainingRigNote(const GscEntityRef *ref,const char *event,const char *payload){
 GscEventValue v={0};int woken=-1,ok;char error[GSC_SESSION_ERROR_CAP]={0};
 if(!G_Cod1EntitySameAllocation(ref)||!GscTestTurretCurrent(NULL)||strlen(payload)>=sizeof(v.string))return 0;
 v.kind=GSC_EVENT_STRING;strcpy(v.string,payload);
 ok=gsc_session_notify_entity_with_payload(gscTestSession,gscTestId,ref,event,&v,1,&woken,error,sizeof(error));
 G_Printf("[Training tower] note owner=%u/%u host=%d event=%s payload=%s woken=%d result=%d %s\n",ref->slot,ref->generation,level.time,event,payload,woken,ok,error);
 return ok&&woken>=0;
}
typedef struct {GscSession*session;uint64_t id,epoch,generation;int now;} GscVehicleSessionFrame;
/* Re-read live control fields on every boundary, including the nested
 * vehicle callbacks. A task count and native statistics are not involved
 * in admitting or resuming a frame. */
static int GscVehicleSessionCurrent(void*u){GscVehicleSessionFrame*c=u;GscSessionTiming s;GscR237FrameView v;
 return gscVehicleFramesSelected&&!gscTestStopRequested&&!gscTestCompleted&&c->session==gscTestSession&&c->id==gscTestId&&c->epoch==G_Cod1EntityMapEpoch()&&level.time==c->now&&!level.restarted&&
  gsc_session_timing(c->session,&s)&&s.session_id==c->id&&!s.busy&&!s.has_error&&s.state==GSC_SESSION_RUNNING&&s.origin_host_ms>=0&&s.last_host_ms==c->now&&
  gsc_session_r237_frame_view(c->session,c->id,&v)&&v.frame_open&&v.frame_generation==c->generation&&v.host_now_ms==s.logical_ms&&c->now-s.origin_host_ms==s.logical_ms;
}
static int GscVehicleSessionNote(void*u,const GscEntityRef*owner,const char*event){GscVehicleSessionFrame*c=u;int woken=-1,ok;char error[GSC_SESSION_ERROR_CAP];
 if(!GscVehicleSessionCurrent(c))return 0;
 ok=gsc_session_notify_entity(c->session,c->id,owner,event,&woken,error,sizeof(error));
 G_Printf("[vehicle path] tick=%d owner=%u event=%s woken=%d result=%d\n",c->now,owner->slot,event,woken,ok);
 return ok&&woken>=0&&GscVehicleSessionCurrent(c);
}
#include "g_cod1_map_clock_driver.inc"
#include "g_cod1_trigger_queue_host.inc"
static int GscVehicleSessionAdvance(int now,int*advanced,int (*expired)(void),char*error,size_t cap){
 GscSessionTiming s;GscR237FrameView view;GscVehicleSessionFrame c;GscPlaybackCursor playback={0};
 int decision,result;
 if(!gsc_session_r237_frame_buckets_selected(gscTestSession)||!gscVehicleBankEpoch||gscVehicleBankEpoch!=G_Cod1EntityMapEpoch()||
  !gsc_session_timing(gscTestSession,&s)||s.session_id!=gscTestId||s.busy||s.has_error||s.origin_host_ms<0||
  !gsc_session_r237_frame_view(gscTestSession,gscTestId,&view))return GscTestNativeFrameError(error,cap,"vehicle Session frame identity unavailable");
 memset(&c,0,sizeof(c));c.session=gscTestSession;c.id=gscTestId;c.epoch=gscVehicleBankEpoch;c.now=now;
 if(gscFrameCursor.mapClock.q.stage){
  c.generation=gscFrameCursor.mapClock.q.generation;
  if(!GscVehicleSessionCurrent(&c))return GscTestNativeFrameError(error,cap,"map actor frame retired");
 }else{
  decision=C1NativeThreadFrameDecision(s.origin_host_ms,s.last_host_ms,s.logical_ms,view.host_now_ms,view.frame_open,now);
  if(decision==C1_NATIVE_FRAME_REFUSE)return GscTestNativeFrameError(error,cap,"vehicle physical/logical frame clocks differ");
  if(decision==C1_NATIVE_FRAME_SAME){*advanced=0;return 1;}
  if(!gsc_session_r237_frame_begin(c.session,c.id,now,&c.generation,error,cap)){
   if(error&&cap&&*error)return 0;
   return GscTestNativeFrameError(error,cap,"Session refused native frame begin");
  }
  if(!GscVehicleSessionCurrent(&c))return GscTestNativeFrameError(error,cap,"Session changed after native frame begin");
  if(gscTriggerQueue.count&&(!GscMapTriggerFrame(&c,error,cap)||!GscVehicleSessionCurrent(&c))){
   if(error&&cap&&*error)return 0;
   return GscTestNativeFrameError(error,cap,"map trigger wave lost its frame");
  }
  if(!GscVehicleFrames(now,GscVehicleSessionCurrent,&c,GscVehicleSessionNote,&c))
   return GscTestNativeFrameError(error,cap,"vehicle frame or firstthink refused");
  if(!GscTurretFactoryFrames(now,GscVehicleSessionCurrent,&c))
   return GscTestNativeFrameError(error,cap,"turret factory frame refused");
 }
 result=GscMapClockAdvance(&c,expired,error,cap);
 if(!result)return 0; /* Preserve the clock or VM diagnostic. */
 if(result==2)return 2;
 if(result==C1MC_COMPLETE)
  return GscProfilePhase53(c.session,c.id,c.generation,1,NULL,error,cap,GSC53_EXCLUSIVE);
 return GscProfilePhase53(c.session,c.id,c.generation,0,NULL,error,cap,GSC53_CURRENT)&&
  GscPlaybackFrame(&playback,c.generation,NULL,error,cap)==1&&
  GscProfilePhase53(c.session,c.id,c.generation,1,NULL,error,cap,GSC53_EXCLUSIVE);
}
enum { NATIVE_BEGIN,NATIVE_TRIGGERS,NATIVE_GOALS,NATIVE_RIG,NATIVE_JUMPER_BEGIN,NATIVE_MOODY_BEGIN,
       NATIVE_COURSE,NATIVE_MOODY_END,NATIVE_JUMPER_END,NATIVE_CURRENT,NATIVE_EXCLUSIVE };
#include "../g_cod1_actor_read_phase.h"
#include "../cod1_gsc/gsc_map_ordinary_source.h"
extern int G_Cod1ActorMapPredictionRead(const GscEntityRef*,const C1MCRequest*,
 C1MCPrepared*,uint64_t*,uint64_t*);
extern int64_t MapSessionPrediction(GscSession*,uint64_t,uint64_t,GscEntityClock,
 const GscActorMethodRequest*,int(*)(void*),void*,uint64_t,uint64_t,uint64_t,uint64_t);
/* A gait, pain or death note can resume the retained MAIN inside its own
 * STEP. Never treat another prepared row as that interrupt. */
extern int MapSessionPoseWrite(const void*,uint64_t,int,const GscEntityRef*,
 const GscStringCastValue*,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,int,uint64_t,int);
/* ClientBegin can publish an initial snapshot before the first
 * animation tick. The server clock can already include earlier maps. */
int G_Cod1GscMapInitialTick(void){
 GscSessionTiming t;
 return gscTestSession&&gscTestId&&gscTestMapEpoch&&gscTestMapEpoch==G_Cod1EntityMapEpoch()&&
     !gscTestCompleted&&!gscTestStopRequested&&gsc_session_timing(gscTestSession,&t)&&
     t.session_id==gscTestId&&t.state==GSC_SESSION_RUNNING&&!t.busy&&!t.has_error&&
     t.origin_host_ms==level.time&&t.last_host_ms==level.time&&!t.logical_ms;
}
int G_Cod1GscMapTriggerPhase(const cod1ActorReadPhase_t*);
/* A queued trigger runs the current VM before PREPARE. Only that wave
 * can finish an interrupted gait on a still-closed previous pose while
 * no clock row exists yet. The caller has already checked the live
 * tree and pending death. MapSessionPoseWrite still checks MAIN. */
static int GscMapTriggerPoseFrame(uint64_t frame){
 const C1MCCursor*w=&gscFrameCursor.mapClock;
 const C1MCBinding*b=&gscMapClockBinding;
 const C1MCResources resources=G_Cod1ActorMapClockResources();
 const GscMapExecutionCertificate map={G_Cod1EntityMapEpoch(),GscCampaignProgramCurrent};
 cod1ActorReadPhase_t p;
 return frame&&!gscMapClockCall&&!gscMapClockBucket&&!w->q.stage&&!w->q.generation&&
     !w->next&&!w->count&&!w->controller&&b->bank.epoch==gscVehicleBankEpoch&&
     b->bank.program==b->key.program&&!memcmp(&resources,&b->resources,sizeof(resources))&&
     GscMapReceiverScope(&b->bank,map)&&G_Cod1GscActorReadPhase(&p)&&
     G_Cod1GscMapTriggerPhase(&p)&&p.generation==frame&&p.epoch==b->bank.epoch&&
     p.session==gscTestId&&p.instance==gscTestSession&&p.now==level.time&&
     p.previousTime==level.previousTime&&p.gameFrame==level.framenum;
}
int G_Cod1GscMapPoseStore(const cod1ActorLease_t*l,uint64_t identity,const GscEntityRef*entity,
 const GscStringCastValue*value,uint64_t runtime,uint64_t catalog,uint64_t selection,
 uint64_t frame,int source,uint64_t selected,int partial){
 const C1MCBinding*b=&gscMapClockBinding;
 /* The retained death MAIN can also wake between two other actors'
  * notes. A closed actor row does not imply a drained map clock. */
 const int death=source==GSC_MAP_DEATH;
 /* A final stance note can wake during STEP or after the last row
  * has drained. In the latter case the completed set must be unique. */
 const int gait=source>=1&&source<=3;
 const int complete=(death||gait||source==GSC_MAP_PAIN||source==GSC_MAP_COMBAT)&&!partial&&!gscMapClockBucket&&
     gscFrameCursor.mapClock.next==gscFrameCursor.mapClock.count;
 /* Combat delegates the stance change to a member of its selected
  * MAIN family. Retain the same family check used on a closed prefix. */
 const int rootOnly=death||(complete&&(gait||source==GSC_MAP_PAIN))||(partial&&source!=GSC_MAP_COMBAT);
 GscSessionTiming t;
 if(!l||!identity||!entity||!value||!runtime||!catalog||!G_Cod1ScriptFrameEntered()||
    !gscVehicleFramesSelected||g_gametype.integer!=GT_SINGLE_PLAYER||
    gscTestMapEpoch!=b->bank.epoch||gscFrameCursor.nativeStage!=NATIVE_BEGIN||
    b->key.runtime!=runtime||b->key.catalog!=catalog||
    (partial==2?(!gait||!selected||selected>=frame||frame-selected!=1||
                 (GscActorMethodFrame()?!GscMapUpcomingPoseRow(l,identity,frame):
                                          !GscMapTriggerPoseFrame(frame))):
     frame!=GscActorMethodFrame()||(partial?(partial!=1||((source<1||source>3)&&source!=GSC_MAP_PAIN&&
              source!=GSC_MAP_DEATH&&source!=GSC_MAP_COMBAT&&source!=GSC_MAP_REACQUIRE)||
              !GscMapCurrentPoseRow(l,identity,frame)):
              !GscMapSteppedActor(l,identity,frame,complete,death)))||memcmp(entity,&l->entity,sizeof(*entity))||
    !gsc_session_timing(gscTestSession,&t)||t.session_id!=gscTestId||!t.busy||t.has_error||
    t.state!=GSC_SESSION_RUNNING||t.last_host_ms!=level.time||t.origin_host_ms<0||
    level.time-t.origin_host_ms!=t.logical_ms)return 0;
 return MapSessionPoseWrite(gscTestSession,gscTestId,t.logical_ms,entity,value,runtime,
    catalog,l->serial,selection,frame,source,selected,rootOnly);
}
/* The ordinary map has its own cursor. Check the physical row independently
 * of the task. An open clock still needs the in-progress STEP bucket. */
static int GscMapPredictionFrame(const GscEntityRef*entity,uint64_t runtime,
 uint64_t generation,cod1ActorReadPhase_t*out){
 const C1MCCursor*w=&gscFrameCursor.mapClock;
 const C1MCRequest*q=&w->q;
 const C1MCBinding*b=&gscMapClockBinding;
 GscMapExecutionCertificate map={G_Cod1EntityMapEpoch(),GscCampaignProgramCurrent};
 C1MCResources resources=G_Cod1ActorMapClockResources();
 C1MCPrepared row={0};
 cod1ActorReadPhase_t p;
 unsigned i;
 memset(&p,0,sizeof(p));
 if(!out||!entity||!runtime||!generation||!G_Cod1ScriptFrameEntered()||
    !gscVehicleFramesSelected||gscTestCompleted||level.restarted||level.spawning||
    g_gametype.integer!=GT_SINGLE_PLAYER||gscTestMapEpoch!=map.receipt||
    generation!=GscActorMethodFrame()||
    gscFrameCursor.sessionId!=b->bank.id||gscFrameCursor.nativeStage!=NATIVE_BEGIN||
    !GscMapReceiverScope(&b->bank,map)||b->bank.epoch!=gscVehicleBankEpoch||
    b->key.runtime!=runtime||b->bank.program!=b->key.program||
    memcmp(b,&q->binding,sizeof(*b))||memcmp(&resources,&b->resources,sizeof(resources))||
    level.time!=q->now||level.previousTime!=q->previous||level.framenum!=q->gameFrame||
    !w->count||w->count>C1MC_CAPACITY||w->next>w->count||
    !G_Cod1ActorMapPredictionRead(entity,q,&row,&p.selection,&p.selectedFrame))return 0;
 if(gscFrameCursor.stage==GSC_FRAME_ACTORS){
  if(p.selectedFrame!=generation||!GscMapControllerRow(&b->bank,entity,
     level.time,generation,&row.lease,row.identity))return 0;
 }else{
  if(gscFrameCursor.stage!=GSC_FRAME_NATIVE||p.selectedFrame>=generation||
     (q->stage?(q->stage!=C1MC_STEP||gscMapClockBucket!=w||w->next==w->count):
               (w->next!=w->count||gscMapClockBucket!=NULL)))return 0;
  for(i=0;i<w->count;i++){
   const C1MCPrepared*r=w->owners+i;
   if(!r->body&&row.identity==r->identity&&!memcmp(&r->lease,&row.lease,sizeof(row.lease)))break;
  }
  if(i==w->count)return 0;
 }
 p.instance=gscTestSession;p.session=gscTestId;p.epoch=gscTestMapEpoch;p.generation=generation;
 p.now=level.time;p.previousTime=level.previousTime;p.gameFrame=level.framenum;
 p.nativeStage=NATIVE_EXCLUSIVE+gscFrameCursor.stage;
 p.actorSerial=row.lease.serial;p.treeIdentity=row.identity;
 *out=p;
 return 1;
}
static int GscMapPredictionPhase(uint64_t runtime,uint64_t generation,cod1ActorReadPhase_t*out){
 const GscActorMethodGameCall*c=gscPredictionCall;
 const C1MCBinding*b=&gscMapClockBinding;
 cod1ActorReadPhase_t p;
 if(!out||!c||!c->request||!GscActorMethodGameScope(c)||runtime!=c->request->runtime_identity||
    c->request->now_ms!=level.time||!GscMapPredictionFrame(&c->request->entity,runtime,generation,&p))return 0;
 p.origin=MapSessionPrediction(c->session,c->session_id,b->bank.early,b->key,c->request,
    c->current,c->context,p.actorSerial,p.selection,generation,p.selectedFrame);
 if(p.origin<0||p.origin>level.time)return 0;
 p.logical=(int)(p.now-p.origin);
 *out=p;
 return 1;
}
/* A separate animation invocation can reuse the physical snapshot only.
 * MapSessionPathCommand supplies its own instruction and MAIN proofs. */
int G_Cod1GscMapPredictionEdit(const GscActorAnimationRequest*q,const cod1ActorReadPhase_t*saved){
 cod1ActorReadPhase_t p;
 GscSessionTiming t;
 if(!q||!saved||gscPredictionCall||q->now_ms!=level.time||
    q->catalog_identity!=gscMapClockBinding.key.catalog||
    !GscMapPredictionFrame(&q->entity,q->runtime_identity,saved->generation,&p)||
    !gsc_session_timing(gscTestSession,&t)||t.session_id!=p.session||!t.busy||t.has_error||
    t.state!=GSC_SESSION_RUNNING||t.last_host_ms!=p.now||t.origin_host_ms<0||
    p.now-t.origin_host_ms!=t.logical_ms)return 0;
 p.origin=t.origin_host_ms;p.logical=t.logical_ms;
 return !memcmp(saved,&p,sizeof(p));
}
/* Reserve operations require a running task in the matching physical slice.
 * A suspended cursor alone cannot qualify. This receipt is not a VM permit. */
int G_Cod1GscReservePhase(uint64_t runtime,uint64_t generation,cod1ActorReadPhase_t *out) {
    cod1ActorReadPhase_t p;
    if(gscVehicleFramesSelected)return GscMapPredictionPhase(runtime,generation,out);
    if(!out || !G_Cod1ScriptFrameEntered() || !gscTestSession || !gscTestId ||
       gscTestStopRequested || gscTestCompleted || !gscTestMapEpoch ||
       gscTestMapEpoch!=G_Cod1EntityMapEpoch() || gscFrameCursor.stage!=GSC_FRAME_NATIVE ||
       gscFrameCursor.sessionId!=gscTestId || gscFrameCursor.generation!=generation ||
       gscFrameCursor.nativeStage<NATIVE_TRIGGERS || gscFrameCursor.nativeStage>NATIVE_EXCLUSIVE)return 0;
    memset(&p,0,sizeof(p));
    p.origin=gsc_session_actor_frame_origin(gscTestSession,gscTestId,runtime,generation,level.time);
    if(p.origin<0)return 0;
    p.instance=gscTestSession; p.session=gscTestId; p.epoch=gscTestMapEpoch; p.generation=generation;
    p.now=level.time; p.previousTime=level.previousTime; p.gameFrame=level.framenum;
    p.logical=(int)(level.time-p.origin); p.nativeStage=gscFrameCursor.nativeStage;
    *out=p;
    return 1;
}
/* Unlike a VM invocation, the linked driver's locational trace runs
 * between the trigger bucket and the first map STEP. Its Session must
 * be idle in this open frame. This is a read of the last closed tree
 * and cannot authorize a trigger, animation command or clock step. */
static int GscVehicleAimReadPhase(cod1ActorReadPhase_t*out){
 GscVehicleDriveLease*d=gscVehicleAimTrace;
 GscVehicleMethodLease*l;
 GscVehicleSessionFrame*c;
 GscSessionTiming s;
 cod1ActorReadPhase_t p={0};
 if(!out||!d||!(l=d->frame)||l->current!=GscVehicleSessionCurrent||
    !(c=l->context)||!c->generation||!c->epoch||c->epoch!=gscTestMapEpoch||
    c->epoch!=gscVehicleBankEpoch||l->epoch!=c->epoch||l->time!=c->now||
    !l->expected.driver.epoch||l->expected.mode!=2||l->expected.driverBlocked||
    !l->expected.weaponItem||l->expected.firstThink||!l->expected.record.targetActive||
    d->sample.health<=0||gscMapTriggerBucket||gscMapClockBucket||
    gscFrameCursor.stage!=GSC_FRAME_NATIVE||gscFrameCursor.sessionId!=c->id||
    gscFrameCursor.nativeStage!=NATIVE_BEGIN||gscFrameCursor.mapClock.q.stage||
    gscFrameCursor.generation||!G_Cod1ScriptFrameEntered()||
    !GscVehicleDriveCurrent(d)||!gsc_session_timing(c->session,&s)||
    s.busy||s.session_id!=c->id||s.last_host_ms!=level.time)return 0;
 p.instance=c->session;p.epoch=c->epoch;p.session=c->id;p.generation=c->generation;
 p.origin=s.origin_host_ms;p.now=c->now;p.previousTime=level.previousTime;
 p.gameFrame=level.framenum;p.logical=s.logical_ms;
 p.nativeStage=NATIVE_EXCLUSIVE+GSC_FRAME_ACTORS+1;
 *out=p;
 return 1;
}
int G_Cod1GscActorReadPhase(cod1ActorReadPhase_t*out){
 GscSessionTiming s;GscR237FrameView v;cod1ActorReadPhase_t p;uint64_t epoch;
 uint64_t generation=gscFrameCursor.generation;
 int stage=gscFrameCursor.nativeStage;
 if(gscVehicleAimTrace)return GscVehicleAimReadPhase(out);
 /* The map runs stage 1 before the Actor cursor is initialized. Its
  * current VM may sample the preceding completed pose without advancing
  * it. Keep the reservation cursor and the active clock untouched. */
 if(gscMapTriggerBucket){
  GscTriggerContext*c=gscMapTriggerBucket;
  if(!c->map||!GscTestTriggerCurrent(c)||!gscTriggerQueue.draining||
     c->generation!=gscTriggerQueue.frame||gscTriggerQueue.phase!=2||
     gscFrameCursor.mapClock.q.stage||generation||stage!=NATIVE_BEGIN)return 0;
  generation=c->generation;
  stage=NATIVE_TRIGGERS;
 }
 if(!out||!gscTestSession||!gscTestId||gscTestStopRequested||gscTestCompleted||level.spawning||level.restarted||
     gscFrameCursor.stage!=GSC_FRAME_NATIVE||stage<NATIVE_TRIGGERS||
     stage>NATIVE_EXCLUSIVE||
    gscFrameCursor.sessionId!=gscTestId||!generation||
    !(epoch=G_Cod1EntityMapEpoch())||!gsc_session_r237_frame_buckets_selected(gscTestSession)||
    !gsc_session_timing(gscTestSession,&s)||s.session_id!=gscTestId||s.state!=GSC_SESSION_RUNNING||
    !s.busy||s.has_error||s.origin_host_ms<0||s.last_host_ms!=level.time||
    (int64_t)level.time-s.origin_host_ms!=s.logical_ms||
    !gsc_session_r237_frame_view(gscTestSession,gscTestId,&v)||!v.frame_open||
    v.frame_generation!=generation||v.host_now_ms!=s.logical_ms)return 0;
 memset(&p,0,sizeof(p));p.instance=gscTestSession;p.epoch=epoch;p.session=gscTestId;p.generation=v.frame_generation;p.origin=s.origin_host_ms;
  /* A VM bucket may run between partial actor steps or in the later phases.
   * This receipt seals that invocation context, not any actor's readiness.
   * Row consumers still authenticate their own clock/notify/resource owner. */
  p.now=level.time;p.previousTime=level.previousTime;p.gameFrame=level.framenum;p.logical=s.logical_ms;p.nativeStage=stage;
 *out=p;return 1;
}
/* Only a live stage-1 VM wave can write a face blend on the preceding
 * pose. A read receipt from a later bucket cannot be promoted. */
int G_Cod1GscMapTriggerPhase(const cod1ActorReadPhase_t*phase){
 return phase&&gscMapTriggerBucket&&phase->nativeStage==NATIVE_TRIGGERS&&
    phase->generation==gscMapTriggerBucket->generation&&
    phase->instance==gscMapTriggerBucket->session&&phase->session==gscMapTriggerBucket->id&&
    phase->epoch==gscMapTriggerBucket->epoch&&phase->now==gscMapTriggerBucket->now;
}
static int GscTestNativeFrameAdvance(int now,int*advanced,int (*expired)(void),char*error,size_t cap){
 GscSessionTiming s;GscR237FrameView view;int decision,result;
 if(!advanced)return 0;*advanced=1;
 if(gscFrameCursor.nativeStage==NATIVE_BEGIN){
  if(gscVehicleFramesSelected)return GscVehicleSessionAdvance(now,advanced,expired,error,cap);
  if(!gsc_session_r237_frame_buckets_selected(gscTestSession)){
   if(gscTestTurret.nativeThreads)return GscTestNativeFrameError(error,cap,"native thread selection lost frame capability");
   return gsc_session_advance(gscTestSession,gscTestId,(int64_t)now,error,cap);
  }
  if(!gscTestTurret.nativeThreads||G_Cod1GscFeature47(C1CP47_F_NATIVE_THREADS)!=1||
     !GscTestEarlyCurrent()||gscTestStopRequested||level.restarted||
     !gsc_session_timing(gscTestSession,&s)||s.session_id!=gscTestId||s.busy||s.has_error||
     !gsc_session_r237_frame_view(gscTestSession,gscTestId,&view)||view.frame_open||s.origin_host_ms<0||
     s.last_host_ms<s.origin_host_ms||now<s.last_host_ms)
   return GscTestNativeFrameError(error,cap,"native thread/frame owner or monotonic host clock retired");
  decision=C1NativeThreadFrameDecision(s.origin_host_ms,s.last_host_ms,s.logical_ms,view.host_now_ms,view.frame_open,now);
  if(decision==C1_NATIVE_FRAME_REFUSE)
   return GscTestNativeFrameError(error,cap,"native thread/frame physical and logical clocks differ");
  /* This helper skips duplicate VM phases and subsequent Actor/turret work.
   * Earlier committed event producers retain the caller delivery order. */
  if(decision==C1_NATIVE_FRAME_SAME){*advanced=0;return 1;}
  if(!gsc_session_r237_frame_begin(gscTestSession,gscTestId,now,&gscFrameCursor.generation,error,cap))return 0;
  gscFrameCursor.nativeStage=GscTestTriggerQueueSelected()?NATIVE_TRIGGERS:NATIVE_GOALS;
 }
 for(;;){
  uint64_t generation=gscFrameCursor.generation;
  const int stageAtStart=gscFrameCursor.nativeStage;
  c1fp35Token profilePart=C1FP35_Begin(now);
  switch(gscFrameCursor.nativeStage){
   case NATIVE_TRIGGERS: result=GscTestTriggerQueueFrame(now,generation,expired,error,cap);break;
   case NATIVE_GOALS: result=!!G_Cod1TrainingStationaryGoals(now,GscTestTurretCurrent,GscTestTurretGoal,NULL);break;
   case NATIVE_RIG: result=!!TrainingRigFrame(now,TrainingRigNote);break;
   case NATIVE_JUMPER_BEGIN: result=!!TrainingJumperClock(now,generation,1,GscTestTurretCurrent,NULL);break;
   case NATIVE_MOODY_BEGIN: result=!!TrainingMoodyBeforeVm(now,generation,1);break;
   case NATIVE_COURSE:
    result=FoleyPrivateBeforeVm(now,generation,gscFrameCursor.actorClockPaused,expired);
    gscFrameCursor.actorClockPaused=result==2;
    break;
   case NATIVE_MOODY_END:
    result=TrainingMoodyEndBeforeVm(now,generation,gscFrameCursor.actorClockPaused,expired);
    gscFrameCursor.actorClockPaused=result==2;
    break;
   case NATIVE_JUMPER_END:
    result=TrainingJumperClockEndSlice(now,generation,gscFrameCursor.actorClockPaused,GscTestTurretCurrent,NULL,expired);
    gscFrameCursor.actorClockPaused=result==2;
    break;
   case NATIVE_CURRENT:
   case NATIVE_EXCLUSIVE:
    result=GscProfilePhase53(gscTestSession,gscTestId,generation,
              gscFrameCursor.nativeStage==NATIVE_EXCLUSIVE,expired,error,cap,
              gscFrameCursor.nativeStage==NATIVE_EXCLUSIVE?GSC53_EXCLUSIVE:GSC53_CURRENT);
    break;
   default:return GscTestNativeFrameError(error,cap,"invalid native frame phase");
  }
  C1FP35_End(stageAtStart==NATIVE_COURSE?C1FP35_COURSE:stageAtStart==NATIVE_CURRENT?C1FP35_VM_CURRENT:
             stageAtStart==NATIVE_EXCLUSIVE?C1FP35_VM_EXCLUSIVE:C1FP35_NATIVE_OTHER,profilePart,result);
  if(!result){G_Printf("[native frame] tick=%d failed phase=%d\n",now,gscFrameCursor.nativeStage);return 0;}
  if(result==2)return 2;
  if(stageAtStart==NATIVE_TRIGGERS){
   if(!gsc_session_timing(gscTestSession,&s)||s.session_id!=gscTestId||s.busy||s.has_error)
    return GscTestNativeFrameError(error,cap,"trigger wave retired its Session");
   /* The new early current pass can finish the last script. Close its
    * logical frame before POST; do not enter actor producers on a completed
    * Session or leave an open R237 frame behind. */
   if(s.state==GSC_SESSION_COMPLETED){
    gscFrameCursor.nativeStage=NATIVE_EXCLUSIVE;
    if(expired&&expired())return 2;
    continue;
   }
  }
  if(gscFrameCursor.nativeStage==NATIVE_EXCLUSIVE)return 1;
  ++gscFrameCursor.nativeStage;
  if(expired && expired())return 2;
 }
}
