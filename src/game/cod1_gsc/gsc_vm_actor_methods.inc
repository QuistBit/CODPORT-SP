int gsc_program_select_actor_method(GscProgram *program) {
    if (!program || program->invalid || program->linked || program->module_count ||
        program->actor_method_selected)
        return 0;
    program->actor_method_selected = 1;
    return 1;
}

int gsc_runtime_select_actor_method(GscRuntime *runtime, const GscActorMethodHost *host) {
    if (!runtime || !host || runtime->started || runtime->advancing || runtime->error[0] ||
        runtime->actor_method_enabled || !runtime->program->actor_method_selected ||
        !runtime->entities_enabled || runtime_private_overlap(runtime, host, sizeof(*host)) ||
        !host->invoke)
        return 0;
    runtime->actor_method = *host;
    runtime->actor_method_enabled = 1;
    return 1;
}

/* Script API[0], 469A70. Cast to bool, distinct from GetInt. Numeric
 * strings use the low dword of the signed decimal prefix, including wrap.
 * The native zero check accepts a leading zero or .0 after an optional sign.
 * Keep argument errors pending until GAME checks the receiver. */
static int actor_method_bool(const Value*v,int*out){
    if(v->kind==V_NUMBER){
        if(v->integer && v->integer_exact){*out=v->integer_value!=0;return 1;}
        if(!isfinite(v->number))return 0;
        if(v->integer && (trunc((double)v->number)!=v->number ||
           (double)v->number<INT32_MIN || (double)v->number>INT32_MAX))return 0;
        *out=v->number!=0;
        return 1;
    }
    if(v->kind==V_STRING && memchr(v->str,0,sizeof(v->str))){
        const unsigned char*p=(const unsigned char*)v->str,*z=p;
        uint32_t value=0;
        while(*p==' '||(*p>=9&&*p<=13))p++;
        if(*p=='-'||*p=='+')p++;
        while(*p>='0'&&*p<='9'){value=value*10u+(*p-'0');p++;}
        if(value){*out=1;return 1;}
        while(*z && (*z<=32||*z>=128))z++;
        if(*z=='-'||*z=='+')z++;
        if(*z=='0'||(*z=='.'&&z[1]=='0')){*out=0;return 1;}
    }
    return 0;
}
typedef struct {char event[64],payload[128];} ActorMethodNote;
typedef struct {
    ActorMethodNote *notes;
    unsigned count,capacity;
    GscRuntime *runtime;
    Task *task;
    uint64_t serial;
    const GscActorMethodRequest *request;
    GscActorMethodRequest snapshot;
    GscActorMethodHost host;
    int checking, retired, groundSent, line;
} ActorMethodVmLease;

static int actor_method_vm_scope(const ActorMethodVmLease *lease) {
    const GscRuntime *r = lease->runtime;
    return !lease->retired && !r->error[0] && r->entity_method_busy &&
        r->actor_method_enabled && r->array_token == lease->snapshot.runtime_identity &&
        r->now_ms == lease->snapshot.now_ms && r->executing_task == lease->task &&
        lease->task && lease->task->serial == lease->serial && lease->task->status != TASK_DEAD &&
        r->actor_method.user == lease->host.user && r->actor_method.invoke == lease->host.invoke &&
        !memcmp(lease->request, &lease->snapshot, sizeof(lease->snapshot));
}

static int actor_method_vm_current(void *opaque) {
    ActorMethodVmLease *lease = opaque;
    int current;

    if (!actor_method_vm_scope(lease))
        return 0;
    if (lease->checking) {
        lease->retired = 1;
        return 0;
    }
    lease->checking = 1;
    current = entity_task_current(lease->runtime) && actor_method_vm_scope(lease) &&
        state_entity_live(lease->runtime, &lease->snapshot.entity) == 1 &&
        actor_method_vm_scope(lease) && entity_task_current(lease->runtime) &&
        actor_method_vm_scope(lease);
    lease->checking = 0;
    return current;
}

static int payload_deliver(GscRuntime *,const GscEntityRef *,const char *,const Value *,int,int);

