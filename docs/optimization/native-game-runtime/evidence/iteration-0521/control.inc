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
