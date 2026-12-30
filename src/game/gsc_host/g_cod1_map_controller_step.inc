#include "../cod1_gsc/gsc_map_ordinary_source.h"
#include "g_cod1_map_controller_attachment.inc"
extern int MapSessionControllerStep(GscSession*,uint64_t,uint64_t,GscMapExecutionCertificate,
 GscEntityClock,const GscActorPresenceHost*,const GscActorScriptedControllerHost*,
 const GscActorControllerRequest*,const GscActorControllerAnimationServices*,
 int(*)(void*),void*,int,uint64_t);
C1MCRequest G_Cod1MapStepView(const cod1ActorBankOwner_t*b,const GscActorScriptedControllerHost*host,
 const GscActorControllerRequest*q,const GscActorControllerAnimationServices*api,int(*current)(void*),
 void*token,int claim,const cod1ActorLease_t*lease,uint64_t identity,uint64_t selection){
 GscMapExecutionCertificate map={G_Cod1EntityMapEpoch(),GscCampaignProgramCurrent};
 const C1MCRequest*frame=&gscFrameCursor.mapClock.q;
 C1MCRequest none={0};
 if(!q||!api||!selection||!GscMapControllerRow(b,&q->entity,q->now_ms,q->frame_generation,lease,identity)||
    q->actor_serial!=lease->serial||(q->locomotion_source&&!GscMapControllerSource(q->locomotion_source))||
    !MapSessionControllerStep(gscTestSession,b->id,b->early,map,frame->binding.key,
        G_Cod1ActorPresenceHost(),host,q,api,current,token,claim,selection))return none;
 return *frame;
}
