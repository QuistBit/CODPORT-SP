/* This path can only call fixed readers of native data. A substituted
 * provider, an invalidated plan or a different VM callback retains the
 * individual callback fences, in their original order. Nothing is cached
 * across an ENGINE call or across two public entries. */
static int session_postcohort_readers(const SessionActorBootstrapLease*l){
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    const GscSession*s=l?l->session:NULL;
    return s&&(l->late_native_call==1||l->late_native_call==2)&&
        s->actor_bootstrap_enabled&&s->actor_program_enabled&&s->node_program_enabled&&s->node_program_admitted&&
        gsc_placed_postcohort_reader(l->late_current)&&
        G_Cod1PostCohortReaders(s->actor_bootstrap.map_certificate,s->node_script_selection.map_certificate,
            s->actor_program.current,s->node_program.current);
#else
    (void)l;return 0;
#endif
}
