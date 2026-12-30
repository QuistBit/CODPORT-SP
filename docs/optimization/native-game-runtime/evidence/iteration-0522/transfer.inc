static int GscVehicleNotifyOwner(const GscEntityRef *q,uint64_t serial){
    const GscVehicleDeleteLease *l=&gscVehicleDelete;
    return l->active&&l->notifying&&l->detached.serial==serial&&
        GscVehicleRef(q,&l->refs[0])&&GscVehicleDeleteScope()&&
        GscVehicleBodyMatches(&l->detached,q);
}
int G_Cod1VehicleHandoffCurrent(const GscEntityRef *q){
    const GscVehicleDeleteLease *l=&gscVehicleDelete;
    return q&&l->active&&l->handoff&&!l->notifying&&l->detached.serial&&
        GscVehicleRef(q,&l->refs[0])&&GscVehicleDeleteScope()&&GscVehicleBodyMatches(&l->detached,q);
}
static int GscVehicleTransfer(GscVehicleDeleteLease *l,char *error,size_t cap){
    GscVehicleRow *r=l->row;
    const GscEntityRef *ref=l->refs;
    gentity_t *e=g_entities+ref->slot;
    GscVehicleBodyReceipt *b=gscVehicleBodies+ref->slot;
    GscEntityExecutionCertificate proof;
    if(!GscVehicleDeleteCurrent()||b->serial||ref->generation==UINT32_MAX||
       !r->serial||r->program!=l->request.vehicle_program||!l->api.handoff||
       gscVehicleBankEpoch!=ref->epoch)return 0;
    /* 3E830 publishes every existing helper silently before freeing any.
     * The owner never passes through G_FreeEntity or an unlink here. */
    e->health=0;l->bodies[0].health=0;
    if(!GscVehicleDeleteHelpers(l)||!GscVehicleDeleteCurrent()||b->serial)return 0;
    e->nextthink=0;e->think=NULL;e->takedamage=qfalse;
    e->s.pos.trType=TR_STATIONARY;e->s.apos.trType=TR_STATIONARY;
    e->s.loopSound=0;
    e->classname="script_vehicle_corpse";
    l->bodies[0]=*e;
    memset(b,0,sizeof(*b));b->owner=*ref;b->serial=r->serial;b->modelIndex=r->modelIndex;
    b->treeRevision=r->treeRevision;b->topology=r->topology.topologySerial;
    l->detached=*b;
    memset(r,0,sizeof(*r));l->expected=*r;
    if(!GscVehicleDeleteCurrent())return 0;
    l->notifying=1;
    if(l->api.notify_death(l->api.context,error,cap)!=1)return 0;
    l->notifying=0;
    if(!GscVehicleDeleteCurrent())return 0;
    l->handoff=1;
    if(!G_Cod1VehicleEntityHandoff(ref))return 0;
    l->handoff=0;b->published=1;l->detached=*b;
    memset(&proof,0,sizeof(proof));proof.owner=*ref;proof.serial=b->serial;proof.current=GscVehicleReturnedBody;
    return GscVehicleDeleteCurrent()&&l->api.handoff(l->api.context,&proof)==1&&
        GscVehicleDeleteCurrent()&&GscVehicleReturnedBody(ref,b->serial);
}
