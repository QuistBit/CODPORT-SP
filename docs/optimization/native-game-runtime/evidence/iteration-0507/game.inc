static GscActorMethodGameCall *gscSentientCall;
static int GscSentientBound(GscSession *s,uint64_t id,const GscActorMethodRequest *q,void *context){
    GscActorMethodGameCall *c=gscSentientCall;
    return c && c==context && c->session==s && c->session_id==id && c->request==q &&
        q->method>=GSC_SENTIENT_SET_FRIENDLY_CHAIN && q->method<=GSC_ACTOR_CAN_ATTACK_ENEMY_NODE &&
        !q->invalid_operands && !q->initializing &&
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
