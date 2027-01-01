/* R88 private VM state. No engine pointers, raw-slot identity or native tags.
 * Fixed records own inline values; proved entity deletion retires its fields.
 * Other stale owners keep their existing Runtime lifetime. */
static int state_ref_equal(const GscEntityRef *a,const GscEntityRef *b) {
    return a->epoch==b->epoch&&a->slot==b->slot&&a->generation==b->generation;
}
static void task_retire_context(GscRuntime *r,Task *task) {
    /* The only transition into a retired context. Record both the loss
     * of runnable ownership and the eventual release of backing storage.
     * No dispatch or external callback occurs while the transition runs. */
    r54_dirty_mark_task(r,task);
    task->context_retired=1;task_retire_frames(task);task->status=TASK_DEAD;
    task_retirement_mark(r,task);
}
static void entity_task_retire(GscRuntime *r,Task *task) {
    task_retire_context(r,task);
    task->event_scope=EVENT_LEVEL;
    memset(&task->event_owner,0,sizeof(task->event_owner));task->event[0]=0;
}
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
    entity_task_retire(r,t);return 0;
}
/* The VM is always responsible for actual Actor ownership, including
 * task retirement and the post-call time-root check. The ordinary
 * certificate and the synchronous Session reader share this operation. */
static int entity_owner_current(GscRuntime *r,Task *task,uint64_t time_root){
    GscEntityExecutionCertificate copy;int current;
    if(!task->certificate.serial)return 1;
    if(task->status==TASK_DEAD)return 0;
    if(r->entity_prepare_busy||r->entity_certificate_busy)
        return rfail(r,0,"entity execution certificate callback reentered");
    copy=task->certificate;r->entity_certificate_busy=1;
    current=copy.current(&copy.owner,copy.serial);
    r->entity_certificate_busy=0;
    if(!r237_owner_current(r,time_root))return rfail(r,0,"time-root changed during entity execution certificate");
    if(r->error[0])return 0;
    if(current!=0&&current!=1)return rfail(r,0,"invalid entity execution certificate result");
    if(!current){entity_task_retire(r,task);}
    return current;
}
static int entity_certificate_read(GscRuntime *r,Task *task,
    GscActivationReader open,int *native) {
    int current;uint64_t time_root;
    if(!task)return 1;
    if(!r237_owner_enter(r,&time_root))return rfail(r,0,"Task has no current time-root allocation");
    if(!developer_runtime_read(r,open,native))return 0;
    if(!r237_owner_current(r,time_root))return rfail(r,0,"time-root changed during developer validation");
    /* GscMapDeveloperCurrent checks the live campaign program before its
     * final synchronous cvar reads. Only GAME's matching native binding
     * declares this relationship. It is valid in this invocation alone.
     * Keep validation of the namespace, Task, map and entity independent. */
    const GscReadOnlyContext *scan=&r->readonly_context;
    int checkedAnimationMap=0,checkedProgram=0;
    if(r->anim_data_enabled && r->animation_namespace_enabled &&
       !r->animation_refs_enabled && scan->frame_active &&
       r->readonly_entity_user==r->entities.user && r->readonly_entity_validate==r->entities.validate &&
       r->anim_data.receipt && r->anim_data.receipt==scan->animation.receipt &&
       r->anim_data.current==scan->animation.current){
        const GscProgram *g=r->program;
        int sameMap=task->map_certificate.receipt==r->anim_data.receipt &&
                    task->map_certificate.current==r->anim_data.current;
        int shared=r->native_readonly_scan==1 && r->map_actor_animations_enabled &&
            scan->developer_program.receipt==r->anim_data.receipt &&
            scan->developer_program.current==r->anim_data.current &&
            g->developer_selected && g->map_developer_selected &&
            !g->developer_value_only && !r->developer_admitted &&
            g->developer.certificate.receipt==scan->developer.receipt &&
            g->developer.certificate.current==scan->developer.current;
        if((sameMap||shared)&&scan->frame_active()){
            checkedAnimationMap=sameMap;
            /* No reference provider or other callback can intervene here.
             * Fall through to the regular validator for all errors. */
            checkedProgram=shared && task->status!=TASK_DEAD &&
                !r->entity_prepare_busy && !r->entity_certificate_busy &&
                animation_namespace_scope(r);
        }
    }
    if(native&&(!checkedProgram||!time_root))*native=0;
    if(r->anim_data_enabled&&!checkedProgram&&!anim_data_current(r,task))return 0;
    if(!r237_owner_current(r,time_root))return rfail(r,0,"time-root changed during animation validation");
    if(task->map_certificate.receipt) {
        GscMapExecutionCertificate map=task->map_certificate;
        if(task->status==TASK_DEAD)return 0;
        if(r->entity_prepare_busy||r->entity_certificate_busy)
            return rfail(r,0,"map execution certificate callback reentered");
        if(checkedAnimationMap && map.receipt==r->anim_data.receipt && map.current==r->anim_data.current){
            /* The animation check above already fenced this read. */
            current=1;
        }else{
            r->entity_certificate_busy=1;current=map.current(map.receipt);r->entity_certificate_busy=0;
            if(!r237_owner_current(r,time_root))return rfail(r,0,"time-root changed during map execution certificate");
        }
        if(r->error[0])return 0;
        if(current!=0&&current!=1)return rfail(r,0,"invalid map execution certificate result");
        if(!current){entity_task_retire(r,task);return 0;}
    }
    if(task->returned_body.serial){
        if(!returning_body_current(r,task,time_root))return 0;
        if(returning_self(r,task,&task->certificate.owner))return 1;
    }
    return entity_owner_current(r,task,time_root);
}
static int entity_certificate_current(GscRuntime *r,Task *task) {
    return entity_certificate_read(r,task,NULL,NULL);
}
static int entity_task_current(GscRuntime *r) {
    if(r->state_arena_busy||r->entity_prepare_busy||r->entity_certificate_busy)
        return rfail(r,0,"entity access during guarded host preparation");
    return !r->executing_task||entity_certificate_current(r,r->executing_task);
}
static int readonly_context_selected(const GscRuntime *,const Task *);
static int entity_validate_read(GscRuntime *r,const GscEntityRef *ref,int *current,int entered) {
    GscEntityRef original,borrowed;int alive,native;
    if(!ref)return 0;
    original=*ref;borrowed=original;
    if(!entered&&r->executing_task&&(r->anim_data_enabled||r->executing_task->certificate.serial||r->executing_task->map_certificate.receipt)&&
       !entity_certificate_current(r,r->executing_task))return 0;
    /* Only the bound GAME allocator is read synchronously after the entry
     * certificate. Generic hosts and failed reads retain the ordered fences. */
    native=entered || (current && r->native_readonly_scan && r->executing_task &&
           r->executing_task->status!=TASK_DEAD && r->readonly_context.frame_active &&
           readonly_context_selected(r,r->executing_task));
    alive=r->entities.validate(r->entities.user,&borrowed);
    if(!state_ref_equal(&borrowed,&original))
        return rfail(r,0,"entity validator mutated its borrowed identity");
    if(native && alive==1 && !r->error[0]){*current=1;return 1;}
    if(r->executing_task&&(r->anim_data_enabled||r->executing_task->certificate.serial||r->executing_task->map_certificate.receipt))
        (void)entity_certificate_current(r,r->executing_task);
    return alive;
}
static int entity_validate(GscRuntime *r,const GscEntityRef *ref) {
    return entity_validate_read(r,ref,NULL,0);
}
static int state_entity_live_read(GscRuntime *r,const GscEntityRef *ref,int entered) {
    GscEntityRef copy;int alive,current=0;
    if(!ref||!ref->epoch||!ref->generation)return 0;
    copy=*ref;alive=entity_validate_read(r,&copy,&current,entered)==1;
    if(current)return 1;
    if(r->executing_task&&!entity_certificate_current(r,r->executing_task)&&r->error[0])return -1;
    return r->error[0]?-1:alive;
}
static int state_entity_live(GscRuntime *r,const GscEntityRef *ref) {
    return state_entity_live_read(r,ref,0);
}
static int refresh_state_context(GscRuntime *,Task *);
static int readonly_receivers_live(GscRuntime *,Task *,int *);
#include "gsc_vm_entity_fields.inc"
#include "gsc_vm_entity_methods.inc"
/* The captured physical slot is only a hint. Re-read the current
 * directory on every scope check, before dereferencing a borrowed Task.
 * Never retain an address in extra_tasks across an allocation. */
