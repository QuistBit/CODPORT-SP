/* Fixed, callback-free readers of already checked native rows. */
int gsc_placed_postcohort_reader(int (*)(void*));
int G_Cod1PostCohortReaders(GscMapExecutionCertificate,GscMapExecutionCertificate,
    int (*)(void*,uint64_t,uint64_t),int (*)(void*,uint64_t,uint64_t));
/* 1 current, 0 stale, -1 use the ordinary checked calls with their
 * original callback boundaries. No lease escapes to the caller. */
int gsc_session_postcohort_graph_refs(struct GscSession*,uint64_t,uint64_t,
    const GscMapExecutionCertificate*,const GscNodeScriptRef*,unsigned);
