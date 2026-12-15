GscActorLeafSelection gsc_session_prepared_actor_leaves(GscSession*s,uint64_t id,uint64_t program,
 GscMapExecutionCertificate map,size_t count){
    GscActorLeafSelection empty={0},out;
    GscMapAnimationNamespaceSelection selection={0};
    unsigned i;
    const GscAnimationCatalog*c=session_checked_actor_catalog(s,id,program,map,count);
    if(!c||!s->map_actor_animations_enabled||!s->map_actor_program_enabled||
       !s->actor_program_enabled||s->actor_program.epoch!=map.receipt||
       c!=s->animation_namespace_catalogs[0]||s->runtime)return empty;
    selection.map_certificate=map;
    for(i=0;i<s->map_animation_names.count;i++)selection.catalogs[i]=s->animation_namespace_catalogs[i];
    /* The certificate has returned. This construction has no external calls.
     * Hold even a no-leaf plan until runtime installation or Session teardown. */
    if(!s->boundMap&&!gsc_program_bind_map(s->program,&selection,&s->boundMap))return empty;
    out=gsc_bound_map_leaves(s->boundMap,s->program,&selection);
    if(out.program!=program||out.declared!=count||!out.source||!out.definition||!out.nodes)return empty;
    return out;
}
