int gsc_runtime_entity_clock(const GscRuntime *r,GscEntityClock key,const GscAnimationCatalog *def) {
    const AnimationNamespaceCatalog *c;
    if(!def || !animation_namespace_scope(r) || !r->r237_frame_open || r->advancing ||
       r->entity_tree_active || r->entity_method_busy || !r->entity_tree.scripted ||
       !key.runtime || key.runtime!=r->array_token || !key.program ||
       key.program!=gsc_runtime_program_identity(r) || key.catalog!=r->animation_namespace.identity ||
       !key.index || key.index>r->program->map_animation_names.count ||
       key.index>GSC_MAP_ANIMATION_CATALOGS)return 0;
    c=&r->animation_namespace.catalogs[key.index-1];
    return def->token==c->source_token && key.definition && key.definition==c->definition.identity &&
        key.nodes && key.nodes==c->definition.count;
}
