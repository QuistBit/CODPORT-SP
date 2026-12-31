/* R204 explicit death-before-free transaction. No scheduler entry, Task-status
 * bypass for unrelated methods, or public Session notification is introduced. */
int gsc_program_select_delete_transactions(GscProgram *g) {
    if(!g||g->invalid||g->linked||g->delete_transactions_selected||
       !g->entity_operations_selected||!g->endon_selected||!g->event_payload_syntax)return 0;
    g->delete_transactions_selected=1;return 1;
}
int gsc_runtime_select_delete_transactions(GscRuntime *r,const GscDeleteTransactionHost *host) {
    if(!r||!host||!host->invoke||r->started||r->advancing||r->executing_task||r->task_count||r->error[0]||
       !r->program->delete_transactions_selected||r->delete_transactions_enabled||
       !r->entity_operations_enabled||!r->endon_enabled||!r->event_payloads_enabled||
       !r->entities_enabled||!r->results_enabled||!r->lifetime_enabled||
       !gsc_runtime_storage_separate(r,host,sizeof(*host)))return 0;
    r->delete_transactions=*host;r->delete_transactions_enabled=1;return 1;
}
typedef struct {
    GscRuntime *runtime;Task *task;uint64_t serial;int now_ms,line,active,notified,current_busy;
    GscEntityRef owner,released;GscMapExecutionCertificate map;GscEntityExecutionCertificate body;
    const GscDeleteTransactionRequest *request;
    const GscDeleteTransactionServices *services;
} DeleteTransactionLease;
static int delete_transaction_current(void *context) {
    DeleteTransactionLease *l=context;GscRuntime *r=l?l->runtime:NULL;int ok;
    if(!l||!l->active||!r||r->delete_transaction_scope!=l||!r->entity_method_busy||r->error[0]||
       r->executing_task!=l->task||!l->task||l->task->serial!=l->serial||r->now_ms!=l->now_ms)return 0;
    if(l->current_busy||r->entity_prepare_busy||r->entity_certificate_busy)
        return rfail(r,l->line,"delete transaction map callback reentered");
    if(!l->map.receipt)return 1;
    l->current_busy=1;r->entity_certificate_busy=1;ok=l->map.current(l->map.receipt);
    r->entity_certificate_busy=0;l->current_busy=0;
    if(r->error[0])return 0;
    if(ok!=0&&ok!=1)return rfail(r,l->line,"invalid delete transaction map certificate result");
    return ok;
}
/* The ordinary validator consults the caller's execution certificate. That is
 * deliberately unsuitable after death endon canceled the caller: the actual
 * host result must still be proved against the exact receiver allocation. */
