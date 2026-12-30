/* The root receipt owns the conversion from VM time to GAME time.
 * Callbacks are synchronous and cannot borrow a later invocation. */
int gsc_session_select_hints(GscSession *s,const GscHintHost *host,char *error,size_t cap){
    if(!s||!host||(cap&&!error)||session_animation_namespace_private(s,host,sizeof(*host))||
       session_animation_namespace_private(s,error,cap)||
       session_animation_namespace_overlap(host,sizeof(*host),error,cap))return 0;
    if(!host->invoke||s->busy||s->program||s->runtime||s->view.state!=GSC_SESSION_EMPTY||
       s->view.error[0]||s->abort_requested||!s->execution_extensions||
       !s->root_map_enabled||s->hints.invoke)
        return session_reject(error,cap,"hints require idle root execution and one typed host");
    s->hints=*host;
    return 1;
}
typedef struct {
    GscSession *session;
    GscRuntime *runtime;
    uint64_t id,instance;
    int64_t origin;
    GscMapExecutionCertificate map;
    GscHintHost host;
    const GscHintRequest *input;
    GscHintRequest logical,physical;
    int (*current)(void *);
    void *context;
    int checking,cancelled;
} SessionHintCall;
static SessionHintCall *session_hint_active;
static uintptr_t session_hint_serial;
static int session_hint_scope(const SessionHintCall *l){
    GscSession *s=l->session;
    return !l->cancelled&&s->busy&&!s->abort_requested&&!s->view.error[0]&&
        s->view.state==GSC_SESSION_RUNNING&&s->view.session_id==l->id&&l->id&&
        s->runtime==l->runtime&&l->instance&&l->instance==gsc_runtime_instance_identity(s->runtime)&&
        s->root_map_enabled&&s->root_map.receipt==l->map.receipt&&s->root_map.current==l->map.current&&
        s->hints.invoke==l->host.invoke&&s->hints.user==l->host.user&&
        s->view.origin_host_ms==l->origin&&s->view.logical_ms==l->logical.now_ms&&
        s->view.last_host_ms==l->physical.now_ms&&l->physical.now_ms==l->origin+l->logical.now_ms&&
        !memcmp(l->input,&l->logical,sizeof(l->logical))&&
        !memcmp(&l->physical.owner,&l->logical.owner,sizeof(l->logical.owner))&&
        l->physical.clear==l->logical.clear&&!memcmp(l->physical.message,l->logical.message,sizeof(l->logical.message));
}
static int session_hint_current(void *token){
    SessionHintCall *l=session_hint_active;
    int ok;
    if(!l||!token||(uintptr_t)token!=session_hint_serial)return 0;
    if(l->checking){l->cancelled=1;return 0;}
    l->checking=1;
    ok=session_hint_scope(l)&&l->current(l->context)==1&&session_hint_scope(l)&&
       session_animation_namespace_certificate(l->session,&l->session->root_map)&&
       session_hint_scope(l)&&l->current(l->context)==1&&session_hint_scope(l);
    l->checking=0;
    if(!ok)l->cancelled=1;
    return ok;
}
static int session_hint_dispatch(void *user,const GscHintRequest *q,char *error,size_t cap,
                                 int (*current)(void *),void *context){
    GscSession *s=user;
    SessionHintCall l={0};
    void *token;
    int ok;
    if(session_hint_active){session_hint_active->cancelled=1;return 0;}
    if(!s||!q||!current||!s->busy||!s->runtime||!s->hints.invoke||!s->root_map.current||
       !s->root_map.receipt||session_hint_serial==UINTPTR_MAX||(cap&&!error)||
       session_animation_namespace_private(s,q,sizeof(*q))||session_animation_namespace_private(s,error,cap)||
       session_animation_namespace_overlap(q,sizeof(*q),error,cap))return 0;
    l.session=s;l.runtime=s->runtime;l.id=s->view.session_id;
    l.instance=gsc_runtime_instance_identity(s->runtime);
    l.origin=s->view.origin_host_ms;l.host=s->hints;l.map=s->root_map;
    l.input=q;l.logical=*q;l.current=current;l.context=context;
    if(l.logical.owner.epoch!=l.map.receipt||l.origin<0||l.origin>INT32_MAX||
       l.logical.now_ms<0||l.logical.now_ms>INT32_MAX-l.origin)return 0;
    l.physical=l.logical;
    l.physical.now_ms=(int)(l.origin+l.logical.now_ms);
    token=(void *)++session_hint_serial;session_hint_active=&l;
    ok=session_hint_current(token)&&l.host.invoke(l.host.user,&l.physical,error,cap,session_hint_current,token)==1&&
       session_hint_current(token);
    session_hint_active=NULL;
    return ok;
}
