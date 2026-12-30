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
    int recordTaken;
} SessionMapScripted;
static int session_map_scripted_scope(SessionMapScripted *l){
    GscSession *s=l->base.s;
    return session_map_actor_animation_scope(&l->base) && s->map_actor_presence_enabled &&
        s->map_script_state_enabled && s->r243_scripted_prefix_enabled && s->r243_scripted_start_enabled &&
        s->r243_scripted_init_dependency_enabled && s->entity_tree.scripted &&
        !memcmp(&l->prefix,&s->r243_scripted_prefix,sizeof(l->prefix)) &&
        !memcmp(&l->start,l->logical.argc?&s->r243_scripted_start:&s->map_scripted_stop,sizeof(l->start)) &&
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
    l->prefix=s->r243_scripted_prefix;l->start=q->argc?s->r243_scripted_start:s->map_scripted_stop;
    l->input=q;l->logical=l->physical=*q;l->physical.now_ms=l->base.hostNow;
    l->expected=l->physical;l->recordTaken=0;
    return session_map_scripted_current(l);
}
/* A fresh prefix may use the map catalog only during its own borrowed
 * invocation. End the loan before returning the queue receipt to the VM. */
static SessionMapScripted*session_active_prefix;
static uintptr_t session_prefix_sequence;
static int session_map_prefix_current(void*token){
 SessionMapScripted*l=session_active_prefix;
 if(!l||(uintptr_t)token!=session_prefix_sequence)return 0;
 if(session_map_scripted_current(l))return 1;
 l->base.cancelled=1;return 0;
}
extern GscActorCatalogView R243MapPrefixBindings(const GscRuntime*,const GscAnimationCatalog*,
 GscMapExecutionCertificate,const GscActorScriptedPrefixRequest*,int(*)(void*),void*,const GscActorPresenceHost*,uint64_t,GscMapExecutionCertificate,uint64_t,uint64_t);
GscActorCatalogView MapSessionPrefixView(GscSession*s,uint64_t id,uint64_t early,GscMapExecutionCertificate map,
 const GscActorScriptedPrefixHost*provider,const GscActorScriptedPrefixRequest*q,int(*current)(void*),
 void*token,int claim,const GscActorPresenceHost*presence,uint64_t serial,uint64_t selection,uint64_t frame){
 SessionMapScripted*l=session_active_prefix;
 GscActorCatalogView none={0},v;
 if(!l||!s||s!=l->base.s||id!=l->base.id||!provider||!provider->invoke||
    provider->invoke!=l->prefix.invoke||provider->user!=l->prefix.user||
    (uintptr_t)token!=session_prefix_sequence||current!=session_map_prefix_current||
    q!=&l->physical||l->base.checking||(claim!=0&&claim!=1)||l->base.taken==claim||
    !session_map_scripted_scope(l)||!MapSessionResources(s,early,map,l->base.map,presence))return none;
 v=R243MapPrefixBindings(l->base.r,s->animation_namespace_catalogs[0],map,l->input,
      l->base.current,l->base.context,presence,serial,s->actor_bootstrap.map_certificate,selection,frame);
 if(!v.program||v.instance!=l->base.instance||v.program!=s->actor_cache_program||
    v.program!=s->script_roots_program||v.program!=gsc_program_identity(s->program))return none;
 if(claim)l->base.taken=1;
 return v;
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
    if(session_active_prefix||session_prefix_sequence==UINTPTR_MAX)return 0;
    ++session_prefix_sequence;session_active_prefix=&l;
    ok=l.prefix.invoke(l.prefix.user,&l.physical,&receipt,&result,error,cap,session_map_prefix_current,(void*)session_prefix_sequence);
    session_active_prefix=NULL;    if(ok!=1 || !session_map_scripted_current(&l) || (result!=0 && result!=1))return 0;
    *out=receipt;*admitted=result;
    return 1;
}
/* Synchronous single-thread map dispatch. Neither stack address nor
 * allocation serial by itself authorizes a second call. Never recycle
 * the opaque callback token, even on a later Session at the same address. */
