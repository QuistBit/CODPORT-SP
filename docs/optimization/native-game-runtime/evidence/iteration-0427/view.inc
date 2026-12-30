/* Read-only data identity. Declared ordinals and dynamic node indexes are
 * independent. Neither one is a playback capability. */
GscActorCatalogView gsc_runtime_actor_catalog_view(const GscRuntime*r,
 const GscAnimationCatalog*def,uint64_t program,GscMapExecutionCertificate map){
 GscActorCatalogView out={0};const AnimationNamespaceCatalog*c;
 if(!def||!def->token||!program||!map.receipt||!map.current||
    strcmp(def->tree,"generic_human")||!def->count)return out;
 if(r){
  if(!animation_namespace_scope(r)||r->advancing||r->entity_tree_active||r->entity_method_busy||
     !r->entity_tree.scripted||r->animation_namespace_busy||!r->array_token||
     r->animation_namespace.map_certificate.receipt!=map.receipt||
     r->animation_namespace.map_certificate.current!=map.current||
     gsc_runtime_program_identity(r)!=program||!r->program->map_animation_names.count||
     strcmp(r->program->map_animation_names.names[0],def->tree))return out;
  c=&r->animation_namespace.catalogs[0];
  if(c->source_token!=def->token||strcmp(c->tree,def->tree)||c->declared_count!=def->count||
     !c->definition.identity||!c->definition.count)return out;
  out.instance=r->array_token;out.space=r->animation_namespace.identity;
  out.definition=c->definition.identity;out.nodes=c->definition.count;
  out.rows_available=c->definition.count<=DYNAMIC_TREE_MAX;
 }
 out.program=program;out.source=def->token;out.declared=def->count;
 return out;
}
