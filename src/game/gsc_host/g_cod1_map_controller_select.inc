/* Authenticate a closed, already advanced owner against the same immutable
 * map bank chosen before the first tick. This query cannot enter the VM. */
extern int MapSessionControllerSelect(GscSession*,uint64_t,uint64_t,GscMapExecutionCertificate,
 GscEntityClock,const GscActorPresenceHost*,const GscActorScriptedControllerHost*,
 GscControllerSelectWithCleanup,const GscActorControllerRequest*,int(*)(void*),void*,int);
static int GscMapControllerRow(const cod1ActorBankOwner_t*b,
 const GscEntityRef*entity,int now,uint64_t generation,const cod1ActorLease_t*lease,uint64_t identity){
 GscMapExecutionCertificate map={G_Cod1EntityMapEpoch(),GscCampaignProgramCurrent};
 const C1MCCursor*c=&gscFrameCursor.mapClock;
 const C1MCRequest*frame=&c->q;
 const C1MCPrepared*row;
 C1MCResources resources=G_Cod1ActorMapClockResources();
 if(!b||!entity||!lease||!identity||!GscMapReceiverScope(b,map)||
    gscFrameCursor.stage!=GSC_FRAME_ACTORS||gscFrameCursor.sessionId!=b->id||
    frame->stage||!frame->generation||frame->generation!=generation||
    c->next!=c->count||c->count>C1MC_CAPACITY||c->controller>=c->count||
    level.spawning||level.restarted||frame->gameFrame!=level.framenum||
    now!=level.time||frame->now!=now||frame->previous!=level.previousTime||
    memcmp(b,&frame->binding.bank,sizeof(*b))||memcmp(&gscMapClockBinding,&frame->binding,sizeof(frame->binding))||
    memcmp(&resources,&frame->binding.resources,sizeof(resources)))return 0;
 row=c->owners+c->controller;
 return !row->body&&identity==row->identity&&lease->serial&&!memcmp(&row->lease,lease,sizeof(*lease))&&
    !memcmp(entity,&lease->entity,sizeof(*entity));
}
int G_Cod1MapControllerSelection(const cod1ActorBankOwner_t*b,
 const GscActorScriptedControllerHost*provider,GscControllerSelectWithCleanup select,
 const GscActorControllerRequest*q,int(*current)(void*),void*token,int claim,
 const cod1ActorLease_t*lease,uint64_t identity){
 GscMapExecutionCertificate map={G_Cod1EntityMapEpoch(),GscCampaignProgramCurrent};
 const C1MCRequest*frame=&gscFrameCursor.mapClock.q;
 return q&&GscMapControllerRow(b,&q->entity,q->now_ms,q->frame_generation,lease,identity)&&
    q->actor_serial==lease->serial&&
    MapSessionControllerSelect(gscTestSession,b->id,b->early,map,frame->binding.key,
       G_Cod1ActorPresenceHost(),provider,select,q,current,token,claim);
}
#include "g_cod1_map_controller_start.inc"
#include "g_cod1_map_controller_step.inc"
#include "g_cod1_map_controller_update.inc"
