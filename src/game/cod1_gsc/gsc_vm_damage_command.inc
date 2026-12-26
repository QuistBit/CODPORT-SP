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
/* DoDamage and magicbullet both borrow the executing statement. The
 * command, frame and bucket must survive every call out to GAME. */
typedef struct {
    GscRuntime *r;
    const GscProgram *program;
    Task *task;
    Frame *frame;
    int *budget;
    uint64_t serial,allocation,generation,root;
    int depth,pc,fn,bucket,line;
} DamageActivation;
static int damage_activation_begin(DamageActivation *a,GscRuntime *r,int line){
    Task *t=r->executing_task;
    if(!r->started||!r->r237_frame_buckets_enabled||!r->advancing||!r->execution_budget||
       !r->array_token||!t||t->serial>=r->next_serial||!task_member(r,t)||t->depth<=0||t->depth>MAX_FRAMES||
       r->entity_method_busy||r->entity_field_busy||r->entity_prepare_busy||
       r->entity_certificate_busy||r->entity_inheritance_busy||r->entity_sequence_busy)return 0;
    a->r=r;a->program=r->program;a->task=t;a->serial=t->serial;a->depth=t->depth;
    a->frame=t->frames+a->depth-1;a->pc=a->frame->pc;a->fn=a->frame->fn;
    a->allocation=a->frame->allocation;a->generation=r->r237_frame_generation;
    a->root=r237_owner_stamp(r);a->bucket=r237_bucket(r);a->line=line;a->budget=r->execution_budget;
    return a->allocation!=0;
}
static int damage_activation_live(const DamageActivation *a,uint64_t runtime,int now){
    GscRuntime *r=a->r;
    Task *t=a->task;
    return r->entity_method_busy&&r->advancing&&!r->error[0]&&
        r->execution_budget==a->budget&&r->executing_task==t&&t->serial==a->serial&&
        t->status==TASK_READY&&!t->context_retired&&t->depth==a->depth&&!t->wait_archive&&
        !t->r237_enqueued&&a->frame==t->frames+t->depth-1&&a->frame->allocation==a->allocation&&
        a->frame->fn==a->fn&&a->frame->pc==a->pc&&r->program==a->program&&
        r->array_token==runtime&&r->now_ms==now&&r->r237_frame_generation==a->generation&&
        r237_owner_current(r,a->root)&&r237_bucket(r)==a->bucket;
}
typedef struct {
    DamageActivation activation;
    int posted,checking,failed;
    GscDamageRequest request,seal;
    GscDamageHost host;
    GscDamageFence fence;
    void *outer;
} DamageVm;
static DamageVm *damage_vm_call;
static uintptr_t damage_vm_nonce;
static int damage_vm_scope(DamageVm *b){
    GscRuntime *r=b->activation.r;
    return damage_vm_call==b&&!b->failed&&
        damage_activation_live(&b->activation,b->seal.runtime,b->seal.now_ms)&&
        r->damage.invoke==b->host.invoke&&r->damage.user==b->host.user&&
        !memcmp(&b->request,&b->seal,sizeof(b->seal));
}
static int damage_vm_final(void *opaque){
    DamageVm *b=opaque;
    return damage_vm_scope(b)&&entity_method_finish(b->activation.r,&b->seal.owner,b->activation.line)==1&&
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
    if(!world_object(b->activation.r,b->seal.owner.epoch,values+hit))goto done;
    if(hit)scalar_integer(values,take);
    b->posted=action;
    ok=payload_deliver_guarded(b->activation.r,&b->seal.owner,hit?"damage":"death",values,1+hit,
                               b->activation.line,NULL,0,damage_vm_final,b)>=0&&damage_vm_scope(b);
done:
    b->fence=NULL;b->outer=NULL;b->checking=0;
    if(!ok)b->failed=1;
    return ok;
}
/* Don't infer the vector producer from equal coordinates. The native
 * getter must run in this statement. A copied value, a nested call or
 * another native vector between the read and command has no such proof. */