static int actor_query_member(const GscRuntime *r,const Task *t,unsigned slot){
    if(slot && slot<=NOTIFY_SLOTS && r->lifetime_enabled && r->expand_map_tasks &&
       r->task_count>0 && slot<=(unsigned)r->task_count &&
       (slot<=GSC_LIFETIME_TASK_CAPACITY || (r->extra_tasks && r->extra_capacity>0 &&
        slot-GSC_LIFETIME_TASK_CAPACITY<=(unsigned)r->extra_capacity)) &&
       task_at(r,(int)slot-1)==t)return 1;
    return task_member(r,t);
}
/* The caller owns an immediately preceding task certificate. The
 * receiver itself is still a new value and must be checked live. */
static int state_receiver_after_entry(GscRuntime *r,const Value *receiver,int line,int *allocationRead) {
    int alive;
    if(allocationRead)*allocationRead=0;
    if(!r->state_enabled||!receiver)return rfail(r,line,"state receiver is unavailable");
    if(receiver->kind==V_HUDELEM)return hud_receiver(r,receiver,line);
    if(receiver->kind==V_LEVEL)return 1;
    if(receiver->kind==V_ANIM)return anim_data_value_valid(r,receiver)&&anim_data_current(r,r->executing_task)?1:0;
    if(receiver->kind==V_STRUCT&&world_handle(r,receiver->object))
        return rfail(r,line,"WORLD receiver requires native class authority");
    if(receiver->kind==V_STRUCT)return struct_value_valid(r,receiver)?1:
        rfail(r,line,"state structure receiver is invalid or belongs to another runtime");
    if(receiver->kind==V_VEHICLE_NODE){if(!vehicle_node_value_live(r,receiver,line,&alive))return 0;return alive?1:rfail(r,line,"vehicle-node receiver is stale");}
    if(receiver->kind==V_NODE){
        if(!node_value_live(r,receiver,line,&alive))return 0;
        return alive?1:rfail(r,line,"path-node receiver is stale");
    }
    if(receiver->kind!=V_ENTITY)return rfail(r,line,"state field/script receiver requires an entity or level");
    /* entity_task_current above already fenced this operation. The selected
     * validator reads the bound allocation table only, as in refresh_state_context.
     * Allocation loss and generic bindings retain the exit fence. */
    if(r->executing_task && r->readonly_context.frame_active &&
       readonly_context_selected(r,r->executing_task)){
        Task *task=r->executing_task;
        GscEntityRef original=receiver->entity,borrowed=original;
        int read=0,owners=1;
        alive=original.epoch && original.generation &&
              r->entities.validate(r->entities.user,&borrowed)==1;
        if(!state_ref_equal(&borrowed,&original))
            return rfail(r,line,"entity validator mutated its borrowed identity");
        if(alive && !r->error[0])owners=readonly_receivers_live(r,task,&read);
        if(r->native_readonly_scan && alive && owners && !r->error[0]){
            /* Report only the bound allocation scan, including this new
             * receiver and every live self. Generic validation, lifetime
             * loss and the fallback certificate never produce this flag. */
            if(allocationRead)*allocationRead=1;
            return 1;
        }
        if(!entity_certificate_current(r,task)||r->error[0])return 0;
        if(!alive)return rfail(r,line,"state receiver is stale or missing");
        if(!owners){entity_task_retire(r,task);}
        return 1;
    }
    alive=state_entity_live(r,&receiver->entity);
    if(alive!=1)return entity_task_current(r)?rfail(r,line,"state receiver is stale or missing"):0;
    if(r->executing_task&&!refresh_state_context(r,r->executing_task))return 0;
    return 1;
}
static int state_receiver(GscRuntime *r,const Value *receiver,int line) {
    return entity_task_current(r)&&state_receiver_after_entry(r,receiver,line,NULL);
}
/* WORLD is issued by the class directory. An old object retains its
 * fields after the cache is retired. A field owner alone never authorizes
 * a method, a thread or an event on that object. */
