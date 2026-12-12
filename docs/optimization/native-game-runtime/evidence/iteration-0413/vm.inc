/* Synchronous metadata lookup. A returned copy cannot alias the live
 * definition or be used as permission to advance or dispatch a tree. */
GscEntityTreeNode gsc_runtime_entity_tree_node(const GscRuntime *r,const GscEntityTreeRequest *q,
    GscEntityTreeCurrent current,void *context,const GscAnimationCatalog *def,unsigned index){
    GscEntityTreeNode out={0};
    const DynamicTreeNode *row;
    if(!gsc_runtime_entity_tree_matches(r,q,current,context,def)||!def||
       q->compiled_count>DYNAMIC_TREE_MAX||index>=q->compiled_count)return out;
    row=&r->animation_namespace.catalogs[q->tree_index-1].definition.rows[index];
    if(!index){
        if(row->ordinal||row->parent||!row->children)return out;
        out.flags=GSC_ANIMATION_NODE_BRANCH|GSC_ANIMATION_NODE_IMPLICIT_ROOT;
    }else if(row->ordinal==TREE_VOID||row->ordinal==TREE_VOID_LOOP){
        if(row->children)return out;
        out.implicit_leaf=row->ordinal==TREE_VOID_LOOP?2u:1u;
    }else{
        const GscAnimationCatalogEntry *entry;
        if(!row->ordinal||row->ordinal>def->count)return out;
        entry=def->entries+row->ordinal-1;
        if(!memchr(entry->name,0,sizeof(entry->name))||!entry->name[0]||
           entry->ordinal!=row->ordinal||!!(entry->flags&GSC_ANIMATION_NODE_BRANCH)!=!!row->children)return out;
        out.declaration=entry->ordinal;out.flags=entry->flags;
        strcpy(out.name,entry->name);
    }
    out.parent=row->parent;out.children=row->children;out.first=row->first;
    out.present=1;
    return out;
}

/* A catalog ordinal names a declaration. Only a retained row in this exact
 * compiled definition can supply the native low word of a scripted reference. */
static int entity_scripted_operand(const GscRuntime *r,const Value *value,int branch,
    uint32_t *packed,const AnimationNamespaceEntry **resolved){
    const AnimationNamespaceEntry *bound;
    const DynamicTreeDefinition *d;
    unsigned index;
    if(value->kind!=V_NAMESPACED_ANIMATION||!animation_namespace_value_valid(r,value))return 0;
    bound=r->animation_namespace.entries+value->object-1;
    if(bound->catalog>=r->program->map_animation_names.count||
       !!(bound->declaration.flags&GSC_ANIMATION_NODE_BRANCH)!=branch)return 0;
    d=&r->animation_namespace.catalogs[bound->catalog].definition;
    if(!d->identity||!d->count||d->count>DYNAMIC_TREE_MAX)return 0;
    for(index=0;index<d->count;index++){
        const DynamicTreeNode *row=d->rows+index;
        if(row->ordinal!=bound->declaration.ordinal)continue;
        if(!!row->children!=branch||(!index&&!(bound->declaration.flags&GSC_ANIMATION_NODE_IMPLICIT_ROOT)))return 0;
        *packed=((bound->catalog+1u)<<16)|index;
        *resolved=bound;
        return 1;
    }
    return 0;
}

static int entity_scripted_operands(const GscRuntime *r,const Value *a,int argc,GscEntityTreeRequest *q){
    const AnimationNamespaceEntry *clip,*root;
    const AnimationNamespaceCatalog *c;
    const char *end;
    unsigned i;
    if(!a||argc<4||argc>6||a[0].kind!=V_STRING||a[1].kind!=V_VECTOR||a[2].kind!=V_VECTOR||
       !(end=memchr(a[0].str,0,sizeof(a[0].str)))||end==a[0].str||
       (size_t)(end-a[0].str)>=sizeof(q->notify)||
       (argc>4&&(a[4].kind!=V_STRING||!memchr(a[4].str,0,sizeof(a[4].str))||strcmp(a[4].str,"normal")))||
       !entity_scripted_operand(r,a+3,0,&q->clip,&clip))return 0;
    c=&r->animation_namespace.catalogs[clip->catalog];
    q->tree_index=clip->catalog+1;
    q->root=q->tree_index<<16;
    if(argc==6&&(!entity_scripted_operand(r,a+5,1,&q->root,&root)||root->catalog!=clip->catalog))return 0;
    if(!memchr(clip->declaration.name,0,sizeof(clip->declaration.name))||
       !clip->declaration.name[0]||!memchr(c->tree,0,sizeof(c->tree))||!c->declared_count)return 0;
    q->definition_identity=c->definition.identity;q->declared_count=c->declared_count;
    q->compiled_count=c->definition.count;q->argc=(uint32_t)argc;
    strcpy(q->tree,c->tree);strcpy(q->animation,clip->declaration.name);
    memcpy(q->notify,a[0].str,(size_t)(end-a[0].str));
    for(i=0;i<3;i++){
        if(!isfinite(a[1].vector[i])||!isfinite(a[2].vector[i]))return 0;
        memcpy(q->origin_bits+i,a[1].vector+i,4);
        memcpy(q->angles_bits+i,a[2].vector+i,4);
    }
    return 1;
}
