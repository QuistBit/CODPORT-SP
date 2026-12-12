/* GAME side of the normal, unparented script_model path. Selection and
 * the animation phase driver are separate from transport. */
static void GscPlaybackRequest(cod1PlayRequest_t *in,const GscTreeModel *m,
        const GscScriptPlayback *p,unsigned op,int time) {
    memset(in,0,sizeof(*in));
    in->version=COD1_PLAYBACK_VERSION;in->bytes=sizeof(*in);
    in->key=m->key;in->topology=m->topology;in->revision=m->revision;
    in->space=p->space;in->cursor=p->cursor;in->operation=op;in->gameTime=time;
}
static int GscPlaybackResult(const cod1PlayResult_t *out,uint64_t prior) {
    return out->version==COD1_PLAYBACK_VERSION && out->bytes==sizeof(*out) &&
        out->frame && out->cursor>prior;
}
static int GscPlaybackLayout(GscSession *s,const GscEntityTreeRequest *q,
        GscEntityTreeCurrent current,void *ctx,int time,cod1PlayLayout_t *layout) {
    unsigned i;
    if (q->compiled_count<2 || q->compiled_count>32 || !q->definition_identity ||
        !(q->clip&65535) || (q->clip&65535)>=q->compiled_count) return 0;
    for (i=0;i<q->compiled_count;++i) {
        GscEntityTreeNode row=gsc_session_entity_tree_node(s,q,current,ctx,time,i);
        cod1PlayRow_t *target=layout->row+i;
        if (!row.present || row.implicit_leaf || (i && row.parent>=i) ||
            (!i && (row.parent || !row.children))) return 0;
        target->parent=row.parent;target->children=row.children;
        if (row.children) {
            if (row.flags!=(unsigned)(GSC_ANIMATION_NODE_BRANCH|(i?0:GSC_ANIMATION_NODE_IMPLICIT_ROOT))) return 0;
        } else {
            if (!row.declaration || row.flags || !memchr(row.name,0,sizeof(row.name)) ||
                !row.name[0] || (i==(q->clip&65535) && strcmp(row.name,q->animation))) return 0;
            strcpy(target->name,row.name);
        }
    }
    return !layout->row[q->clip&65535].children;
}
static int GscPlaybackInvoke(void *user,const GscEntityTreeRequest *q,char *error,size_t cap,
        GscEntityTreeCurrent current,void *ctx) {
    GscSession *s=user;
    GscTreeModel *model,seal;
    GscScriptPlayback *state;
    cod1PlayLayout_t layout={0};
    cod1PlayRequest_t in;
    cod1PlayResult_t out={0};
    int now=level.time,frame=level.framenum,start;
    uint64_t id=gscTestId;
    (void)error;(void)cap;
    if (!s || s!=gscTestSession || !id || !q || !current || gscTestStopRequested ||
        q->entity.epoch!=gscTestMapEpoch || !G_Cod1ScriptFrameEntered() ||
        !gsc_session_running_at(s,id,q->now_ms,now) ||
        !gsc_session_entity_tree_physical(s,q,current,ctx,now,0) || current(ctx,q)!=1) return 0;
    start=q->method==GSC_ENTITY_NORMAL_START;
    if (!start && q->method!=GSC_ENTITY_NORMAL_STOP) return 0;
    model=G_Cod1ScriptTreeAcquire(&q->entity);
    if (!model || !model->topology) return 0;
    seal=*model;
    state=G_Cod1ScriptPlayback(&q->entity,model);
    if (!state || !GscTreeModelCurrent(model,&seal,NULL,s,q,current,ctx,now,frame,0)) return 0;
    GscPlaybackRequest(&in,model,state,start?COD1_PLAY_LOAD:COD1_PLAY_STOP,now);
    if (start) {
        in.space.runtime=q->runtime_identity;in.space.program=q->program_identity;
        in.space.catalog=q->catalog_identity;in.space.index=q->tree_index;
        in.space.nodes=q->compiled_count;in.space.definition=q->definition_identity;
        if (!GscPlaybackLayout(s,q,current,ctx,now,&layout) ||
            !GscTreeModelCurrent(model,&seal,NULL,s,q,current,ctx,now,frame,0) ||
            trap_Cod1DObjPlayback(&in,&layout,&out,NULL)!=COD1_DOBJ_OK ||
            out.version!=in.version || out.bytes!=sizeof(out) || !out.frame || out.cursor!=in.cursor) return 0;
        in.operation=COD1_PLAY_START;
    } else if (state->clip && (!state->cursor || state->space.runtime!=q->runtime_identity ||
        state->space.program!=q->program_identity || state->space.catalog!=q->catalog_identity)) return 0;
    /* VFS activity ends before the irreversible command. Recheck the
     * request and the allocation before using any borrowed row again. */
    if (s!=gscTestSession || id!=gscTestId || gscTestStopRequested ||
        !GscTreeModelCurrent(model,&seal,NULL,s,q,current,ctx,now,frame,0) ||
        current(ctx,q)!=1 || !GscTreeModelCurrent(model,&seal,NULL,s,q,current,ctx,now,frame,1) ||
        state!=G_Cod1ScriptPlayback(&q->entity,model) || state->cursor!=in.cursor) return 0;
    if (start) {
        const gentity_t *entity=g_entities+q->entity.slot;
        in.clip=q->clip;in.root=q->root;
        memcpy(in.origin,q->origin_bits,12);memcpy(in.angles,q->angles_bits,12);
        memcpy(in.current,entity->r.currentOrigin,12);memcpy(in.facing,entity->r.currentAngles,12);
        memcpy(in.notify,q->notify,sizeof(in.notify));
    } else {
        if (!state->clip) return 1;
        in.clip=state->clip;
    }
    if (trap_Cod1DObjPlayback(&in,NULL,&out,NULL)!=COD1_DOBJ_OK ||
        !GscPlaybackResult(&out,in.cursor) ||
        !GscTreeModelCurrent(model,&seal,NULL,s,q,current,ctx,now,frame,0) ||
        state->cursor!=in.cursor) return 0;
    state->cursor=out.cursor;state->space=in.space;
    state->clip=start?in.clip:0;
    /* The constructor writes through +54. The tail is not its property. */
    if (start) memcpy(state->record,out.record,88);
    else memset(state->record,0,sizeof(state->record));
    return 1;
}

