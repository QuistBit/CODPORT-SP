/* Shared DObj refresh for the physical script_vehicle. Native setmodel
 * preserves the seven parts, refreshes the role and child bindings and
 * finally relinks the same entity. Editing a part omits that last link. */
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
        gscVehicleFramesSelected && !gscTestStopRequested && !level.restarted && !level.spawning &&
        g_gametype.integer==GT_SINGLE_PLAYER &&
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
static int GscVehicleRefresh(const GscEntityRef *input,const char *model,
        cod1VehiclePartEdit_t edit,void *context,int (*current)(void *),void *map,char *error,size_t size){
    GscVehiclePartsLease l={0};
    GscTreeModel previous={0},issued;
    cod1VehicleRefresh_t request={0},sent;
    cod1ScriptComposition_t *models=&request.previous.models;
    cod1ScriptModelRequest_t *q=&models->base;
    cod1VehicleRefreshResult_t result={0};
    cod1VehicleCompositionResult_t *out=&result.composition;
    const cod1DObjSummary_t *top=&out->summary;
    const char *path=NULL;
    unsigned definition,keep;
    int type,wheels;
    gentity_t *ent;
    GscVehicleRow *r;
    const char *why="vehicle composition owner changed";
    int committed=0,status=0,ok=0;
    if(gscVehicleBusy || gscVehiclePartsEditing){gscVehicleCancelled=1;return 0;}
    if(!input || !current || (!model && (!edit || !context)) || !gscTestId || !gscTestSession ||
       (size && !error) || GscVehiclePrivate(input,sizeof(*input)) || GscVehiclePrivate(error,size) ||
       C1V14_Overlap(input,sizeof(*input),error,size) ||
       !G_Cod1VehicleScriptSnapshot(input,&previous,NULL) || !(r=GscVehicleFind(input)) ||
       !r->serial || !r->program || r->record.entity!=(int)input->slot ||
       !r->primaryBones || r->primaryBones>r->topology.boneCount || r->primaryBones>=128 ||
       r->treePending || strlen(r->model)>=sizeof(q->path))return 0;
    definition=(unsigned)r->record.definition;
    if(definition>=gscVehicleBank.count || definition>=C1V14_DEFINITIONS)return 0;
    type=gscVehicleBank.definitions[definition].type;
    if(!C1V14_TagsValid(type,r->topology.boneCount,r->record.tags))return 0;
    wheels=C1V14_Wheels(type);
    request.requiredRoles=((1u<<wheels)-1u)<<C1VT14_WHEEL;
    if(r->driver.epoch)request.requiredRoles|=1u<<C1VT14_PLAYER;
    ent=g_entities+input->slot;
    keep=model?0:r->primaryBones;
    if(model){
        size_t length=strlen(model);
        if(!length || length>=sizeof(request.replacement) || ent->r.linkcount==INT_MAX ||
           GscVehiclePrivate(model,length+1) || C1V14_Overlap(model,length+1,error,size))return 0;
        memcpy(request.replacement,model,length+1);
    }
    l.row=r;l.before=*r;l.borrowed=input;l.current=current;l.map=map;
    l.parts=gscVehicleParts+(r-gscVehicles);l.saved=*l.parts;
    l.session=gscTestSession;l.id=gscTestId;l.now=level.time;l.frame=level.framenum;
    l.health=GscVehicleHealth(r);l.links=g_entities[input->slot].r.linkcount;
    gscVehicleBusy=gscVehiclePartsEditing=1;gscVehicleCancelled=0;
    if(!GscVehiclePartsCurrent(&l))goto done;
    models->parts=l.saved;
    if(model){
        int index=G_Cod1ScriptModelResolve(request.replacement,&path);
        if(!GscVehiclePartsCurrent(&l) || index<=0 || index>=MAX_MODELS ||
           !path || strcmp(request.replacement,path)){
            why="vehicle model registration refused";goto done;
        }
        request.replacementIndex=(unsigned)index;
        /* Before permitting changed indices prove the old name/index pairs
         * without sampling animation or changing any linked frame. */
        gscVehicleBusy=0;
        status=G_Cod1VehiclePartsRelink(&l.before.owner,&previous,NULL,0);
        gscVehicleBusy=1;
        if(!status){why="vehicle previous bindings refused";goto done;}
    }else if(!edit(context,&models->parts,GscVehiclePartsCurrent,&l)){
        why="vehicle attachment descriptor refused";goto done;
    }
    if(!GscVehiclePartsCurrent(&l))goto done;
    q->version=COD1_VEHICLE_REFRESH_API;q->bytes=sizeof(request);
    q->key=previous.key;q->topology=previous.topology;q->expected=previous.revision;
    q->gameTime=l.now;q->modelIndex=r->modelIndex;strcpy(q->path,r->model);
    request.previous.resultBytes=sizeof(result);sent=request;
    status=trap_Cod1DObjScriptModel(q,&out->base);
    if(status!=COD1_DOBJ_OK){why="vehicle DObj refresh refused";goto done;}
    committed=1;
    /* Do not mix the retained collision box with the new visual bounds. */
    if(!GscVehiclePartsBase(&l) || memcmp(&request,&sent,sizeof(sent)) ||
       out->base.version!=q->version || out->base.bytes!=sizeof(result) || !out->base.frame ||
       out->base.topology<=previous.topology || out->base.topology!=top->topologySerial ||
       (r->treeSpace.definition ? out->base.revision<=previous.revision :
                                  out->base.revision!=previous.revision) ||
       top->version!=COD1_DOBJ_VERSION || top->bytes!=sizeof(*top) ||
       !top->modelCount || top->modelCount>COD1_DOBJ_MODELS_MAX ||
       top->skippedCount>models->parts.count ||
       top->modelCount+top->skippedCount!=1+models->parts.count ||
       !top->boneCount || top->boneCount>=128 ||
       !result.primaryBones || result.primaryBones>top->boneCount ||
       !C1V14_TagsValid(type,top->boneCount,result.tags) ||
       (r->driver.epoch && result.tags[C1VT14_PLAYER]<0) ||
       (model ? strcmp(path,request.replacement) :
         (result.primaryBones!=r->primaryBones ||
          memcmp(&top->firstModelBounds,&r->topology.firstModelBounds,sizeof(top->firstModelBounds))))){
        why="vehicle DObj receipt changed";goto done;
    }
    /* If the primary was retained, its indices cannot have moved. A
     * formerly absent role may come from an additional model. */
    for(unsigned i=0;i<C1VT14_COUNT;i++){
        int old=r->record.tags[i];
        if(((unsigned)old<keep || (unsigned)result.tags[i]<keep) && old!=result.tags[i]){
            why="vehicle primary role changed";goto done;
        }
    }
    if(model){
        ent->s.modelindex=r->modelIndex=(int)request.replacementIndex;
        ent->model=(char*)path;
        strcpy(r->model,request.replacement);
    }
    memcpy(r->record.tags,result.tags,sizeof(result.tags));
    r->primaryBones=result.primaryBones;
    r->topology=*top;r->treeRevision=out->base.revision;
    *l.parts=models->parts;
    l.before=*r;l.saved=*l.parts;
    issued=previous;issued.topology=out->base.topology;issued.revision=out->base.revision;
    /* Relink performs only sealed, index-only reads. It takes the link
     * guard and must use the public vehicle reader. Keep edits reserved. */
    gscVehicleBusy=0;
    status=G_Cod1VehiclePartsRelink(&l.before.owner,&previous,&issued,keep);
    gscVehicleBusy=1;
    if(!status){why="vehicle part relink refused";goto done;}
    if(model){
        if(!GscVehiclePartsBase(&l) || ent->model!=path)goto done;
        trap_LinkEntity(ent);
        ++l.links;
    }
    ok=GscVehiclePartsCurrent(&l) && (!model || ent->model==path);
done:
    if(!ok && committed && GscVehicleSameRow(r,&l.before) &&
       G_Cod1EntitySameAllocation(&l.before.owner))r->broken=1;
    gscVehiclePartsEditing=gscVehicleBusy=0;
    if(!ok && size && !error[0])snprintf(error,size,"%s (%d)",why,status);
    return ok;
}

int G_Cod1VehicleChangeParts(const GscEntityRef *input,cod1VehiclePartEdit_t edit,void *context,
                             int (*current)(void *),void *map,char *error,size_t size){
    return GscVehicleRefresh(input,NULL,edit,context,current,map,error,size);
}
static int GscVehicleSetModelCurrent(void *map){
    const GscEntityRef *owner=map;
    return GscCampaignProgramCurrent(owner->epoch);
}
int G_Cod1VehicleSetModel(const GscEntityRef *input,const char *model,char *error,size_t size){
    GscEntityRef owner;
    if(!input || !model)return 0;
    owner=*input;
    return GscVehicleRefresh(input,model,NULL,NULL,GscVehicleSetModelCurrent,&owner,error,size);
}
