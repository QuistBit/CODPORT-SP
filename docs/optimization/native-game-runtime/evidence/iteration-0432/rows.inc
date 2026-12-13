/* Internal server read. Borrow the original topology and bind data.
 * Do not reconstruct a second model or retain any caller-supplied pointer.
 * No VM call, VFS read, animation command or world placement in this interval.
 * A tree's old mappings and ready bits cannot migrate to a new association. */
struct cdScriptPose_s {
    uint64_t topology, revision, resource;
    c1DObjSingle_t single;
    c1DObjBones_t bones;
    c1ast14Bank_t bank;
    unsigned char byNode[32];
};

static int CDS_Index(const c1dtTopology_t *top,const char *name) {
    char lower[C1MR_NAME_MAX];
    unsigned i;
    if (!name || !*name) return -1;
    for (i=0;i<sizeof(lower);++i) {
        unsigned c=(unsigned char)name[i];
        if (c>=128) return -1;
        if (!c) { lower[i]=0;return C1DT_FindBone(top,lower); }
        lower[i]=(char)(c>='A' && c<='Z'?c+32:c);
    }
    return -1;
}

/* Private immutable decoder output, distinct from the per-slot mapping. */
static int CDS_Map(const c1dtTopology_t *top,const c1ab14Clip_t *body,unsigned char *map) {
    unsigned i;
    unsigned char seen[128]={0};
    if (body->magic!=C1AB14_MAGIC || !body->bones || body->bones>=128) return 0;
    for (i=0;i<body->bones;++i) {
        int idx=CDS_Index(top,body->bone[i].name);
        if (idx<0 || (unsigned)idx>=top->boneCount || seen[idx]) return 0;
        seen[idx]=1;
        map[i]=(unsigned char)idx;
    }
    return 1;
}

static int CDS_ActiveNodes(cdScriptPose_t *pose,const cdTree_t *tree,
        c1ast14Node_t nodes[32],unsigned *count) {
    const cdAssets_t *a=tree->assets;
    const cdPlayback_t *play=tree->playback;
    unsigned i,n=1;
    unsigned char ordinal[32]={0};
    nodes[0].ordinal=0;
    nodes[0].parent=nodes[0].leaf=-1;
    nodes[0].phase=0;
    nodes[0].currentWeight=1;
    ordinal[0]=1;
    if (play) for (i=1;i<tree->nodes;++i) {
        const c1atl14Node_t *src=&play->state.nodes[i];
        unsigned parent=a->def[i].parent;
        int leaf=-1;
        if (parent>=i || !(src->currentWeight>=0 && src->currentWeight<=1)) return 0;
        if (!ordinal[parent] || !src->currentWeight) continue;
        if (!a->def[i].children) {
            const c1ab14Clip_t *body=a->body[i];
            if (!body) return 0;
            if (!pose->byNode[i]) {
                unsigned next=pose->bank.count;
                if (next>=C1AST14_LEAVES ||
                    !CDS_Map(pose->single.top,body,pose->bank.map[next])) return 0;
                pose->bank.clip[next]=body;
                pose->bank.count=next+1;
                pose->byNode[i]=(unsigned char)(next+1);
            }
            leaf=(int)pose->byNode[i]-1;
            if (pose->bank.clip[leaf]!=body) return 0;
        }
        ordinal[i]=(unsigned char)(n+1);
        nodes[n].ordinal=i;
        nodes[n].parent=ordinal[parent]-1;
        nodes[n].leaf=leaf;
        nodes[n].currentWeight=src->currentWeight;
        nodes[n].phase=src->phase;
        ++n;
    }
    *count=n;
    return 1;
}

/* Return a borrowed row for immediate internal use only. The caller must
 * authorize the live VM space before entry and copy before any callback. */
static const float *CDS_CurrentRow(const cod1PlayRequest_t *q,
        const cod1ScriptModelRequest_t *model,
        uint64_t frame,const char *name) {
    cdScriptSpace_t space;
    cdTree_t *tree;
    cdTreeSlot_t *slot;
    cdScriptPose_t *pose;
    const cod1DObjInstance_t *object;
    const cod1DObjResourceEntry_t *entry;
    sharedEntity_t *ent;
    c1DObjBonePlan_t plan;
    int index;
    if (!q || !model ||
        cdPlayBusy || !frame || frame!=SV_Cod1DObjFrameWorkCurrent().generation ||
        q->version!=COD1_PLAYBACK_VERSION || q->bytes!=sizeof(*q) ||
        model->version!=COD1_TREE_API || model->bytes!=sizeof(*model) ||
        !CS_KeyEqual(&model->key,&q->key) || model->topology!=q->topology ||
        model->expected!=q->revision || model->gameTime!=q->gameTime ||
        CD_ScriptEligible(model,&ent)!=COD1_DOBJ_OK) return NULL;
    tree=CDPA_Find(q,&space);
    if (!tree || !tree->assets || !tree->assets->refs ||
        tree->assets->epoch!=q->key.epoch ||
        memcmp(&tree->assets->space,&q->space,sizeof(q->space))) return NULL;
    slot=cdTrees+q->key.slot;
    object=slot->server.model;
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
        pose->topology=q->topology;
        pose->revision=q->revision;
        pose->resource=entry->identity;
        pose->single.top=&object->topology;
        pose->single.bindQ=entry->scriptBind;
        pose->single.count=pose->bank.bones=object->topology.boneCount;
        slot->pose=pose;
    }
    if (pose->topology!=q->topology || pose->revision!=q->revision ||
        pose->resource!=entry->identity ||
        pose->single.top!=&object->topology || pose->single.bindQ!=entry->scriptBind) return NULL;
    if (frame!=pose->bones.generation &&
        !C1DObjBonesResetSingle(&pose->bones,&pose->single,frame)) return NULL;
    if (!C1DObjBoneReady(&pose->bones,(unsigned)index)) {
        c1ab14Accumulator_t compact[128];
        c1ast14Node_t nodes[32];
        unsigned n;
        if (!C1DObjPlanBone(&pose->bones,(unsigned)index,&plan) ||
            !CDS_ActiveNodes(pose,tree,nodes,&n)) return NULL;
        if (n==1) memset(compact,0,plan.count*sizeof(*compact));
        else if (!C1AST14_SampleBones(&pose->bank,nodes,n,plan.lane,plan.count,compact,128))
            return NULL;
        if (!C1DObjBuildBones(&pose->bones,&plan,compact)) return NULL;
    }
    return pose->bones.pose.matrix[index];
}
