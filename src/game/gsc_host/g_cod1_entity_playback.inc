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
static int GscPlaybackLayout(const GscSession *s,const GscEntityTreeRequest *q,
        GscEntityTreeCurrent current,void *ctx,int time,unsigned leaf,cod1PlayLayout_t *layout) {
    unsigned i;
    if (q->compiled_count<2 || q->compiled_count>32 || !q->definition_identity ||
        !leaf || leaf>=q->compiled_count) return 0;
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
                !row.name[0] || (i==leaf && q->method==GSC_ENTITY_NORMAL_START && strcmp(row.name,q->animation))) return 0;
            strcpy(target->name,row.name);
        }
    }
    return !layout->row[leaf].children;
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
        cod1PlaySpace_t selected=GscTreeSpace(q);
        if (memcmp(&selected,&in.space,sizeof(selected))) return 0;
        if (!GscPlaybackLayout(s,q,current,ctx,now,q->clip&65535,&layout) ||
            !GscTreeModelCurrent(model,&seal,NULL,s,q,current,ctx,now,frame,0) ||
            trap_Cod1DObjPlayback(&in,&layout,&out,NULL)!=COD1_DOBJ_OK ||
            out.version!=in.version || out.bytes!=sizeof(out) || !out.frame || out.cursor!=in.cursor) return 0;
        in.operation=COD1_PLAY_START;
    } else if (state->clip && (!state->recordLive || state->space.runtime!=q->runtime_identity ||
        state->space.program!=q->program_identity || state->space.catalog!=q->catalog_identity)) return 0;
    /* VFS activity ends before the irreversible command. Recheck the
     * request and the allocation before using any borrowed row again. */
    if (s!=gscTestSession || id!=gscTestId || gscTestStopRequested ||
        !GscTreeModelCurrent(model,&seal,NULL,s,q,current,ctx,now,frame,0) ||
        current(ctx,q)!=1 || !GscTreeModelCurrent(model,&seal,NULL,s,q,current,ctx,now,frame,1) ||
        state!=G_Cod1ScriptPlayback(&q->entity,model) || state->cursor!=in.cursor ||
        memcmp(&state->space,&in.space,sizeof(in.space))) return 0;
    if (start) {
        const gentity_t *entity=g_entities+q->entity.slot;
        in.clip=q->clip;in.root=q->root;
        memcpy(in.origin,q->origin_bits,12);memcpy(in.angles,q->angles_bits,12);
        memcpy(in.current,entity->r.currentOrigin,12);memcpy(in.facing,entity->r.currentAngles,12);
        memcpy(in.notify,q->notify,sizeof(in.notify));
    } else {
        if (!state->clip) {
            if (state->recordLive) {
                state->recordLive=0;
                memset(state->record,0,sizeof(state->record));
            }
            return 1;
        }
        in.clip=state->clip;
    }
    if (trap_Cod1DObjPlayback(&in,NULL,&out,NULL)!=COD1_DOBJ_OK ||
        !GscPlaybackResult(&out,in.cursor) ||
        !GscTreeModelCurrent(model,&seal,NULL,s,q,current,ctx,now,frame,0) ||
        state->cursor!=in.cursor || memcmp(&state->space,&in.space,sizeof(in.space))) return 0;
    state->cursor=out.cursor;
    state->clip=start?in.clip:0;
    state->recordLive=start;
    if(!G_Cod1ScriptPlayingSet(&q->entity,model))return 0;
    /* The constructor writes through +54. The tail is not its property. */
    if (start) memcpy(state->record,out.record,88);
    else memset(state->record,0,sizeof(state->record));
    return 1;
}

/* Dynamic script_model registrations. The host owns early current and
 * exclusive. No borrowed pointers survive a notification or a slice. */
typedef struct {
    uint64_t id,generation,epoch;
    int now,frame;
    unsigned stage,next;
} GscPlaybackCursor;
static int gscPlaybackBusy;
static cod1PlayBatch_t gscPlaybackEvents;

