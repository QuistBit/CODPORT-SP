int gsc_session_actor_ground(GscSession *s,const GscActorMethodRequest *q,
    int (*current)(void *),void *context,int commit) {
    const SessionActorMethodLease *l;
    if(!gsc_session_actor_method_bound(s,q,current,context))return 0;
    l=s->actor_method_active;
    return gsc_runtime_actor_ground(s->runtime,l->input,l->vm_current,l->vm_context,commit) &&
        gsc_session_actor_method_bound(s,q,current,context);
}
