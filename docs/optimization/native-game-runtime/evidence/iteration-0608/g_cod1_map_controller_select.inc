/* Authenticate a closed, already advanced owner against the same immutable
 * map bank chosen before the first tick. This query cannot enter the VM. */
extern int MapSessionControllerSelect(GscSession*,uint64_t,uint64_t,GscMapExecutionCertificate,
 GscEntityClock,const GscActorPresenceHost*,const GscActorScriptedControllerHost*,
 GscControllerSelectWithCleanup,const GscActorControllerRequest*,int(*)(void*),void*,int);
int G_Cod1MapControllerSelection(const cod1ActorBankOwner_t*b,
 const GscActorScriptedControllerHost*provider,GscControllerSelectWithCleanup select,
 const GscActorControllerRequest*q,int(*current)(void*),void*token,int claim,
 const cod1ActorLease_t*lease,uint64_t identity){
 GscMapExecutionCertificate map={G_Cod1EntityMapEpoch(),GscCampaignProgramCurrent};
 const C1MCCursor*c=&gscFrameCursor.mapClock;
 const C1MCRequest*frame=&c->q;
 const C1MCPrepared*row;
 C1MCResources resources=G_Cod1ActorMapClockResources();
 if(!b||!q||!lease||!identity||!GscMapReceiverScope(b,map)||
    gscFrameCursor.stage!=GSC_FRAME_ACTORS||gscFrameCursor.sessionId!=b->id||
    frame->stage||!frame->generation||frame->generation!=q->frame_generation||
    c->next!=c->count||c->count>COD1_ACTOR_CAPACITY||c->controller>=c->count||
    level.spawning||level.restarted||frame->gameFrame!=level.framenum||
    q->now_ms!=level.time||frame->now!=q->now_ms||frame->previous!=level.previousTime||
    memcmp(b,&frame->binding.bank,sizeof(*b))||memcmp(&gscMapClockBinding,&frame->binding,sizeof(frame->binding))||
    memcmp(&resources,&frame->binding.resources,sizeof(resources)))return 0;
 row=c->owners+c->controller;
 return identity==row->identity&&q->actor_serial==lease->serial&&
    !memcmp(&row->lease,lease,sizeof(*lease))&&
    !memcmp(&q->entity,&lease->entity,sizeof(q->entity))&&
    MapSessionControllerSelect(gscTestSession,b->id,b->early,map,frame->binding.key,
       G_Cod1ActorPresenceHost(),provider,select,q,current,token,claim);
}
