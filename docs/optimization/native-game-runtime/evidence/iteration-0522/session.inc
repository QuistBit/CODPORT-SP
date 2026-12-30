static int session_delete_handoff(void *context,const GscEntityExecutionCertificate *body){
    SessionDeleteTransactionLease *l=context;GscEntityExecutionCertificate copy;
    if(!l||!body||!l->active||!l->claimed||!l->backend.handoff||
       !gsc_runtime_storage_separate(l->runtime,body,sizeof(*body))||
       session_delete_overlap(body,sizeof(*body),l,sizeof(*l))||
       session_delete_overlap(body,sizeof(*body),l->session,sizeof(*l->session)))return 0;
    copy=*body;
    return session_delete_current(l)&&l->backend.handoff(l->backend.context,&copy)==1&&
        !memcmp(&copy,body,sizeof(copy))&&session_delete_current(l);
}
int gsc_session_vehicle_transfer_begin(const GscDeleteTransactionRequest *q,const GscDeleteTransactionServices *api){
    SessionDeleteTransactionLease *l;
    if(!q||!api||!q->vehicle_program||api->current!=session_delete_current||
       api->notify_death!=session_delete_death||api->handoff!=session_delete_handoff||
       !(l=api->context)||!l->active||l->claimed||l->facade!=api||l->request!=q||
       !l->expected||memcmp(q,l->expected,sizeof(*q)))return 0;
    l->claimed=1;
    return 1;
}
