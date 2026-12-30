/* Each registration has one stable owner until explicit free or map reset.
 * A valid lease can outlive a removed model and may precede the first model. */
static uint64_t scriptModelSerial,scriptModelScene;
static int ScriptTreeRelease(const GscEntityRef *ref) {
    ScriptModelThreadOwner *r;
    cod1DObjFree_t q={0};
    uint64_t lease;
    if (!ref || ref->slot>=MAX_GENTITIES) return 0;
    r=scriptModelThreads+ref->slot;
    if (!r->tree.key.lease || memcmp(ref,&r->owner,sizeof(*ref))) return 1;
    q.version=COD1_DOBJ_VERSION;q.bytes=sizeof(q);q.key=r->tree.key;
    lease=q.key.lease;
    if (r->releasing) return 0;
    r->releasing=1;
    if (trap_Cod1DObjFree(&q)!=COD1_DOBJ_OK) {
        if (r->tree.key.lease==lease) r->releasing=0;
        return 0;
    }
    if (r->tree.key.lease!=lease || memcmp(ref,&r->owner,sizeof(*ref))) return 0;
    memset(&r->tree,0,sizeof(r->tree));
    r->releasing=r->loading=0;
    return 1;
}

static int ScriptTreeRefresh(const GscEntityRef *ref,ScriptModelThreadOwner *r) {
    cod1ScriptModelRequest_t q={0};
    cod1ScriptModelResult_t out={0};
    gentity_t *ent;
    int status,frame=level.framenum;
    if (r->loading || r->releasing || !r->tree.key.lease || !G_Cod1ScriptFrameEntered() ||
        !ScriptModelThreadCurrent(ref,ref->generation) || r->kind!=1) return 0;
    ent=g_entities+ref->slot;
    q.version=COD1_TREE_API;q.bytes=sizeof(q);q.key=r->tree.key;
    q.gameTime=level.time;q.topology=r->tree.topology;q.expected=r->tree.revision;
    q.modelIndex=ent->s.modelindex;
    if (q.modelIndex) {
        if (!ent->model || strlen(ent->model)>=sizeof(q.path)) return 0;
        strcpy(q.path,ent->model);
    } else if (ent->model && ent->model[0]) return 0;
    r->loading=1;
    scriptModelScene=ref->epoch;
    status=trap_Cod1DObjScriptModel(&q,&out);
    if (!r->loading || r->tree.key.lease!=q.key.lease ||
        memcmp(&r->owner,ref,sizeof(*ref))) return 0;
    r->loading=0;
    if (status!=COD1_DOBJ_OK || !G_Cod1ScriptFrameEntered() ||
        level.time!=q.gameTime || level.framenum!=frame ||
        !ScriptModelThreadCurrent(ref,ref->generation) ||
        (unsigned)ent->s.modelindex!=q.modelIndex ||
        strcmp(ent->model ? ent->model : "",q.path) ||
        out.version!=COD1_TREE_API || out.bytes!=sizeof(out) ||
        !out.frame || out.revision<=q.expected || (!!q.modelIndex != !!out.topology)) {
        if (status!=COD1_DOBJ_OK && !q.expected) memset(&r->tree,0,sizeof(r->tree));
        r->broken=1;
        return 0;
    }
    r->tree.topology=out.topology;r->tree.revision=out.revision;
    return 1;
}

int G_Cod1ScriptTreeCurrent(const GscEntityRef *ref,const GscTreeModel *model) {
    ScriptModelThreadOwner *r;
    if (!ref || !model || !ScriptModelThreadCurrent(ref,ref->generation)) return 0;
    r=scriptModelThreads+ref->slot;
    return r->kind==1 && &r->tree==model && !r->loading && !r->releasing &&
        model->key.lease && model->revision && model->script &&
        (!!model->topology == !!g_entities[ref->slot].s.modelindex);
}
GscTreeModel *G_Cod1ScriptTreeAcquire(const GscEntityRef *input) {
    GscEntityRef ref;
    ScriptModelThreadOwner *r;
    if (!input || !G_Cod1ScriptFrameEntered()) return NULL;
    ref=*input;
    if (!ScriptModelThreadCurrent(&ref,ref.generation)) return NULL;
    r=scriptModelThreads+ref.slot;
    if (r->kind!=1 || r->loading || r->releasing) return NULL;
    if (!r->tree.key.lease) {
        if (scriptModelSerial==UINT64_MAX) return NULL;
        r->tree.key.epoch=ref.epoch;r->tree.key.generation=ref.generation;
        r->tree.key.slot=ref.slot;r->tree.key.lease=++scriptModelSerial;r->tree.script=1;
        if (!ScriptTreeRefresh(&ref,r)) {
            if (!r->tree.revision && !memcmp(&r->owner,&ref,sizeof(ref)) && !r->broken)
                memset(&r->tree,0,sizeof(r->tree));
            return NULL;
        }
    }
    return G_Cod1ScriptTreeCurrent(&ref,&r->tree) ? &r->tree : NULL;
}
