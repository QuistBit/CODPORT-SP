/* Model parts on the current physical script_vehicle. No alternate entity,
 * fake Actor certificate, script_model adoption or hull relink is involved. */
typedef struct {
    GscVehicleRow *row,before;
    cod1ScriptParts_t *parts,saved;
    const GscEntityRef *borrowed;
    const GscSession *session;
    uint64_t id;
    int now,frame,health,links;
    int (*current)(void *);
    void *map;
} GscVehiclePartsLease;
static int gscVehiclePartsEditing;

static int GscVehiclePartsBase(const GscVehiclePartsLease *l){
    const GscEntityRef *ref=&l->before.owner;
    return gscVehicleBusy && gscVehiclePartsEditing && !gscVehicleCancelled &&
        gscVehicleFramesSelected && !gscTestStopRequested &&
        gscTestSession==l->session && gscTestId==l->id && gsc_session_is_running(l->session,l->id) &&
        !GscVehicleDeleteInProgress() && G_Cod1ScriptFrameEntered() &&
        level.time==l->now && level.framenum==l->frame &&
        gscVehicleBankEpoch==ref->epoch && G_Cod1EntityMapEpoch()==ref->epoch &&
        GscVehicleRef(ref,l->borrowed) && !memcmp(l->row,&l->before,sizeof(l->before)) &&
        !memcmp(l->parts,&l->saved,sizeof(l->saved)) &&
        GscVehicleCommitted(l->row,ref,l->before.serial) &&
        GscVehiclePreparedAtHealth(l->row,l->health) &&
        g_entities[ref->slot].r.linkcount==l->links && GscVehicleSeatProof(l->row,NULL,NULL);
}
static int GscVehiclePartsCurrent(void *context){
    GscVehiclePartsLease *l=context;
    return GscVehiclePartsBase(l) && l->current(l->map)==1 && GscVehiclePartsBase(l);
}
int G_Cod1VehicleChangeParts(const GscEntityRef *input,cod1VehiclePartEdit_t edit,void *context,
                             int (*current)(void *),void *map,char *error,size_t size){
    GscVehiclePartsLease l={0};
    GscTreeModel previous={0},issued;
    cod1VehicleComposition_t request={0},sent;
    cod1ScriptModelRequest_t *q=&request.models.base;
    cod1VehicleCompositionResult_t out={0};
    const cod1DObjSummary_t *top=&out.summary;
    GscVehicleRow *r;
    const char *why="vehicle composition owner changed";
    int committed=0,status=0,ok=0;
    if(gscVehicleBusy || gscVehiclePartsEditing){gscVehicleCancelled=1;return 0;}
    if(!input || !current || !edit || !context || !gscTestId || !gscTestSession ||
       (size && !error) || GscVehiclePrivate(input,sizeof(*input)) || GscVehiclePrivate(error,size) ||
       C1V14_Overlap(input,sizeof(*input),error,size) ||
       !G_Cod1VehicleScriptSnapshot(input,&previous,NULL) || !(r=GscVehicleFind(input)) ||
       !r->serial || !r->program || r->record.entity!=(int)input->slot ||
       r->treePending || strlen(r->model)>=sizeof(q->path))return 0;

    l.row=r;l.before=*r;l.borrowed=input;l.current=current;l.map=map;
    l.parts=gscVehicleParts+(r-gscVehicles);l.saved=*l.parts;
    l.session=gscTestSession;l.id=gscTestId;l.now=level.time;l.frame=level.framenum;
    l.health=GscVehicleHealth(r);l.links=g_entities[input->slot].r.linkcount;
    gscVehicleBusy=gscVehiclePartsEditing=1;gscVehicleCancelled=0;
    if(!GscVehiclePartsCurrent(&l))goto done;
    request.models.parts=l.saved;
    if(!edit(context,&request.models.parts,GscVehiclePartsCurrent,&l)){
        why="vehicle attachment descriptor refused";goto done;
    }
    if(!GscVehiclePartsCurrent(&l))goto done;
    q->version=COD1_VEHICLE_COMPOSITION_API;q->bytes=sizeof(request);
    q->key=previous.key;q->topology=previous.topology;q->expected=previous.revision;
    q->gameTime=l.now;q->modelIndex=r->modelIndex;strcpy(q->path,r->model);
    request.resultBytes=sizeof(out);sent=request;
    status=trap_Cod1DObjScriptModel(q,&out.base);
    if(status!=COD1_DOBJ_OK){why="vehicle DObj refresh refused";goto done;}
    committed=1;
    /* Publish the returned physical receipt before the next map callback.
     * The retained first XModel gives the original hull and tag roles. */
    if(!GscVehiclePartsBase(&l) || memcmp(&request,&sent,sizeof(sent)) ||
       out.base.version!=q->version || out.base.bytes!=sizeof(out) || !out.base.frame ||
       out.base.topology<=previous.topology || out.base.topology!=top->topologySerial ||
       (r->treeSpace.definition ? out.base.revision<=previous.revision :
                                  out.base.revision!=previous.revision) ||
       top->version!=COD1_DOBJ_VERSION || top->bytes!=sizeof(*top) ||
       !top->modelCount || top->modelCount>COD1_DOBJ_MODELS_MAX ||
       top->skippedCount>request.models.parts.count ||
       top->modelCount+top->skippedCount!=1+request.models.parts.count ||
       !top->boneCount || top->boneCount>=128 ||
       memcmp(&top->firstModelBounds,&r->topology.firstModelBounds,sizeof(top->firstModelBounds))){
        why="vehicle DObj receipt changed";goto done;
    }
    r->topology=*top;r->treeRevision=out.base.revision;
    *l.parts=request.models.parts;
    l.before=*r;l.saved=*l.parts;
    issued=previous;issued.topology=out.base.topology;issued.revision=out.base.revision;
    /* Relink performs only sealed, index-only reads. It takes the link
     * guard and must use the public vehicle reader. Keep edits reserved. */
    gscVehicleBusy=0;
    ok=G_Cod1VehiclePartsRelink(&l.before.owner,&previous,&issued);
    gscVehicleBusy=1;
    if(!ok){why="vehicle part relink refused";goto done;}
    ok=GscVehiclePartsCurrent(&l);
done:
    if(!ok && committed && GscVehicleSameRow(r,&l.before) &&
       G_Cod1EntitySameAllocation(&l.before.owner))r->broken=1;
    gscVehiclePartsEditing=gscVehicleBusy=0;
    if(!ok && size && !error[0])snprintf(error,size,"%s (%d)",why,status);
    return ok;
}