static int delete_transaction_entity_live(DeleteTransactionLease *l,const GscEntityRef*ref) {
    GscRuntime *r=l->runtime;GscEntityRef owner=*ref;int alive;
    if(!delete_transaction_current(l))return -1;
    if(r->entity_certificate_busy||r->entity_prepare_busy){rfail(r,l->line,"delete identity validation reentered");return -1;}
    r->entity_certificate_busy=1;alive=r->entities.validate(r->entities.user,&owner);r->entity_certificate_busy=0;
    if(r->error[0])return -1;
    if(!entity_ref_equal(&owner,ref)){rfail(r,l->line,"delete validator mutated borrowed owner");return -1;}
    if(alive!=0&&alive!=1){rfail(r,l->line,"invalid delete identity validation result");return -1;}
    return delete_transaction_current(l)?alive:-1;
}
static int delete_transaction_owner_live(DeleteTransactionLease*l){
    return delete_transaction_entity_live(l,&l->owner);
}
static int delete_transaction_external(DeleteTransactionLease *l,const void *p,size_t n) {
    return gsc_runtime_storage_separate(l->runtime,p,n)&&
        !Cod1ModelStringOverlap(p,n,l,sizeof(*l))&&
        !Cod1ModelStringOverlap(p,n,l->request,sizeof(*l->request))&&
        !Cod1ModelStringOverlap(p,n,l->services,sizeof(*l->services));
}
static int delete_transaction_release_turret(void*context,const GscEntityRef*gun){
    DeleteTransactionLease*l=context;GscEntityRef copy;
    if(!l||!gun||!l->notified||l->released.epoch||!delete_transaction_current(l)||
       l->request->vehicle_program||!l->runtime->native_turret_events_enabled||
       !l->runtime->program->map_turret_events||!delete_transaction_external(l,gun,sizeof(*gun)))return 0;
    copy=*gun;
    if(!copy.slot||!copy.generation||copy.slot==l->owner.slot||copy.epoch!=l->owner.epoch||
       delete_transaction_entity_live(l,&copy)!=1||!entity_ref_equal(gun,&copy))return 0;
    l->released=copy;
    return 1;
}
static int delete_transaction_death(void *context,char *error,size_t cap) {
    DeleteTransactionLease *l=context;GscRuntime *r=l?l->runtime:NULL;
    /* Deletion selects lifetime storage. A waiter can occupy any of its
     * stable slots, including slots beyond the legacy embedded task array.
     * A root map without a prior resource task can have serial zero. Store
     * serial+1 so zero only denotes an unmatched slot. task_acquire reserves
     * UINT64_MAX for exhaustion in this lifetime profile. */
    uint64_t local_waiters[GSC_LIFETIME_TASK_CAPACITY], *waiters=local_waiters;
    int n,matched,slots;
    if(!l||!r||!delete_transaction_external(l,error,cap))return 0;
    if(!delete_transaction_current(l))return 0;
    if(l->notified)return rfail(r,l->line,"delete death notification already attempted");
    slots=r->task_count;
    if(slots<0||slots>task_directory_limit(r))return rfail(r,l->line,"invalid delete task count");
    l->notified=1;
    if(delete_transaction_owner_live(l)!=1)return rfail(r,l->line,"delete death owner is stale or missing");
    if(slots>GSC_LIFETIME_TASK_CAPACITY){
        if((size_t)slots>SIZE_MAX/sizeof(*waiters))return rfail(r,l->line,"death waiter count overflow");
        waiters=GSC_RUNTIME_CALLOC((size_t)slots,sizeof(*waiters));
        if(!waiters)return rfail(r,l->line,"death waiter allocation failed");
    }else memset(waiters,0,(size_t)slots*sizeof(*waiters));
    for(n=0;n<slots;n++) {
        Task *t=task_at(r,n);
        if(payload_matches(t,&l->owner,"death")&&!endon_matches(r,t,&l->owner,"death")&&
           waittillmatch_matches(t,NULL,0))waiters[n]=t->serial+1;
    }
    matched=entity_notify_internal(r,&l->owner,"death");
    if(matched<0||r->error[0]){
        if(waiters!=local_waiters)GSC_RUNTIME_FREE(waiters);
        return 0;
    }
    /* Delivery has copied its payload and ended the wait. Consume only these
     * matched registrations, preserving each Task execution certificate. A
     * level observer may resume after free; owner-bound tasks still retire. */
    for(n=0;n<slots;n++) {
        Task *t=task_at(r,n);
        if(waiters[n]&&waiters[n]-1==t->serial&&t->status==TASK_READY&&
           t->event_scope==EVENT_ENTITY&&entity_ref_equal(&t->event_owner,&l->owner)&&
           !strcmp(t->event,"death"))clear_wait_owner(t);
    }
    if(waiters!=local_waiters)GSC_RUNTIME_FREE(waiters);
    if(!delete_transaction_current(l))return 0;
    if(error&&cap)error[0]=0;return 1;
}
/* The host has notified death and proved free of this exact allocation.
 * A controller MAIN waiting for killanimscript cannot wake on a destroyed
 * owner. Its transferred VM reference must die with the GAME actor. */
