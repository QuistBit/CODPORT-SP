int gsc_session_select_entity_tree(GscSession *s,const GscEntityTreeHost *host,char *error,size_t cap){
    GscEntityTreeHost copy;
    if(!s||!host||(cap&&!error)||session_animation_namespace_private(s,host,sizeof(*host))||
       session_animation_namespace_private(s,error,cap)||
       session_animation_namespace_overlap(host,sizeof(*host),error,cap))return 0;
    copy=*host;
    if(!session_enter(s,error,cap))return 0;
    if(!copy.invoke||s->entity_tree.invoke||s->program||s->runtime||s->view.state!=GSC_SESSION_EMPTY||
       !s->root_map_enabled||!s->animation_namespace_enabled||!s->map_animation_names.count||
       s->turret_animations_enabled||s->declaration_namespace_enabled||
       s->root_map.receipt!=s->animation_namespace_map.receipt||
       s->root_map.current!=s->animation_namespace_map.current||
       !session_animation_namespace_map_current(s)||copy.user!=host->user||copy.invoke!=host->invoke)
        return session_leave_rejected(s,"entity trees require a map namespace and dedicated provider",error,cap);
    s->entity_tree=copy;s->busy=0;
    return 1;
}
typedef struct {
    GscSession *s;
    GscRuntime *runtime;
    uint64_t id;
    GscEntityTreeHost host;
    GscMapExecutionCertificate map;
    GscEntityTreeCurrent current;
    void *context;
    const GscEntityTreeRequest *input;
    const GscAnimationCatalog *definition;
    int checking,cancelled;
} SessionEntityTreeCall;
static int session_entity_tree_scope(const SessionEntityTreeCall *l,const GscEntityTreeRequest *q){
    const GscSession *s=l->s;
    return q==l->input&&!l->cancelled&&s->busy&&!s->abort_requested&&!s->view.error[0]&&
        s->view.state==GSC_SESSION_RUNNING&&s->runtime==l->runtime&&s->view.session_id==l->id&&
        s->view.logical_ms==q->now_ms&&s->entity_tree.user==l->host.user&&s->entity_tree.invoke==l->host.invoke&&
        s->root_map_enabled&&s->root_map.current==l->map.current&&s->root_map.receipt==l->map.receipt&&
        s->animation_namespace_enabled&&s->animation_namespace_map.current==l->map.current&&
        s->animation_namespace_map.receipt==l->map.receipt&&q->tree_index<=GSC_MAP_ANIMATION_CATALOGS&&
        q->tree_index<=s->map_animation_names.count&&
        (!q->tree_index||s->animation_namespace_catalogs[q->tree_index-1]==l->definition)&&
        gsc_runtime_entity_tree_matches(l->runtime,q,l->current,l->context,l->definition);
}
static int session_entity_tree_current(void *p,const GscEntityTreeRequest *q){
    SessionEntityTreeCall *l=p;
    int ok;
    if(!session_entity_tree_scope(l,q))return 0;
    if(l->checking){l->cancelled=1;return 0;}
    l->checking=1;
    ok=l->current(l->context,q)==1&&session_entity_tree_scope(l,q);
    l->checking=0;
    return ok;
}
static int session_entity_tree_invoke(void *user,const GscEntityTreeRequest *input,char *error,
    size_t cap,GscEntityTreeCurrent current,void *context){
    GscSession *s=user;
    SessionEntityTreeCall l={0};
    int ok;
    if(!s||!input||!s->runtime||!s->entity_tree.invoke||!current||!context||
       input->tree_index>GSC_MAP_ANIMATION_CATALOGS||input->tree_index>s->map_animation_names.count)return 0;
    l.s=s;l.runtime=s->runtime;l.id=s->view.session_id;l.host=s->entity_tree;l.map=s->root_map;
    l.current=current;l.context=context;l.input=input;
    if(input->tree_index)l.definition=s->animation_namespace_catalogs[input->tree_index-1];
    /* The VM has just validated this exact borrowed request. No callback
     * intervenes between the scope check here and the provider entry. */
    if(!session_entity_tree_scope(&l,input))return 0;
    ok=l.host.invoke(l.host.user,input,error,cap,session_entity_tree_current,&l);
    return session_entity_tree_scope(&l,input)&&ok==1;
}
static int session_entity_tree_runtime(GscSession *s){
    GscEntityTreeHost forward={s,session_entity_tree_invoke};
    return gsc_runtime_select_entity_tree(s->runtime,&forward);
}
