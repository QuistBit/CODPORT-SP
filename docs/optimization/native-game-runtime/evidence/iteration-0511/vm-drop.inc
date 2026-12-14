/* Map Actor authority never selects a turret namespace. The native method
 * below is shared. Each program can receive exactly one physical host. */
int gsc_program_select_map_actor_drop(GscProgram*g){
    if(!g||g->invalid||g->linked||g->module_count||g->actor_drop_selected||
       g->turret_animations_selected||!g->animation_namespace_selected||
       !g->map_actor_animations_selected||!g->native_animation_roots_selected||
       !g->map_animation_names.count||strcmp(g->map_animation_names.names[0],"generic_human"))return 0;
    g->actor_drop_selected=g->map_actor_drop_selected=1;
    return 1;
}
int gsc_runtime_select_map_actor_drop(GscRuntime*r,const GscActorDropHost*input){
    GscActorDropHost h;
    if(!input||!animation_namespace_quiescent(r)||!r->program->map_actor_drop_selected||
       !r->program->actor_drop_selected||!r->program->map_actor_animations_selected||
       !r->program->map_animation_names.count||r->turret_animations_enabled||
       !animation_namespace_scope(r)||r->actor_drop_enabled||
       runtime_private_overlap(r,input,sizeof(*input)))return 0;
    h=*input;
    if(!h.invoke||!anim_data_current(r,NULL)||memcmp(input,&h,sizeof(h)))return 0;
    r->actor_drop=h;r->actor_drop_enabled=1;
    return 1;
}
