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
