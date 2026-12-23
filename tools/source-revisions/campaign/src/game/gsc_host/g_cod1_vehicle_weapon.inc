/* GAME 3AAF0..3ABD5 resolves the built-in weapon via AF90, then uses
 * the ordinary 1C490 registrar. Slot zero is the unarmed result. A GAME
 * definition index must never be treated as a player inventory slot. */
static int GscVehicleWeaponReady(const GscVehicleRow*r){
 const cwDef_t *weapon;
 int item=r->weaponItem;
 if(!item)return !r->weaponRevision&&!r->weaponEpoch&&!r->weaponIncarnation&&!r->weaponHash;
 return item>0&&item<COD1_ITEM_COUNT&&r->weaponRevision&&
        r->weaponRevision==CW_RegistryRevision()&&r->weaponRevision==gscTestItem.registry_revision&&
        gscTestItem.owned&&gscTestItem.marker_ready&&!gscTestItem.failed&&
        gscTestItem.session==gscTestSession&&gscTestItem.id==gscTestId&&
        r->owner.epoch==gscTestItem.map_epoch&&r->owner.epoch==gscVehicleBankEpoch&&
        gscTestItem.epoch==r->weaponEpoch&&gscTestItem.incarnation==r->weaponIncarnation&&
        gscTestItem.registered[item]&&gscTestItem.complete[item]&&
        (weapon=CW_Get(item-1))!=NULL&&weapon->hash==r->weaponHash;
}
static int GscVehicleRegisterWeapon(GscVehicleRow*r,const GscVehicleSpawnRequest*q,
                                    char*error,size_t cap){
 GscPrecacheItemEvent event={0};
 GscVehicleRow saved;
 GscTestItemScene items;
 C1V14Definition before;
 cod1ItemDescriptor_t descriptor;
 const cwDef_t *weapon;
 unsigned index=(unsigned)r->record.definition,hash,revision;
 int def,initial=gscTestItemInitialization,now=level.time;
 if(!gscVehicleBusy||gscVehicleCancelled||r->weaponItem||index>=gscVehicleBank.count||
    gscVehicleBank.count>C1V14_DEFINITIONS||!GscVehiclePrepared(r))return 0;
 before=gscVehicleBank.definitions[index];
 if(!memchr(before.turretWeapon,0,sizeof(before.turretWeapon)))return 0;
 if(!*before.turretWeapon||!Q_stricmp(before.turretWeapon,"none"))return 1;
 def=CW_Find(before.turretWeapon);
 if(def<0){
  G_DPrintf("Couldn't find vehicle weapon \"%s\"\n",before.turretWeapon);
  return 1;
 }
 items=gscTestItem;
 revision=CW_RegistryRevision();weapon=CW_Get(def);
 if(!weapon||!revision||revision!=items.registry_revision||
    !GscTestItemIdentity(&items)||!items.marker_ready||items.failed||gscTestItemBusy||
    !CI_Resolve(before.turretWeapon,&descriptor)||descriptor.type!=1||!descriptor.dynamic||
    descriptor.weapon_index!=def||descriptor.index!=def+1||def+1>=COD1_ITEM_COUNT)return 0;
 hash=weapon->hash;saved=*r;
 if(initial){
  event.operation_id=q?q->precache_operation:gsc_session_vehicle_item(gscTestSession,gscTestId,r->program);
  if(!event.operation_id||strlen(weapon->name)>=sizeof(event.name))return 0;
  strcpy(event.name,weapon->name);
  if(!GscTestItemPublishPhase(q==NULL,items.id,q?q->now_ms:0,&event,error,cap)||
     gscTestItem.operation_id!=event.operation_id)return 0;
 }else if(!q||!gsc_session_is_running(gscTestSession,gscTestId)||!items.registered[def+1]||!items.complete[def+1]){
  GscTestError(error,cap,"vehicle turret weapon is not precached");return 0;
 }
 if(!gscVehicleBusy||gscVehicleCancelled||level.time!=now||level.restarted||level.spawning||
    gscTestItemInitialization!=initial||!GscTestItemIdentity(&items)||!GscVehiclePrepared(r)||
    memcmp(&saved,r,sizeof(saved))||gscVehicleBankEpoch!=items.map_epoch||
    index>=gscVehicleBank.count||memcmp(&before,gscVehicleBank.definitions+index,sizeof(before))||
    revision!=CW_RegistryRevision()||CW_Get(def)!=weapon||weapon->hash!=hash||
    !gscTestItem.complete[def+1]||!gscTestItem.registered[def+1])return 0;
 r->weaponItem=def+1;r->weaponRevision=revision;r->weaponHash=hash;
 r->weaponEpoch=items.epoch;r->weaponIncarnation=items.incarnation;
 return GscVehicleWeaponReady(r);
}
/* BSP vehicles have a physical allocation before the item scene opens.
 * Resolve them once the shared marker exists, before any map entry runs. */
static int GscVehicleWeaponsBegin(char*error,size_t cap){
 unsigned i;int ok=1;
 if(!gscVehicleFramesSelected)return 1;
 if(gscVehicleBusy){gscVehicleCancelled=1;return 0;}
 gscVehicleBusy=1;gscVehicleCancelled=0;
 for(i=0;i<C1V14_CAPACITY;i++){
  GscVehicleRow*r=gscVehicles+i;
  if(!r->present)continue;
  if(!r->committed||r->freeing||!r->firstThink||
     !GscVehicleRegisterWeapon(r,NULL,error,cap)){ok=0;break;}
 }
 gscVehicleBusy=0;
 if(!ok&&cap&&!error[0])GscTestError(error,cap,"placed vehicle weapon registration refused");
 return ok;
}
