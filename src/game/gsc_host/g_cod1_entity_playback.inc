/* Entity animation playback. Commands own no frame or VM state. */
#include "../cod1_entity_knob.h"
#include "g_cod1_script_record_edge.h"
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
        if (!row.present || row.implicit_leaf || row.children>=q->compiled_count ||
            (i && row.parent>=i) || (!i && (row.parent || !row.children))) return 0;
        target->parent=row.parent;target->children=row.children;target->branchFlags=0;
        if (!i) {
            if (row.flags!=(GSC_ANIMATION_NODE_BRANCH|GSC_ANIMATION_NODE_IMPLICIT_ROOT)) return 0;
        } else if (row.children) {
            const unsigned attrs=GSC_ANIMATION_NODE_COMPLETE|GSC_ANIMATION_NODE_LOOPSYNC|
                                 GSC_ANIMATION_NODE_NONLOOPSYNC;
            if (!row.declaration || (row.flags&~attrs)!=GSC_ANIMATION_NODE_BRANCH ||
                ((row.flags&GSC_ANIMATION_NODE_LOOPSYNC) && (row.flags&GSC_ANIMATION_NODE_NONLOOPSYNC))) return 0;
            if (row.flags&GSC_ANIMATION_NODE_COMPLETE) target->branchFlags|=COD1_PLAY_BRANCH_COMPLETE;
            if (row.flags&GSC_ANIMATION_NODE_LOOPSYNC) target->branchFlags|=COD1_PLAY_BRANCH_LOOPSYNC;
            if (row.flags&GSC_ANIMATION_NODE_NONLOOPSYNC) target->branchFlags|=COD1_PLAY_BRANCH_NONLOOPSYNC;
        } else {
            if (!row.declaration || row.flags || !memchr(row.name,0,sizeof(row.name)) ||
                !row.name[0] || (i==leaf && (q->method==GSC_ENTITY_NORMAL_START ||
                 Cod1EntityGoalOperation(q->method)) && strcmp(row.name,q->animation))) return 0;
            strcpy(target->name,row.name);
        }
    }
    return !layout->row[leaf].children;
}
/* Goal commands share the selected DObj clock. Keep vehicle paths and
 * the independent script_model normal record out of the transaction. */
static int GscEntityGoalCurrent(const GscTreeModel *m,const GscTreeModel *seal,
        GscVehicleRow *row,GscScriptPlayback *play,const GscSession *s,
        const GscEntityTreeRequest *q,GscEntityTreeCurrent current,void *ctx,
        int now,int frame,const cod1PlayRequest_t *in,int claim) {
    if (!GscTreeModelCurrent(m,seal,row,s,q,current,ctx,now,frame,0)) return 0;
    if (row) {
        if (play || row->treeCursor!=in->cursor ||
            memcmp(&row->treeSpace,&in->space,sizeof(in->space))) return 0;
    } else if (!play || play!=G_Cod1ScriptPlayback(&q->entity,m) ||
               play->cursor!=in->cursor || memcmp(&play->space,&in->space,sizeof(in->space))) return 0;
    return !claim || gsc_session_entity_tree_physical(s,q,current,ctx,now,1);
}
static int GscEntityGoalInvoke(GscSession *s,const GscEntityTreeRequest *q,
        GscEntityTreeCurrent current,void *ctx) {
    cod1PlayRequest_t in={0};
    cod1PlayResult_t out={0};
    GscTreeModel vehicle={0},*model,seal;
    GscVehicleRow *row=NULL;
    GscScriptPlayback *play=NULL;
    int now=level.time,frame=level.framenum;
    unsigned op;
    if (!s || !q || !current || !(op=Cod1EntityGoalOperation(q->method)) ||
        !q->definition_identity || !(q->clip&65535) || q->clip>>16!=q->tree_index ||
        !gsc_session_entity_tree_physical(s,q,current,ctx,now,0) ||
        !G_Cod1EntitySameAllocation(&q->entity)) return 0;
    if (g_entities[q->entity.slot].s.density==COD1_VEHICLE_NET_MARKER) {
        if (!G_Cod1VehicleScriptTree(&q->entity,&vehicle) ||
            !(row=GscVehicleFind(&q->entity))) return 0;
        model=&vehicle;
        in.cursor=row->treeCursor;
    } else {
        model=G_Cod1ScriptTreeSelected(&q->entity);
        if (!model || !(play=G_Cod1ScriptPlayback(&q->entity,model))) return 0;
        in.cursor=play->cursor;
    }
    if (!model->topology) return 0;
    seal=*model;
    in.version=COD1_PLAYBACK_VERSION;in.bytes=sizeof(in);
    in.key=model->key;in.topology=model->topology;in.revision=model->revision;
    in.space=GscTreeSpace(q);in.gameTime=now;
    if (!GscEntityGoalCurrent(model,&seal,row,play,s,q,current,ctx,now,frame,&in,0) ||
        current(ctx,q)!=1 ||
        !GscEntityGoalCurrent(model,&seal,row,play,s,q,current,ctx,now,frame,&in,0)) return 0;
    if (!in.cursor) {
        cod1PlayLayout_t layout={0};
        in.operation=COD1_PLAY_LOAD;
        if (!GscPlaybackLayout(s,q,current,ctx,now,q->clip&65535,&layout) ||
            trap_Cod1DObjPlayback(&in,&layout,&out,NULL)!=COD1_DOBJ_OK ||
            out.version!=in.version || out.bytes!=sizeof(out) || !out.frame || out.cursor) return 0;
    }
    /* Resource reads may have retired the receiver. Claim this exact
     * request once, immediately before the callback-free command. */
    if (!GscEntityGoalCurrent(model,&seal,row,play,s,q,current,ctx,now,frame,&in,0) ||
        current(ctx,q)!=1 ||
        !GscEntityGoalCurrent(model,&seal,row,play,s,q,current,ctx,now,frame,&in,1)) return 0;
    in.operation=op;in.clip=q->clip;in.root=q->root;
    memcpy(in.origin,q->origin_bits,sizeof(in.origin));
    memcpy(in.notify,q->notify,sizeof(in.notify));
    if (trap_Cod1DObjPlayback(&in,NULL,&out,NULL)!=COD1_DOBJ_OK ||
        !GscPlaybackResult(&out,in.cursor) ||
        !GscEntityGoalCurrent(model,&seal,row,play,s,q,current,ctx,now,frame,&in,0)) return 0;
    if (row) row->treeCursor=out.cursor;
    else {
        play->cursor=out.cursor;
        if (!G_Cod1ScriptPlayingSet(&q->entity,model)) return 0;
    }
    if (g_debugMove.integer>1)
        G_Printf("[entity animation] owner=%u tick=%d tree=%s clip=%s node=%u event=%s op=%u\n",
                 q->entity.slot,now,q->tree,q->animation,in.clip&65535,in.notify,op);
    return 1;
}

