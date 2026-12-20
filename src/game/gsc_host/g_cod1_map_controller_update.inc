extern int G_Cod1MapTouchOwned(const GscEntityRef*,uint64_t,int,
    const GscEntityRef*,int(*)(void*),void*);
extern int MapSessionControllerUpdate(GscSession*,uint64_t,uint64_t,GscMapExecutionCertificate,
 GscEntityClock,const GscActorPresenceHost*,const GscActorScriptedControllerHost*,
 const GscActorControllerRequest*,int(*)(void*),void*,int,uint64_t,
 int(*)(const GscEntityRef*,uint64_t,int,
    const GscEntityRef*,int(*)(void*),void*));
int G_Cod1MapControllerUpdate(const cod1ActorBankOwner_t*b,const GscActorScriptedControllerHost*host,
 const GscActorControllerRequest*q,int(*current)(void*),void*token,int claim,
 const cod1ActorLease_t*lease,uint64_t identity,uint64_t selection){
 GscMapExecutionCertificate map={G_Cod1EntityMapEpoch(),GscCampaignProgramCurrent};
 const C1MCRequest*frame=&gscFrameCursor.mapClock.q;
 return q&&selection&&GscMapControllerRow(b,&q->entity,q->now_ms,q->frame_generation,lease,identity)&&
    q->actor_serial==lease->serial&&!q->locomotion_source&&
    MapSessionControllerUpdate(gscTestSession,b->id,b->early,map,frame->binding.key,
        G_Cod1ActorPresenceHost(),host,q,current,token,claim,selection,G_Cod1MapTouchOwned);
}
