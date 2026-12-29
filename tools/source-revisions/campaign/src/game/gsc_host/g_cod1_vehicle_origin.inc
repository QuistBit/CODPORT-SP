/* GAME 38980 moves the entity trajectory. The path controller keeps
 * its own origin, wheel contacts and velocity until its next publication.
 * The next controller publication also moves the sound children. */
int G_Cod1VehicleOriginField(const GscEntityRef *input,const float origin[3]){
    GscEntityRef owner;
    GscTreeModel model;
    GscVehicleRow *row,before;
    const GscSession *session;
    gentity_t *entity;
    vec3_t value;
    uint64_t id;
    int i,frame,time,links,health,ok=0;
    if(gscVehicleBusy||gscVehiclePartsEditing){gscVehicleCancelled=1;return 0;}
    if(!input||!origin||!gscTestId||!gscTestSession||level.time<0||
       level.restarted||level.spawning||!G_Cod1MapEntities()||g_gametype.integer!=GT_SINGLE_PLAYER||
       GscVehiclePrivate(input,sizeof(*input))||GscVehiclePrivate(origin,sizeof(value))||
       C1V14_Overlap(input,sizeof(*input),origin,sizeof(value)))return 0;
    owner=*input;
    memcpy(value,origin,sizeof(value));
    for(i=0;i<3;i++)if(!isfinite(value[i]))return 0;
    if(!owner.slot||owner.slot>=MAX_GENTITIES||
       !G_Cod1VehicleScriptSnapshot(&owner,&model,NULL)||!(row=GscVehicleFind(&owner))||
       !row->serial||!row->program||row->treePending||row->record.entity!=(int)owner.slot||
       !GscCampaignProgramCurrent(owner.epoch))return 0;
    entity=g_entities+owner.slot;
    links=entity->r.linkcount;
    if(links<0||links==INT_MAX)return 0;
    session=gscTestSession;id=gscTestId;
    frame=level.framenum;time=level.time;health=GscVehicleHealth(row);
    gscVehicleBusy=1;gscVehicleCancelled=0;
    row->fieldOriginActive=1;
    memcpy(row->fieldOrigin,value,sizeof(value));
    before=*row;
    G_SetOrigin(entity,value);
    trap_LinkEntity(entity);
    if(gscVehicleBusy&&!gscVehicleCancelled&&!level.restarted&&!level.spawning&&
       time==level.time&&frame==level.framenum&&g_gametype.integer==GT_SINGLE_PLAYER&&
       owner.epoch==gscVehicleBankEpoch&&G_Cod1MapEntities()&&G_Cod1EntitySameAllocation(&owner)&&
       gscTestSession==session&&id==gscTestId&&GscCampaignProgramCurrent(owner.epoch)&&
       !memcmp(input,&owner,sizeof(owner))&&!memcmp(origin,value,sizeof(value))&&
       !memcmp(row,&before,sizeof(before))&&entity->r.linkcount==links+1&&
       GscVehiclePreparedAtHealth(row,health))ok=1;
    /* Linking is observable. Never restore stale memory over a new owner. */
    if(!ok&&GscVehicleSameRow(row,&before)&&G_Cod1EntitySameAllocation(&owner))row->broken=1;
    gscVehicleBusy=0;
    return ok;
}
