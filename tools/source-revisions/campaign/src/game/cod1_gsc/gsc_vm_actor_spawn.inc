/* R101 typed actor-spawner dispatch. Construction is host-owned; this bridge
 * neither fabricates actor state nor re-enters the public notification API. */
static int actor_spawn_runtime_preflight(const GscProgram *g,const GscPreflightRange *range,
    const GscActorSpawnHost *host,char *error,size_t size) {
    int n;
    for(n=range->code_start;n<range->code_end;n++) {
        const Instr *i=&g->code[n];
        if(i->kind==I_METHOD&&i->receiver_binding_kind==GSC_RECEIVER_TARGET_ENTITY_NATIVE&&
           actor_spawn_native_descriptor(i->receiver_native_target)&&(!host||!host->prepare||!host->finish)) {
            if(error&&size)snprintf(error,size,"line %d: dospawn requires a complete actor-spawner capability",i->line);
            return 0;
        }
    }
    for(n=range->expr_start;n<range->expr_end;n++) {
        const Expr *e=&g->expr[n];
        if(e->kind==E_METHOD_CALL&&e->receiver_binding_kind==GSC_RECEIVER_TARGET_ENTITY_NATIVE&&
           actor_spawn_native_descriptor(e->receiver_native_target)&&(!host||!host->prepare||!host->finish)) {
            if(error&&size)snprintf(error,size,"line %d: dospawn requires a complete actor-spawner capability",e->line);
            return 0;
        }
    }
    return 1;
}
static int actor_spawn_finish(GscRuntime *r,const GscActorSpawnTicket *ticket,
    int published,int line) {
    GscActorSpawnTicket copy=*ticket;char error[256];int ok;
    error[0]=0;
    if(r->actor_spawn_finishing)return rfail(r,line,"recursive actor-spawner finalization");
    r->actor_spawn_finishing=&copy;r->actor_spawn_finish_published=published;
    ok=r->actor_spawners.finish(r->actor_spawners.user,&copy,published,error,sizeof(error));
    r->actor_spawn_finishing=NULL;r->actor_spawn_finish_published=0;
    error[sizeof(error)-1]=0;
    if(r->error[0])return 0;
    if(!ok)return rfail(r,line,"actor-spawner finalization: %s",error[0]?error:"host rejected ticket");
    return 1;
}
static int actor_spawn_context(GscRuntime *r) {
    if(r->error[0])return 0;
    return !r->executing_task||
        (refresh_state_context(r,r->executing_task)&&r->executing_task->status!=TASK_DEAD);
}
static int actor_spawn_expression(GscRuntime *r,int descriptor,const Value *receiver,const Value *args,
    int argc,int line,Value *out) {
    GscActorSpawnRequest request,borrowed;
    GscActorSpawnTicket produced,ticket;Value payload,result;
    char error[256];int created=-1,ok,alive,prior_used,prior_line;
    Task *prior_preparing;const GscActorSpawnRequest *prior_request;uint64_t prior_serial;GscEntityRef prior_source;
    GscEntityExecutionCertificate prior_issued;int prior_init_used;
    if(!r->actor_spawners_enabled||!r->actor_spawners.prepare||!r->actor_spawners.finish||
       !actor_spawn_native_descriptor(descriptor)||!receiver||!out||argc<0||argc>MAX_PARAMS||(!args&&argc))
        return rfail(r,line,"invalid actor-spawner binding or capability");
    if(receiver->kind!=V_ENTITY)return rfail(r,line,"dospawn requires an entity receiver");
    memset(&request,0,sizeof(request));request.spawner=receiver->entity;request.arg_count=argc;
    request.wrapper=descriptor==ENTITY_METHOD_STALINGRADSPAWN?GSC_ACTOR_SPAWN_STALINGRAD:GSC_ACTOR_SPAWN_DOSPAWN;
    if(argc==1) {
        /* Value tags are translated explicitly, never original VM IDs. The
         * host gate precedes getter/type admission; a nonstring is not rejected
         * here because same-frame calls must return undefined without getter. */
        switch(args[0].kind) {
          case V_UNDEFINED:request.single_kind=GSC_ACTOR_SPAWN_UNDEFINED;break;
          case V_NUMBER:
            request.single_kind=GSC_ACTOR_SPAWN_NUMBER;
            request.scalar.integer=args[0].integer;
            request.scalar.exact=args[0].integer_exact;
            request.scalar.integer_value=args[0].integer_value;
            request.scalar.number=args[0].number;
            break;
          case V_STRING:
            request.single_kind=GSC_ACTOR_SPAWN_STRING;
            memcpy(request.single_string,args[0].str,sizeof(request.single_string));break;
          case V_VECTOR:
            request.single_kind=GSC_ACTOR_SPAWN_VECTOR;
            memcpy(request.single_vector,args[0].vector,sizeof(request.single_vector));break;
          case V_ENTITY:request.single_kind=GSC_ACTOR_SPAWN_ENTITY;break;
          case V_LEVEL:request.single_kind=GSC_ACTOR_SPAWN_LEVEL;break;
          case V_ARRAY:request.single_kind=GSC_ACTOR_SPAWN_ARRAY;break;
          case V_FUNCTION:
            if(!function_value_valid(r,&args[0]))return rfail(r,line,"invalid dospawn function value");
            request.single_kind=GSC_ACTOR_SPAWN_FUNCTION;break;
          default:request.single_kind=GSC_ACTOR_SPAWN_OTHER;break;
        }
    }
    if(!actor_spawn_context(r))return 0;
    alive=state_entity_live(r,&request.spawner);
    if(!actor_spawn_context(r))return 0;
    if(alive!=1)return rfail(r,line,"dospawn receiver is stale or missing");
    borrowed=request;memset(&produced,0,sizeof(produced));error[0]=0;
    /* A factory may invoke one projected native-data/entry prefix for this
     * exact source and caller. Finish and arbitrary callbacks receive no such
     * authority. A nested script task cannot borrow the suspended caller. */
    prior_request=r->actor_spawn_preparing_request;r->actor_spawn_preparing_request=&request;
    prior_line=r->actor_spawn_preparing_line;r->actor_spawn_preparing_line=line;
    prior_preparing=r->actor_spawn_preparing;prior_serial=r->actor_spawn_preparing_serial;
    prior_source=r->actor_spawn_preparing_source;prior_used=r->actor_spawn_preparing_used;
    prior_init_used=r->actor_spawn_init_used;r->actor_spawn_init_used=0;
    prior_issued=r->actor_spawn_issued;memset(&r->actor_spawn_issued,0,sizeof(r->actor_spawn_issued));
    r->actor_spawn_preparing=r->executing_task;
    r->actor_spawn_preparing_serial=r->executing_task?r->executing_task->serial:0;
    r->actor_spawn_preparing_source=request.spawner;r->actor_spawn_preparing_used=0;
    ok=r->actor_spawners.prepare(r->actor_spawners.user,&borrowed,&produced,&created,error,sizeof(error));
    r->actor_spawn_preparing_request=prior_request;
    r->actor_spawn_preparing_line=prior_line;
    r->actor_spawn_preparing=prior_preparing;r->actor_spawn_preparing_serial=prior_serial;
    r->actor_spawn_preparing_source=prior_source;r->actor_spawn_preparing_used=prior_used;
    r->actor_spawn_issued=prior_issued;r->actor_spawn_init_used=prior_init_used;
    /* Copy before ANY validation callback. A retained output pointer is not a
     * supported host contract and cannot retarget the copied result. */
    ticket=produced;error[sizeof(error)-1]=0;
    if(!ok||r->error[0]) {
        if(created==1||ticket.operation)(void)actor_spawn_finish(r,&ticket,0,line);
        if(!entity_task_current(r))return 0;
        return rfail(r,line,"actor-spawner prepare: %s",error[0]?error:"host rejected spawn");
    }
    if((created!=0&&created!=1)||(!created&&ticket.operation)) {
        rfail(r,line,"actor-spawner returned invalid created flag or no-spawn reservation");
        if(ticket.operation)(void)actor_spawn_finish(r,&ticket,0,line);
        return 0;
    }
    memset(&result,0,sizeof(result));
    if(!created) {
        if(!actor_spawn_context(r))return 0;
        *out=result;return 1;
    }
    if(!actor_spawn_context(r))goto cancel;
    if(!ticket.operation||!entity_ref_equal(&ticket.spawner,&request.spawner)||
       !ticket.actor.epoch||!ticket.actor.generation) {
        rfail(r,line,"actor-spawner returned malformed or retargeted ticket");goto cancel;
    }
    alive=state_entity_live(r,&ticket.spawner);
    if(!actor_spawn_context(r))goto cancel;
    if(alive!=1) {rfail(r,line,"actor-spawner retired its spawner");goto cancel;}
    alive=state_entity_live(r,&ticket.actor);
    if(!actor_spawn_context(r))goto cancel;
    if(alive!=1) {rfail(r,line,"actor-spawner returned a stale actor");goto cancel;}
    memset(&payload,0,sizeof(payload));payload.kind=V_ENTITY;payload.entity=ticket.actor;
    /* Current waiters only; binding is atomic and execution remains deferred.
     * Native order: full construction, spawned(actor), count--, time, result. */
    if(payload_deliver(r,&ticket.spawner,"spawned",&payload,1,line)<0)goto cancel;
    if(!actor_spawn_finish(r,&ticket,1,line))return 0;
    if(!actor_spawn_context(r))return 0;
    alive=state_entity_live(r,&ticket.spawner);
    if(!actor_spawn_context(r))return 0;
    if(alive!=1)return rfail(r,line,"actor-spawner finalization retired its spawner");
    alive=state_entity_live(r,&ticket.actor);
    if(!actor_spawn_context(r))return 0;
    if(alive!=1)return rfail(r,line,"actor-spawner finalization retired its actor");
    result=payload;*out=result;return 1;
  cancel:
    (void)actor_spawn_finish(r,&ticket,0,line);
    return 0;
}