static int state_field_owner(GscRuntime *r,const Value *receiver,int line) {
    if(!receiver||receiver->kind!=V_STRUCT||!world_handle(r,receiver->object))
        return state_receiver(r,receiver,line);
    if(!entity_task_current(r))return 0;
    return r->state_enabled&&struct_value_valid(r,receiver)?1:
        rfail(r,line,"invalid WORLD field owner or runtime token");
}
static int state_field_receiver(GscRuntime *r,const Value *receiver,const char *name,int line) {
    if(!state_field_owner(r,receiver,line))return 0;
    if(receiver->kind==V_STRUCT&&world_handle(r,receiver->object)) {
        /* R168: no registered name may fall through to a private field.
         * Reference and control providers are separate from scalar fields. */
        static const char *const registered[]={
            "enemy","grenade","origin","angles","target","targetname",
#include "gsc_entity_native_fields.inc"
        };
        size_t n;
        if(!name||!name[0])return rfail(r,line,"missing WORLD field name");
        for(n=0;n<sizeof(registered)/sizeof(registered[0]);++n)
            if(control_field_equal(name,registered[n]))
                return rfail(r,line,"registered WORLD field requires native class authority");
    }
    return 1;
}
static int state_field_match(const GscRuntime *r,const StateField *field,
                             const Value *receiver,const char *name){
    return field->used&&field->owner_kind==receiver->kind&&
           (receiver->kind==V_LEVEL||
            (receiver->kind==V_HUDELEM?hud_ref_equal(&field->hud_owner,&receiver->hud):
             receiver->kind==V_VEHICLE_NODE?vehicle_node_ref_equal(&field->vehicle_owner,&receiver->vehicle_node):
             receiver->kind==V_NODE?node_ref_equal(&field->node_owner,&receiver->node):
            (receiver->kind==V_STRUCT||receiver->kind==V_ANIM)?field->struct_owner==receiver->object:
             state_ref_equal(&field->owner,&receiver->entity)))&&
           (r->controls_enabled?control_field_equal(field->name,name):!strcmp(field->name,name));
}
static int state_field_index(GscRuntime *r,const Value *receiver,const char *name) {
    int n,end=state_fields_scan_end(r);
    if(state_fields_indexed(r)&&name&&receiver){
        int kind=receiver->kind,previous=0;
        unsigned bucket=state_field_bucket(kind,kind==V_LEVEL?0:
            kind==V_HUDELEM?receiver->hud.index:
            kind==V_VEHICLE_NODE?receiver->vehicle_node.index:
            kind==V_NODE?receiver->node.index:
            (kind==V_STRUCT||kind==V_ANIM)?receiver->object:receiver->entity.slot,name);
        int slot=r->field_heads[bucket];
        while(slot&&slot>previous&&slot<=end){
            n=slot-1;
            if(state_field_match(r,r->state_fields+n,receiver,name))return n;
            previous=slot;slot=r->field_next[n];
        }
        if(!slot)return -1;
    }
    for(n=0;n<end;n++)if(state_field_match(r,r->state_fields+n,receiver,name))return n;
    return -1;
}
/* A committed deletion owns this callback-free retirement boundary. Keep
 * indices/high-water storage stable: removing the exact old incarnation's
 * fields also drops its array roots, without touching live aliases or Tasks. */
