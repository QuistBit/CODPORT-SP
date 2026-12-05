/* The immutable ready CAR registry is metadata. Adopt only the existing
 * initialized empty journal and its exact CS marker; never create complete bits.
 * Existing R121 profile/initial permission remains required in this stage. */
static int GscItemMapBindingCurrent(const GscTestItemScene*l,int state){
 GscItemMapBinding before=gscItemMapBinding;int now=level.time,busy=gscTestItemBusy,guard=weaponRegistrationGuard.active;
 uint64_t operation=gscTestItem.operation_id,guardSerial=weaponRegistrationGuard.serial;
 if(!GscItemMapBindingMatches(l)||(state!=GSC_SESSION_PREPARED&&state!=GSC_SESSION_RUNNING)||
    !GscMapItemOwner(state==GSC_SESSION_PREPARED)||!GscItemMapBindingMatches(l)||
    before.revision!=gscMapItems.registry.registryRevision||before.fingerprint!=gscMapItems.registry.descriptorFingerprint||
    before.metadata!=gscMapItems.registry.metadataFingerprint||
    !GscMapItemOwner(state==GSC_SESSION_PREPARED)||!CAR_Current(&gscMapItems.registry)||level.time!=now||
    memcmp(&before,&gscItemMapBinding,sizeof(before)))return 0;
 return GscItemMapBindingMatches(l)&&gscTestItem.owner_serial==l->owner_serial&&gscTestItem.owner_kind==l->owner_kind&&
  !gscTestItem.failed&&!gscTestStopRequested&&!gscTestCompleted&&!level.restarted&&!level.spawning&&
  gscTestItem.operation_id==operation&&gscTestItemBusy==busy&&weaponRegistrationGuard.active==guard&&
  weaponRegistrationGuard.serial==guardSerial&&!weaponRegistrationGuard.cancelled;
}
static int GscItemMapBindingAdopt(void){
 GscTestItemScene old=gscTestItem;GscItemMapBinding staged;int i,ok=0,now=level.time;
 if(gscItemMapBindingBusy){gscItemMapBindingCancelled=1;return 0;}
 if(gscItemMapBinding.active||gscItemMapBindingSerial==UINT64_MAX||gscTestItemBusy||weaponRegistrationGuard.active||
    old.owner_kind!=C1_ITEM_OWNER_LEGACY||old.owner_serial||!old.marker_ready||old.failed||old.operation_id||
    !gscMapItems.ready||gscMapItems.constructing||!GscMapItemOwner(1)||!GscTestItemCurrent(&old))return 0;
 for(i=0;i<COD1_ITEM_COUNT;i++)if(old.registered[i]||old.complete[i])return 0;
 gscItemMapBindingBusy=1;gscItemMapBindingCancelled=0;
 memset(&staged,0,sizeof(staged));staged.session=old.session;staged.id=old.id;staged.mapEpoch=old.map_epoch;
 staged.journalEpoch=old.epoch;staged.incarnation=old.incarnation;staged.moduleId=old.module_id;
 staged.fingerprint=old.fingerprint;staged.revision=old.registry_revision;staged.metadata=gscMapItems.registry.metadataFingerprint;
 if(!CAR_Current(&gscMapItems.registry)||staged.revision!=gscMapItems.registry.registryRevision||
    staged.fingerprint!=gscMapItems.registry.descriptorFingerprint||!GscTestItemMarker(&old,0,0)||
    !GscMapItemOwner(1)||gscMapItems.constructing||!gscMapItems.ready||
    staged.metadata!=gscMapItems.registry.metadataFingerprint||
    gscItemMapBindingCancelled||gscTestItemBusy||weaponRegistrationGuard.active||
    memcmp(&old,&gscTestItem,sizeof(old))||!GscTestItemCurrent(&old)||
    staged.revision!=gscMapItems.registry.registryRevision||staged.fingerprint!=gscMapItems.registry.descriptorFingerprint||
    !GscMapItemOwner(1)||!CAR_Current(&gscMapItems.registry))goto done;
 if(gscItemMapBindingCancelled||gscItemMapBinding.active||gscTestItemBusy||weaponRegistrationGuard.active||
    level.time!=now||gscMapItems.constructing||!gscMapItems.ready||
    staged.revision!=gscMapItems.registry.registryRevision||staged.fingerprint!=gscMapItems.registry.descriptorFingerprint||
    staged.metadata!=gscMapItems.registry.metadataFingerprint||memcmp(&old,&gscTestItem,sizeof(old)))goto done;
 /* No callback follows publication. There cannot be a valid prior public
  * registration receipt: that reader requires RUNNING, adoption PREPARED. */
 staged.serial=++gscItemMapBindingSerial;staged.active=1;gscItemMapBinding=staged;
 gscTestItem.owner_kind=C1_ITEM_OWNER_MAP;gscTestItem.owner_serial=staged.serial;ok=1;
done:gscItemMapBindingBusy=0;return ok;
}
