/* A placed actor can be the first consumer of the unmounted bank.
 * Acquire it during map spawning, with the same owner as an earlier
 * consumer. Loading data does not grant a clock or a controller. */
static int ActorPlacedBankCurrent(uint64_t epoch,uint64_t revision,uint64_t receipt){
 return epoch&&epoch==cod1EntityEpoch&&level.spawning&&!level.restarted&&cod1EntityActive&&
  !cod1GenericOperation.busy&&!cod1GenericLookBusy&&cod1GenericLookRevision==revision&&
  (!cod1GenericLookEpoch||cod1GenericLookEpoch==epoch)&&receipt&&receipt==cod1TurretAnimationReceipt;
}
int G_Cod1ActorPlacedCurrentResourcesLoad(void){
 uint64_t epoch=cod1EntityEpoch,revision=cod1GenericLookRevision,receipt=cod1TurretAnimationReceipt;
 if(!ActorPlacedBankCurrent(epoch,revision,receipt)||!ActorGenericBuild()||
    !ActorPlacedBankCurrent(epoch,revision,receipt)||!ActorGenericLookLoad()||
    !ActorPlacedBankCurrent(epoch,revision,receipt)||cod1GenericLookEpoch!=epoch)return 0;
 if(!G_Cod1ActorFaceResourcesLoad()||!ActorPlacedBankCurrent(epoch,revision,receipt)||
    !G_Cod1ActorScriptedResourcesLoad()||!ActorPlacedBankCurrent(epoch,revision,receipt)||
    !ActorLocomotionLoad())return 0;
 if(G_Cod1GscFeature47(C1CP47_F_RIGS)==1&&
    (!G_Cod1ActorJumperScriptedResourcesLoad()||!TrainingRigPlaybackLoad()))return 0;
 return ActorPlacedBankCurrent(epoch,revision,receipt)&&ActorScriptedReady(epoch)&&
  ActorLocomotionReady(epoch)&&cod1GenericReceipt==receipt&&TurretAnimationBanks();
}
