/* A composed map may finish all placed entries without retaining a
 * placed-cohort continuation. The cached main still belongs to the outer
 * startup invocation. Validate the map, program and actual prelude before
 * allowing the VM to dispatch just this root. */
typedef struct {
    SessionRootMapLease root;
    GscMapExecutionCertificate group;
    uint64_t program;
} SessionComposedStart;
static int session_composed_header(const SessionComposedStart *pin){
    const SessionRootMapLease *l=&pin->root;
    GscSession *s=l->s;
    return s&&s->busy&&!s->abort_requested&&!s->view.error[0]&&
        s->view.state==GSC_SESSION_RUNNING&&s->view.session_id==l->id&&
        !s->view.logical_ms&&s->runtime==l->r&&s->root_map_enabled&&
        s->map_actor_program_enabled&&s->actor_program_enabled&&s->actor_bootstrap_enabled&&
        s->actor_construct_complete&&s->actor_bootstrap_attempted&&!s->actor_bootstrap_running&&
        !s->actor_bootstrap.placed_cohort&&s->actor_bootstrap.placed_count&&
        s->actor_construct_count==s->actor_bootstrap.placed_count&&
        pin->program&&s->actor_construct_program==pin->program&&
        gsc_runtime_program_identity(s->runtime)==pin->program&&s->script_roots_enabled&&
        s->script_roots_ready&&s->root_map.receipt==s->actor_program.epoch&&
        !memcmp(&s->root_map,&l->map,sizeof(l->map))&&
        !memcmp(&s->actor_bootstrap.map_certificate,&pin->group,sizeof(pin->group));
}
static int session_composed_start_current(void *p){
    const SessionComposedStart *pin=p;
    GscSession *s=pin->root.s;
    return session_composed_header(pin)&&pin->root.map.current&&
        pin->root.map.current(pin->root.map.receipt)==1&&session_composed_header(pin)&&
        session_script_roots_current(s)&&session_actor_program_current(s)&&
        session_script_roots_cache_current(s)&&session_actor_cache_current(s)&&
        session_composed_header(pin);
}
