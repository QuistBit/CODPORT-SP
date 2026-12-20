/* GAME state methods. C47 has no wheel tags; query that real topology rather
 * than assuming that an arbitrary plane shares the resource's skeleton. */
typedef struct {
 GscVehicleMethodRequest q;const GscVehicleMethodRequest*input;
 GscVehicleRow*row,expected;cod1VehiclePathLease_t graph;
 int time,health;uint64_t epoch;int(*current)(void*);void*context;
} GscVehicleMethodLease;
static int GscVehicleMethodBase(const GscVehicleMethodLease*l){
 return gscVehicleBusy&&!gscVehicleCancelled&&level.time==l->time&&G_Cod1EntityMapEpoch()==l->epoch&&
 !level.spawning&&!level.restarted&&!memcmp(l->input,&l->q,sizeof(l->q))&&!memcmp(l->row,&l->expected,sizeof(l->expected))&&
 GscVehiclePreparedAtHealth(l->row,l->health)&&
 (l->q.kind<GSC_VEHICLE_ENGINE_ON||(l->epoch==gscVehicleBankEpoch&&l->epoch&&
  g_gametype.integer==GT_SINGLE_PLAYER&&G_Cod1MapEntities()&&
  l->row->record.entity==(int)l->q.owner.slot&&!l->row->deleteAttempted))&&(!l->graph.epoch||G_Cod1VehiclePathCurrent(&l->graph,(l->q.kind==1||l->q.kind==3)?&l->q.node:NULL));
}
static int GscVehicleMethodCurrent(GscVehicleMethodLease*l){return GscVehicleMethodBase(l)&&l->current(l->context)==1&&GscVehicleMethodBase(l);}
static int GscVehicleNoWheels(GscVehicleMethodLease*l){
 static const char*names[]={"tag_wheel_front_left","tag_wheel_front_right","tag_wheel_back_left","tag_wheel_back_right","tag_wheel_middle_left","tag_wheel_middle_right"};
 cod1DObjQuery_t q,expected;cod1DObjQueryResult_t result;unsigned i;int status;
 for(i=0;i<6;i++){
  if(!GscVehicleMethodCurrent(l))return 0;memset(&q,0,sizeof(q));memset(&result,0,sizeof(result));
  q.version=COD1_DOBJ_QUERY_VERSION;q.bytes=sizeof(q);q.key=GscVehicleKey(l->row);q.topologySerial=l->expected.topology.topologySerial;q.phase=COD1_DOBJ_QUERY_BONE;strcpy(q.tag,names[i]);expected=q;
  status=trap_Cod1DObjQuery(&q,&result);
  if(!GscVehicleMethodCurrent(l)||memcmp(&q,&expected,sizeof(q))||status!=COD1_DOBJ_OK||result.version!=COD1_DOBJ_QUERY_VERSION||result.bytes!=sizeof(result)||
   result.topologySerial!=q.topologySerial||result.modelCount!=1||result.boneCount!=l->expected.topology.boneCount||!memchr(result.model,0,sizeof(result.model))||strcmp(result.model,l->expected.model)||result.boneIndex!=-1)return 0;
 }return 1;
}
static int GscVehicleMethodPublish(GscVehicleMethodLease*l,const C1V14Record*record){
 gentity_t*e;unsigned i;int changed=0;GscVehicleRow*r=l->row;
 if(!GscVehicleMethodCurrent(l))return 0;e=g_entities+r->owner.slot;
 for(i=0;i<3;i++)if(e->r.currentOrigin[i]!=record->origin[i]||e->s.pos.trBase[i]!=record->origin[i]||e->r.currentAngles[i]!=record->angles[i]||e->s.apos.trBase[i]!=record->angles[i])changed=1;
 r->record=*record;
 if(changed){G_SetOrigin(e,r->record.origin);G_SetAngle(e,r->record.angles);e->s.pos.trType=e->s.apos.trType=TR_INTERPOLATE;}
 l->expected=*r;
 if(!changed)return GscVehicleMethodCurrent(l);
 trap_LinkEntity(e);if(!GscVehicleMethodCurrent(l))return 0;
 for(i=0;i<2;i++)if(r->children[i].epoch){
  GscEntityRef owner=r->children[i];e=g_entities+owner.slot;
  if(!GscVehicleMethodCurrent(l)||!G_Cod1EntitySameAllocation(&owner))return 0;
  G_SetOrigin(e,r->record.origin);G_SetAngle(e,r->record.angles);e->s.pos.trType=e->s.apos.trType=TR_INTERPOLATE;
  memcpy(r->childOrigin[i],r->record.origin,12);memcpy(r->childAngles[i],r->record.angles,12);r->childLinked[i]=1;l->expected=*r;
  trap_LinkEntity(e);
  if(!GscVehicleMethodCurrent(l)||!G_Cod1EntitySameAllocation(&owner)||!e->r.linked||memcmp(e->r.currentOrigin,r->record.origin,12)||memcmp(e->r.currentAngles,r->record.angles,12))return 0;
 }
 return 1;
}
/* 40540/40560 and 40580/40620/40700 write only vehicle-owned state.
 * Helper links, trajectory, pose and event publication belong to other phases.
 * No host callbacks between the last authorization and these writes. */
