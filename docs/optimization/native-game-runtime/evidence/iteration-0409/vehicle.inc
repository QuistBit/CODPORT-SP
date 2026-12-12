/* Borrow the committed row. Keys and topology are owned by the constructor.
 * Keep just the acknowledged revision on the row, including after detach. */
static int GscVehicleTreeCurrent(GscVehicleRow *row,const GscTreeModel *model,
    const GscEntityTreeRequest *q){
    return row && !model->script && !gscVehicleBusy && !GscVehicleDeleteInProgress() &&
        !level.spawning && !level.restarted && g_gametype.integer==GT_SINGLE_PLAYER &&
        gscVehicleBankEpoch==q->entity.epoch && q->program_identity &&
        row->program==q->program_identity && !row->deleteAttempted &&
        GscVehicleCommitted(row,&q->entity,model->key.lease) &&
        row->topology.topologySerial==model->topology &&
        row->treeRevision==model->revision && GscVehiclePrepared(row);
}
