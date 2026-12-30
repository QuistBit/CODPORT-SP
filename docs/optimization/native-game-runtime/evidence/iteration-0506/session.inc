int gsc_session_prediction_graph_bound(const GscSession *s,uint64_t id,uint64_t receipt,
    const GscActorMethodRequest *q,void (*retire)(uint64_t)) {
    return session_method_graph_bound(s,id,receipt,q,retire,GSC_ACTOR_PREDICT_ORIGIN_ANGLES);
}
/* The current invocation may borrow exactly the authored node it passed.
 * No VM call, mutation or scheduling authority follows from this query. */
int gsc_session_chain_graph_bound(const GscSession *s,uint64_t id,uint64_t receipt,
    const GscActorMethodRequest *q,void (*retire)(uint64_t)) {
    return session_method_graph_bound(s,id,receipt,q,retire,GSC_SENTIENT_SET_FRIENDLY_CHAIN) &&
        q->operand.node.epoch && q->operand.node.generation==1 &&
        q->operand.node.index<GSC_NODE_QUERY_CAPACITY;
}
int gsc_session_chain_graph_ref(GscSession *s,uint64_t id,uint64_t receipt,
    const GscActorMethodRequest *q,void (*retire)(uint64_t),GscMapExecutionCertificate map,
    GscNodeScriptRef ref) {
    if(!map.receipt || !map.current ||
       !gsc_session_chain_graph_bound(s,id,receipt,q,retire) ||
       q->operand.node.epoch!=map.receipt ||
       s->node_script_selection.map_certificate.receipt!=map.receipt ||
       s->node_script_selection.map_certificate.current!=map.current ||
       !session_node_scripts_current(s) ||
       !gsc_session_chain_graph_bound(s,id,receipt,q,retire))return 0;
    return (!ref.cache && !ref.entry) || gsc_runtime_node_script_current(s->runtime,ref);
}
