/* R204 Session keeps the borrowed transaction facade internal to the active
 * native call. Public Session start/advance/notify/unload still reject reentry. */
static int session_delete_overlap(const void *a,size_t na,const void *b,size_t nb) {
    uintptr_t x=(uintptr_t)a,y=(uintptr_t)b;return a&&b&&na&&nb&&(x<=y?y-x<na:x-y<nb);
}
int gsc_session_select_r204_delete_transactions(GscSession *s,const GscDeleteTransactionHost *input,char *error,size_t cap) {
    if(!s||!input||session_delete_overlap(input,sizeof(*input),s,sizeof(*s))||
       session_delete_overlap(error,cap,s,sizeof(*s))||session_delete_overlap(input,sizeof(*input),error,cap))return 0;
    if(!input->invoke||s->busy||s->program||s->runtime||!s->execution_extensions||
       !s->entity_operations_enabled||s->delete_transactions_enabled)
        return session_reject(error,cap,"delete transaction requires idle selected R198 entity operations");
    s->delete_transactions=*input;s->delete_transactions_enabled=1;return 1;
}
typedef struct {
    GscSession *session;GscRuntime *runtime;uint64_t id;int now_ms,active;
    GscDeleteTransactionServices backend;int claimed;
    const GscDeleteTransactionRequest *expected;
    const GscDeleteTransactionRequest *request;
    const GscDeleteTransactionServices *facade;
} SessionDeleteTransactionLease;
static int session_delete_current(void *context) {
    SessionDeleteTransactionLease *l=context;GscSession *s=l?l->session:NULL;
    return l&&l->active&&s&&s->busy&&!s->abort_requested&&s->runtime==l->runtime&&
        s->view.session_id==l->id&&s->view.state==GSC_SESSION_RUNNING&&s->view.logical_ms==l->now_ms&&
        l->backend.current&&l->backend.current(l->backend.context);
}
static int session_delete_death(void *context,char *error,size_t cap) {
    SessionDeleteTransactionLease *l=context;
    if(!l||!gsc_runtime_storage_separate(l->runtime,error,cap)||
       session_delete_overlap(error,cap,l,sizeof(*l))||
       session_delete_overlap(error,cap,l->session,sizeof(*l->session))||
       session_delete_overlap(error,cap,l->request,sizeof(*l->request))||
       session_delete_overlap(error,cap,l->facade,sizeof(*l->facade)))return 0;
    if(!session_delete_current(l))return session_reject(error,cap,"delete death outside current Session transaction");
    if(!l->backend.notify_death(l->backend.context,error,cap))return 0;
    return session_delete_current(l);
}
static int session_delete_release_turret(void*context,const GscEntityRef*gun){
    SessionDeleteTransactionLease*l=context;
    GscEntityRef copy;
    if(!l||!gun||!l->active||l->claimed||!l->backend.release_turret||
       !l->expected||l->expected->vehicle_program||memcmp(l->expected,l->request,sizeof(*l->expected))||
       !gsc_runtime_storage_separate(l->runtime,gun,sizeof(*gun))||
       session_delete_overlap(gun,sizeof(*gun),l,sizeof(*l))||
       session_delete_overlap(gun,sizeof(*gun),l->session,sizeof(*l->session))||
       session_delete_overlap(gun,sizeof(*gun),l->request,sizeof(*l->request))||
       session_delete_overlap(gun,sizeof(*gun),l->facade,sizeof(*l->facade)))return 0;
    copy=*gun;
    return session_delete_current(l)&&l->backend.release_turret(l->backend.context,&copy)==1&&
       !memcmp(&copy,gun,sizeof(copy))&&session_delete_current(l);
}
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
static int session_delete_transaction(void *user,const GscDeleteTransactionRequest *input,
    const GscDeleteTransactionServices *services,char *error,size_t cap) {
    GscSession *s=user;SessionDeleteTransactionLease lease;
    GscDeleteTransactionRequest request,expected;GscDeleteTransactionServices facade,original;int ok;
    if(!s||!input||!services||!services->current||!services->notify_death||!s->delete_transactions_enabled||
       !s->delete_transactions.invoke||!s->runtime)return session_reject(error,cap,"delete outside selected Session transaction");
    memset(&lease,0,sizeof(lease));memset(&facade,0,sizeof(facade));request=*input;expected=request;
    lease.session=s;lease.runtime=s->runtime;lease.id=s->view.session_id;lease.now_ms=request.now_ms;
    lease.active=1;lease.backend=*services;lease.request=&request;lease.facade=&facade;lease.expected=&expected;
    facade.context=&lease;facade.current=session_delete_current;facade.notify_death=session_delete_death;
    if(request.vehicle_program){
        if(!s->vehicle_methods_enabled||!services->handoff)return 0;
        facade.handoff=session_delete_handoff;
    }else if(services->release_turret)facade.release_turret=session_delete_release_turret;
    original=facade;
    if(!session_delete_current(&lease)){lease.active=0;return session_reject(error,cap,"delete Session transaction lease expired");}
    ok=s->delete_transactions.invoke(s->delete_transactions.user,&request,&facade,error,cap);
    if(memcmp(&request,&expected,sizeof(request))||memcmp(&facade,&original,sizeof(facade))) {
        lease.active=0;return session_reject(error,cap,"delete host mutated borrowed Session request or services");
    }
    if(!session_delete_current(&lease)||(expected.vehicle_program&&!lease.claimed))ok=0;
    lease.active=0;return ok==1;
}
