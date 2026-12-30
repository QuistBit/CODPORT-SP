/* Map calls keep their existing physical request and nonce. The transient
 * R232 services have their own VM token. Neither can be used as the other. */
static int session_map_event_owner(const SessionR232TurretLease*n,const void*out,size_t bytes){
    SessionMapTurretCommand*l=activeMapTurretCommand;
    return l&&n&&n==session_native_turret_active&&n->map&&l->s==n->session&&l->id==n->id&&
        n->runtime==l->r&&n->current==session_command_current&&l->nonce==(uintptr_t)n->context&&
        l->input==n->input&&n->request==&l->logical&&l->logical.kind==GSC_TURRET_SHOOT&&
        l->delivering&&l->taken&&!l->checking&&session_command_scope(l)&&
        !session_native_turret_overlap(l,sizeof(*l),out,bytes);
}
static int session_map_event_dispatch(SessionMapTurretCommand*l,void*key){
    SessionR232TurretLease op={0};int ok;
    if(!l->s->native_turret_events_enabled||session_native_turret_active||
       gsc_runtime_native_turret_events(l->r,l->current,l->ctx,&op.native)!=1)return 0;
    op.map=1;op.session=l->s;op.id=l->id;op.runtime=l->r;op.logical_ms=l->logical.now_ms;
    op.host=l->h;op.current=session_command_current;op.context=key;op.kind=GSC_TURRET_SHOOT;
    op.input=l->input;op.request=&l->logical;op.original=l->logical;
    session_native_turret_active=&op;
    ok=l->h.invoke(l->s,&l->physical,&l->reply,l->error,sizeof(l->error),session_command_current,key)==1;
    ok=ok&&op.issued&&session_turret_scope(&op);
    session_native_turret_active=NULL;
    return ok;
}
