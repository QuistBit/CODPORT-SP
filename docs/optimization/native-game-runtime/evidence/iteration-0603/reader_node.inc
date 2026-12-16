 {
    int read=gsc_session_postcohort_graph_refs(s,id,receipt,&map,p->scripts,p->count);
    if(read>=0){ok=read==1&&Cod1NodePreparedOwner(p->registryEpoch);goto done;}
 }