static int damage_inline_operand(const GscProgram *g,int index,int depth){
    const Expr *e;
    if(index<0||index>=g->expr_count||depth>64)return 0;
    e=g->expr+index;
    switch(e->kind){
    case E_NUMBER:case E_VAR:return 1;
    case E_FIELD:
        return control_property_descriptor(g,e->name)<0&&damage_inline_operand(g,e->a,depth+1);
    case E_UNARY:return damage_inline_operand(g,e->a,depth+1);
    case E_INDEX:case E_BINARY:
        return damage_inline_operand(g,e->a,depth+1)&&damage_inline_operand(g,e->b,depth+1);
    default:return 0;
    }
}
static void damage_origin_capture(GscRuntime *r,const GscEntityRef *owner,const float *point){
    const GscProgram *g=r->program;
    const Task *t=r->executing_task;
    const Frame *f;
    const Instr *i;
    const Expr *e;
    DamageOriginRead *d=&r->damage_origin;
    d->allocation=0;
    if(!t||t->depth<=0||t->depth>MAX_FRAMES)return;
    f=t->frames+t->depth-1;
    if(f->pc<=0||f->pc>g->code_count||!f->allocation)return;
    i=&g->code[f->pc-1];
    if(i->kind!=I_METHOD||i->receiver_binding_kind!=GSC_RECEIVER_TARGET_ENTITY_NATIVE||
       i->receiver_native_target!=ENTITY_METHOD_DO_DAMAGE||i->argc!=2||
       i->args[1]<0||i->args[1]>=g->expr_count)return;
    e=g->expr+i->args[1];
    if(e->kind!=E_FIELD||control_property_descriptor(g,e->name)!=ENTITY_PROPERTY_ORIGIN||
       !damage_inline_operand(g,e->a,0)||!damage_inline_operand(g,i->args[0],0)||
       !damage_inline_operand(g,i->receiver,0))return;
    d->owner=*owner;d->serial=t->serial;d->depth=t->depth;
    d->fn=f->fn;d->pc=f->pc;d->allocation=f->allocation;
    d->generation=r->r237_frame_generation;d->now_ms=r->now_ms;
    memcpy(d->point,point,sizeof(d->point));
}
static int damage_origin_consume(const DamageActivation *a,const GscDamageRequest *q){
    DamageOriginRead *d=&a->r->damage_origin;
    int ok=d->allocation==a->allocation&&d->serial==a->serial&&d->depth==a->depth&&
           d->pc==a->pc&&d->fn==a->fn&&d->generation==a->generation&&d->now_ms==q->now_ms&&
           state_ref_equal(&d->owner,&q->owner)&&!memcmp(d->point,q->point,sizeof(q->point));
    d->allocation=0;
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
    if(damage_vm_call||damage_vm_nonce==UINTPTR_MAX||!r->damage.invoke||
       !damage_activation_begin(&b.activation,r,line))
        return rfail(r,line,"DoDamage requires an active nonreentrant statement");
    if(!scalar_float(r,args,line,&b.request.amount))return 0;
    for(k=0;k<3;++k){
        if(!isfinite(args[1].vector[k]))return rfail(r,line,"invalid source point");
        b.request.point[k]=args[1].vector[k];
    }
    b.host=r->damage;
    b.request.owner=receiver->entity;b.request.now_ms=r->now_ms;b.request.runtime=r->array_token;
    b.request.inline_owner_origin=damage_origin_consume(&b.activation,&b.request);
    b.seal=b.request;
    ++damage_vm_nonce;damage_vm_call=&b;r->entity_method_busy=1;
    ok=damage_vm_final(&b)&&
       b.host.invoke(b.host.user,&b.request,damage_vm_gate,damage_vm_nonce)==1&&
       b.posted&&damage_vm_final(&b);
    r->entity_method_busy=0;damage_vm_call=NULL;
    if(ok)return 1;
    if(t->context_retired&&t->status==TASK_DEAD&&!r->error[0])return 0;
    return rfail(r,line,"DoDamage command refused or retired");
}

