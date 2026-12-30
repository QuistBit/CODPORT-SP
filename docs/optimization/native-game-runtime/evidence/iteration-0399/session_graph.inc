/* A read within the active method. Do not enter Session again or reuse a
 * bootstrap or idle graph pin. The VM owns this stack until the host returns. */
int gsc_session_prediction_graph_bound(const GscSession *s,uint64_t id,uint64_t receipt,
    const GscActorMethodRequest *q,void (*retire)(uint64_t)) {
    const SessionActorMethodLease *l=s?s->actor_method_active:NULL;
    return l && id && receipt && retire && l->session==s && l->session_id==id &&
        q==&l->forwarded && q->method==GSC_ACTOR_PREDICT_ORIGIN_ANGLES &&
        !q->invalid_operands && !q->initializing && !l->checking &&
        s->node_graph_id==id && s->node_graph_receipt==receipt && s->node_graph_retire==retire &&
        !s->node_graph_pin && !s->node_graph_pin_id && !s->actor_graph_query &&
        s->node_scripts_enabled && s->node_script_phase==3 && !s->node_script_map_busy &&
        !s->node_program_busy && (!s->node_program_enabled || s->node_program_admitted) &&
        s->program && session_actor_method_scope(l);
}
int gsc_session_prediction_graph_refs(GscSession *s,uint64_t id,uint64_t receipt,
    const GscActorMethodRequest *q,void (*retire)(uint64_t),GscMapExecutionCertificate map,
    const GscNodeScriptRef *refs,unsigned count) {
    unsigned i;
    if(!refs || !count || count>2048 || !map.receipt || !map.current ||
       !gsc_session_prediction_graph_bound(s,id,receipt,q,retire) ||
       s->node_script_selection.map_certificate.receipt!=map.receipt ||
       s->node_script_selection.map_certificate.current!=map.current ||
       !session_node_scripts_current(s) ||
       !gsc_session_prediction_graph_bound(s,id,receipt,q,retire))return 0;
    /* Cache checks are pure. Do not replay all map callbacks per node. */
    for(i=0;i<count;++i)if((refs[i].cache || refs[i].entry) &&
        !gsc_runtime_node_script_current(s->runtime,refs[i]))return 0;
    return 1;
}