static int r243_main_task_owned(const GscRuntime *,const Task *,uint64_t);
static int delete_transaction_release_main(GscRuntime *r,const GscEntityRef *entity,int line){
    unsigned i;
    for(i=0;i<sizeof(r->r243_controller_main)/sizeof(r->r243_controller_main[0]);i++){
        R243ControllerMainOwner *owner=&r->r243_controller_main[i];
        Task *task;
        if(!owner->used||!state_ref_equal(&owner->entity,entity))continue;
        task=owner->task;
        if(!owner->receipt||owner->runtime!=r->array_token||
           !r243_main_task_owned(r,task,owner->task_serial)||task->retained_owner_refs!=1||
           !state_ref_equal(&owner->certificate.owner,entity)||
           memcmp(&owner->certificate,&task->certificate,sizeof(owner->certificate)))
            return rfail(r,line,"freed actor MAIN receipt or task identity changed");
        entity_task_retire(r,task);
        task->retained_owner_refs--;
        memset(owner,0,sizeof(*owner));
    }
    return 1;
}
/* Queue selection only revisits READY and SLEEP tasks. A different
 * notification on a freed entity, or an event awaited by its suspended
 * receiver, can never run another ownership check. Cancel those waits
 * at the successful free boundary, after death observers left TASK_EVENT.
 * Local variables containing an entity reference do not own a thread. */
static void delete_transaction_retire_waiters(GscRuntime *r,const GscEntityRef *owner){
    int n,k;
    for(n=0;n<r->task_count;n++){
        Task *t=task_at(r,n);
        if(t->status!=TASK_EVENT)continue;
        if(!(t->event_scope==EVENT_ENTITY&&entity_ref_equal(&t->event_owner,owner))&&
           !(t->initial_self.kind==V_ENTITY&&entity_ref_equal(&t->initial_self.entity,owner))){
            for(k=0;k<t->depth;k++)
                if(t->frames[k].self.kind==V_ENTITY&&entity_ref_equal(&t->frames[k].self.entity,owner))break;
            if(k==t->depth)continue;
        }
        entity_task_retire(r,t);
        clear_wait_owner(t);t->blast_wait_serial=0;
        memset(t->endon,0,sizeof(t->endon));t->endon_count=0;
    }
}
/* A successful conversion has already delivered death and uncached this
 * script reference. Unlike deletion it leaves a physical allocation alive.
 * Only the invoking task can receive a proof, never a waiting observer. */
static int delete_transaction_handoff(void *context,const GscEntityExecutionCertificate *input){
    DeleteTransactionLease *l=context;GscEntityExecutionCertificate body;int ok;
    if(!l||!input||!l->active||l->body.serial||!l->notified||!l->request->vehicle_program||
       !delete_transaction_external(l,input,sizeof(*input)))return 0;
    body=*input;
    if(!body.serial||!body.current||!entity_ref_equal(&body.owner,&l->owner)||
       delete_transaction_owner_live(l)!=0)return 0;
    l->body=body;
    l->runtime->entity_certificate_busy=1;ok=body.current(&body.owner,body.serial);l->runtime->entity_certificate_busy=0;
    if(ok==1&&!memcmp(&l->body,&body,sizeof(body))&&!memcmp(input,&body,sizeof(body))&&delete_transaction_current(l))return 1;
    return rfail(l->runtime,l->line,"retained vehicle body expired at script release");
}
static int delete_transaction_returning(DeleteTransactionLease *l){
    Task *t=l->task;int i,matched=0;
    if(!l->body.serial||!entity_ref_equal(&l->body.owner,&l->owner)||
       t!=l->runtime->executing_task||t->serial!=l->serial||t->status==TASK_DEAD)return 0;
    for(i=-1;i<t->depth;i++){
        const Value *self=i<0?&t->initial_self:&t->frames[i].self;
        if(self->kind==V_ENTITY&&entity_ref_equal(&self->entity,&l->owner))matched=1;
    }
    if(!matched)return 1;
    if(t->returned_body.serial)return 0;
    t->returned_body=l->body;t->returned_serial=l->serial;
    return 1;
}
/* Only the executing interpreter can prove that a nested receiver has
 * finished its final use. The proof needs the active continuation layout. */
