/* Single owner until namespace installation. Keep ordinal selection, native
 * order and pruned ancestors in the existing DynamicActorIndex. Do not retain
 * a borrowed catalog or reconstruct the graph in GAME. */
static int animation_namespace_whole(AnimationNamespace*t,const GscAnimationCatalog *const *catalogs){
    int i;
    for(i=0;i<t->program->expr_count;i++)if(!animation_namespace_bind_atom(t->program,catalogs,t,i))return 0;
    return !t->program->entity_tree_selected||dynamic_tree_definitions(t,catalogs);
}
static int bound_map_program(const GscProgram*g){
    return g&&g->linked&&!g->invalid&&gsc_program_identity(g)&&g->map_actor_animations_selected&&
        g->actor_animations_selected&&g->entity_tree_selected&&g->native_animation_roots_selected&&
        g->animation_namespace_selected&&!g->turret_animations_selected&&!g->function_admission_selected&&
        g->map_animation_names.count&&g->map_animation_names.count<=GSC_MAP_ANIMATION_CATALOGS&&
        !strcmp(g->map_animation_names.names[0],"generic_human");
}
static int bound_map_current(const AnimationNamespace*t,const GscProgram*g,
                             const GscMapAnimationNamespaceSelection*map){
    unsigned i;
    if(!t||!map||!bound_map_program(g)||t->program!=g||t->boundProgram!=gsc_program_identity(g)||t->identity||t->runtime_identity||
       !map->map_certificate.receipt||!map->map_certificate.current||
       map->map_certificate.receipt!=t->map_certificate.receipt||
       map->map_certificate.current!=t->map_certificate.current||
       !t->actorIndex.cells||!t->actorIndex.definition||
       t->actorIndex.definition!=t->catalogs[0].definition.identity||
       t->actorIndex.stride!=t->catalogs[0].declared_count+1)return 0;
    for(i=0;i<g->map_animation_names.count;++i){
        const GscAnimationCatalog*c=map->catalogs[i];
        if(!c||!c->token||!memchr(c->tree,0,sizeof(c->tree))||t->catalogs[i].source_token!=c->token||
           c->count!=t->catalogs[i].declared_count||strcmp(c->tree,t->catalogs[i].tree)||
           !t->catalogs[i].definition.identity||!t->catalogs[i].definition.count)return 0;
    }
    return 1;
}
static void bound_map_release(GscBoundMap*t){
    if(t){dynamic_actor_release(&t->actorIndex);GSC_RUNTIME_FREE(t);}
}
void gsc_bound_map_free(GscBoundMap**owner){
    GscBoundMap*t=owner?*owner:NULL;
    if(t&&t->boundOwner==owner&&!t->selecting){
        *owner=NULL;bound_map_release(t);
    }
}
int gsc_bound_map_overlap(const GscBoundMap*t,const void*p,size_t n){
    return t&&p&&n&&(Cod1ModelStringOverlap(t,sizeof(*t),p,n)||
        (t->actorIndex.cells&&Cod1ModelStringOverlap(t->actorIndex.cells,
          5u*t->actorIndex.stride*sizeof(*t->actorIndex.cells),p,n)));
}
int gsc_program_bind_map(const GscProgram*g,const GscMapAnimationNamespaceSelection*map,GscBoundMap**owner){
    AnimationNamespace*t;
    int i,k;
    if(!owner||!bound_map_program(g)||!map||Cod1ModelStringOverlap(owner,sizeof(*owner),g,sizeof(*g))||
       Cod1ModelStringOverlap(owner,sizeof(*owner),map,sizeof(*map))||*owner||!map->map_certificate.receipt||!map->map_certificate.current)return 0;
    t=GSC_RUNTIME_CALLOC(1,sizeof(*t));if(!t)return 0;
    t->program=g;t->map_certificate=map->map_certificate;t->boundProgram=gsc_program_identity(g);
    for(i=0;i<animation_namespace_count(g);i++){
        const GscAnimationCatalog*c=map->catalogs[i];
        if(!animation_namespace_catalog_valid(c,i,g)||Cod1ModelStringOverlap(owner,sizeof(*owner),c,sizeof(*c))||Cod1ModelStringOverlap(c,sizeof(*c),map,sizeof(*map)))goto failed;
        for(k=0;k<i;k++)if(Cod1ModelStringOverlap(c,sizeof(*c),map->catalogs[k],sizeof(*c)))goto failed;
        strcpy(t->catalogs[i].tree,c->tree);t->catalogs[i].declared_count=c->count;t->catalogs[i].source_token=c->token;
    }
    if(animation_namespace_whole(t,map->catalogs)&&bound_map_current(t,g,map)){
        t->boundOwner=owner;*owner=t;return 1;
    }
failed:
    bound_map_release(t);return 0;
}
GscActorLeafSelection gsc_bound_map_leaves(const GscBoundMap*t,const GscProgram*g,
                                          const GscMapAnimationNamespaceSelection*map){
    GscActorLeafSelection out={0},none={0};
    const GscAnimationCatalog*c;
    unsigned i;
    if(!bound_map_current(t,g,map)||t->selecting||!t->boundOwner||*t->boundOwner!=t)return none;
    c=map->catalogs[0];
    if(!c->count||c->count>GSC_ANIMATION_CATALOG_CAPACITY)return none;
    for(i=0;i<c->count;i++){
        const GscAnimationCatalogEntry*e=c->entries+i;
        if(!t->actorIndex.cells[i+1])continue;
        if(e->ordinal!=i+1||!dynamic_actor_lookup(&t->actorIndex,&t->catalogs[0].definition,i+1,e->parent))return none;
        if(e->flags&GSC_ANIMATION_NODE_BRANCH)continue;
        out.leaves[i>>5]|=UINT32_C(1)<<(i&31);out.count++;
    }
    out.program=gsc_program_identity(g);out.source=c->token;out.declared=c->count;
    out.definition=t->actorIndex.definition;out.nodes=t->catalogs[0].definition.count;
    return out;
}