static int GscPlaybackInvoke(void *user,const GscEntityTreeRequest *q,char *error,size_t cap,
        GscEntityTreeCurrent current,void *ctx) {
    GscSession *s=user;
    GscTreeModel *model,seal;
    GscScriptPlayback *state;
    cod1PlayLayout_t layout={0};
    cod1PlayRequest_t in;
    cod1PlayResult_t out={0};
    cod1ScriptRecordEdge_t edge;
    int now=level.time,frame=level.framenum,start;
    uint64_t id=gscTestId;
    (void)error;(void)cap;
    if (!s || s!=gscTestSession || !id || !q || !current || gscTestStopRequested ||
        q->entity.epoch!=gscTestMapEpoch || !G_Cod1ScriptFrameEntered() ||
        !gsc_session_running_at(s,id,q->now_ms,now) ||
        !gsc_session_entity_tree_physical(s,q,current,ctx,now,0) || current(ctx,q)!=1) return 0;
    start=q->method==GSC_ENTITY_NORMAL_START;
    if ((!start && q->method!=GSC_ENTITY_NORMAL_STOP)||q->death_plant>1||
        (q->death_plant&&(!start||q->argc<5||q->argc>6))) return 0;
    /* A BSP script_model can already own a selected tree. Reuse its
     * verified lease for PLAY and STOP without issuing a spawn receipt
     * or constructing a new tree for an unselected placed model. */
    model=G_Cod1ScriptTreeSelectAcquire(&q->entity,0);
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
        if (!G_Cod1ScriptRecordPrepare(&q->entity,&edge) || (q->death_plant&&edge.parent.epoch) ||
            !GscTreeModelCurrent(model,&seal,NULL,s,q,current,ctx,now,frame,0) ||
            state!=G_Cod1ScriptPlayback(&q->entity,model) || state->cursor!=in.cursor ||
            memcmp(&state->space,&in.space,sizeof(in.space))) return 0;
        in.clip=q->clip;in.root=q->root;
        memcpy(in.origin,q->origin_bits,12);memcpy(in.angles,q->angles_bits,12);
        memcpy(in.current,entity->r.currentOrigin,12);memcpy(in.facing,entity->r.currentAngles,12);
        memcpy(in.notify,q->notify,sizeof(in.notify));
    } else {
        if (!state->clip) {
            if (state->recordLive) {
                state->recordLive=state->deathPlant=0;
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
    if (start && !G_Cod1ScriptRecordCommit(&q->entity,&edge)) return 0;
    state->cursor=out.cursor;
    state->clip=start?in.clip:0;
    state->recordLive=start;
    state->deathPlant=start?q->death_plant:0;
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
/* Both classes share one server-entity order. Look up membership again
 * after each VM visit, including when a partial step revisits its own slot. */
static int GscPlaybackNext(unsigned first,GscEntityRef *out,GscVehicleRow **vehicle) {
    int found=G_Cod1ScriptPlayingNext(first,out);
    unsigned i;
    *vehicle=NULL;
    if (found<0) return -1;
    for (i=0;i<sizeof(gscVehicles)/sizeof(*gscVehicles);++i) {
        GscVehicleRow *row=gscVehicles+i;
        if (!row->treeCursor || row->owner.slot<first) continue;
        if (!row->present || row->owner.slot>=(unsigned)level.num_entities ||
            (found && row->owner.slot==out->slot)) return -1;
        if (!found || row->owner.slot<out->slot) {
            *out=row->owner;*vehicle=row;found=1;
        }
    }
    return found;
}

static int GscPlaybackAdvance(const GscPlaybackCursor *p,const GscEntityRef *ref,
        GscVehicleRow *vehicle,cod1PlayResult_t *out) {
    GscTreeModel *m,seal,model;
    cod1PlayRequest_t in={0};
    GscEntityClock key;
    uint64_t *cursor;
    uint32_t *pending;
    int prepare=p->stage==1;
    if (!GscPlaybackCurrent(p) || ref->epoch!=p->epoch) return 0;
    if (vehicle) {
        if (vehicle!=GscVehicleFind(ref) || !vehicle->treeCursor ||
            vehicle->program!=vehicle->treeSpace.program || GscVehicleDeleteInProgress() ||
            !G_Cod1VehicleScriptTree(ref,&model)) return 0;
        m=&model;cursor=&vehicle->treeCursor;pending=&vehicle->treePending;
        in.version=COD1_PLAYBACK_VERSION;in.bytes=sizeof(in);
        in.key=m->key;in.topology=m->topology;in.revision=m->revision;
        in.space=vehicle->treeSpace;in.cursor=*cursor;in.gameTime=p->now;
    } else {
        GscScriptPlayback *state;
        if (!(m=G_Cod1ScriptTreePlaying(ref)) || !(state=G_Cod1ScriptPlayback(ref,m))) return 0;
        cursor=&state->cursor;pending=&state->pending;
        GscPlaybackRequest(&in,m,state,0,p->now);
    }
    key.runtime=in.space.runtime;key.program=in.space.program;
    key.catalog=in.space.catalog;key.definition=in.space.definition;
    key.index=in.space.index;key.nodes=in.space.nodes;
    if (!gsc_session_entity_clock(gscTestSession,p->id,p->now,p->generation,p->epoch,key))return 0;
    seal=*m;
    in.operation=prepare?COD1_PLAY_PREPARE:*pending?COD1_PLAY_RESUME:COD1_PLAY_STEP;
    if (trap_Cod1DObjPlayback(&in,NULL,out,prepare?NULL:&gscPlaybackEvents)!=COD1_DOBJ_OK ||
        !GscPlaybackResult(out,in.cursor) || out->resume>1 || out->count>COD1_PLAYBACK_EVENTS ||
        (prepare && (out->resume || out->count)) || !GscPlaybackCurrent(p)) return 0;
    if (vehicle) {
        if (vehicle!=GscVehicleFind(ref) || !G_Cod1VehicleScriptTree(ref,&model) ||
            memcmp(&vehicle->treeSpace,&in.space,sizeof(in.space))) return 0;
    } else if (!G_Cod1ScriptTreeCurrent(ref,m)) return 0;
    if (memcmp(&seal,m,sizeof(seal)) || *cursor!=in.cursor) return 0;
    *cursor=out->cursor;*pending=out->resume;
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
        GscVehicleRow *vehicle;
        int found=GscPlaybackNext(p->next,&receiver,&vehicle);
        if(found<0)return 0;
        if(!found){
            if(++p->stage==3)return 1;
            p->next=4;
            if(expired && expired())return 2;
            continue;
        }
        if(!GscPlaybackAdvance(p,&receiver,vehicle,&out))return 0;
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
            if(vehicle && g_debugMove.integer>1)
                G_Printf("[vehicle note] owner=%u tick=%d node=%u event=%s payload=%s awakened=%d\n",
                         receiver.slot,p->now,event->node,event->name,event->payload,woken);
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