int gsc_program_select_magicbullet(GscProgram *g){
    if(!g||g->linked||g->invalid||!g->damage_selected||g->magicbullet_selected)return 0;
    g->magicbullet_selected=1;return 1;
}
int gsc_runtime_select_magicbullet(GscRuntime *r,const GscShotHost *h){
    if(!r||!h||r->started||r->advancing||r->error[0]||r->magicbullet.invoke||
       !r->program->magicbullet_selected||!r->damage.invoke||runtime_private_overlap(r,h,sizeof(*h))||
       !h->invoke)return 0;
    r->magicbullet=*h;return 1;
}
typedef struct {
    DamageActivation activation;
    GscMapExecutionCertificate map;
    GscShotRequest request,seal;
    GscShotHost host;
    GscDamageFence fence;
    void *outer;
    GscEntityRef target,last;
    int checking,failed,finished,posted,canDie;
} ShotVm;
static ShotVm *shot_vm_call;
static uintptr_t shot_vm_nonce;
static int shot_vm_scope(ShotVm *b){
    GscRuntime *r=b->activation.r;
    Task *t=b->activation.task;
    return shot_vm_call==b&&!b->failed&&damage_activation_live(&b->activation,b->seal.runtime,b->seal.now_ms)&&
        (!b->seal.vehicle.epoch||(r->vehicle_methods_enabled&&!r->vehicle_spawn_busy&&
          b->seal.program==gsc_runtime_program_identity(r)))&&
        t->map_certificate.receipt==b->map.receipt&&t->map_certificate.current==b->map.current&&
        b->host.invoke==r->magicbullet.invoke&&b->host.user==r->magicbullet.user&&
        !memcmp(&b->request,&b->seal,sizeof(b->seal));
}
static int shot_vm_final(void *opaque){
    ShotVm *b=opaque;
    GscRuntime *r=b->activation.r;
    return shot_vm_scope(b)&&entity_certificate_current(r,b->activation.task)&&shot_vm_scope(b)&&
           (!b->seal.vehicle.epoch||event_owner_live(r,&b->seal.vehicle)==1)&&shot_vm_scope(b)&&
           (!b->target.generation||event_owner_live(r,&b->target)==1)&&shot_vm_scope(b)&&
           (!b->fence||b->fence(b->outer)==1)&&shot_vm_scope(b);
}
static int shot_vm_gate(uintptr_t token,const GscShotRequest *q,int action,GscEntityRef target,
                        int32_t take,GscDamageFence fence,void *outer){
    ShotVm *b=shot_vm_call;
    Value values[2];int ok=0,damage=action==SH_DAMAGE;
    if(!b||!token||token!=shot_vm_nonce)return 0;
    if(b->checking||q!=&b->request||!fence||!outer||b->finished||!shot_vm_scope(b)){
        b->failed=1;return 0;
    }
    b->checking=1;b->fence=fence;b->outer=outer;
    if(action==SH_CHECK||action==SH_DISCHARGE||action==SH_NO_SHOT){
        if(take||target.epoch||target.slot||target.generation||!shot_vm_final(b))goto done;
        if(action!=SH_CHECK){
            if((!q->valid_vectors&&!q->vehicle.epoch)||
               (action==SH_NO_SHOT&&(b->posted||q->vehicle.epoch)))goto done;
            b->finished=1;
        }
        ok=1;goto done;
    }
    if((!q->valid_vectors&&!q->vehicle.epoch)||!target.generation||target.epoch!=b->seal.epoch||
       (damage?take<=0:take!=0)||(action!=SH_DAMAGE&&action!=SH_DEATH&&action!=SH_TRIGGER)||
       (action==SH_DEATH&&(!b->canDie||!entity_ref_equal(&b->last,&target))))goto done;
    b->target=target;
    if(!shot_vm_final(b))goto done;
    if(q->vehicle.epoch){
        Value *source=values+damage;
        memset(source,0,sizeof(*source));
        source->kind=V_ENTITY;source->entity=q->vehicle;
    }else if(!world_object(b->activation.r,q->epoch,values+damage))goto done;
    if(damage)scalar_integer(values,take);
    ok=payload_deliver_guarded(b->activation.r,&b->target,damage?"damage":action==SH_TRIGGER?"trigger":"death",
        values,1+damage,b->activation.line,NULL,0,shot_vm_final,b)>=0&&shot_vm_scope(b);
    b->last=target;b->canDie=damage;b->posted=1;
done:
    memset(&b->target,0,sizeof(b->target));
    b->fence=NULL;b->outer=NULL;b->checking=0;
    if(!ok)b->failed=1;
    return ok;
}
/* Both producers borrow the same current time root. A vehicle chooses
 * its registered definition and flash poses in GAME, never from operands. */
