/* Only the current statement owns this route. Never call a scheduler
 * entry, release a frame or run a waiting task on the native call stack. */
int gsc_program_select_damage(GscProgram *g){
    if(!g||g->linked||g->invalid||g->damage_selected||!g->names_syntax||!g->event_payload_syntax)return 0;
    g->damage_selected=1;return 1;
}
int gsc_runtime_select_damage(GscRuntime *r,const GscDamageHost *h){
    if(!r||!h||r->started||r->advancing||r->error[0]||r->damage.invoke||
       !r->program->damage_selected||!r->entities_enabled||!r->event_payloads_enabled||
       !r->state_enabled||!r->structs_enabled||runtime_private_overlap(r,h,sizeof(*h))||!h->invoke)return 0;
    r->damage=*h;return 1;
}
typedef struct {
    GscRuntime *r;
    const GscProgram *program;
    Task *task;
    Frame *frame;
    int *budget;
    uint64_t serial,allocation,generation,root;
    int depth,pc,fn,bucket,line,posted,checking,failed;
    GscDamageRequest request,seal;
    GscDamageHost host;
    GscDamageFence fence;
    void *outer;
} DamageVm;
static DamageVm *damage_vm_call;
static uintptr_t damage_vm_nonce;
static int damage_vm_scope(DamageVm *b){
    GscRuntime *r=b->r;
    Task *t=b->task;
    return damage_vm_call==b&&!b->failed&&r->entity_method_busy&&r->advancing&&!r->error[0]&&
        r->execution_budget==b->budget&&r->executing_task==t&&t->serial==b->serial&&
        t->status==TASK_READY&&!t->context_retired&&t->depth==b->depth&&!t->wait_archive&&
        !t->r237_enqueued&&b->frame==t->frames+t->depth-1&&b->frame->allocation==b->allocation&&
        b->frame->fn==b->fn&&b->frame->pc==b->pc&&r->program==b->program&&
        r->array_token==b->seal.runtime&&r->now_ms==b->seal.now_ms&&
        r->r237_frame_generation==b->generation&&r237_owner_current(r,b->root)&&
        r237_bucket(r)==b->bucket&&r->damage.invoke==b->host.invoke&&r->damage.user==b->host.user&&
        !memcmp(&b->request,&b->seal,sizeof(b->seal));
}
static int damage_vm_final(void *opaque){
    DamageVm *b=opaque;
    return damage_vm_scope(b)&&entity_method_finish(b->r,&b->seal.owner,b->line)==1&&
        damage_vm_scope(b)&&(!b->fence||b->fence(b->outer)==1)&&damage_vm_scope(b);
}
static int damage_vm_gate(uintptr_t token,const GscDamageRequest *q,int action,int32_t take,
                          GscDamageFence fence,void *outer){
    DamageVm *b=damage_vm_call;
    Value values[2];
    int ok=0,hit=action==DD_DAMAGE;
    if(!b||!token||token!=damage_vm_nonce)return 0;
    if(b->checking||q!=&b->request||!fence||!outer||!damage_vm_scope(b)){b->failed=1;return 0;}
    b->checking=1;b->fence=fence;b->outer=outer;
    if(!damage_vm_final(b))goto done;
    if(action==DD_CHECK){ok=take==0;goto done;}
    if(action==DD_PREVENTED||action==DD_IGNORED){
        if(!b->posted&&!take){b->posted=action;ok=1;}
        goto done;
    }
    if(hit?(b->posted||take<=0):(action!=DD_DEATH||b->posted!=DD_DAMAGE||take))goto done;
    if(!world_object(b->r,b->seal.owner.epoch,values+hit))goto done;
    if(hit)scalar_integer(values,take);
    b->posted=action;
    ok=payload_deliver_guarded(b->r,&b->seal.owner,hit?"damage":"death",values,1+hit,
                               b->line,NULL,0,damage_vm_final,b)>=0&&damage_vm_scope(b);
done:
    b->fence=NULL;b->outer=NULL;b->checking=0;
    if(!ok)b->failed=1;
    return ok;
}
static int entity_damage_invoke(GscRuntime *r,const Value *receiver,const Value *args,int argc,int line){
    DamageVm b={0};Task *t=r->executing_task;
    int ok=0,k;
    if(!receiver||receiver->kind!=V_ENTITY||!receiver->entity.generation||!receiver->entity.epoch||
       !args||argc!=2||args[0].kind!=V_NUMBER||args[1].kind!=V_VECTOR)
        return rfail(r,line,"DoDamage requires a receiver, amount and source point");
    /* The inline root may be born with serial zero. Require a real
     * allocated task and an issued serial, then pin both by identity. */
    if(damage_vm_call||damage_vm_nonce==UINTPTR_MAX||!r->damage.invoke||!r->started||
       !r->r237_frame_buckets_enabled||!r->advancing||!r->execution_budget||
       !r->array_token||!t||t->serial>=r->next_serial||!task_member(r,t)||t->depth<=0||t->depth>MAX_FRAMES||
       r->entity_method_busy||r->entity_field_busy||r->entity_prepare_busy||
       r->entity_certificate_busy||r->entity_inheritance_busy||r->entity_sequence_busy)
        return rfail(r,line,"DoDamage requires an active nonreentrant statement");
    if(!scalar_float(r,args,line,&b.request.amount))return 0;
    for(k=0;k<3;++k){
        if(!isfinite(args[1].vector[k]))return rfail(r,line,"invalid source point");
        b.request.point[k]=args[1].vector[k];
    }
    b.r=r;b.program=r->program;b.task=t;b.serial=t->serial;b.depth=t->depth;
    b.frame=t->frames+b.depth-1;b.pc=b.frame->pc;b.fn=b.frame->fn;b.allocation=b.frame->allocation;
    b.generation=r->r237_frame_generation;b.root=r237_owner_stamp(r);b.bucket=r237_bucket(r);
    b.line=line;b.budget=r->execution_budget;b.host=r->damage;
    b.request.owner=receiver->entity;b.request.now_ms=r->now_ms;b.request.runtime=r->array_token;
    b.seal=b.request;
    ++damage_vm_nonce;damage_vm_call=&b;r->entity_method_busy=1;
    ok=b.allocation&&damage_vm_final(&b)&&
       b.host.invoke(b.host.user,&b.request,damage_vm_gate,damage_vm_nonce)==1&&
       b.posted&&damage_vm_final(&b);
    r->entity_method_busy=0;damage_vm_call=NULL;
    if(ok)return 1;
    if(t->context_retired&&t->status==TASK_DEAD&&!r->error[0])return 0;
    return rfail(r,line,"DoDamage command refused or retired");
}
