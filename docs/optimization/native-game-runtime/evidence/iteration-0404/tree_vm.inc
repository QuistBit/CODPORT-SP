/* Dynamic Entity tree association is separate from controller and clip methods. */
int gsc_program_select_entity_tree(GscProgram *g){
    if(!g||g->invalid||g->linked||g->module_count||g->expr_count||g->func_count||
       !g->map_animation_names.count||!g->animation_namespace_selected||
       g->turret_animations_selected||g->entity_tree_selected)return 0;
    g->entity_tree_selected=1;
    return 1;
}
int gsc_runtime_select_entity_tree(GscRuntime *r,const GscEntityTreeHost *host){
    if(!host||!animation_namespace_quiescent(r)||!animation_namespace_scope(r)||
       !r->program->entity_tree_selected||r->entity_tree.invoke||r->turret_animations_enabled||
       runtime_private_overlap(r,host,sizeof(*host))||!host->invoke)return 0;
    r->entity_tree=*host;
    return 1;
}
typedef struct {
    GscRuntime *r;
    Task *task;
    uint64_t serial;
    const GscProgram *program;
    GscEntityTreeHost host;
    GscEntityTreeRequest original;
    const GscEntityTreeRequest *input;
    GscMapExecutionCertificate map,anim;
    GscEntityExecutionCertificate entity;
    int checking;
} EntityTreeCall;
static int entity_tree_scope(const EntityTreeCall *l,const GscEntityTreeRequest *q){
    const GscRuntime *r=l->r;
    return q==l->input&&r->entity_tree_active==l&&r->entity_method_busy&&r->advancing&&
        r->program==l->program&&r->executing_task==l->task&&l->task->status==TASK_READY&&
        l->task->serial==l->serial&&l->task->host_entry_pins&&animation_namespace_scope(r)&&
        !memcmp(q,&l->original,sizeof(*q))&&r->array_token==q->runtime_identity&&
        r->animation_namespace.identity==q->catalog_identity&&r->now_ms==q->now_ms&&
        r->entity_tree.invoke==l->host.invoke&&r->entity_tree.user==l->host.user&&
        !memcmp(&l->task->certificate,&l->entity,sizeof(l->entity))&&
        !memcmp(&l->task->map_certificate,&l->map,sizeof(l->map))&&
        !memcmp(&r->anim_data,&l->anim,sizeof(l->anim));
}
static int entity_tree_current(void *p,const GscEntityTreeRequest *q){
    EntityTreeCall *l=p;
    GscRuntime *r=l->r;
    int ok;
    if(!entity_tree_scope(l,q))return 0;
    if(l->checking)return rfail(r,0,"entity tree current reentered");
    l->checking=1;
    ok=entity_task_current(r)&&entity_tree_scope(l,q)&&
       anim_data_current(r,l->task)&&entity_tree_scope(l,q)&&
       state_entity_live(r,&q->entity)==1&&entity_tree_scope(l,q)&&
       anim_data_current(r,l->task)&&entity_tree_scope(l,q);
    l->checking=0;
    return ok;
}
int gsc_runtime_entity_tree_matches(const GscRuntime *r,const GscEntityTreeRequest *q,
    GscEntityTreeCurrent current,void *context,const GscAnimationCatalog *def){
    if(!r||!q||!context||r->entity_tree_active!=context||current!=entity_tree_current||
       !entity_tree_scope(context,q))return 0;
    if(q->method==GSC_ANIMATION_STOP_USE_TREE)return !def&&!q->tree_index;
    return q->method==GSC_ANIMATION_USE_TREE&&def&&def->token==q->definition_identity&&
        def->count==q->declared_count&&!strcmp(def->tree,q->tree);
}
static int entity_tree_invoke(GscRuntime *r,const Value *receiver,int descriptor,
    const Value *args,int argc,int line){
    GscEntityTreeRequest q={0};
    EntityTreeCall l={0};
    Task *task=r->executing_task;
    char error[256]={0};
    int accepted=0,live;
    q.method=turret_animation_kind(descriptor);
    if(!r->entity_tree.invoke||!receiver||receiver->kind!=V_ENTITY||!entity_method_argc_valid(descriptor,argc)||
       !task||task->status!=TASK_READY||task->host_entry_pins==UINT_MAX||!r->advancing||
       r->entity_method_busy||r->entity_field_busy||r->entity_inheritance_busy||r->entity_prepare_busy||
       r->entity_sequence_busy||r->entity_certificate_busy||r->entity_tree_active||!animation_namespace_scope(r))
        return rfail(r,line,"entity tree receiver or call owner unavailable");
    q.entity=receiver->entity;q.runtime_identity=r->array_token;
    q.catalog_identity=r->animation_namespace.identity;q.now_ms=r->now_ms;
    if(q.method==GSC_ANIMATION_USE_TREE){
        const AnimationNamespaceCatalog *c;
        if(!args||args->kind!=V_ANIMATION_TREE||!animation_namespace_value_valid(r,args))
            return rfail(r,line,"useAnimTree requires a live tree value");
        q.tree_index=args->object;
        c=&r->animation_namespace.catalogs[q.tree_index-1];
        q.definition_identity=c->source_token;q.declared_count=c->declared_count;
        if(!q.definition_identity||!q.declared_count||!memchr(c->tree,0,sizeof(c->tree)))
            return rfail(r,line,"entity tree has no live definition");
        strcpy(q.tree,c->tree);
    }else if(q.method!=GSC_ANIMATION_STOP_USE_TREE)return rfail(r,line,"unknown entity tree operation");
    l.r=r;l.task=task;l.serial=task->serial;l.program=r->program;l.host=r->entity_tree;
    l.original=q;l.input=&q;l.map=task->map_certificate;l.anim=r->anim_data;l.entity=task->certificate;
    ++task->host_entry_pins;r->entity_method_busy=1;r->entity_tree_active=&l;
    live=entity_tree_current(&l,&q);
    if(live){
        accepted=l.host.invoke(l.host.user,&q,error,sizeof(error),entity_tree_current,&l);
        error[sizeof(error)-1]=0;
        live=entity_tree_current(&l,&q);
    }
    r->entity_tree_active=NULL;r->entity_method_busy=0;--task->host_entry_pins;
    if(!live)return rfail(r,line,"entity tree ownership retired during request");
    return accepted==1?1:rfail(r,line,"entity tree host refused: %s",error);
}