static void state_fields_retire_entity(GscRuntime *r,const GscEntityRef *owner) {
    int n,end=state_fields_scan_end(r);
    for(n=0;n<end;n++) {
        StateField *field=r->state_fields+n;
        if(field->used&&field->owner_kind==V_ENTITY&&state_ref_equal(&field->owner,owner))
            state_field_erase(r,n);
    }
}
/* A native corpse can leave GAME without a script delete transaction.
 * A validated new spawn proves that lower generations of this slot in
 * the same map have retired. Never follow or clear values held by other
 * owners, including level aliases to the previous allocation. */
static void state_fields_retire_predecessors(GscRuntime *r,const GscEntityRef *current) {
    int n,end=state_fields_scan_end(r);
    if(current->generation<=1)return;
    for(n=0;n<end;++n){
        const StateField *field=r->state_fields+n;
        if(field->used&&field->owner_kind==V_ENTITY&&field->owner.epoch==current->epoch&&
           field->owner.slot==current->slot&&field->owner.generation<current->generation)
            state_field_erase(r,n);
    }
}
/* Unregistered HUD properties belong to the script allocation. Retire
 * its array roots on destruction, even if a stale script alias survives. */
static void state_fields_retire_hud(GscRuntime *r,const GscHudElemRef *owner){
    int n,end=state_fields_scan_end(r);
    for(n=0;n<end;n++){
        StateField *field=r->state_fields+n;
        if(field->used&&field->owner_kind==V_HUDELEM&&hud_ref_equal(&field->hud_owner,owner))
            state_field_erase(r,n);
    }
}
static int state_field_value_read(GscRuntime *r,const Value *receiver,const char *name,
                                  int line,Value *out,int property,int *checked,int entry) {
    int index,classified=0;
    if(checked)*checked=0;
    if(r->executing_task&&r->executing_task->status==TASK_DEAD)return 0;
    if(receiver->kind==V_ENTITY) {
        /* Classification can supply a read only for the VM table.
         * All provider paths below discard it before dispatch. */
        /* Only the resumed native read path supplies checked, immediately
         * after state_receiver_after_entry. Ordinary reads pass 0. */
        int native=entity_field_classify_read(r,&receiver->entity,name,line,&classified,
            checked?(eval_run(entry)?EVAL_RUN:EVAL_LOCAL):0);
        if(native<0)return 0;
        if(native==GSC_ENTITY_FIELD_REFERENCE || native==GSC_ENTITY_FIELD_ASSIGNABLE_REFERENCE)
            return entity_field_read_reference(r,&receiver->entity,name,line,out,checked);
        if(native==GSC_ENTITY_FIELD_VALUE)return entity_field_read(r,&receiver->entity,name,line,out,checked);
    }
    if(r->controls_enabled&&receiver->kind==V_ENTITY&&control_metadata_name(name))
        return bridge_control_string(r,receiver,name,line,out);
    if(receiver->kind==V_ENTITY&&property>=0){
        if(!bridge_property_read(r,receiver,property,line,out))return 0;
        if(property==ENTITY_PROPERTY_ORIGIN&&r->damage.invoke)
            damage_origin_capture(r,&receiver->entity,out->vector);
        return 1;
    }
    index=state_field_index(r,receiver,name);
    memset(out,0,sizeof(*out));
    if(index>=0)*out=r->state_fields[index].value;
    /* A single result can be tested alongside the empty array returned
     * by a failed lookup. Keep native and explicit script fields first,
     * and only supply the implicit size after validating the entity. */
    else if(r->arrays_enabled&&receiver->kind==V_ENTITY&&control_field_equal(name,"size"))
        scalar_integer(out,1);
    else if(receiver->kind==V_VEHICLE_NODE)return vehicle_node_field_read(r,receiver,name,line,out);
    if(checked)*checked=classified;
    return 1;
}
static int state_field_value(GscRuntime *r,const Value *receiver,const char *name,
                             int line,Value *out,int property,int *checked) {
    return state_field_value_read(r,receiver,name,line,out,property,checked,0);
}
static int state_field_read(GscRuntime *r,const Value *receiver,const char *name,
                            int line,Value *out) {
    int property=control_property_descriptor(r->program,name);
    if(receiver&&receiver->kind==V_HUDELEM&&hud_elem_field(name))return hud_field_read(r,receiver,name,line,out);
    if(receiver&&receiver->kind==V_NODE){
        int index;
        /* Read through the live registry first. Never substitute script state
         * for a stale node, a malformed map value or an absent native field. */
        if(!node_field_read(r,receiver,name,line,out))return 0;
        if(out->kind==V_UNDEFINED&&!node_native_field(name)&&
           (index=state_field_index(r,receiver,name))>=0)*out=r->state_fields[index].value;
        return 1;
    }
    if(!state_field_receiver(r,receiver,name,line))return 0;
    return state_field_value(r,receiver,name,line,out,property,NULL);
}
/* Match console_statement's spelling and its campaign-only capability.
 * Receivers and operands have already run. Keep ordinary field reads,
 * arithmetic and script string conversion strict. */