/* This is a zero-argument entity notification, independent of the clip
 * notetrack packet. Enqueue through normal waittill/endon handling. */
int gsc_runtime_actor_ground(GscRuntime *r,const GscActorMethodRequest *request,
    int (*current)(void *),void *context,int commit) {
    ActorMethodVmLease *l=r?r->actor_method_active:NULL;
    if(!l || context!=l || l->request!=request || current!=actor_method_vm_current ||
       l->checking || !actor_method_vm_scope(l) || request->method!=GSC_ACTOR_PREDICT_ORIGIN_ANGLES ||
       !r->event_payloads_enabled || l->groundSent || (unsigned)commit>1)return 0;
    if(!commit)return 1;
    l->groundSent=1;
    return payload_deliver(r,&l->snapshot.entity,"groundEntChanged",NULL,0,l->line)>=0 &&
        actor_method_vm_scope(l);
}

/* Stage owned strings while GAME still has an unpublished transaction.
 * This path does not call any host, deliver an event or run a task. */
int gsc_runtime_actor_method_note(GscRuntime *r,const GscActorMethodRequest *request,
    int (*current)(void *),void *context,unsigned count,const char *event,const char *payload) {
    ActorMethodVmLease *l=r?r->actor_method_active:NULL;
    ActorMethodNote *note;
    const char *a,*b;
    if(!l || context!=l || l->request!=request || current!=actor_method_vm_current ||
       l->checking || !actor_method_vm_scope(l) || request->method!=GSC_ACTOR_PREDICT_ANIM ||
       !request->operand.notify || !r->event_payloads_enabled || !count || count>1024 ||
       !event || !payload || !(a=memchr(event,0,64)) || a==event ||
       !(b=memchr(payload,0,128)))return 0;
    /* The event name identifies the registration. Its single string
     * argument may contain zero characters and still wakes a waiter. */
    if(!l->notes) {
        l->notes=malloc(count*sizeof(*note));
        if(!l->notes)return 0;
        l->capacity=count;
    }
    if(l->capacity!=count || l->count>=count)return 0;
    note=l->notes+l->count++;
    memcpy(note->event,event,(size_t)(a-event)+1);
    memcpy(note->payload,payload,(size_t)(b-payload)+1);
    return 1;
}

/* Commit the prepared notifications to the ordinary VM queue. Never call
 * the external scheduler recursively from an executing receiver. */
static int actor_method_deliver(ActorMethodVmLease *l,int line) {
    unsigned i;
    if(l->count!=l->capacity)return 0;
    for(i=0;i<l->count;i++) {
        const ActorMethodNote *note=l->notes+i;
        Value v={0};
        v.kind=V_STRING;
        memcpy(v.str,note->payload,strlen(note->payload)+1);
        if(payload_deliver(l->runtime,&l->snapshot.entity,note->event,&v,1,line)<0 ||
           !actor_method_vm_current(l))return 0;
    }
    return 1;
}