static SessionMapScripted *session_active_start;
static uintptr_t session_start_sequence;
static int session_map_start_current(void *token){
    SessionMapScripted *l=session_active_start;
    if(!l || (uintptr_t)token!=session_start_sequence)return 0;
    if(session_map_scripted_current(l))return 1;
    l->base.cancelled=1;
    return 0;
}
static uint64_t session_map_start_serial(const GscActorScriptedStartHost *provider,
        const GscActorScriptedPrefixRequest *q,int(*current)(void*),void *token,int claim){
    SessionMapScripted *l=session_active_start;
    uint64_t serial;
    if(!l || (uintptr_t)token!=session_start_sequence || current!=session_map_start_current ||
       q!=&l->physical || !provider || l->base.checking || l->base.taken==claim ||
       provider->user!=l->start.user || provider->invoke!=l->start.invoke ||
       !session_map_scripted_scope(l))return 0;
    serial=gsc_runtime_scripted_start_owner(l->base.r,l->input,l->base.current,l->base.context);
    if(serial && claim)l->base.taken=1;
    return serial;
}
uint64_t gsc_session_scripted_start_claim(const GscActorScriptedStartHost *provider,
        const GscActorScriptedPrefixRequest *q,int(*current)(void*),void *token){
    return session_map_start_serial(provider,q,current,token,1);
}
uint64_t gsc_session_scripted_start_owner(const GscActorScriptedStartHost *provider,
        const GscActorScriptedPrefixRequest *q,int(*current)(void*),void *token){
    return session_map_start_serial(provider,q,current,token,0);
}
static int session_map_dispatch_record(void *user,const GscActorScriptedPrefixRequest *input,
        char *error,size_t cap,int(*current)(void*),void *ctx){
    SessionMapScripted l;
    int ok;
    if(session_active_start || !session_map_scripted_begin(&l,user,input,error,cap,current,ctx) ||
       session_start_sequence==UINTPTR_MAX)return 0;
    if(!l.start.invoke)return 0;
    ++session_start_sequence;
    session_active_start=&l;
    ok=l.start.invoke(l.start.user,&l.physical,error,cap,session_map_start_current,(void*)session_start_sequence);
    session_active_start=NULL;
    return ok==1 && session_map_scripted_current(&l);
}
static int session_map_start_invoke(void *u,const GscActorScriptedPrefixRequest *q,
        char *error,size_t cap,int(*current)(void*),void *ctx){
    return q&&q->argc==6&&session_map_dispatch_record(u,q,error,cap,current,ctx);
}
static int session_map_stop_invoke(void *u,const GscActorScriptedPrefixRequest *q,
        char *error,size_t cap,int(*current)(void*),void *ctx){
    return q&&!q->argc&&session_map_dispatch_record(u,q,error,cap,current,ctx);
}
/* Exact idle map and explicit Actor selections, before or after consumption.
 * Never re-enter the host from this query or retain a VM pointer. */
GscActorCatalogView gsc_session_map_actor_catalog_view(const GscSession*s,uint64_t id,
 uint64_t early,GscMapExecutionCertificate map,int prepared){
 GscActorCatalogView none={0};uint64_t program;
 if(!s||!id||!early||!map.receipt||!map.current||s->busy||s->animation_namespace_map_busy||
    (prepared!=0&&prepared!=1)||s->view.state!=(prepared?GSC_SESSION_PREPARED:GSC_SESSION_COMPILED)||
    !(program=gsc_session_prepared_program_identity(s,id))||!s->actor_program_enabled||
    !s->map_actor_program_enabled||!s->map_actor_animations_enabled||!s->map_script_state_enabled||
    !s->r243_scripted_init_dependency_enabled||!s->r243_scripted_prefix_enabled||
    !s->r243_scripted_start_enabled||!s->map_scripted_stop.invoke||
    !s->animation_namespace_enabled||!s->root_map_enabled||!s->map_animation_names.count||
    strcmp(s->map_animation_names.names[0],"generic_human")||
    s->actor_program.epoch!=map.receipt||s->actor_program.receipt!=early||
    s->root_map.receipt!=map.receipt||s->root_map.current!=map.current||
    s->animation_namespace_map.receipt!=map.receipt||s->animation_namespace_map.current!=map.current||
    (prepared&&(!s->runtime||!s->actor_bootstrap_enabled||!s->actor_admission_attempted)))return none;
 return gsc_runtime_actor_catalog_view(prepared?s->runtime:NULL,s->animation_namespace_catalogs[0],program,map);
}
int gsc_session_select_map_scripted_stop(GscSession*s,const GscActorScriptedStartHost*h,char*error,size_t cap){
    GscActorScriptedStartHost copy;
    if(!s||!h||(cap&&!error)||session_animation_namespace_private(s,h,sizeof(*h))||
       session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(h,sizeof(*h),error,cap)||
       s->busy||s->abort_requested||s->view.state!=GSC_SESSION_EMPTY||s->view.error[0]||s->program||s->runtime||
       !s->map_actor_animations_enabled||!s->r243_scripted_init_dependency_enabled||
       !s->r243_scripted_start_enabled||!s->r243_scripted_prefix_enabled||s->map_scripted_stop.invoke||
       !h->invoke||h->invoke==s->r243_scripted_start.invoke)return 0;
    copy=*h;
    if(!session_enter(s,error,cap))return 0;
    if(!session_animation_resources_current(s)||!session_actor_program_current(s)||
       !session_animation_resources_current(s)||memcmp(h,&copy,sizeof(copy)))
        return session_failed(s,"Actor stop provider retired",error,cap);
    s->map_scripted_stop=copy;s->busy=0;return 1;
}