static int console_missing_enabled(const GscRuntime *r,const Expr *e) {
    return e->console_display&&r->console_int32_enabled&&r->state_enabled&&
           r->program->r232_source_float_selected;
}
static int state_expression_field(GscRuntime *r,const Value *owner,const Expr *e,
                                  int line,Value *out) {
    if(owner->kind==V_UNDEFINED&&console_missing_enabled(r,e)) {
        memset(out,0,sizeof(*out));
        return 1;
    }
    return state_field_read(r,owner,e->name,line,out);
}
static int console_append_missing(const GscRuntime *r,const Expr *e,const Value *prefix,Value *suffix) {
    if(prefix->kind!=V_STRING||e->kind!=E_BINARY||e->op!='+'||!console_missing_enabled(r,e))return 0;
    memset(suffix,0,sizeof(*suffix));
    suffix->kind=V_STRING;
    memcpy(suffix->str,"undefined",sizeof("undefined"));
    return 1;
}
static int state_field_commit(GscRuntime *r,const Value *receiver,const char *name,
                              const Value *value,int line,int entry) {
    StateField copy;int n,index,property=control_property_descriptor(r->program,name);
    if(receiver&&receiver->kind==V_HUDELEM&&hud_elem_field(name))return hud_field_write(r,receiver,name,value,line);
    if(receiver&&receiver->kind==V_VEHICLE_NODE&&vehicle_node_field_builtin(name))return rfail(r,line,"vehicle-node builtin field write is not qualified");
    if(value&&animation_namespace_kind(value->kind)&&!animation_namespace_value_valid(r,value))return rfail(r,line,"invalid animation metadata field value");
    if(value&&value->kind==V_ANIMATION&&!animation_value_valid(r,value))return rfail(r,line,"invalid animation reference field value");
    if(value&&value->kind==V_ANIM)return rfail(r,line,"whole anim owner field value is unsupported");
    if(!value||!name||!name[0]||strlen(name)>=sizeof(copy.name)||
       value->kind<V_UNDEFINED||
       (animation_namespace_kind(value->kind)?!animation_namespace_value_valid(r,value):value->kind==V_HUDELEM?!hud_value_valid(r,value):value->kind==V_VEHICLE_NODE?!vehicle_node_value_valid(r,value):value->kind==V_NODE?!node_value_valid(r,value):value->kind==V_ANIMATION?!animation_value_valid(r,value):value->kind==V_STRUCT?!struct_value_valid(r,value):
        value->kind>(r->objectives_enabled?V_LOCALIZED_STRING:r->function_refs_enabled?V_FUNCTION:r->arrays_enabled?V_ARRAY:V_LEVEL)))
        return rfail(r,line,"invalid state field value or name");
    if(value->kind==V_FUNCTION&&!function_value_valid(r,value))return rfail(r,line,"invalid function reference state value");
    /* A direct plain store can consume the pending expression's proof.
     * Always validate the actual receiver and its allocation, including
     * when the opening guard covered this exact Actor. The assignment
     * ends the run unconditionally before any setter is invoked. */
    if(eval_run(entry)&&receiver&&(receiver->kind==V_LEVEL||receiver->kind==V_ENTITY)&&
       !r->error[0]&&!r->state_arena_busy&&!r->entity_prepare_busy&&!r->entity_certificate_busy){
#if GSC_EVAL_VERIFY
        if(!entity_task_current(r))return rfail(r,line,"field assignment lost its task");
#endif
        if(!state_receiver_after_entry(r,receiver,line,NULL))return 0;
    }else{
        if(!state_field_receiver(r,receiver,name,line))return 0;
    }
    if(r->executing_task&&r->executing_task->status==TASK_DEAD)return 1;
    if(receiver->kind==V_ENTITY) {
        /* state_field_receiver just renewed the task and this receiver.
         * Only the native classification can finish on that check. No
         * proof is passed into a setter or a later assignment. */
        int native=entity_field_classify_read(r,&receiver->entity,name,line,NULL,1);
        if(native<0)return r->executing_task&&r->executing_task->status==TASK_DEAD&&!r->error[0];
        if(native==GSC_ENTITY_FIELD_ASSIGNABLE_REFERENCE)
            return entity_field_write_reference(r,receiver,name,value,line);
        if(native==GSC_ENTITY_FIELD_REFERENCE)return rfail(r,line,"native entity reference field is read-only");
        if(native==GSC_ENTITY_FIELD_VALUE)return entity_field_write(r,&receiver->entity,name,value,line);
    }
    if(r->controls_enabled&&receiver->kind==V_ENTITY&&control_metadata_name(name))
        return rfail(r,line,"entity target/targetname metadata is read-only");
    if(receiver->kind==V_ENTITY&&property>=0)
        return bridge_script_property_write(r,receiver,property,value,line);
    if(receiver->kind==V_NODE){
        Value authored;
        /* Mission scripts mark positions through aliases returned by
         * getnode and getnodearray. Do not write to the path graph. */
        if(node_native_field(name))return rfail(r,line,"node metadata fields are read-only");
        if(!node_field_read(r,receiver,name,line,&authored))return 0;
        if(authored.kind!=V_UNDEFINED)return rfail(r,line,"authored node field is read-only");
    }
    if(value->kind==V_UNDEFINED&&(receiver->kind==V_NODE||
       (receiver->kind==V_STRUCT&&world_handle(r,receiver->object)))) {
        index=state_field_index(r,receiver,name);
        if(index>=0)state_field_erase(r,index);
        return 1;
    }
    /* Copy every input before a reserve may move the arena. */
    memset(&copy,0,sizeof(copy));copy.used=1;copy.owner_kind=receiver->kind;
    if(receiver->kind==V_ENTITY)copy.owner=receiver->entity;
    if(receiver->kind==V_HUDELEM)copy.hud_owner=receiver->hud;
    if(receiver->kind==V_VEHICLE_NODE)copy.vehicle_owner=receiver->vehicle_node;
    if(receiver->kind==V_NODE)copy.node_owner=receiver->node;
    if(receiver->kind==V_STRUCT||receiver->kind==V_ANIM)copy.struct_owner=receiver->object;
    str_copy(copy.name,sizeof(copy.name),name);copy.value=*value;
    index=state_field_index(r,receiver,name);
    if(index<0){if(!state_fields_reserve_free(r,1,line))return 0;
     for(n=state_fields_search_start(r);n<r->state_field_capacity;n++)if(!r->state_fields[n].used){index=n;break;}
     if(index<0)return rfail(r,line,"state arena reserved slot unavailable");
     /* Every lower slot is occupied. No callback or allocation occurs
      * between this ordered search and the publication directly below. */
     if(state_fields_indexed(r))r->field_dense_prefix=index;}
    state_field_publish(r,index,&copy);return 1;
}
static int state_field_write(GscRuntime *r,const Value *receiver,const char *name,
                             const Value *value,int line) {
    return state_field_commit(r,receiver,name,value,line,0);
}
/* The event owner is a pending wait, not self. Keep both initial ownership and
 * temporary receiver-call contexts alive across sleep/events/frame unwinding.
 * A stale context retires this whole task, never another task or reused slot. */