static int shot_vm_invoke(GscRuntime *r,const Value *vehicle,const Value *args,int argc,int line){
    ShotVm b={0};Task *t=r->executing_task;char error[192]={0};int ok;
    const char *name=vehicle?"fireTurret":"magicbullet";
    if(!vehicle&&(argc!=3||!args||args[0].kind!=V_STRING||!args[0].str[0]||
       !memchr(args[0].str,0,sizeof(args[0].str))||strlen(args[0].str)>=sizeof(b.request.weapon)))
        return rfail(r,line,"magicbullet requires a weapon, start and destination");
    if(shot_vm_call||shot_vm_nonce==UINTPTR_MAX||!r->magicbullet.invoke||
       !damage_activation_begin(&b.activation,r,line)||!t->map_certificate.current||!t->map_certificate.receipt)
        return rfail(r,line,"%s requires a live map statement",name);
    b.host=r->magicbullet;b.map=t->map_certificate;
    b.request.runtime=r->array_token;b.request.epoch=b.map.receipt;b.request.now_ms=r->now_ms;
    if(vehicle){
        if(!r->vehicle_methods_enabled||r->vehicle_spawn_busy||vehicle->kind!=V_ENTITY||
           !vehicle->entity.slot||!vehicle->entity.generation||vehicle->entity.epoch!=b.request.epoch||
           !(b.request.program=gsc_runtime_program_identity(r)))
            return rfail(r,line,"fireTurret requires a current vehicle");
        b.request.vehicle=vehicle->entity;
    }else{
        memcpy(b.request.weapon,args[0].str,strlen(args[0].str)+1);
        /* GAME resolves the weapon before reporting bad vector operands.
         * Carry the result of the shape check without reading an inactive value. */
        if(args[1].kind==V_VECTOR&&args[2].kind==V_VECTOR){
            b.request.valid_vectors=1;
            for(int i=0;i<3;i++){
                if(!isfinite(args[1].vector[i])||!isfinite(args[2].vector[i])){b.request.valid_vectors=0;break;}
                b.request.start[i]=args[1].vector[i];b.request.destination[i]=args[2].vector[i];
            }
        }
    }
    b.seal=b.request;
    ++shot_vm_nonce;shot_vm_call=&b;r->entity_method_busy=1;
    ok=shot_vm_final(&b)&&b.host.invoke(b.host.user,&b.request,shot_vm_gate,shot_vm_nonce,error,sizeof(error))==1&&
       b.finished&&shot_vm_final(&b);
    r->entity_method_busy=0;shot_vm_call=NULL;
    if(ok)return 1;
    if(t->context_retired&&t->status==TASK_DEAD&&!r->error[0])return 0;
    error[sizeof(error)-1]=0;
    return rfail(r,line,"%s: %s",name,error[0]?error:"shot refused or retired");
}
static int magicbullet_invoke(GscRuntime *r,const Value *args,int argc,int line){
    return shot_vm_invoke(r,NULL,args,argc,line);
}
static int vehicle_fire_invoke(GscRuntime *r,const Value *receiver,int line){
    return shot_vm_invoke(r,receiver,NULL,0,line);
}
