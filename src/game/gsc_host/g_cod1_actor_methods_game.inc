typedef struct {
    GscSession *session;
    uint64_t session_id, epoch;
    int now, previous_time, frame, checked, reading;
    const GscActorMethodRequest *request;
    GscActorMethodRequest snapshot;
    int (*current)(void *);
    void *context;
} GscActorMethodGameCall;

static int GscActorMethodGameScope(const GscActorMethodGameCall *call) {
    return call->session == gscTestSession && call->session_id == gscTestId &&
        !gscTestStopRequested && !gscTestCompleted && !level.spawning && !level.restarted &&
        g_gametype.integer == GT_SINGLE_PLAYER && call->epoch == G_Cod1EntityMapEpoch() &&
        call->epoch == gscTestMapEpoch && level.time == call->now &&
        level.previousTime == call->previous_time && level.framenum == call->frame &&
        !memcmp(call->request, &call->snapshot, sizeof(call->snapshot));
}

static int GscActorMethodGameCurrent(void *opaque) {
    GscActorMethodGameCall *call = opaque;
    return GscActorMethodGameScope(call) && call->current(call->context) == 1 &&
        GscActorMethodGameScope(call);
}

static uint64_t GscActorMethodFrame(void);
static GscActorMethodGameCall *gscPredictionCall;

int G_Cod1GamePredictionCurrent(const GscActorMethodRequest *request,uint64_t generation,void *context) {
    GscActorMethodGameCall *c=gscPredictionCall;
    if(!c || c!=context || c->request!=request || !generation ||
       generation!=GscActorMethodFrame() || c->checked ||
       !gsc_session_actor_method_bound(c->session,request,c->current,c->context))return 0;
    c->checked=1;
    return GscActorMethodGameCurrent(c) && generation==GscActorMethodFrame() &&
        gsc_session_actor_method_bound(c->session,request,c->current,c->context);
}

/* Only a checked method invocation can request the private node sample.
 * The one-shot admission remains consumed across all subsequent reads. */
static int GscPredictionScope(const GscActorMethodGameCall *c,const GscActorMethodRequest *q) {
    return c && c==gscPredictionCall && c->checked && c->request==q &&
        q->method==GSC_ACTOR_PREDICT_ORIGIN_ANGLES && GscActorMethodGameScope(c) &&
        gsc_session_actor_method_bound(c->session,q,c->current,c->context);
}
int G_Cod1GamePredictionBound(GscSession *s,uint64_t id,const GscActorMethodRequest *q) {
    const GscActorMethodGameCall *c=gscPredictionCall;
    return GscPredictionScope(c,q) && c->reading && c->session==s && c->session_id==id;
}
int G_Cod1GamePredictionLive(const GscActorMethodRequest *q,uint64_t frame,void *context,
                             const C1PredictionStamp *stamp) {
    GscActorMethodGameCall *c=gscPredictionCall;
    int ok;
    if(!c || c!=context || c->reading || !frame || frame!=GscActorMethodFrame() ||
       !GscPredictionScope(c,q))return 0;
    c->reading=1;
    ok=GscActorMethodGameCurrent(c) && GscPredictionScope(c,q) && frame==GscActorMethodFrame() &&
       (!stamp || G_Cod1NodePredictionStamp(c->session,c->session_id,q,stamp));
    c->reading=0;
    return ok;
}
C1PredictionNodes G_Cod1GamePredictionNodes(const GscActorMethodRequest *q,uint64_t frame,
                                            void *context,const float *origin) {
    C1PredictionNodes nodes={0};
    GscActorMethodGameCall *c=gscPredictionCall;
    if(!c || c!=context || c->reading || !frame || frame!=GscActorMethodFrame() ||
       !GscPredictionScope(c,q))return nodes;
    c->reading=1;
    nodes=G_Cod1NodePredictionQuery(c->session,c->session_id,q,origin);
    c->reading=0;
    if(frame!=GscActorMethodFrame() || !GscPredictionScope(c,q))nodes.stamp.receipt=0;
    return nodes;
}

int G_Cod1GamePredictionGround(const GscActorMethodRequest *q,uint64_t frame,void *context,int commit) {
    GscActorMethodGameCall *c=gscPredictionCall;
    int ok;
    if(!c || c!=context || c->reading || !frame || frame!=GscActorMethodFrame() ||
       !GscPredictionScope(c,q))return 0;
    c->reading=1;
    ok=gsc_session_actor_ground(c->session,q,c->current,c->context,commit);
    c->reading=0;
    return ok && GscPredictionScope(c,q) && frame==GscActorMethodFrame();
}

int G_Cod1GamePredictionNote(const GscActorMethodRequest *q,uint64_t generation,void *context,
                              unsigned count,const char *event,const char *payload) {
    GscActorMethodGameCall *c=gscPredictionCall;
    return c && c==context && c->checked && q==c->request &&
        generation==GscActorMethodFrame() && GscActorMethodGameScope(c) &&
        gsc_session_actor_method_note(c->session,q,c->current,c->context,count,event,payload);
}