void gsc_runtime_bind_scan(GscRuntime *r, const GscReadOnlyContext *context,
    void *user, int (*validate)(void *, const GscEntityRef *), int native) {
    if (!r || !context || !validate || r->started || r->executing_task ||
        r->error[0] || r->entity_certificate_busy || r->entity_prepare_busy ||
        r->entities.user != user || r->entities.validate != validate ||
        !context->map.current || !context->map.receipt ||
        !context->animation.current || !context->animation.receipt ||
        !context->developer.current || !context->developer.receipt) return;
    r->readonly_context = *context;
    r->native_readonly_scan = native;
    r->readonly_entity_user = user;
    r->readonly_entity_validate = validate;
}
void gsc_runtime_bind_readonly_context(GscRuntime *r, const GscReadOnlyContext *context,
    void *user, int (*validate)(void *, const GscEntityRef *)) {
    gsc_runtime_bind_scan(r,context,user,validate,0);
}
static int readonly_certificate_matches(const GscMapExecutionCertificate *a,
    const GscMapExecutionCertificate *b) {
    return a->receipt == b->receipt && a->current == b->current;
}
/* Independent campaign programs keep the captured developer callback
 * in the immutable program. A turret admission owns a separate copy. */
static int readonly_developer_selected(const GscRuntime*r,const GscReadOnlyContext*c){
    const GscProgram*g=r->program;
    if(g->developer_value_only)return r->developer_admitted&&
        readonly_certificate_matches(&r->developer_admission.certificate,&c->developer);
    return r->native_readonly_scan&&c->frame_active&&r->map_actor_animations_enabled&&
        g->developer_selected&&g->map_developer_selected&&!r->developer_admitted&&
        readonly_certificate_matches(&g->developer.certificate,&c->developer);
}
/* Private Session bridge. Check the actual live binding on every read.
 * No frame callbacks, allocations or borrowed Runtime addresses escape. */