/* Private VM callback scope. Independent of the expired prepare grant and of
 * executing-task liveness: endon(spawned) may retire that task before finish. */
uint64_t gsc_actor_spawn_finish_program(const GscRuntime*r,const GscActorSpawnTicket*t,int published){
 if(!r||!t||!r->actor_spawn_finishing||(published!=0&&published!=1)||
    r->actor_spawn_finish_published!=published||memcmp(t,r->actor_spawn_finishing,sizeof(*t)))return 0;
 return gsc_runtime_program_identity(r);
}

uint64_t gsc_actor_spawn_prepare_program(const GscRuntime*r,const GscActorSpawnRequest*q){
 if(!r||!q||!r->actor_spawn_preparing_request||r->error[0]||!r->actor_spawn_preparing||
    r->executing_task!=r->actor_spawn_preparing||
    r->actor_spawn_preparing->serial!=r->actor_spawn_preparing_serial||
    memcmp(q,r->actor_spawn_preparing_request,sizeof(*q)))return 0;
 return gsc_runtime_program_identity(r);
}

int gsc_actor_spawn_call_current(const GscRuntime*r,const GscActorSpawnRequest*q,int logical){
    return r&&r->now_ms==logical&&r->executing_task&&!r->executing_task->context_retired&&
        r->executing_task->status!=TASK_DEAD&&gsc_actor_spawn_prepare_program(r,q)&&
        gsc_projected_spawn_entry_program(r,&q->spawner);
}
/* No re-authorization. Distinguish the actual host.prepare window from
 * its unwind after the single-use grant and before any certificate. */
