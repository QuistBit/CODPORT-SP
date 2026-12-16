/* Ordinary script fields are imported before any placed entry. A retained
 * INIT cohort may use this transaction only on the promoted, map-owned
 * construction path. The usual field validation, graph transfer and one-use
 * VM witness are still required at their respective boundaries. */
static int session_bsp_actors_can_import(const GscSession *s){
    if(!s->actor_bootstrap_enabled||!s->actor_construct_complete)return 0;
    if(!s->actor_bootstrap.placed_cohort)return 1;
    return s->root_map_enabled&&s->map_actor_program_enabled&&s->actor_program_enabled&&
        s->actor_bootstrap.construct&&s->actor_bootstrap.placed_init_initial&&
        s->actor_bootstrap.placed_init_return&&s->bsp_promoted&&s->bsp_count&&
        s->bsp_count==s->actor_bootstrap.placed_count&&s->actor_construct_count==s->bsp_count&&
        !s->actor_bootstrap_attempted&&!s->actor_bootstrap_running&&
        s->r237_frame_buckets_enabled&&s->r243_thread_start_enabled&&
        s->r243_thread_entities_enabled&&s->r243_scripted_init_dependency_enabled&&
        s->configured_precache_interval_enabled&&s->node_scripts_enabled&&
        s->node_script_phase==3&&s->node_graph_id==s->view.session_id&&
        s->node_graph_receipt&&s->node_graph_retire&&!s->node_graph_pin&&!s->node_graph_pin_id;
}
