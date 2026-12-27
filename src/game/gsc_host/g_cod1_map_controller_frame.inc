/* The last eligible actor is the last one actually prepared for this
 * frame. Actors created by a subsequent callback start on a later tick.
 * Yield only between complete controller calls. */
static int GscMapControllerFrameCurrent(const C1MCCursor*c){
 const C1MCRequest*q=&c->q;
 const cod1ActorBankOwner_t*b=&q->binding.bank;
 GscMapExecutionCertificate map={G_Cod1EntityMapEpoch(),GscCampaignProgramCurrent};
 C1MCResources resources=G_Cod1ActorMapClockResources();
 GscR237FrameView v;
 return c==&gscFrameCursor.mapClock&&!q->stage&&q->generation&&c->count<=C1MC_CAPACITY&&
   c->next==c->count&&c->controller<=c->count&&gscFrameCursor.sessionId==b->id&&
   (gscFrameCursor.stage==GSC_FRAME_POST||gscFrameCursor.stage==GSC_FRAME_ACTORS)&&
   !level.spawning&&!level.restarted&&!gscTestCompleted&&q->gameFrame==level.framenum&&
   q->now==level.time&&q->previous==level.previousTime&&b->epoch==gscVehicleBankEpoch&&
   !memcmp(&q->binding,&gscMapClockBinding,sizeof(q->binding))&&
   !memcmp(&resources,&q->binding.resources,sizeof(resources))&&GscMapReceiverScope(b,map)&&
   gsc_session_r237_frame_view(gscTestSession,b->id,&v)&&!v.frame_open&&v.frame_generation==q->generation;
}
extern int G_Cod1MapActorRoute(GscSession*,uint64_t,const C1MCRequest*,const C1MCPrepared*,
 const GscActorControllerPrefixRun*,char*,size_t);
extern int G_Cod1MapActorPublish(const C1MCRequest*,const C1MCPrepared*,char*,size_t);
int G_Cod1GscMapPoseCurrent(const C1MCRequest*q,const C1MCPrepared*row){
 const C1MCCursor*c=&gscFrameCursor.mapClock;
 return q==&c->q&&c->controller<c->count&&c->count<=C1MC_CAPACITY&&
   row==c->owners+c->controller&&gscFrameCursor.stage==GSC_FRAME_ACTORS&&
   GscMapControllerFrameCurrent(c);
}

/* A movement retry may plan a route between the solve and publication
 * on a closed Actor visit. Bind the graph to this exact slot and frame. */
#include "../g_cod1_navigation_route.h"
int G_Cod1GscMapReplan(const C1MCRequest*q,const C1MCPrepared*row,
 const cod1ActorRouteGraphInput_t*in,const cod1ActorRouteGraphServices_t*services,
 cod1ActorRouteGraphPlan_t*out){
 return G_Cod1GscMapPoseCurrent(q,row)&&in&&in->request.now==q->now&&
     G_Cod1NodeGraphPlanActorPath(gscTestSession,gscTestId,in,services,out)&&
     G_Cod1GscMapPoseCurrent(q,row);
}

extern int G_Cod1NodeMapRecovery(GscSession*,uint64_t,int,uint64_t,const float*,C1PredictionNodes*);
int G_Cod1GscMapRecovery(const C1MCRequest*q,const C1MCPrepared*row,uint64_t graph,
 const float*center,C1PredictionNodes*out){
 return G_Cod1GscMapPoseCurrent(q,row)&&
     G_Cod1NodeMapRecovery(gscTestSession,gscTestId,q->now,graph,center,out)&&
     G_Cod1GscMapPoseCurrent(q,row);
}

/* Called after the new physics and ground entity become visible, on the
 * completed actor frame. Entity notification queues existing waiters only. */
static int GscMapActorMotionEvent(const C1MCRequest*q,const C1MCPrepared*row,const char*name,int trace){
 GscEntityRef ref;
 int awakened=0;
 char reason[192]={0};
 if(!G_Cod1GscMapPoseCurrent(q,row))return 0;
 ref=row->lease.entity;
 if(!gsc_session_notify_entity(gscTestSession,q->binding.bank.id,&ref,name,&awakened,reason,sizeof(reason))){
  G_Printf("[map motion] refused %s owner=%u tick=%d error=%s\n",name,ref.slot,q->now,reason);
  return 0;
 }
 if(g_debugMove.integer>1&&(trace||awakened))
  G_Printf("[map motion] %s owner=%u tick=%d awakened=%d\n",name,ref.slot,q->now,awakened);
 return G_Cod1GscMapPoseCurrent(q,row)&&!memcmp(&row->lease.entity,&ref,sizeof(ref));
}
int G_Cod1GscMapActorGround(const C1MCRequest*q,const C1MCPrepared*row){
 return GscMapActorMotionEvent(q,row,"groundEntChanged",1);
}
int G_Cod1GscMapBodyDeath(const C1MCRequest*q,const C1MCPrepared*row){
 return GscMapActorMotionEvent(q,row,"death",1);
}
int G_Cod1GscMapActorPain(const C1MCRequest*q,const C1MCPrepared*row){
 return GscMapActorMotionEvent(q,row,"pain",0);
}
int G_Cod1GscMapActorGoal(const C1MCRequest*q,const C1MCPrepared*row){
 return GscMapActorMotionEvent(q,row,"goal",0);
}
extern int G_Cod1MapTouchOwned(const GscEntityRef*,uint64_t,int,const GscEntityRef*,int(*)(void*),void*);
/* 11E10 queues the touch on the brush before the actor. This call runs
 * after the ordinary movement has been linked, outside a VM invocation. */
