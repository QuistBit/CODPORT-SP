
/* Item initialization includes original script execution AND placed-weapon
 * host registration after SessionStart. It is not the VM-only model window. */
static int GscItemMapStartupSame(const GscItemMapBinding*b){
 return b&&b->active&&b->initialPhase>=C1_ITEM_STARTUP_PREPARED&&b->initialPhase<=C1_ITEM_STARTUP_HOST&&
  !memcmp(b,&gscItemMapBinding,sizeof(*b))&&GscItemMapBindingMatches(&gscTestItem)&&
  gscTestBusy&&!gscTestStopRequested&&!gscTestCompleted&&!gscTestItem.failed&&!level.spawning&&!level.restarted&&
  level.time==b->startNow&&b->mapEpoch==G_Cod1EntityMapEpoch()&&gscTestSession==b->session&&gscTestId==b->id&&gscTestMapEpoch==b->mapEpoch&&
  gscMapItems.selected&&gscMapItems.ready&&!gscMapItems.constructing&&gscMapItems.session==b->session&&
  gscMapItems.id==b->id&&gscMapItems.epoch==b->mapEpoch&&b->revision==gscMapItems.registry.registryRevision&&
  b->fingerprint==gscMapItems.registry.descriptorFingerprint&&b->metadata==gscMapItems.registry.metadataFingerprint;
}
static int GscItemMapStartupState(const GscItemMapBinding*b,GscSessionSnapshot*out){
 GscSessionSnapshot view;uint64_t op=gscTestItem.operation_id,serial=weaponRegistrationGuard.serial;
 int busy=gscTestItemBusy,guard=weaponRegistrationGuard.active;
 if(!GscItemMapStartupSame(b)||!GscVehicleMapCurrent(b->mapEpoch)||!GscTestModuleReadCurrent()||
    !CAR_Current(&gscMapItems.registry)||!gsc_session_snapshot(b->session,&view)||view.session_id!=b->id||
    !view.has_runtime||view.error[0]||!GscItemMapStartupSame(b)||gscTestItem.operation_id!=op||
    gscTestItemBusy!=busy||weaponRegistrationGuard.active!=guard||weaponRegistrationGuard.serial!=serial||
    weaponRegistrationGuard.cancelled)return 0;
 *out=view;return 1;
}
static int GscItemMapStartupToken(uint64_t*out){
 if(gscTestItem.owner_kind==C1_ITEM_OWNER_LEGACY){if(gscMapItems.selected||gscItemMapBinding.active)return 0;*out=0;return 1;}
 if(!GscItemMapStartupSame(&gscItemMapBinding)||gscItemMapBinding.initialPhase!=C1_ITEM_STARTUP_PREPARED)return 0;
 *out=gscItemMapBinding.serial;return 1;
}
static int GscItemMapStartupEnterVm(uint64_t token){
 GscItemMapBinding b=gscItemMapBinding;GscSessionSnapshot s;
 if(!token)return gscTestItem.owner_kind==C1_ITEM_OWNER_LEGACY&&!gscMapItems.selected&&!gscItemMapBinding.active;
 if(gscTestItem.owner_kind!=C1_ITEM_OWNER_MAP||gscTestItem.owner_serial!=token||b.serial!=token)return 0;
 if(b.initialPhase!=C1_ITEM_STARTUP_PREPARED||!GscItemMapStartupState(&b,&s)||
    s.state!=GSC_SESSION_PREPARED||s.busy||s.active_threads)return 0;
 gscItemMapBinding.initialPhase=C1_ITEM_STARTUP_VM;return 1;
}
static int GscItemMapStartupHost(uint64_t token){
 GscItemMapBinding b=gscItemMapBinding;GscSessionSnapshot s;
 if(!token)return gscTestItem.owner_kind==C1_ITEM_OWNER_LEGACY&&!gscMapItems.selected&&!gscItemMapBinding.active;
 if(gscTestItem.owner_kind!=C1_ITEM_OWNER_MAP||gscTestItem.owner_serial!=token||b.serial!=token)return 0;
 if(b.initialPhase!=C1_ITEM_STARTUP_VM||!GscItemMapStartupState(&b,&s)||s.busy||
    (s.state!=GSC_SESSION_RUNNING&&s.state!=GSC_SESSION_COMPLETED)||
    s.origin_host_ms!=b.startNow||s.last_host_ms!=b.startNow||s.logical_ms)return 0;
 gscItemMapBinding.initialPhase=C1_ITEM_STARTUP_HOST;return 1;
}
static int GscItemMapStartupInitial(const GscTestItemScene*l){
 GscItemMapBinding b=gscItemMapBinding;GscSessionSnapshot s;
 if(!GscItemMapBindingMatches(l)||(b.initialPhase!=C1_ITEM_STARTUP_VM&&b.initialPhase!=C1_ITEM_STARTUP_HOST)||
    !GscItemMapStartupState(&b,&s)||s.state!=GSC_SESSION_RUNNING||
    s.busy!=(b.initialPhase==C1_ITEM_STARTUP_VM)||s.origin_host_ms!=b.startNow||
    s.last_host_ms!=b.startNow||s.logical_ms)return 0;
 return GscItemMapBindingMatches(l);
}
static int GscItemMapStartupClose(uint64_t token,int completed){
 GscItemMapBinding b=gscItemMapBinding;GscSessionSnapshot s;int ok=1;
 if(!token)return gscTestItem.owner_kind==C1_ITEM_OWNER_LEGACY&&!gscMapItems.selected&&!gscItemMapBinding.active;
 if(gscTestItem.owner_kind!=C1_ITEM_OWNER_MAP||gscTestItem.owner_serial!=token||b.serial!=token)return 0;
 if(completed)ok=b.initialPhase==C1_ITEM_STARTUP_HOST&&GscItemMapStartupState(&b,&s)&&!s.busy&&
  (s.state==GSC_SESSION_RUNNING||s.state==GSC_SESSION_COMPLETED)&&s.origin_host_ms==b.startNow&&
  s.last_host_ms==b.startNow&&!s.logical_ms;
 if(gscItemMapBinding.serial!=b.serial||gscTestItem.owner_serial!=b.serial)return 0;
 gscItemMapBinding.initialPhase=C1_ITEM_STARTUP_CLOSED;return ok;
}