GscDeveloperAfterProgram gsc_runtime_namespace_developer(const GscRuntime *r,
    const GscProgram *program,const void *session,int (*validate)(void *,const GscEntityRef *),
    const GscMapExecutionCertificate *map,const GscMapExecutionCertificate *animation,
    const GscMapExecutionCertificate *developer) {
    const GscReadOnlyContext *c;
    if(!r||!program||!session||!validate||!map||!animation||!developer||
       r->program!=program||r->native_readonly_scan!=1||r->error[0]||
       !r->entities_enabled||r->entities.user!=session||r->readonly_entity_user!=session||
       r->entities.validate!=validate||r->readonly_entity_validate!=validate||
       !r->anim_data_enabled||!r->animation_namespace_enabled||r->animation_refs_enabled||
       program->developer_value_only)return NULL;
    c=&r->readonly_context;
    if(!c->developer_after_program||!c->actor_current||!c->map.current||
       !readonly_developer_selected(r,c)||!readonly_certificate_matches(&c->map,map)||
       !readonly_certificate_matches(&c->animation,animation)||
       !readonly_certificate_matches(&c->developer_program,animation)||
       !readonly_certificate_matches(&r->anim_data,animation)||
       !readonly_certificate_matches(&c->developer,developer))return NULL;
    return c->developer_after_program;
}
/* The published turret, touch and placed-model readers bind to the birth
 * generation of the original BSP allocation. Match the reader and the
 * issuing task only. The caller must still check the certificate before
 * the first allocation read, including the placed model's role check. */
static int readonly_bsp_thread(const GscRuntime *r,const Task *task) {
    const GscReadOnlyContext *c=&r->readonly_context;
    const GscEntityExecutionCertificate *cert=&task->certificate;
    if(!cert->current||(cert->current!=c->turret_current&&cert->current!=c->touch_current&&
       cert->current!=c->placed_model_current))return 0;
    if(r->executing_task!=task||!r->advancing||!r->execution_budget||
       !r->r237_frame_buckets_enabled||!r->r243_thread_start_enabled||
       r->placed_cohort||r->r55_breakdown_scope||r->stack_program.words||
       !task->serial||task->status!=TASK_READY||task->context_retired||
       !cert->owner.epoch||!cert->owner.generation||cert->serial!=cert->owner.generation||
       task->initial_self.kind!=V_ENTITY||
       !state_ref_equal(&cert->owner,&task->initial_self.entity))return 0;
    /* main and its pinned inline children execute before an R237 frame
     * opens. Verify the actual start root and clock in that interval. */
    if(r->r237_start_draining)return task->host_entry_pins&&gsc_runtime_model_starting(r);
    return r->r237_frame_open!=0;
}
static int readonly_context_selected(const GscRuntime *r, const Task *task) {
    const GscReadOnlyContext *c = &r->readonly_context;
    int owner=task->certificate.serial!=0;
    int actor=owner&&c->actor_current&&task->certificate.current==c->actor_current;
    if(c->frame_active&&!c->frame_active())return 0;
    if(owner&&!c->frame_active)return 0;
    /* These native object threads require the exact bootstrap map.
     * Validate the vehicle, damage trigger, spawner or model on entry.
     * An invalid model marks its old lifetime broken on this same check.
     * Do not carry that result over a script instruction or a host call. */
    if(owner&&!actor){
        if(!c->actor_current||!task->certificate.current||task->returned_body.serial||
           r->native_readonly_scan!=1||r->program->developer_value_only||
           !r->map_actor_animations_enabled||!c->map.receipt||
           !readonly_certificate_matches(&task->map_certificate,&c->map))return 0;
        if(task->certificate.current!=c->vehicle_current&&
           task->certificate.current!=c->damage_trigger_current&&
           task->certificate.current!=c->script_model_current&&
           task->certificate.current!=c->spawner_current&&
           !readonly_bsp_thread(r,task))return 0;
    }
    return c->map.current && r->executing_task == task &&
        r->entities.user == r->readonly_entity_user && r->entities.validate == r->readonly_entity_validate &&
        !r->error[0] && r->entities_enabled && r->anim_data_enabled &&
        r->animation_namespace_enabled && !r->animation_refs_enabled &&
        readonly_developer_selected(r,c) &&
        (readonly_certificate_matches(&task->map_certificate,&c->map) ||
         (actor && (!task->map_certificate.receipt ||
                    readonly_certificate_matches(&task->map_certificate,&c->animation)))) &&
        readonly_certificate_matches(&r->anim_data,&c->animation);
}
static int actor_same_native_reader(const GscRuntime *,const Task *,const GscEntityRef *);
/* Immediately after entity_task_current and a successful scope check.
 * A native campaign certificate already covers this animation namespace,
 * map and Actor. Only the exact same receiver and synchronous allocation
 * reader can use it. The allocation itself, the host validation and both
 * failure fences remain live. A new current() starts from scratch. */
