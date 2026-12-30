int gsc_session_prediction_graph_bound(const GscSession *,uint64_t,uint64_t,
    const GscActorMethodRequest *,void (*)(uint64_t));
int gsc_session_prediction_graph_refs(GscSession *,uint64_t,uint64_t,
    const GscActorMethodRequest *,void (*)(uint64_t),GscMapExecutionCertificate,
    const GscNodeScriptRef *,unsigned);