static GscActorMethodGameCall *gscSentientCall;
static int GscSentientBound(GscSession *s,uint64_t id,const GscActorMethodRequest *q,void *context){
    GscActorMethodGameCall *c=gscSentientCall;
    return c && c==context && c->session==s && c->session_id==id && c->request==q &&
        q->method>=GSC_SENTIENT_SET_FRIENDLY_CHAIN && q->method<=GSC_ACTOR_PUSH_PLAYER &&
        (!q->invalid_operands || q->method>=GSC_ACTOR_ANIM_CUSTOM) && !q->initializing &&
        GscActorMethodGameScope(c) && gsc_session_actor_method_bound(s,q,c->current,c->context);
}
int G_Cod1GameSentientTake(GscSession *s,uint64_t id,const GscActorMethodRequest *q,void *context){
    GscActorMethodGameCall *c=gscSentientCall;
    if(!c || c->checked || !GscSentientBound(s,id,q,context))return 0;
    c->checked=1;
    return 1;
}
int G_Cod1GameSentientCurrent(GscSession *s,uint64_t id,const GscActorMethodRequest *q,void *context,int check){
    GscActorMethodGameCall *c=gscSentientCall;
    if(!c || !c->checked || c->reading || !GscSentientBound(s,id,q,context))return 0;
    if(check){
        int ok;
        c->reading=1;
        ok=GscActorMethodGameCurrent(c);
        c->reading=0;
        return ok && GscSentientBound(s,id,q,context);
    }
    return 1;
}
static int GscActorMethodGameInvoke(void *user, const GscActorMethodRequest *request,
                                    GscActorMethodReply *out, char *error, size_t cap,
                                    int (*current)(void *), void *context) {
    GscActorMethodGameCall call = {0};
    GscActorMethodReply reply = {0};
    const char *why;

    if (!user || !request || !out || !current || (cap && !error) || !gscTestId ||
        !request->runtime_identity || !request->entity.epoch || request->now_ms != level.time)
        return 0;
    call.session = user;
    call.session_id = gscTestId;
    call.epoch = request->entity.epoch;
    call.now = level.time;
    call.previous_time = level.previousTime;
    call.frame = level.framenum;
    call.request = request;
    memcpy(&call.snapshot, request, sizeof(call.snapshot));
    call.current = current;
    call.context = context;
    if (!GscActorMethodGameCurrent(&call))
        return 0;
    if (request->method >= GSC_SENTIENT_SET_FRIENDLY_CHAIN &&
        request->method <= GSC_ACTOR_PUSH_PLAYER) {
        if(request->invalid_operands && request->method<GSC_ACTOR_ANIM_CUSTOM){
            if(cap)snprintf(error,cap,"SetFriendlyChain expects exactly one path node");
            return 0;
        }
        if(gscSentientCall || !gsc_session_actor_method_bound(call.session,request,current,context))return 0;
        gscSentientCall=&call;
        if(request->method==GSC_ACTOR_ANIM_CUSTOM || request->method==GSC_ACTOR_PUSH_PLAYER){
            why=G_Cod1ActorDirective(call.session,call.session_id,request,&call);
            reply.kind=GSC_ACTOR_METHOD_RESULT_VOID;
        }else if(request->method==GSC_SENTIENT_SET_FRIENDLY_CHAIN){
            why=G_Cod1SentientSetFriendlyChain(call.session,call.session_id,request,&call);
            reply.kind=GSC_ACTOR_METHOD_RESULT_VOID;
        }else{
            reply.kind=GSC_ACTOR_METHOD_RESULT_INTEGER;
            why=G_Cod1ActorCover(call.session,call.session_id,request,&call,&reply.integer);
        }
        gscSentientCall=NULL;
    } else if (request->method == GSC_ACTOR_BEGIN_PREDICTION || request->method == GSC_ACTOR_END_PREDICTION ||
        request->method == GSC_ACTOR_PREDICT_ANIM || request->method == GSC_ACTOR_LERP_POSITION ||
        request->method == GSC_ACTOR_PREDICT_ORIGIN_ANGLES ||
        (request->method>=GSC_ACTOR_GET_GROUND_TYPE && request->method<=GSC_ACTOR_IS_DEFLECTED)) {
        uint64_t frame=GscActorMethodFrame();
        if(gscPredictionCall || !frame || request->initializing || request->invalid_operands ||
           !gsc_session_actor_method_bound(call.session,request,current,context))return 0;
        gscPredictionCall=&call;
        reply.kind=request->method==GSC_ACTOR_PREDICT_ANIM ?
            GSC_ACTOR_METHOD_RESULT_INTEGER : GSC_ACTOR_METHOD_RESULT_VOID;
        why=G_Cod1ActorPredictionInvoke(request,frame,&call,&reply);
        gscPredictionCall=NULL;
    } else if (request->method == GSC_ACTOR_TELEPORT) {
        c1TeleportResult result;
        if (request->invalid_operands) {
            if (cap)
                snprintf(error,cap,"Actor teleport expects an origin and optional angles");
            return 0;
        }
        result = G_Cod1ActorTeleport(&request->entity,request->operand.teleport.origin,
            request->operand.teleport.has_angles ? request->operand.teleport.angles : NULL,
            request->now_ms,request->initializing,GscActorMethodGameCurrent,&call);
        why = result == C1_TELEPORT_UNAVAILABLE ? "Actor teleport state or view unavailable" : NULL;
        reply.kind = GSC_ACTOR_METHOD_RESULT_INTEGER;
        reply.integer = result == C1_TELEPORT_ACCEPTED;
    } else {
        if(request->method==GSC_ACTOR_MAGIC_MANUAL &&
           !gsc_session_actor_method_bound(call.session,request,current,context))return 0;
        why = G_Cod1ActorGrenadeInvoke(request, &reply, GscActorMethodGameCurrent, &call);
    }
    if (!GscActorMethodGameCurrent(&call))
        return 0;
    if (why) {
        if (cap)
            snprintf(error, cap, "%s", why);
        return 0;
    }
    *out = reply;
    return 1;
}
