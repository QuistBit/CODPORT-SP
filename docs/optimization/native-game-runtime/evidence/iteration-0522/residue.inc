/* The vehicle pool can be reused as soon as the controller detaches.
 * A retained body is indexed by physical allocation, not by vehicle row. */
typedef struct {
    GscEntityRef owner;
    uint64_t serial,topology,treeRevision;
    int modelIndex,published,freeing;
} GscVehicleBodyReceipt;
static GscVehicleBodyReceipt gscVehicleBodies[MAX_GENTITIES];
static int GscVehicleNotifyOwner(const GscEntityRef*,uint64_t);
static int GscVehicleBodyMatches(const GscVehicleBodyReceipt *b,const GscEntityRef *ref){
    const gentity_t *e;
    if(!b->serial||b->freeing||!b->topology||!GscVehicleRef(ref,&b->owner)||
       !G_Cod1EntitySameAllocation(ref))return 0;
    e=g_entities+ref->slot;
    return e->classname&&!strcmp(e->classname,"script_vehicle_corpse")&&
        !e->health&&!e->takedamage&&e->s.eType==ET_GENERAL&&
        e->s.density==COD1_VEHICLE_NET_MARKER&&e->s.modelindex==b->modelIndex;
}
int G_Cod1VehicleBodyPublished(const GscEntityRef *ref){
    return ref&&ref->slot<MAX_GENTITIES&&gscVehicleBodies[ref->slot].published&&
        GscVehicleBodyMatches(gscVehicleBodies+ref->slot,ref);
}
static int GscVehicleReturnedBody(const GscEntityRef *ref,uint64_t serial){
    return serial&&G_Cod1VehicleBodyPublished(ref)&&gscVehicleBodies[ref->slot].serial==serial;
}
static int GscVehicleReleaseBody(const GscEntityRef *ref){
    GscVehicleBodyReceipt *b=gscVehicleBodies+ref->slot,expected;
    cod1DObjFree_t q,request;int status;
    if(!b->serial)return 1;
    if(b->freeing||!GscVehicleRef(ref,&b->owner))return 0;
    b->freeing=1;expected=*b;
    memset(&q,0,sizeof(q));q.version=COD1_DOBJ_VERSION;q.bytes=sizeof(q);
    q.key.epoch=ref->epoch;q.key.slot=ref->slot;q.key.generation=ref->generation;q.key.lease=b->serial;
    request=q;status=trap_Cod1DObjFree(&request);
    if(memcmp(b,&expected,sizeof(expected)))return 0;
    if(status!=COD1_DOBJ_OK||memcmp(&q,&request,sizeof(q))){b->freeing=0;return 0;}
    memset(b,0,sizeof(*b));return 1;
}
static int GscVehicleReleaseMapBodies(void){
    int i,ok=1;
    for(i=0;i<MAX_GENTITIES;i++)if(gscVehicleBodies[i].serial){
        GscEntityRef ref=gscVehicleBodies[i].owner;
        if(G_Cod1EntitySameAllocation(&ref))G_FreeEntity(g_entities+i);
        else if(!GscVehicleReleaseBody(&ref))ok=0;
        if(gscVehicleBodies[i].serial||G_Cod1EntitySameAllocation(&ref))ok=0;
    }
    return ok;
}
