static int GscEntityTreeApply(const GscSession *s,const GscEntityTreeRequest *q,
    GscEntityTreeCurrent current,void *ctx){
    GscVehicleRow *row;
    GscTreeModel vehicle={0},*model;
    if(!q||q->compiled_count>32|| (!!q->compiled_count != !!q->definition_identity) ||
       !G_Cod1ScriptFrameEntered()||
       !gsc_session_entity_tree_physical(s,q,current,ctx,level.time,0))return 0;
    if(!G_Cod1EntitySameAllocation(&q->entity))return 0;
    if(g_entities[q->entity.slot].s.density==COD1_VEHICLE_NET_MARKER){
        row=GscVehicleFind(&q->entity);
        if(!row)return 0;
        vehicle.key=GscVehicleKey(row);
        vehicle.topology=row->topology.topologySerial;
        vehicle.revision=row->treeRevision;
        return GscTreeModelApply(&vehicle,row,s,q,current,ctx);
    }
    /* Acquiring a script_model can load resources, so keep its own
     * pre-acquisition callback. Vehicles already own the resident model. */
    if(current(ctx,q)!=1||!gsc_session_entity_tree_physical(s,q,current,ctx,level.time,0))return 0;
    model=G_Cod1ScriptTreeAcquire(&q->entity);
    return model && GscTreeModelApply(model,NULL,s,q,current,ctx);
}
