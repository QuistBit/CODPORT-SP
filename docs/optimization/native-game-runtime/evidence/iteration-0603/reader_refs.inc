/* A single checked read of a GAME-owned ref table. No foreign call,
 * scheduling, task mutation or graph publication inside the loop. */
int gsc_session_postcohort_graph_refs(GscSession*s,uint64_t id,uint64_t receipt,
    const GscMapExecutionCertificate*map,const GscNodeScriptRef*refs,unsigned count){
    SessionActorBootstrapLease*l=session_cohort_active;
    size_t size;
    unsigned i;
    if(session_composed_owners_active||!l||!s||s!=l->session||id!=l->id||receipt!=l->late_receipt||
       !session_postcohort_readers(l))return -1;
    if(!refs||!count||count>2048||!gsc_session_postcohort_graph_map_matches(s,id,receipt,map))return 0;
    size=(size_t)count*sizeof(*refs);
    if(session_animation_namespace_private(s,refs,size)||!gsc_runtime_storage_separate(s->runtime,refs,size))return 0;
    for(i=0;i<count;i++){
        if(refs[i].cache&&!gsc_runtime_node_script_current(s->runtime,refs[i]))return 0;
    }
    return 1;
}