static int GscVehicleControl(GscVehicleMethodLease *l,char *error,size_t cap){
    const GscVehicleMethodRequest *q=&l->q;
    GscVehicleRow *r=l->row;
    C1V14Record *v=&r->record;
    int target=q->kind==GSC_VEHICLE_TARGET_ENTITY;
    int clear=q->kind==GSC_VEHICLE_TARGET_CLEAR;
    if(q->kind==GSC_VEHICLE_ENGINE_ON||q->kind==GSC_VEHICLE_ENGINE_OFF){
        v->enabled=(q->kind==GSC_VEHICLE_ENGINE_ON);
        return 1;
    }
    if(!clear&&l->health<=0){GscTestError(error,cap,"vehicle target requires positive health");return 0;}
    if(target&&(q->bad==1||!G_Cod1EntitySameAllocation(&q->target)||q->target.slot>=2047)){
        GscTestError(error,cap,"invalid vehicle target entity");return 0;
    }
    v->targetActive=!clear;
    v->targetEntity=target?(int)q->target.slot:2047;
    if(target)r->target=q->target;
    else memset(&r->target,0,sizeof(r->target));
    if(q->bad){GscTestError(error,cap,"invalid vehicle target vector");return 0;}
    if(target||clear){
        memset(v->values190,0,3*sizeof(float));
        if(target)memcpy(v->values190+3,q->point,3*sizeof(float));
        else memset(v->values190+3,0,3*sizeof(float));
    }else{
        v->values190[0]=q->point[0];v->values190[1]=q->point[1];
        memset(v->values190+3,0,3*sizeof(float));v->values190[2]=q->point[2];
    }
    return 1;
}
static int GscVehicleMethod(void*u,const GscVehicleMethodRequest*input,char*error,size_t cap,int(*current)(void*),void*context){
 GscVehicleMethodLease l;GscVehicleRow*r;C1V14Record staged;unsigned mode,count=0;int ok=0;(void)u;
 if(gscVehicleBusy){gscVehicleCancelled=1;return 0;}
 if(!input||!current||(cap&&!error)||GscVehiclePrivate(input,sizeof(*input))||GscVehiclePrivate(error,cap)||C1V14_Overlap(input,sizeof(*input),error,cap))return 0;
 memset(&l,0,sizeof(l));l.q=*input;l.input=input;l.current=current;l.context=context;l.time=level.time;l.epoch=G_Cod1EntityMapEpoch();
 r=GscVehicleFind(&l.q.owner);if(!r||!r->committed||r->freeing||r->broken||r->program!=l.q.program||l.q.kind<1||l.q.kind>GSC_VEHICLE_TARGET_CLEAR)return 0;
 if(l.q.kind>=GSC_VEHICLE_ENGINE_ON){
  if(!G_Cod1EntitySameAllocation(&l.q.owner)||!gsc_session_vehicle_claim(input,current,context))return 0;
  l.health=g_entities[l.q.owner.slot].health;
 }
 if(!GscVehiclePreparedAtHealth(r,l.health))return 0;
 l.row=r;l.expected=*r;gscVehicleBusy=1;gscVehicleCancelled=0;
 if(!GscVehicleMethodCurrent(&l))goto done;
 if(l.q.kind>=GSC_VEHICLE_ENGINE_ON){
  ok=GscVehicleControl(&l,error,cap);
  gscVehicleBusy=0;return ok;
 }
 if(l.q.kind==1||l.q.kind==3){
  if(!G_Cod1VehiclePathCopy(&l.q.node,gscVehicleGraph,GSC_VEHICLE_NODE_CAPACITY,&l.graph)||!GscVehicleMethodCurrent(&l))goto done;count=l.graph.count;
 }else if(l.q.kind==2){l.graph=r->pathLease;if(!G_Cod1VehiclePathCurrent(&l.graph,NULL)||!GscVehicleMethodCurrent(&l))goto done;count=l.graph.count;}
 if(!C1VM14_Apply(&r->record,r->mode,l.q.kind,gscVehicleGraph,count,(int)l.q.node.index,l.q.values[0],l.q.values[1],&staged,&mode))goto done;
 if(l.q.kind==1){
  if(!GscVehicleMethodPublish(&l,&staged)||!GscVehicleNoWheels(&l))goto done;
  r->pathLease=l.graph;l.expected=*r;
 }else{r->record=staged;r->mode=mode;l.expected=*r;}
 ok=GscVehicleMethodCurrent(&l);
done:
 /* A failed world callback is terminal for this exact owner. Never adopt
  * the state supplied by that callback as a new expected allocation/pose. */
 if(!ok&&GscVehicleSameRow(r,&l.expected))r->broken=1;
 gscVehicleBusy=0;if(!ok)GscTestError(error,cap,"vehicle method owner/path/topology boundary refused");return ok;
}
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
static const GscVehicleMethodHost gscVehicleMethods={NULL,GscVehicleMethod,GscVehicleReadState};
