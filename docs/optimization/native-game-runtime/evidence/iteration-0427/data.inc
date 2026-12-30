int G_Cod1ActorPlacedMapDataCurrent(const cod1ActorBankOwner_t*b,unsigned declared){
 return b&&declared==C1GA_COUNT-1&&ActorGenericMapMatches(b)&&!level.restarted&&
  !cod1PlacedBankBusy&&!cod1GenericOperation.busy&&!cod1GenericEpoch&&!cod1GenericReceipt&&
  !cod1TurretAnimationReceipt&&cod1GenericTopology.count==C1GA_COUNT&&
  cod1LocoResources.epoch==b->epoch&&!cod1LocoResources.busy&&ActorScriptedReady(b->epoch);
}
