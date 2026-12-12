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