static void delete_transaction_drop_final_self(const DeleteTransactionLease *);
static int delete_transaction_call(GscRuntime *r,const Value *receiver,int line,Value *out,int vehicle) {
    DeleteTransactionLease lease;GscDeleteTransactionRequest request,expected;
    GscDeleteTransactionServices services,original;char why[384];int ok=0,accepted,alive,finished;
    if(!r->delete_transactions_enabled||!receiver||receiver->kind!=V_ENTITY||!r->executing_task)
        return rfail(r,line,"delete transaction capability or entity receiver unavailable");
    if(r->delete_transaction_scope||r->entity_method_busy||r->entity_field_busy||r->entity_inheritance_busy||
       r->entity_prepare_busy||r->entity_certificate_busy)return rfail(r,line,"delete transaction callback reentered");
    memset(&lease,0,sizeof(lease));memset(&request,0,sizeof(request));memset(&services,0,sizeof(services));
    request.entity=receiver->entity;request.now_ms=r->now_ms;
    if(vehicle){
        if(!r->vehicle_methods_enabled||!(request.vehicle_program=gsc_runtime_program_identity(r)))
            return rfail(r,line,"vehicle conversion requires a current program");
        services.handoff=delete_transaction_handoff;
    }
    expected=request;
    r->entity_method_busy=1;finished=entity_method_finish(r,&request.entity,line);
    if(finished<0){r->entity_method_busy=0;return finished==-2;}
    lease.runtime=r;lease.task=r->executing_task;lease.serial=lease.task->serial;lease.now_ms=r->now_ms;
    lease.line=line;lease.active=1;lease.owner=request.entity;lease.map=lease.task->map_certificate;
    lease.request=&request;lease.services=&services;
    services.context=&lease;services.current=delete_transaction_current;services.notify_death=delete_transaction_death;
    if(!vehicle&&r->native_turret_events_enabled&&r->program->map_turret_events)
        services.release_turret=delete_transaction_release_turret;
    original=services;
    /* A live notify can consume a death subscription in-place. Keep
     * the original retirement path for that owner even after delivery. */
    const int deathEndon=endon_matches(r,lease.task,&lease.owner,"death");
    r->delete_transaction_scope=&lease;why[0]=0;
    accepted=r->delete_transactions.invoke(r->delete_transactions.user,&request,&services,why,sizeof(why));why[sizeof(why)-1]=0;
    if(r->error[0])goto done;
    if(memcmp(&request,&expected,sizeof(request))||memcmp(&services,&original,sizeof(services))) {
        rfail(r,line,"delete transaction host mutated borrowed request or services");goto done;
    }
    if(!delete_transaction_current(&lease)) {
        if(!r->error[0]){entity_task_retire(r,lease.task);ok=1;}goto done;
    }
    if(accepted!=1){rfail(r,line,"delete transaction refused: %s",why[0]?why:"host callback failed");goto done;}
    if(!lease.notified){rfail(r,line,"delete transaction omitted death notification");goto done;}
    alive=delete_transaction_owner_live(&lease);
    if(alive<0)goto done;
    if(alive){rfail(r,line,"delete transaction host left the receiver alive");goto done;}
    if(vehicle){
        ok=delete_transaction_returning(&lease);
        if(!ok){rfail(r,line,"vehicle script object handoff missing");goto done;}
    }else{
        ok=delete_transaction_release_main(r,&lease.owner,line);
        if(ok)delete_transaction_retire_waiters(r,&lease.owner);
        /* No scheduler entry inside GAME. The original gun allocation
         * remains live and the outgoing MAIN can no longer consume this. */
        if(ok&&lease.released.epoch){
            if(delete_transaction_entity_live(&lease,&lease.released)!=1||
               entity_notify_internal(r,&lease.released,"turretownerchange")<0||
               r->error[0]||!delete_transaction_current(&lease)){
                ok=rfail(r,line,"delete transaction lost released turret");goto done;
            }
        }
    }
    /* Host/death/current/absence proofs and owner-thread retirement finished.
     * No borrowed host state or provider call crosses this field-root commit. */
    if(ok)state_fields_retire_entity(r,&lease.owner);
    if(ok&&!vehicle&&!deathEndon)delete_transaction_drop_final_self(&lease);
done:
    lease.active=0;r->delete_transaction_scope=NULL;r->entity_method_busy=0;
    if(ok&&r->executing_task&&!refresh_state_context(r,r->executing_task))return 0;
    if(ok&&out)memset(out,0,sizeof(*out));return ok;
}
static int delete_transaction_invoke(GscRuntime *r,const Value *receiver,int line,Value *out){
    return delete_transaction_call(r,receiver,line,out,0);
}
