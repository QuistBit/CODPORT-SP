/* An observation is not a controller operation. Snapshot only the queried
 * value and placement, revalidate the physical body across the last external
 * checks. Never adopt a controller or substitute a wheel for a different type. */
typedef struct {
 uint64_t serial,topology,bank;
 int definition,type,health,model,wheel;
 uint32_t raw;
} GscVehicleSample;
static int GscVehicleSampleRead(const GscVehicleRead*q,GscVehicleRow*r,GscVehicleSample*out){
 int index;
 if(!r||!gscVehicleBusy||gscVehicleCancelled||!q->program||r->program!=q->program||
    !r->serial||!GscVehicleCommitted(r,&q->owner,r->serial)||r->deleteAttempted||
    r->record.entity!=(int)q->owner.slot||q->owner.epoch!=gscVehicleBankEpoch||
    gscVehicleBankEpoch!=G_Cod1EntityMapEpoch()||level.spawning||level.restarted||
    g_gametype.integer!=GT_SINGLE_PLAYER||!G_Cod1MapEntities()||!G_Cod1EntitySameAllocation(&q->owner))return 0;
 out->health=g_entities[q->owner.slot].health;
 if(!GscVehiclePreparedAtHealth(r,out->health))return 0;
 index=r->record.definition;
 if(index<0||index>=C1V14_DEFINITIONS||(unsigned)index>=gscVehicleBank.count||
    gscVehicleBank.count>C1V14_DEFINITIONS)return 0;
 out->serial=r->serial;out->topology=r->topology.topologySerial;
 out->bank=gscVehicleBankEpoch;out->model=r->modelIndex;
 out->definition=index;out->type=gscVehicleBank.definitions[index].type;
 if(q->kind==GSC_VEHICLE_SPEED_MPH){
  memcpy(&out->raw,&r->currentSpeed,4);
  return (out->raw&0x7fffffffu)<0x7f800000u;
 }
 if(q->kind!=GSC_VEHICLE_WHEEL_SURFACE||!memchr(q->wheel,0,sizeof(q->wheel)))return 0;
 out->wheel=C1V14_WheelIndex(out->type,q->wheel);
 if(out->wheel<0)return 0;
 memcpy(&out->raw,r->record.wheelSurface+out->wheel,4);
 return 1;
}
static int GscVehicleReadState(void*u,const GscVehicleRead*q,uint64_t nonce){
 GscVehicleSample a={0},b={0};
 GscVehicleReading value={0};
 GscVehicleRow*r;
 int ok=0;
 (void)u;
 if(!q||gscVehicleBusy||!gsc_session_vehicle_read_begin(q,nonce,level.time))return 0;
 r=GscVehicleFind(&q->owner);
 gscVehicleBusy=1;gscVehicleCancelled=0;
 if(!GscVehicleSampleRead(q,r,&a)||!gsc_session_vehicle_read_check(q,nonce,level.time)||
    !GscVehicleSampleRead(q,r,&b)||memcmp(&a,&b,sizeof(a)))goto done;
 if(q->kind==GSC_VEHICLE_SPEED_MPH){
  float current;memcpy(&current,&b.raw,4);
  if(!C1V14_Mph(current,&value.speed))goto done;
 }else{
  int32_t material;memcpy(&material,&b.raw,4);
  strcpy(value.material,C1V14_WheelName(material));
 }
 ok=gsc_session_vehicle_read_publish(q,nonce,level.time,&value);
done:
 gscVehicleBusy=0;
 return ok;
}