/* The caller owns current physical phase admission and the VM recipient.
 * A resumed step takes a fresh model stamp. No row crosses VM delivery. */
static int GscPlaybackStep(const GscEntityRef *ref,const cod1PlaySpace_t *space,
        int resume,cod1PlayResult_t *out,cod1PlayBatch_t *batch) {
    GscTreeModel *model,seal;
    GscScriptPlayback *state;
    cod1PlayRequest_t in;
    int now=level.time,frame=level.framenum;
    if (!ref || !space || !out || !batch || !G_Cod1ScriptFrameEntered() ||
        !G_Cod1EntitySameAllocation(ref) || ref->epoch!=gscTestMapEpoch || gscTestStopRequested ||
        !(model=G_Cod1ScriptTreeAcquire(ref)) || !(state=G_Cod1ScriptPlayback(ref,model)) ||
        !state->cursor || memcmp(&state->space,space,sizeof(*space))) return 0;
    seal=*model;
    GscPlaybackRequest(&in,model,state,resume?COD1_PLAY_RESUME:COD1_PLAY_STEP,now);
    if (trap_Cod1DObjPlayback(&in,NULL,out,batch)!=COD1_DOBJ_OK ||
        !GscPlaybackResult(out,in.cursor) || out->resume>1 || out->count>COD1_PLAYBACK_EVENTS ||
        !G_Cod1ScriptFrameEntered() || level.time!=now || level.framenum!=frame ||
        !G_Cod1ScriptTreeCurrent(ref,model) || memcmp(model,&seal,sizeof(seal)) ||
        state->cursor!=in.cursor) return 0;
    state->cursor=out->cursor;
    return 1;
}
