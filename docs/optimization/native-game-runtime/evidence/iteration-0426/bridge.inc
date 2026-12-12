/* No stored Session pointer. Reacquire the live world before every check. */
int G_Cod1GscPreparedBankLive(const cod1ActorBankOwner_t*b){
 return b&&b->id&&b->program&&b->early&&b->epoch&&gscTestSession&&gscVehicleFramesSelected&&
  !gscTestPreparingEarly&&!gscTestStopRequested&&level.spawning&&!level.restarted&&
  gscTestId==b->id&&gscTestEarlyProgram.id==b->id&&gscTestEarlyProgram.receipt==b->early&&
  gscTestEarlyProgram.epoch==b->epoch&&!gscTestEarlyProgram.cancelled&&GscTestEarlyPending()&&
  gsc_session_prepared_program_identity(gscTestSession,b->id)==b->program;
}
int G_Cod1GscPreparedBankCurrent(const cod1ActorBankOwner_t*b,size_t count){
 GscMapExecutionCertificate map={b?b->epoch:0,GscCampaignProgramCurrent};
 return G_Cod1GscPreparedBankLive(b)&&gsc_session_prepared_actor_catalog_current(gscTestSession,
  b->id,b->program,map,count)&&G_Cod1GscPreparedBankLive(b);
}
GscAnimationCatalogEntry*G_Cod1GscPreparedBankCopy(const cod1ActorBankOwner_t*b,size_t count){
 GscMapExecutionCertificate map={b?b->epoch:0,GscCampaignProgramCurrent};
 GscAnimationCatalogEntry*rows;
 if(!G_Cod1GscPreparedBankLive(b))return NULL;
 rows=gsc_session_copy_prepared_actor_catalog(gscTestSession,b->id,b->program,map,count);
 if(rows&&!G_Cod1GscPreparedBankLive(b)){gsc_session_free_actor_catalog_copy(rows);return NULL;}
 return rows;
}
static int GscLoadPlacedBanks(void){
 cod1ActorBankOwner_t b;
 if(!gscVehicleFramesSelected)return G_Cod1ActorPlacedCurrentResourcesLoad();
 b.epoch=gscTestEarlyProgram.epoch;b.early=gscTestEarlyProgram.receipt;b.id=gscTestId;
 b.program=G_Cod1GscTestEarlyProgramIdentity(b.epoch,b.early);
 return G_Cod1GscPreparedBankLive(&b)&&G_Cod1ActorPlacedMapResourcesLoad(&b)&&G_Cod1GscPreparedBankLive(&b);
}
