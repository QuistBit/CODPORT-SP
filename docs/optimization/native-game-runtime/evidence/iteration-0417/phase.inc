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
