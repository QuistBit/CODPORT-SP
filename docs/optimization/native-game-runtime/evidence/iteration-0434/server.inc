/* Borrow only for immediate internal use. Validate the VM owner in GAME.
 * Before LOAD the caller must identify the exact selection, including an
 * explicitly absent tree. An existing asset binding always requires the
 * playback receipt, even with no active command or an already ready row. */
static int CDS_ResolveTag(const cod1ScriptModelRequest_t *model,
        uint64_t frame,const char *name,uint64_t definition,unsigned count,
        const cod1PlayRequest_t *q,int want,const float **row) {
    cdScriptSpace_t space;
    cdTree_t *tree;
    cdTreeSlot_t *slot;
    cdScriptPose_t *pose;
    const cod1DObjInstance_t *object;
    const cod1DObjResourceEntry_t *entry;
    sharedEntity_t *ent;
    c1DObjBonePlan_t plan;
    int index;
    if (!model || cod1DObjBuildBusy || cdPlayBusy || !frame ||
        frame!=SV_Cod1DObjFrameWorkCurrent().generation ||
        model->version!=COD1_TREE_API || model->bytes!=sizeof(*model) ||
        !model->topology || !model->expected || !model->modelIndex || model->gameTime<0 ||
        CD_ScriptEligible(model,&ent)!=COD1_DOBJ_OK) return -1;
    slot=cdTrees+model->key.slot;
    object=slot->server.model;
    tree=slot->owner;
    if (q) {
        if (definition || count || !tree ||
            q->version!=COD1_PLAYBACK_VERSION || q->bytes!=sizeof(*q) ||
            !CS_KeyEqual(&model->key,&q->key) || model->topology!=q->topology ||
            model->expected!=q->revision || model->gameTime!=q->gameTime ||
            CDPA_Find(q,&space)!=tree || !tree->assets || !tree->assets->refs ||
            tree->assets->epoch!=q->key.epoch ||
            memcmp(&tree->assets->space,&q->space,sizeof(q->space))) return -1;
    } else {
        if (slot->script!=ent || slot->scriptIndex!=(int)model->modelIndex ||
            !object || object!=cod1DObjInstances[model->key.slot] ||
            slot->server.tree!=tree || !CD_QueryResourcesValid(object)) return -1;
        if (tree) {
            if (!definition || !count || count>32 || tree->definition!=definition ||
                tree->nodes!=count || !CS_KeyEqual(&tree->key,&model->key) ||
                tree->assets || tree->playback) return -1;
        } else if (definition || count) return -1;
    }
    if (object->entity!=ent || object->topology.modelCount!=1) return -1;
    entry=cod1DObjResources+object->resources[0].slot;
    if (Q_stricmp(entry->path,model->path)) return -1;
    index=CDS_Index(&object->topology,name);
    if (index<0 || (unsigned)index>=object->topology.boneCount) return -1;
    if (want==-1) return index;
    if (want!=index || !entry->scriptBind || !row) return -1;
    pose=slot->pose;
    if (!pose) {
        pose=Z_Malloc(sizeof(*pose));
        if (!pose) return -1;
        memset(pose,0,sizeof(*pose));
        pose->topology=model->topology;
        pose->revision=model->expected;
        pose->resource=entry->identity;
        pose->single.top=&object->topology;
        pose->single.bindQ=entry->scriptBind;
        pose->single.count=pose->bank.bones=object->topology.boneCount;
        slot->pose=pose;
    }
    if (pose->topology!=model->topology || pose->revision!=model->expected ||
        pose->resource!=entry->identity ||
        pose->single.top!=&object->topology || pose->single.bindQ!=entry->scriptBind) return -1;
    if (frame!=pose->bones.generation &&
        !C1DObjBonesResetSingle(&pose->bones,&pose->single,frame)) return -1;
    if (!C1DObjBoneReady(&pose->bones,(unsigned)index)) {
        c1ab14Accumulator_t compact[128];
        c1ast14Node_t nodes[32];
        unsigned n=1;
        if (!C1DObjPlanBone(&pose->bones,(unsigned)index,&plan) ||
            (tree && tree->playback && !CDS_ActiveNodes(pose,tree,nodes,&n))) return -1;
        if (n==1) memset(compact,0,plan.count*sizeof(*compact));
        else if (!C1AST14_SampleBones(&pose->bank,nodes,n,plan.lane,plan.count,compact,128))
            return -1;
        if (!C1DObjBuildBones(&pose->bones,&plan,compact)) return -1;
    }
    *row=pose->bones.pose.matrix[index];
    return index;
}

int SV_Cod1DObjScriptTag(const cod1ScriptTagRequest_t *q,cod1ScriptTagResult_t *out) {
    cod1ScriptTagResult_t result={0};
    cod1PlayRequest_t receipt={0};
    cod1PlaySpace_t empty={0};
    const cod1ScriptModelRequest_t *m;
    const cdTree_t *tree;
    const float *row=NULL;
    uint64_t frame=SV_Cod1DObjFrameWorkCurrent().generation;
    unsigned i;
    int loaded,index;
    if (!q || !out || CD_ExportOverlap(q,sizeof(*q),out,sizeof(*out)) ||
        q->version!=COD1_SCRIPT_TAG_API || q->bytes!=sizeof(*q) ||
        q->expectedIndex< -1 || q->expectedIndex>=128 ||
        !q->name[0] || !memchr(q->name,0,sizeof(q->name))) return COD1_DOBJ_INVALID;
    if (!frame || cdPlayBusy || cod1DObjBuildBusy) return COD1_DOBJ_UNAVAILABLE;
    m=&q->model;
    if (m->key.slot>=MAX_GENTITIES) return COD1_DOBJ_INVALID;
    tree=cdTrees[m->key.slot].owner;
    loaded=tree && tree->assets;
    if (tree) {
        if (!q->space.runtime || !q->space.program || !q->space.catalog ||
            !q->space.index || q->space.index>65535 ||
            !q->space.definition || !q->space.nodes) return COD1_DOBJ_STALE;
    } else if (memcmp(&empty,&q->space,sizeof(empty))) return COD1_DOBJ_STALE;
    if (loaded) {
        receipt.version=COD1_PLAYBACK_VERSION;receipt.bytes=sizeof(receipt);
        receipt.key=m->key;receipt.topology=m->topology;receipt.revision=m->expected;
        receipt.gameTime=m->gameTime;receipt.space=q->space;receipt.cursor=q->cursor;
    } else if (q->cursor) return COD1_DOBJ_STALE;
    index=CDS_ResolveTag(m,frame,q->name,loaded?0:q->space.definition,
        loaded?0:q->space.nodes,loaded?&receipt:NULL,q->expectedIndex,&row);
    if (index<0 || frame!=SV_Cod1DObjFrameWorkCurrent().generation)
        return COD1_DOBJ_STALE;
    result.version=q->version;result.bytes=sizeof(result);result.frame=frame;
    result.topology=m->topology;result.revision=m->expected;result.index=index;
    if (row) {
        for (i=0;i<4;i++) memcpy(result.matrix[i],row+4*i,3*sizeof(float));
        result.hasMatrix=1;
    }
    *out=result;
    return COD1_DOBJ_OK;
}