static int actor_query_entry(const GscRuntime *r,const Task *t,const GscEntityRef *ref){
    const GscReadOnlyContext *c=&r->readonly_context;
    return actor_same_native_reader(r,t,ref)&&c->actor_current&&c->developer_after_program&&
        readonly_certificate_matches(&c->developer_program,&r->anim_data)&&
        readonly_context_selected(r,t);
}
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
/* Called only on the current invocation of an exact map Actor reader.
 * Session checked its namespace, live program, developer controls, map and
 * Actor program in that order. No validation result is stored on the
 * runtime or task. The allocation remains a separate read below the
 * command-specific guard. */
static int actor_frame_task_current(GscRuntime *r,Task *task){
    uint64_t stamp;
    if(r->state_arena_busy||r->entity_prepare_busy||r->entity_certificate_busy)
        return rfail(r,0,"entity access during guarded host preparation");
    if(!r237_owner_enter(r,&stamp))return rfail(r,0,"Task has no current time-root allocation");
    return entity_owner_current(r,task,stamp);
}
#endif
/* Qualify the provider without invoking an offered callback. The result
 * lives on the stack of a single current() and may only be used after the
 * actual task, namespace, receiver and call-scope checks have succeeded. */
typedef int (*ActorQueryValidator)(void *,const GscEntityRef *);
static ActorQueryValidator actor_query_program_validation(const GscRuntime *r,
    const Task *t,const GscEntityRef *owner,void *user,ActorQueryValidator validate,int stance){
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    extern ActorQueryValidator gsc_session_actor_query_validation(const GscRuntime *,
        const GscReadOnlyContext *,void *,ActorQueryValidator,const GscEntityRef *,ActorQueryValidator,int);
    const GscReadOnlyContext *c=&r->readonly_context;
    if(t&&t==r->executing_task&&t->status==TASK_READY&&r->program&&r->state_enabled&&
       !r->error[0]&&!r->state_arena_busy&&!r->entity_prepare_busy&&!r->entity_certificate_busy&&
       user&&user==r->entities.user&&user==r->readonly_entity_user&&
       r->entities.validate==r->readonly_entity_validate&&actor_same_native_reader(r,t,owner)&&
       (!t->map_certificate.receipt||readonly_certificate_matches(&t->map_certificate,&c->map)||
        readonly_certificate_matches(&t->map_certificate,&c->animation)))
        return gsc_session_actor_query_validation(r,c,user,r->entities.validate,owner,validate,stance);
#else
    (void)r;(void)t;(void)owner;(void)user;(void)validate;(void)stance;
#endif
    return NULL;
}
/* The selected Session validator only reads its state and the actual GAME
 * allocation table. No script, trap or event dispatch occurs inside this
 * scan. Only adjacent local VM operations that preserve all guarded
 * roots can share a successful native read. A callback or yield ends it. */
static int readonly_receivers_live(GscRuntime *r, Task *task, int *read_any) {
    int n;
    const GscEntityRef *last = NULL;
    for (n = -1; n < task->depth; ++n) {
        const Value *self = n < 0 ? &task->initial_self : &task->frames[n].self;
        if (self->kind == V_ENTITY) {
            GscEntityRef ref = self->entity;
            *read_any = 1;
            /* A chain of nested calls commonly carries the same self.
             * Only the bound native allocation read is side-effect free.
             * Nothing survives the return from this one receiver scan. */
            if (last && state_ref_equal(last,&ref)) continue;
            if (!ref.epoch || !ref.generation || r->entities.validate(r->entities.user,&ref) != 1)
                return 0;
            if (!state_ref_equal(&ref,&self->entity))
                return rfail(r,0,"entity validator mutated its borrowed identity");
            if (r->native_readonly_scan == 1) last = &self->entity;
        }
    }
    return 1;
}
static int refresh_state_context(GscRuntime *r,Task *task) {
    int n,alive;
    if(!r->state_enabled||task->status==TASK_DEAD)return 1;
    if(!entity_certificate_current(r,task))return !r->error[0];
    if (!task->returned_body.serial&&readonly_context_selected(r,task)) {
        int read_any = 0;
        alive = readonly_receivers_live(r,task,&read_any);
        if (!read_any) return 1;
        if (r->error[0]) return 0;
        if (r->native_readonly_scan && alive) return 1;
        if (!entity_certificate_current(r,task)) return !r->error[0];
        if (!alive) goto retired;
        return 1;
    }
    if(task->initial_self.kind==V_ENTITY&&!returning_self(r,task,&task->initial_self.entity)) {
        alive=state_entity_live(r,&task->initial_self.entity);
        if(alive<0)return 0;
        if(!alive)goto retired;
        if(!entity_certificate_current(r,task))return !r->error[0];
    }
    for(n=0;n<task->depth;n++)if(task->frames[n].self.kind==V_ENTITY&&!returning_self(r,task,&task->frames[n].self.entity)) {
        alive=state_entity_live(r,&task->frames[n].self.entity);
        if(alive<0)return 0;
        if(!alive)goto retired;
        if(!entity_certificate_current(r,task))return !r->error[0];
    }
    return 1;
retired:
    entity_task_retire(r,task);
    return 1;
}