int gsc_actor_spawn_unissued_current(const GscRuntime*r,const GscActorSpawnRequest*q,int logical,int preparing){
    return r&&q&&(preparing==0||preparing==1)&&r->started&&r->advancing&&r->execution_budget&&
        r->now_ms==logical&&r->executing_task&&!r->executing_task->context_retired&&
        r->executing_task->status!=TASK_DEAD&&gsc_actor_spawn_prepare_program(r,q)&&
        r->actor_spawn_preparing_used&&!r->actor_spawn_init_used&&
        !r->actor_spawn_issued.serial&&!r->actor_spawn_issued.current&&
        r->entity_sequence_busy==preparing&&r->entity_prepare_busy==preparing&&
        !r->entity_certificate_busy&&!r->entity_inheritance_busy&&!r->entity_field_busy&&
        !r->entity_method_busy&&state_ref_equal(&q->spawner,&r->actor_spawn_preparing_source);
}
/* A mission can keep a named squad member for later dialogue even when
 * the current encounter has left him out of sight. Read only direct level
 * fields, never transient locals, arrays, entity fields or host callbacks. */
int gsc_actor_spawn_level_ref(const GscRuntime *r,const GscActorSpawnRequest *q,
    const GscEntityRef *owner,int logical){
    int i,end;
    if(!gsc_actor_spawn_unissued_current(r,q,logical,1)||!owner||
       !gsc_runtime_storage_separate(r,owner,sizeof(*owner))||
       !owner->generation||owner->epoch!=q->spawner.epoch||owner->slot==q->spawner.slot)return -1;
    end=state_fields_scan_end(r);
    for(i=0;i<end;++i){
        const StateField *field=r->state_fields+i;
        if(field->used&&field->owner_kind==V_LEVEL&&field->value.kind==V_ENTITY&&
           state_ref_equal(&field->value.entity,owner))return 1;
    }
    return 0;
}
/* One inherited spawn may have to retire a different Actor before
 * reservation. Only the borrowed post-copy prepare has this authority.
 * Keep entity_sequence_busy for the entire operation, including death
 * callbacks. The transaction owns the method guard until it returns. */
