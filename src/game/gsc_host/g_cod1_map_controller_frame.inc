/* The last eligible actor is the last one actually prepared for this
 * frame. Actors created by a subsequent callback start on a later tick.
 * Yield only between complete controller calls. */
static int GscMapControllerFrameCurrent(const C1MCCursor*c){
 const C1MCRequest*q=&c->q;
 const cod1ActorBankOwner_t*b=&q->binding.bank;
 GscMapExecutionCertificate map={G_Cod1EntityMapEpoch(),GscCampaignProgramCurrent};
 C1MCResources resources=G_Cod1ActorMapClockResources();
 GscR237FrameView v;
 return c==&gscFrameCursor.mapClock&&!q->stage&&q->generation&&c->count<=COD1_ACTOR_CAPACITY&&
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
extern int G_Cod1MapActorPublish(const C1MCRequest*,const C1MCPrepared*);
int G_Cod1GscMapPoseCurrent(const C1MCRequest*q,const C1MCPrepared*row){
 const C1MCCursor*c=&gscFrameCursor.mapClock;
 return q==&c->q&&c->controller<c->count&&c->count<=COD1_ACTOR_CAPACITY&&
   row==c->owners+c->controller&&gscFrameCursor.stage==GSC_FRAME_ACTORS&&
   GscMapControllerFrameCurrent(c);
}

static int GscMapControllerFrames(int now,int(*expired)(void),char*error,size_t cap){
 C1MCCursor*c=&gscFrameCursor.mapClock;
 if(gscFrameCursor.stage!=GSC_FRAME_ACTORS||c->q.now!=now||!GscMapControllerFrameCurrent(c))return 0;
 while(c->controller<c->count){
  const unsigned cursor=c->controller;
  const C1MCPrepared row=c->owners[cursor];
  int ready=G_Cod1MapControllerReady(&row,now,c->q.generation);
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
   if(!G_Cod1MapActorRoute(gscTestSession,gscTestId,&c->q,c->owners+cursor,NULL,error,cap)||
      !GscMapControllerFrameCurrent(c)||c->controller!=cursor||cursor>=c->count||
      memcmp(&row,c->owners+cursor,sizeof(row)))return 0;
  }
  if(ready){
   if(!G_Cod1MapActorPublish(&c->q,c->owners+cursor)){
    G_Printf("[map pose] refused slot=%u tick=%d\n",row.lease.entity.slot,now);return 0;
   }
  }
  ++c->controller;
  if(ready&&expired&&expired())return 2;
 }
 return 1;
}