static int GscPlaybackCurrent(const GscPlaybackCursor *p) {
    return p->id && p->id==gscTestId && gscTestSession && !gscTestStopRequested &&
        p->epoch==gscTestMapEpoch && p->epoch==G_Cod1EntityMapEpoch() &&
        p->now==level.time && p->frame==level.framenum && !level.restarted &&
        G_Cod1ScriptFrameEntered();
}
static int GscPlaybackAdvance(const GscPlaybackCursor *p,const GscEntityRef *ref,
        cod1PlayResult_t *out) {
    GscTreeModel *m,seal;
    GscScriptPlayback *state;
    cod1PlayRequest_t in;
    GscEntityClock key;
    int prepare=p->stage==1;
    if(!GscPlaybackCurrent(p) || ref->epoch!=p->epoch ||
        !(m=G_Cod1ScriptTreePlaying(ref)) || !(state=G_Cod1ScriptPlayback(ref,m)))return 0;
    key.runtime=state->space.runtime;key.program=state->space.program;
    key.catalog=state->space.catalog;key.definition=state->space.definition;
    key.index=state->space.index;key.nodes=state->space.nodes;
    if(!gsc_session_entity_clock(gscTestSession,p->id,p->now,p->generation,p->epoch,key))return 0;
    seal=*m;
    GscPlaybackRequest(&in,m,state,prepare?COD1_PLAY_PREPARE:
        state->pending?COD1_PLAY_RESUME:COD1_PLAY_STEP,p->now);
    if(trap_Cod1DObjPlayback(&in,NULL,out,prepare?NULL:&gscPlaybackEvents)!=COD1_DOBJ_OK ||
       !GscPlaybackResult(out,in.cursor) || out->resume>1 || out->count>COD1_PLAYBACK_EVENTS ||
       (prepare && (out->resume || out->count)) || !GscPlaybackCurrent(p) ||
       !G_Cod1ScriptTreeCurrent(ref,m) || memcmp(&seal,m,sizeof(seal)) ||
       state->cursor!=in.cursor)return 0;
    state->cursor=out->cursor;state->pending=out->resume;
    return 1;
}

static int GscPlaybackPass(GscPlaybackCursor *p,uint64_t generation,int (*expired)(void),
                           char *error,size_t cap) {
    if(!generation || p->stage>2)return 0;
    if(!p->stage){
        p->now=level.time;p->frame=level.framenum;p->generation=generation;
        p->epoch=gscTestMapEpoch;p->id=gscTestId;p->stage=1;p->next=4;
    }else if(p->generation!=generation || !GscPlaybackCurrent(p) ||
        !gsc_session_resume_game_frame(gscTestSession,p->id,p->now,generation,1))return 0;
    while(GscPlaybackCurrent(p)){
        GscEntityRef receiver;
        cod1PlayResult_t out;
        unsigned i;
        int found=G_Cod1ScriptPlayingNext(p->next,&receiver);
        if(found<0)return 0;
        if(!found){
            if(++p->stage==3)return 1;
            p->next=4;
            if(expired && expired())return 2;
            continue;
        }
        if(!GscPlaybackAdvance(p,&receiver,&out))return 0;
        p->next=receiver.slot+1;
        if(p->stage==1){
            if(expired && expired())return 2;
            continue;
        }
        for(i=0;i<out.count;++i){
            const cod1PlayEvent_t *event=gscPlaybackEvents.events+i;
            GscEventValue ev={0};
            int woken=-1;
            if(!memchr(event->name,0,sizeof(event->name)) ||
               !memchr(event->payload,0,sizeof(event->payload)) ||
               strlen(event->payload)>=sizeof(ev.string))return 0;
            ev.kind=GSC_EVENT_STRING;
            strcpy(ev.string,event->payload);
            if(!gsc_session_notify_entity_with_payload(gscTestSession,p->id,&receiver,
                   event->name,&ev,1,&woken,error,cap) || woken<0 || !GscPlaybackCurrent(p) ||
                   !G_Cod1EntitySameAllocation(&receiver))return 0;
        }
        /* The original dispatches current on a partial return even if
         * nothing woke. A complete step never requests this extra pass. */
        if(out.resume){
            p->next=receiver.slot;
            if(!gsc_session_r237_run_current_bucket(gscTestSession,p->id,generation,error,cap) ||
               !GscPlaybackCurrent(p))return 0;
            if(expired && expired())return 2;
        }
    }
    return 0;
}
static int GscPlaybackFrame(GscPlaybackCursor *p,uint64_t generation,int (*expired)(void),
                            char *error,size_t cap) {
    int result;
    if(gscPlaybackBusy || !p)return 0;
    gscPlaybackBusy=1;
    result=GscPlaybackPass(p,generation,expired,error,cap);
    gscPlaybackBusy=0;
    return result;
}
