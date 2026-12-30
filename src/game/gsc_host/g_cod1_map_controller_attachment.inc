extern int MapSessionMethod(GscSession*,uint64_t,uint64_t,GscMapExecutionCertificate,
 GscEntityClock,const GscActorPresenceHost*,const GscActorScriptedControllerHost*,
 const GscActorControllerRequest*,const GscActorControllerAnimationServices*,
 int(*)(void*),void*,int,uint64_t,const GscEntityRef*,uint32_t,const GscStringCastValue*,int);
int G_Cod1MapAttachment(const cod1ActorBankOwner_t*b,const GscActorScriptedControllerHost*host,
 const GscActorControllerRequest*q,const GscActorControllerAnimationServices*api,int(*current)(void*),
 void*token,int phase,const cod1ActorLease_t*lease,uint64_t identity,uint64_t selection,
 const GscEntityRef*ref,uint32_t method,const GscStringCastValue*args,int argc){
 GscMapExecutionCertificate map={G_Cod1EntityMapEpoch(),GscCampaignProgramCurrent};
 const C1MCRequest*frame=&gscFrameCursor.mapClock.q;
 return q&&api&&selection&&ref&&args&&
    GscMapControllerRow(b,&q->entity,q->now_ms,q->frame_generation,lease,identity)&&
    q->actor_serial==lease->serial&&(!q->locomotion_source||GscMapControllerSource(q->locomotion_source))&&
    !memcmp(&q->entity,ref,sizeof(*ref))&&
    MapSessionMethod(gscTestSession,b->id,b->early,map,frame->binding.key,
        G_Cod1ActorPresenceHost(),host,q,api,current,token,phase,selection,ref,method,args,argc);
}
