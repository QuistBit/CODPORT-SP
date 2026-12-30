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
