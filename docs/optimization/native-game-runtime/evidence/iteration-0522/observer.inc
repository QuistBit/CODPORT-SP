static int delivered,conversions,deletes,copies,replays,faulted;
static int exposed_at_entry;
static int physical(const GscEntityRef*r,uint64_t serial){
    return r->slot==145&&serial==81&&G_Cod1EntitySameAllocation(r);
}
static int resolve(void *u,const GscEntityRef *q,GscEntityExecutionCertificate *out,char *e,size_t cap){
    if(q->slot==144)return G_Cod1VehicleThreadRead(q,out);
    assert(q->slot==145);*out=(GscEntityExecutionCertificate){*q,81,physical};return 1;
}
static GscEntityRef owner;
static uint64_t serial;
static int observe(void*u,const GscDeleteTransactionRequest*q,const GscDeleteTransactionServices*api,char*error,size_t cap){
    const GscDeleteTransactionHost *h=GscTestLoopFxDeleteHost();
    assert(++delivered==1&&api->current(api->context));
    GscVehicleRow *r=gscVehicles;
    gentity_t *e=g_entities+144;
    assert(r->present&&r->committed&&r->owner.slot==144&&r->owner.generation==3);
    assert(GscVehiclePrepared(r)&&r->record.soundEntities[0]==(sample->mask&1?146:2047));
    assert(r->record.soundEntities[1]==(sample->mask&2?(sample->mask&1?147:146):2047));
    assert(GscVehicleRef(&q->entity,&r->owner)&&q->now_ms==0);
    serial=r->serial;owner=q->entity;
    assert(G_Cod1VehicleThreadCurrent(&owner,serial)&&exposed_id(&owner));
    if(sample->fault==11){
        assert(!q->vehicle_program&&!api->handoff);
        int rc=h->invoke(h->user,q,api,error,cap);
        assert(rc==1&&!current_id(&owner)&&!r->present&&!gscVehicleBodies[144].serial&&released==1);
        ++deletes;return rc;
    }
    assert(q->vehicle_program==r->program&&api->handoff);
    GscDeleteTransactionRequest copy=*q;GscDeleteTransactionServices services=*api;
    e->health=sample->health;
    switch(sample->fault){
        case 1:return h->invoke(h->user,&copy,api,error,cap);
        case 2:return h->invoke(h->user,q,&services,error,cap);
        case 3:return 1;
        case 7:r->topology.topologySerial=0;break;
        case 8:e->neverFree=qtrue;break;
    }
    assert(!h->invoke(h->user,&copy,api,error,cap)&&!h->invoke(h->user,q,&services,error,cap));copies+=2;
    assert(!r->deleteAttempted&&r->present&&!gscVehicleBodies[144].serial);
    int ok=h->invoke(h->user,q,api,error,cap);
    if(!ok){assert(sample->fault);return 0;}
    assert(!sample->fault&&!r->present&&!gscVehicleBusy&&!gscVehicleDelete.active);
    assert(!h->invoke(h->user,q,api,error,cap));replays++;
    assert(!released&&G_Cod1VehicleBodyPublished(&owner)&&GscVehicleReturnedBody(&owner,serial));
    assert(!G_Cod1VehicleThreadCurrent(&owner,serial)&&current_id(&owner)&&!exposed_id(&owner));
    assert(e->inuse&&e->r.linked&&e->r.contents==0x2080&&e->clipmask==0x810211&&
        e->s.pos.trType==TR_STATIONARY&&e->s.apos.trType==TR_STATIONARY&&
        e->s.modelindex==1&&!e->takedamage&&!e->health&&!strcmp(e->classname,"script_vehicle_corpse"));
    assert(!g_entities[146].inuse&&!g_entities[147].inuse);
    ++conversions;return 1;
}
int choose(GscSession*s,char*e,size_t cap){
    GscThreadEntityAuthorityHost authority={NULL,resolve};
    GscDeleteTransactionHost transactions={NULL,observe};
    return gsc_session_select_r198_entity_operations(s,G_Cod1EntityDeleteHost(),e,cap)&&
        gsc_session_select_r204_delete_transactions(s,&transactions,e,cap)&&
        gsc_session_select_r243_thread_entities(s,&authority,e,cap)&&
        gsc_session_select_vehicle_nodes(s,G_Cod1VehicleNodeHost(),e,cap)&&
        gsc_session_select_vehicle_spawn(s,&gscVehicleHost,e,cap)&&
        gsc_session_select_vehicle_methods(s,&gscVehicleMethods,e,cap);
}
static int nexts,maps,manual;
void verify(int result){
    assert(delivered==1&&!gscVehicleDelete.active&&!gscVehicleBusy);
    if(!result){
        assert(sample->fault&&!released&&gscVehicles->present&&!gscVehicleBodies[144].serial);
        if(sample->fault==4)assert(!current_id(&(GscEntityRef){77,146,3})&&g_entities[146].inuse);
        if(sample->fault==5)assert(!current_id(&owner)&&g_entities[144].inuse);
        if(sample->fault==6)assert(level.time==17051);
        if(sample->fault==9)assert(gscVehicles[0].treeRevision==91);
        faulted++;return;
    }
    int helpers=!!(sample->mask&1)+!!(sample->mask&2);
    assert(built==1+sample->held&&models==built&&linked==built+helpers);
    assert(unlinked==helpers+(sample->fault==11));
    if(sample->fault==11)return;
    GscEntityRef script={77,144,4},after;
    assert(exposed_id(&script)&&!current_id(&script)&&!exposed_id(&owner)&&current_id(&owner));
    assert(!G_Cod1VehicleThreadCurrent(&owner,serial));
    if(sample->held){
        assert(gscVehicles->committed&&gscVehicles->owner.slot==later_slot()&&gscVehicles->serial!=serial);
        assert(!released&&gscVehicleBodies[144].serial==serial);
        ++nexts;
    }
    if(sample->remote){assert(G_Cod1VehicleMapCleanup());maps++;}
    else{
        G_FreeEntity(g_entities+144);manual++;
        if(sample->held)assert(gscVehicles->present&&released==1);
        assert(G_Cod1VehicleMapCleanup());
    }
    assert(!current_id(&owner)&&!exposed_id(&owner)&&!exposed_id(&script)&&released==built);
    assert(!gscVehicles->present&&!gscVehicleBodies[144].serial&&!g_entities[144].inuse);
    G_InitGentity(g_entities+144);
    assert(G_Cod1EntityCapture(g_entities+144,&after)&&after.generation==5&&exposed_id(&after));
    assert(!current_id(&owner)&&!exposed_id(&owner)&&!exposed_id(&script)&&!current_id(&script));
}
void retirement(void){
    printf("converted=%d ordinary=%d rejected=%d copied=%d replay=%d rows=%d maps=%d manual=%d receipt=%u\n",
        conversions,deletes,faulted,copies,replays,nexts,maps,manual,(unsigned)sizeof(GscVehicleBodyReceipt));
}
