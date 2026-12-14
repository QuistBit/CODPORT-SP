static GscActorMethodGameCall *gscChainCall;
static int GscChainBound(GscSession *s,uint64_t id,const GscActorMethodRequest *q,void *context){
    GscActorMethodGameCall *c=gscChainCall;
    return c && c==context && c->session==s && c->session_id==id && c->request==q &&
        q->method==GSC_SENTIENT_SET_FRIENDLY_CHAIN && !q->invalid_operands && !q->initializing &&
        GscActorMethodGameScope(c) && gsc_session_actor_method_bound(s,q,c->current,c->context);
}
int G_Cod1GameChainTake(GscSession *s,uint64_t id,const GscActorMethodRequest *q,void *context){
    GscActorMethodGameCall *c=gscChainCall;
    if(!c || c->checked || !GscChainBound(s,id,q,context))return 0;
    c->checked=1;
    return 1;
}
int G_Cod1GameChainCurrent(GscSession *s,uint64_t id,const GscActorMethodRequest *q,void *context,int check){
    GscActorMethodGameCall *c=gscChainCall;
    if(!c || !c->checked || c->reading || !GscChainBound(s,id,q,context))return 0;
    if(check){
        int ok;
        c->reading=1;
        ok=GscActorMethodGameCurrent(c);
        c->reading=0;
        return ok && GscChainBound(s,id,q,context);
    }
    return 1;
}
