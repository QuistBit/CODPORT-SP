/* Strict map graphs already require every method at link/prepare time.
 * The implicit init dependency does not enable scoped function admission. */
int gsc_session_select_map_scripted_pair(GscSession *s,const GscActorScriptedPrefixHost *prefix,
        const GscActorScriptedStartHost *start,char *error,size_t cap){
    GscActorScriptedPrefixHost a;
    GscActorScriptedStartHost b;
    GscMapExecutionCertificate map;
    if(!s || !prefix || !start || (cap&&!error) ||
       session_animation_namespace_private(s,prefix,sizeof(*prefix)) ||
       session_animation_namespace_private(s,start,sizeof(*start)) ||
       session_animation_namespace_private(s,error,cap) ||
       session_animation_namespace_overlap(prefix,sizeof(*prefix),start,sizeof(*start)) ||
       session_animation_namespace_overlap(prefix,sizeof(*prefix),error,cap) ||
       session_animation_namespace_overlap(start,sizeof(*start),error,cap))return 0;
    a=*prefix;b=*start;map=s->root_map;
    if(!a.invoke || !b.invoke || !map.receipt || !map.current || s->busy || s->abort_requested ||
       s->view.error[0] || s->view.state!=GSC_SESSION_EMPTY || s->program || s->runtime ||
       !s->host.enabled || !s->modules_enabled || !s->r237_frame_buckets_enabled ||
       !s->r243_thread_start_enabled || s->function_admission_selected || s->turret_animations_enabled ||
       !s->root_map_enabled || !s->map_actor_program_enabled || !s->actor_program_enabled ||
       s->actor_program.epoch!=map.receipt || s->actor_bootstrap_enabled ||
       !s->animation_namespace_enabled || s->animation_namespace_map.current!=map.current ||
       s->animation_namespace_map.receipt!=map.receipt || !s->entity_tree.scripted ||
       !s->map_actor_presence_enabled || !s->map_actor_animations_enabled ||
       !s->map_script_state_enabled || s->r243_scripted_init_dependency_enabled ||
       s->r243_scripted_prefix_enabled || s->r243_scripted_start_enabled)
        return session_reject(error,cap,"mixed scripted methods require strict map Actor and Entity providers");
    if(!session_enter(s,error,cap))return 0;
    if(!session_animation_resources_current(s) || !session_actor_program_current(s) ||
       !session_animation_resources_current(s) || memcmp(prefix,&a,sizeof(a)) ||
       memcmp(start,&b,sizeof(b)) || memcmp(&map,&s->root_map,sizeof(map)))
        return session_failed(s,"mixed scripted declaration retired",error,cap);
    s->r243_scripted_init_dependency_enabled=1;
    s->r243_scripted_prefix=a;s->r243_scripted_prefix_enabled=1;
    s->r243_scripted_start=b;s->r243_scripted_start_enabled=1;
    s->busy=0;
    return 1;
}

typedef struct {
    SessionMapActorAnimationLease base;
    GscActorScriptedPrefixHost prefix;
    GscActorScriptedStartHost start;
    const GscActorScriptedPrefixRequest *input;
    GscActorScriptedPrefixRequest logical,physical,expected;
} SessionMapScripted;
static int session_map_scripted_scope(SessionMapScripted *l){
    GscSession *s=l->base.s;
    return session_map_actor_animation_scope(&l->base) && s->map_actor_presence_enabled &&
        s->map_script_state_enabled && s->r243_scripted_prefix_enabled && s->r243_scripted_start_enabled &&
        s->r243_scripted_init_dependency_enabled && s->entity_tree.scripted &&
        !memcmp(&l->prefix,&s->r243_scripted_prefix,sizeof(l->prefix)) &&
        !memcmp(&l->start,&s->r243_scripted_start,sizeof(l->start)) &&
        !memcmp(l->input,&l->logical,sizeof(l->logical)) &&
        !memcmp(&l->physical,&l->expected,sizeof(l->expected));
}
static int session_map_scripted_current(void *p){
    SessionMapScripted *l=p;
    return session_map_scripted_scope(l) && session_map_actor_animation_current(&l->base) &&
        session_map_scripted_scope(l);
}
static int session_map_scripted_begin(SessionMapScripted *l,GscSession *s,
        const GscActorScriptedPrefixRequest *q,char *error,size_t cap,int(*current)(void*),void *ctx){
    if(!s || !q || session_animation_namespace_private(s,q,sizeof(*q)) ||
       session_animation_namespace_overlap(q,sizeof(*q),error,cap) ||
       !session_map_actor_animation_begin(s,&q->entity,q->runtime_identity,q->now_ms,
                                         &l->base,error,cap,current,ctx))return 0;
    l->prefix=s->r243_scripted_prefix;l->start=s->r243_scripted_start;
    l->input=q;l->logical=l->physical=*q;l->physical.now_ms=l->base.hostNow;
    l->expected=l->physical;
    return session_map_scripted_current(l);
}
static int session_map_prefix_invoke(void *user,const GscActorScriptedPrefixRequest *input,
        GscEntityExecutionCertificate *out,int *admitted,char *error,size_t cap,
        int(*current)(void*),void *ctx){
    GscSession *s=user;
    SessionMapScripted l;
    GscEntityExecutionCertificate receipt={0};
    int result=-1,ok;
    if(!s || !input || !out || !admitted ||
       session_animation_namespace_private(s,out,sizeof(*out)) ||
       session_animation_namespace_private(s,admitted,sizeof(*admitted)) ||
       session_animation_namespace_overlap(input,sizeof(*input),out,sizeof(*out)) ||
       session_animation_namespace_overlap(input,sizeof(*input),admitted,sizeof(*admitted)) ||
       session_animation_namespace_overlap(out,sizeof(*out),admitted,sizeof(*admitted)) ||
       session_animation_namespace_overlap(out,sizeof(*out),error,cap) ||
       session_animation_namespace_overlap(admitted,sizeof(*admitted),error,cap) ||
       !session_map_scripted_begin(&l,s,input,error,cap,current,ctx))return 0;
    ok=l.prefix.invoke(l.prefix.user,&l.physical,&receipt,&result,error,cap,session_map_scripted_current,&l);
    if(ok!=1 || !session_map_scripted_current(&l) || (result!=0 && result!=1))return 0;
    *out=receipt;*admitted=result;
    return 1;
}
static int session_map_start_invoke(void *user,const GscActorScriptedPrefixRequest *input,
        char *error,size_t cap,int(*current)(void*),void *ctx){
    SessionMapScripted l;
    int ok;
    if(!session_map_scripted_begin(&l,user,input,error,cap,current,ctx))return 0;
    ok=l.start.invoke(l.start.user,&l.physical,error,cap,session_map_scripted_current,&l);
    return ok==1 && session_map_scripted_current(&l);
}
