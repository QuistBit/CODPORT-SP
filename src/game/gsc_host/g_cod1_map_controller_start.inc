extern GscActorCatalogView MapSessionControllerStart(GscSession*,uint64_t,uint64_t,GscMapExecutionCertificate,
 GscEntityClock,const GscActorPresenceHost*,const GscActorScriptedStartHost*,
 const GscActorScriptedPrefixRequest*,int(*)(void*),void*,int,uint64_t,uint64_t,uint64_t);
GscActorCatalogView G_Cod1MapStartView(const cod1ActorBankOwner_t*b,
 const GscActorScriptedStartHost*provider,const GscActorScriptedPrefixRequest*q,int(*current)(void*),
 void*token,int claim,const cod1ActorLease_t*lease,uint64_t identity,uint64_t selection,uint64_t generation){
 GscMapExecutionCertificate map={G_Cod1EntityMapEpoch(),GscCampaignProgramCurrent};
 const C1MCRequest*frame=&gscFrameCursor.mapClock.q;
 GscActorCatalogView none={0};
 if(!q||!selection||!GscMapControllerRow(b,&q->entity,q->now_ms,generation,lease,identity))return none;
 return MapSessionControllerStart(gscTestSession,b->id,b->early,map,frame->binding.key,
    G_Cod1ActorPresenceHost(),provider,q,current,token,claim,lease->serial,selection,generation);
}
