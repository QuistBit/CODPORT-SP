/* This is selected only at the existing joint map/Actor declaration site.
 * Direct start and the prefix are distinct GAME consumers. */
static int GscMapActorScriptedSelect(char*error,size_t cap){
 GscDeclarationSelectionSeal seal;
 GscDeclarationSelectionCapture(&seal);
 return gscVehicleFramesSelected&&GscDeclarationSelectionCurrent(&seal)&&
  gsc_session_select_map_scripted_pair(seal.session,G_Cod1ActorScriptedPrefixHost(),
   G_Cod1ActorDirectStartHost(),error,cap)&&GscDeclarationSelectionCurrent(&seal)&&
  gsc_session_select_map_scripted_stop(seal.session,G_Cod1ActorExplicitStopHost(),error,cap)&&
  GscDeclarationSelectionCurrent(&seal)&&gscVehicleFramesSelected;
}
static int GscMapActorBankReport(int prepared){
 GscSession*s=gscTestSession;cod1ActorBankOwner_t b;GscActorCatalogView view;
 GscMapExecutionCertificate map={G_Cod1EntityMapEpoch(),GscCampaignProgramCurrent};
 b.epoch=map.receipt;b.early=gscTestEarlyProgram.receipt;b.id=gscTestId;
 if(!s||!b.id||!b.epoch||!b.early||!gscVehicleFramesSelected||gscTestStopRequested||
    !gscTestEarlyProgram.prepared||gscTestEarlyProgram.consumed!=prepared||
    gscTestEarlyProgram.id!=b.id||gscTestEarlyProgram.epoch!=b.epoch||
    !GscCampaignProgramCurrent(b.epoch)||s!=gscTestSession||b.id!=gscTestId)return 0;
 view=gsc_session_map_actor_catalog_view(s,b.id,b.early,map,prepared);
 b.program=view.program;
 if(!view.source||!G_Cod1ActorPlacedMapDataCurrent(&b,view.declared)||
    (prepared&&(!view.instance||!view.space||!view.definition||!view.nodes)))return 0;
 G_Printf("[Actor catalog] prepared=%d epoch=%llu id=%llu early=%llu program=%llu source=%llu declared=%u runtime=%llu namespace=%llu definition=%llu nodes=%u rows=%d\n",
  prepared,b.epoch,b.id,b.early,b.program,view.source,view.declared,view.instance,view.space,
  view.definition,view.nodes,view.rows_available);
 return s==gscTestSession&&b.id==gscTestId&&!gscTestStopRequested&&
  gscTestEarlyProgram.consumed==prepared&&G_Cod1ActorPlacedMapDataCurrent(&b,view.declared);
}