int G_Cod1GscMapPathTouch(const C1MCRequest*q,const C1MCPrepared*row,
 const GscEntityRef*brush,int(*world)(void*),void*contact){
 GscEntityRef actor,target;
 GscEventValue value={0};
 int side,awakened;
 char reason[192]={0};
 if(!brush||!world||!contact||!G_Cod1GscMapPoseCurrent(q,row))return 0;
 actor=row->lease.entity;target=*brush;
 if(actor.slot==target.slot||!target.generation||actor.epoch!=target.epoch)return 0;
 value.kind=GSC_EVENT_ENTITY;
 for(side=0;side<2;side++){
  const GscEntityRef*ref=side?&actor:&target;
  value.entity=side?target:actor;
  if(!G_Cod1MapTouchOwned(&actor,row->lease.serial,q->now,brush,world,contact)||
     world(contact)!=1||!G_Cod1GscMapPoseCurrent(q,row))return 0;
  if(!gsc_session_notify_entity_with_payload(gscTestSession,q->binding.bank.id,ref,
       "touch",&value,1,&awakened,reason,sizeof(reason))){
   G_Printf("[map contact] refused owner=%u tick=%d error=%s\n",ref->slot,q->now,reason);
   return 0;
  }
  if(g_debugMove.integer>1)
   G_Printf("[map contact] owner=%u tick=%d other=%u awakened=%d\n",ref->slot,q->now,value.entity.slot,awakened);
  if(!G_Cod1GscMapPoseCurrent(q,row)||world(contact)!=1||
     !G_Cod1MapTouchOwned(&actor,row->lease.serial,q->now,brush,world,contact)||
     memcmp(&target,brush,sizeof(target))||memcmp(&actor,&row->lease.entity,sizeof(actor)))return 0;
 }
 return 1;
}

static int GscMapControllerFrames(int now,int(*expired)(void),char*error,size_t cap){
 C1MCCursor*c=&gscFrameCursor.mapClock;
 if(gscFrameCursor.stage!=GSC_FRAME_ACTORS||c->q.now!=now||!GscMapControllerFrameCurrent(c))return 0;
 while(c->controller<c->count){
  const unsigned cursor=c->controller;
  const C1MCPrepared row=c->owners[cursor];
  int ready;
  if(row.body){
   if(!G_Cod1MapBodyPublish(&c->q,c->owners+cursor)||!GscMapControllerFrameCurrent(c)||
      c->controller!=cursor||cursor>=c->count||memcmp(&row,c->owners+cursor,sizeof(row)))return 0;
   ++c->controller;
   if(expired&&expired())return 2;
   continue;
  }
  /* The cursor advances only after the whole Think. A scripted POP
   * can resume the ordinary path below without running entry twice. */
  ready=G_Cod1MapControllerBegin(&c->q,c->owners+cursor);
  if(ready<0){
   if(error&&cap)Com_sprintf(error,cap,"actor %u not ready at %d",row.lease.entity.slot,now);
   return 0;
  }
  if(ready==1){
   GscActorControllerPrefixRun run={0};
   if(!gsc_session_r243_controller_prefix(gscTestSession,gscTestId,&row.lease.entity,row.lease.serial,
          c->q.generation,&run,error,cap)||!GscMapControllerFrameCurrent(c)||
      c->controller!=cursor||cursor>=c->count||memcmp(&row,c->owners+cursor,sizeof(row))||
      memcmp(&run.entity,&row.lease.entity,sizeof(run.entity))||run.actor_serial!=row.lease.serial||
      !run.selection_serial||!run.main_receipt||!run.task_serial||!run.main_status)return 0;
   if(g_debugMove.integer&&(run.source_changed||now%1000==0))
    G_Printf("[map think] played slot=%u tick=%d main=%llu task=%llu record=%d frontier=%d\n",row.lease.entity.slot,now,run.main_receipt,run.task_serial,run.record_present,run.frontier);
   if(!run.record_present&&(!G_Cod1MapActorRoute(gscTestSession,gscTestId,&c->q,c->owners+cursor,&run,error,cap)||
       !GscMapControllerFrameCurrent(c)||c->controller!=cursor||cursor>=c->count||
       memcmp(&row,c->owners+cursor,sizeof(row))))return 0;
  }
  if(ready==3){
   int result=G_Cod1MapActorRoute(gscTestSession,gscTestId,&c->q,c->owners+cursor,NULL,error,cap);
   if((result!=1&&result!=2)||!GscMapControllerFrameCurrent(c)||c->controller!=cursor||
      cursor>=c->count||memcmp(&row,c->owners+cursor,sizeof(row)))return 0;
   if(result==2){
    /* Native think result 2 already published the surviving body. */
    ++c->controller;
    if(expired&&expired())return 2;
    continue;
   }
  }
  if(ready){
   if(!G_Cod1MapActorPublish(&c->q,c->owners+cursor,error,cap)){
    if(error&&cap&&!error[0])Com_sprintf(error,cap,"actor %u/%u pose publication",row.lease.entity.slot,row.lease.entity.generation);
    G_Printf("[map pose] refused slot=%u tick=%d\n",row.lease.entity.slot,now);return 0;
   }
  }
  ++c->controller;
  if(ready&&expired&&expired())return 2;
 }
 return 1;
}
