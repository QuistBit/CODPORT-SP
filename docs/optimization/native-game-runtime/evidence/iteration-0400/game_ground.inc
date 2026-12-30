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
