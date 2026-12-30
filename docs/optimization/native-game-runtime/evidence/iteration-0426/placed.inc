/* Metadata admission only. A map resource owner cannot become a clock. */
static int ActorPlacedBankCurrent(uint64_t epoch,uint64_t revision,uint64_t receipt,const cod1ActorBankOwner_t*b){
 if(b&&(!ActorGenericMapCurrent(b)||receipt))return 0;
 return epoch&&epoch==cod1EntityEpoch&&level.spawning&&!level.restarted&&cod1EntityActive&&
  !cod1GenericOperation.busy&&!cod1GenericLookBusy&&cod1GenericLookRevision==revision&&
  (!cod1GenericLookEpoch||cod1GenericLookEpoch==epoch)&&(b||receipt)&&receipt==cod1TurretAnimationReceipt;
}
static int ActorPlacedBanks(const cod1ActorBankOwner_t*b){
 uint64_t epoch=cod1EntityEpoch,revision=cod1GenericLookRevision,receipt=cod1TurretAnimationReceipt;
 /* Warm map resources need one full map certificate. All remaining tests
  * in this branch are local and cannot dispatch to the host. */
 if(b&&cod1LocoResources.epoch){
  if(G_Cod1GscFeature47(C1CP47_F_RIGS)!=0||!ActorPlacedBankCurrent(epoch,revision,receipt,b))return 0;
  return ActorGenericMapMatches(b)&&cod1GenericTopology.count==C1GA_COUNT&&
   cod1LocoResources.epoch==epoch&&!cod1LocoResources.busy&&ActorScriptedReady(epoch)&&
   C1AUT14_Ready(&cod1GenericUnmountedBank);
 }
 if(!ActorPlacedBankCurrent(epoch,revision,receipt,b)||!ActorGenericBuildFrom(b)||
    !ActorPlacedBankCurrent(epoch,revision,receipt,b)||(b&&!ActorGenericMapMatches(b))||!ActorGenericLookLoad()||
    !ActorPlacedBankCurrent(epoch,revision,receipt,b)||cod1GenericLookEpoch!=epoch)return 0;
 if(!G_Cod1ActorFaceResourcesLoad()||!ActorPlacedBankCurrent(epoch,revision,receipt,b)||
    !G_Cod1ActorScriptedResourcesLoad()||!ActorPlacedBankCurrent(epoch,revision,receipt,b)||
    (b&&!ActorGenericMapMatches(b))||!ActorLocomotionLoad(b))return 0;
 int rigs=G_Cod1GscFeature47(C1CP47_F_RIGS);
 if(b&&rigs!=0)return 0;
 if(rigs==1&&
    (b||!G_Cod1ActorJumperScriptedResourcesLoad()||!TrainingRigPlaybackLoad()))return 0;
 return ActorPlacedBankCurrent(epoch,revision,receipt,b)&&ActorScriptedReady(epoch)&&
  (b?ActorGenericMapMatches(b)&&cod1LocoResources.epoch==epoch&&!cod1LocoResources.busy:
     ActorLocomotionReady(epoch)&&cod1GenericReceipt==receipt&&TurretAnimationBanks());
}
int G_Cod1ActorPlacedCurrentResourcesLoad(void){return ActorPlacedBanks(NULL);}
int G_Cod1ActorPlacedMapResourcesLoad(const cod1ActorBankOwner_t*b){
 cod1ActorBankOwner_t owner;
 if(!b||cod1PlacedBankBusy)return 0;
 owner=*b;cod1PlacedBankBusy=1;
 int ok=ActorPlacedBanks(&owner);
 cod1PlacedBankBusy=0;return ok;
}
