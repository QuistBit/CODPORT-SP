GscActorLeafSelection G_Cod1GscPreparedActorLeaves(const cod1ActorBankOwner_t*b,size_t count){
 GscActorLeafSelection empty={0},out;
 GscMapExecutionCertificate map={b?b->epoch:0,GscCampaignProgramCurrent};
 if(!G_Cod1GscPreparedBankLive(b))return empty;
 out=gsc_session_prepared_actor_leaves(gscTestSession,b->id,b->program,map,count);
 return G_Cod1GscPreparedBankLive(b)&&out.program==b->program&&out.declared==count?out:empty;
}
