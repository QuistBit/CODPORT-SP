/* A type-17 self can finish the current interpreter invocation. The
 * execution certificate below is a proof of the retained physical body only.
 * V_ENTITY validation, methods, fields and script lookup use their normal
 * checks. This proof never crosses the return from run_selected_task. */
static int returning_self(const GscRuntime *r,const Task *t,const GscEntityRef *q){
    return t->returned_body.serial&&r->executing_task==t&&
        t->returned_serial==t->serial&&t->status!=TASK_DEAD&&
        state_ref_equal(&t->returned_body.owner,q);
}
static int returning_body_current(GscRuntime *r,Task *t,uint64_t root){
    GscEntityExecutionCertificate copy=t->returned_body;int ok;
    if(!returning_self(r,t,&copy.owner)||!copy.current||r->entity_prepare_busy||r->entity_certificate_busy)
        return rfail(r,0,"returned body outside its active interpreter invocation");
    r->entity_certificate_busy=1;ok=copy.current(&copy.owner,copy.serial);r->entity_certificate_busy=0;
    if(!r237_owner_current(r,root)||r->error[0]||
       memcmp(&copy,&t->returned_body,sizeof(copy))||!returning_self(r,t,&copy.owner))
        return rfail(r,0,"returned body or VM invocation changed");
    if(ok==1)return 1;
    if(ok!=0)return rfail(r,0,"unexpected retained body result");
    r54_dirty_mark_task(r,t);entity_task_retire(t);return 0;
}