static int actor_method_vm_invoke(GscRuntime *runtime, const Value *receiver, int descriptor,
                                   const Value *args, int argc, int line, Value *out) {
    GscActorMethodRequest request = {0};
    GscActorMethodReply reply = {0};
    ActorMethodVmLease lease = {0};
    char error[256] = {0};
    int ok;

    if (!runtime->actor_method_enabled || !receiver || receiver->kind != V_ENTITY ||
        !actor_method_kind(descriptor) || argc < 0 || argc > MAX_PARAMS)
        return rfail(runtime, line, "Actor receiver or capability unavailable");
    if (runtime->entity_method_busy || runtime->entity_field_busy ||
        runtime->entity_inheritance_busy || runtime->entity_prepare_busy ||
        runtime->entity_certificate_busy)
        return rfail(runtime, line, "Actor callback reentered");

    request.entity = receiver->entity;
    request.runtime_identity = runtime->array_token;
    request.now_ms = runtime->now_ms;
    request.method = actor_method_kind(descriptor);
    lease.line=line;
    lease.runtime = runtime;
    lease.task = runtime->executing_task;
    lease.serial = lease.task ? lease.task->serial : 0;
    lease.request = &request;
    memcpy(&lease.snapshot, &request, sizeof(request));
    lease.host = runtime->actor_method;
    runtime->entity_method_busy = 1;

    if (!actor_method_vm_current(&lease))
        goto retired;
    if (request.method == GSC_ACTOR_ANIM_CUSTOM) {
        request.invalid_operands=argc<1 || !args || !function_value_valid(runtime,args);
        if(!request.invalid_operands)request.operand.callable=args[0].function;
    } else if (request.method == GSC_ACTOR_PUSH_PLAYER) {
        request.invalid_operands=argc<1 || !args || !actor_method_bool(args,&request.operand.push_player);
    } else if (request.method == GSC_SENTIENT_SET_FRIENDLY_CHAIN) {
        request.invalid_operands=argc!=1 || !args || !node_value_valid(runtime,args);
        if(!request.invalid_operands)request.operand.node=args[0].node;
    } else if (request.method == GSC_ACTOR_MAGIC_MANUAL) {
        request.invalid_operands=(argc!=2 && argc!=3) || !args ||
            args[0].kind!=V_VECTOR || args[1].kind!=V_VECTOR ||
            (argc==3 && args[2].kind!=V_NUMBER);
        if(!request.invalid_operands){
            memcpy(request.operand.manual.origin,args[0].vector,sizeof(request.operand.manual.origin));
            memcpy(request.operand.manual.motion,args[1].vector,sizeof(request.operand.manual.motion));
            request.operand.manual.has_time=argc==3;
            if(argc==3 && !scalar_float(runtime,args+2,line,&request.operand.manual.seconds))goto retired;
        }
    } else if (request.method == GSC_ACTOR_LERP_POSITION) {
        request.invalid_operands = argc < 2 || !args ||
            args[0].kind != V_VECTOR || args[1].kind != V_VECTOR;
        if (!request.invalid_operands) {
            memcpy(request.operand.lerp.origin,args[0].vector,sizeof(request.operand.lerp.origin));
            memcpy(request.operand.lerp.angles,args[1].vector,sizeof(request.operand.lerp.angles));
        }
    } else if (request.method == GSC_ACTOR_PREDICT_ANIM) {
        int32_t n=0;
        request.invalid_operands=argc<1 || !args || !scalar_get_integer(runtime,args,line,&n);
        if(runtime->error[0])goto retired;
        request.operand.notify=n!=0;
    } else if (request.method == GSC_ACTOR_GRENADE_CHECK) {
        request.invalid_operands = argc < 2 || !args || args[0].kind != V_VECTOR ||
            args[1].kind != V_STRING || !memchr(args[1].str, 0, sizeof(args[1].str));
        if (!request.invalid_operands) {
            memcpy(request.operand.grenade.offset, args[0].vector, sizeof(request.operand.grenade.offset));
            memcpy(request.operand.grenade.mode, args[1].str, sizeof(request.operand.grenade.mode));
        }
    } else if (request.method == GSC_ACTOR_TELEPORT) {
        request.invalid_operands = argc < 1 || !args || args[0].kind != V_VECTOR ||
            (argc > 1 && args[1].kind != V_VECTOR);
        if (!request.invalid_operands) {
            memcpy(request.operand.teleport.origin,args[0].vector,sizeof(request.operand.teleport.origin));
            if (argc > 1) {
                memcpy(request.operand.teleport.angles,args[1].vector,sizeof(request.operand.teleport.angles));
                request.operand.teleport.has_angles = 1;
            }
        }
    }
    memcpy(&lease.snapshot, &request, sizeof(request));
    runtime->actor_method_active=&lease;
    ok = lease.host.invoke(lease.host.user, &request, &reply, error, sizeof(error),
                           actor_method_vm_current, &lease);
    runtime->actor_method_active=NULL;
    error[sizeof(error)-1] = 0;
    if (!actor_method_vm_current(&lease))
        goto retired;
    if(request.method==GSC_ACTOR_PREDICT_ANIM && ok==1) {
        if(reply.kind!=GSC_ACTOR_METHOD_RESULT_INTEGER || (reply.integer!=0 && reply.integer!=1) ||
           !actor_method_deliver(&lease,line))goto retired;
        free(lease.notes);
        runtime->entity_method_busy=0;
        if(out)scalar_integer(out,reply.integer);
        return 1;
    }
    free(lease.notes);
    runtime->entity_method_busy = 0;

    if (ok != 1)
        return rfail(runtime, line, "Actor method refused: %s", error);
if(request.method==GSC_ACTOR_GET_GROUND_TYPE || request.method==GSC_ACTOR_GET_HIT_TYPE){
        const char *word;
        if(reply.kind!=GSC_ACTOR_METHOD_RESULT_CONTACT)return rfail(runtime,line,"Actor contact type expected");
        switch(reply.integer){
        case GSC_CONTACT_NONE:word="none";break;
        case GSC_CONTACT_WORLD:word="world";break;
        case GSC_CONTACT_OBSTACLE:word="obstacle";break;
        default:return rfail(runtime,line,"Invalid Actor contact type");
        }
        if(out){memset(out,0,sizeof(*out));out->kind=V_STRING;memcpy(out->str,word,strlen(word)+1);}
        return 1;
    }
    if(request.method==GSC_ACTOR_GET_HIT_YAW){
        if(reply.kind!=GSC_ACTOR_METHOD_RESULT_YAW || !isfinite(reply.yaw) || reply.yaw<0 || reply.yaw>360)
            return rfail(runtime,line,"Invalid Actor contact yaw");
        if(out){memset(out,0,sizeof(*out));out->kind=V_NUMBER;out->number=reply.yaw;}
        return 1;
    }
    if(request.method>=GSC_ACTOR_CANT_ATTACK_FROM_COVER &&
       request.method<=GSC_ACTOR_CAN_ATTACK_ENEMY_NODE){
        if(reply.kind!=GSC_ACTOR_METHOD_RESULT_INTEGER || (unsigned)reply.integer>1)
            return rfail(runtime,line,"Invalid Actor cover result");
        if(out)scalar_integer(out,reply.integer);
        return 1;
    }
    if(request.method==GSC_ACTOR_IS_DEFLECTED){
        if(reply.kind!=GSC_ACTOR_METHOD_RESULT_INTEGER || (unsigned)reply.integer>255)
            return rfail(runtime,line,"Invalid Actor deflection");
        if(out)scalar_integer(out,reply.integer);
        return 1;
    }
    if (request.method == GSC_ACTOR_TELEPORT) {
        if (reply.kind != GSC_ACTOR_METHOD_RESULT_INTEGER || (reply.integer != 0 && reply.integer != 1))
            return rfail(runtime,line,"Actor teleport returned an invalid result");
        if (out)
            scalar_integer(out,reply.integer);
        return 1;
    }
    if (request.method != GSC_ACTOR_GRENADE_CHECK)
        return reply.kind == GSC_ACTOR_METHOD_RESULT_VOID ||
            rfail(runtime, line, "Actor void method returned a value");
    if (reply.kind != GSC_ACTOR_METHOD_RESULT_UNDEFINED &&
        (reply.kind != GSC_ACTOR_METHOD_RESULT_VECTOR || !isfinite(reply.vector[0]) ||
         !isfinite(reply.vector[1]) || !isfinite(reply.vector[2])))
        return rfail(runtime, line, "checkGrenadeThrow returned an invalid result");
    if (out) {
        memset(out, 0, sizeof(*out));
        if (reply.kind == GSC_ACTOR_METHOD_RESULT_VECTOR) {
            out->kind = V_VECTOR;
            memcpy(out->vector, reply.vector, sizeof(out->vector));
        }
    }
    return 1;

retired:
    free(lease.notes);
    runtime->entity_method_busy = 0;
    return runtime->error[0] ? 0 : rfail(runtime, line, "Actor task or allocation retired");
}
