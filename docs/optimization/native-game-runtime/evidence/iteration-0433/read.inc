/* Borrow only for immediate internal use. Validate the VM owner in GAME.
 * Before LOAD the caller must identify the exact selection, including an
 * explicitly absent tree. An existing asset binding always requires the
 * playback receipt, even with no active command or an already ready row. */
static const float *CDS_ReadRow(const cod1ScriptModelRequest_t *model,
        uint64_t frame,const char *name,uint64_t definition,unsigned count,
        const cod1PlayRequest_t *q) {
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
        CD_ScriptEligible(model,&ent)!=COD1_DOBJ_OK) return NULL;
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
            memcmp(&tree->assets->space,&q->space,sizeof(q->space))) return NULL;
    } else {
        if (slot->script!=ent || slot->scriptIndex!=(int)model->modelIndex ||
            !object || object!=cod1DObjInstances[model->key.slot] ||
            slot->server.tree!=tree || !CD_QueryResourcesValid(object)) return NULL;
        if (tree) {
            if (!definition || !count || count>32 || tree->definition!=definition ||
                tree->nodes!=count || !CS_KeyEqual(&tree->key,&model->key) ||
                tree->assets || tree->playback) return NULL;
        } else if (definition || count) return NULL;
    }
    if (object->entity!=ent || object->topology.modelCount!=1) return NULL;
    entry=cod1DObjResources+object->resources[0].slot;
    if (!entry->scriptBind || Q_stricmp(entry->path,model->path)) return NULL;
    index=CDS_Index(&object->topology,name);
    if (index<0 || (unsigned)index>=object->topology.boneCount) return NULL;
    pose=slot->pose;
    if (!pose) {
        pose=Z_Malloc(sizeof(*pose));
        if (!pose) return NULL;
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
        pose->single.top!=&object->topology || pose->single.bindQ!=entry->scriptBind) return NULL;
    if (frame!=pose->bones.generation &&
        !C1DObjBonesResetSingle(&pose->bones,&pose->single,frame)) return NULL;
    if (!C1DObjBoneReady(&pose->bones,(unsigned)index)) {
        c1ab14Accumulator_t compact[128];
        c1ast14Node_t nodes[32];
        unsigned n=1;
        if (!C1DObjPlanBone(&pose->bones,(unsigned)index,&plan) ||
            (tree && tree->playback && !CDS_ActiveNodes(pose,tree,nodes,&n))) return NULL;
        if (n==1) memset(compact,0,plan.count*sizeof(*compact));
        else if (!C1AST14_SampleBones(&pose->bank,nodes,n,plan.lane,plan.count,compact,128))
            return NULL;
        if (!C1DObjBuildBones(&pose->bones,&plan,compact)) return NULL;
    }
    return pose->bones.pose.matrix[index];
}

static const float *CDS_CurrentRow(const cod1PlayRequest_t *q,
        const cod1ScriptModelRequest_t *model,uint64_t frame,const char *name) {
    return q ? CDS_ReadRow(model,frame,name,0,0,q) : NULL;
}

static const float *CDS_BindRow(const cod1ScriptModelRequest_t *model,
        uint64_t frame,const char *name,uint64_t definition,unsigned nodes) {
    return CDS_ReadRow(model,frame,name,definition,nodes,NULL);
}