struct ActorSpawnRoom {
    const GscEntityFieldInheritance *expected,*offered;
};
int gsc_actor_spawn_retire(GscRuntime *r,const GscActorSpawnRequest *q,
    const GscEntityFieldInheritance *entry,const GscEntityRef *victim,int logical) {
    const struct ActorSpawnRoom *room;
    GscEntityRef owner;
    Value self;
    int ok;
    if(!r||!q||!entry||!victim||!(room=r->actor_spawn_room)||entry!=room->offered||
       !r->delete_transactions_enabled||r->delete_transaction_scope||
       !gsc_actor_spawn_unissued_current(r,q,logical,1)||
       !state_ref_equal(&entry->source,&room->expected->source)||
       !state_ref_equal(&entry->destination,&room->expected->destination)||
       !state_ref_equal(&entry->source,&q->spawner)||
       !gsc_runtime_storage_separate(r,victim,sizeof(*victim)))return 0;
    owner=*victim;
    if(!owner.generation||owner.epoch!=entry->source.epoch||
       owner.slot==entry->source.slot||owner.slot==entry->destination.slot)return 0;
    memset(&self,0,sizeof(self));self.kind=V_ENTITY;self.entity=owner;
    r->actor_spawn_room=NULL;
    r->entity_prepare_busy=0;
    ok=delete_transaction_invoke(r,&self,r->actor_spawn_preparing_line,NULL);
    r->entity_prepare_busy=1;
    return ok&&state_ref_equal(&owner,victim)&&
        state_ref_equal(&entry->source,&room->expected->source)&&
        state_ref_equal(&entry->destination,&room->expected->destination)&&
        gsc_actor_spawn_unissued_current(r,q,logical,1);
}
uint64_t gsc_actor_spawn_commit_program(const GscRuntime*r,const GscActorSpawnTicket*t){
 return r&&!r->error[0]?gsc_actor_spawn_finish_program(r,t,1):0;
}
