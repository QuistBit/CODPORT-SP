static int entity_notify_internal(GscRuntime *,const GscEntityRef *,const char *);
/* Selected typed effects only. No animation, AI state or fire event is
 * simulated by the interpreter: every admitted effect reaches this host. */
int gsc_program_select_r232_turrets(GscProgram *g) {
    if(!g||g->invalid||g->linked||g->module_count||g->turrets_selected||
       !g->names_syntax||!g->scalar_switch_syntax)return 0;
    g->turrets_selected=1;return 1;
}
int gsc_program_select_map_turret_commands(GscProgram*g){
    if(!g||!g->function_program_token||!gsc_program_select_r232_turrets(g))return 0;
    g->map_turret_commands=1;
    return 1;
}
int gsc_program_select_map_turret_events(GscProgram*g){
    if(!g||!g->map_turret_commands||g->invalid||g->linked||g->module_count||
       !g->function_program_token||g->map_turret_events)return 0;
    g->map_turret_events=1;return 1;
}
int gsc_runtime_select_r232_turrets(GscRuntime *r,const GscTurretHost *host) {
    if(!r||!host||!host->invoke||r->started||r->advancing||r->error[0]||
       !r->program->turrets_selected||r->turrets_enabled||!r->entities_enabled||
       !r->state_enabled||!r->results_enabled||
       runtime_private_overlap(r,host,sizeof(*host)))return 0;
    r->turrets=*host;r->turrets_enabled=1;return 1;
}
typedef struct {
    GscRuntime *runtime;Task *task;uint64_t serial,instance;int now_ms,checking;
    GscTurretHost host;GscEntityRef entity,argument;int has_argument;
    const GscProgram*program;const GscTurretRequest*request,*seal;
    uint64_t timeRoot,token;int slot,depth,fn,pc;
} R232TurretLease;
static int turret_scope(const R232TurretLease *l) {
    GscRuntime *r=l->runtime;
if(l->program){
        Task*t=l->task;
        if(!r||!r->started||!r->advancing||r->program!=l->program||!r->program->map_turret_commands||
           l->token!=r->program->function_program_token||!r237_owner_current(r,l->timeRoot)||
           !t||l->slot>=r->task_count||l->slot>=task_directory_limit(r)||task_at(r,l->slot)!=t||
           t->status!=TASK_READY||t->context_retired||t->depth!=l->depth||
           t->frames[l->depth-1].fn!=l->fn||t->frames[l->depth-1].pc!=l->pc||
           memcmp(l->request,l->seal,sizeof(*l->request)))return 0;
    }
    return r&&!r->error[0]&&r->turrets_enabled&&r->entity_method_busy&&
        r->array_token==l->instance&&r->now_ms==l->now_ms&&
        r->executing_task==l->task&&l->task&&l->task->serial==l->serial&&
        l->task->status!=TASK_DEAD&&!memcmp(&r->turrets,&l->host,sizeof(l->host));
}
/* Certificate expiry can retire the entire script before an ordinary
 * callback returns. Never convert that retirement into a second script
 * error. A refused command on a still-live task remains a real failure. */
static int map_command_retired(const R232TurretLease*l){
    GscRuntime*r=l->runtime;
    return l->program&&r&&r->array_token==l->instance&&r->program==l->program&&
        l->slot<r->task_count&&l->slot<task_directory_limit(r)&&task_at(r,l->slot)==l->task&&
        l->task->serial==l->serial&&l->task->status==TASK_DEAD;
}
static int turret_current(void *context) {
    R232TurretLease *l=context;GscRuntime *r=l->runtime;int ok;
    if(!turret_scope(l))return 0;
    if(l->checking)return rfail(r,0,"turret current callback reentered");
    l->checking=1;
    ok=entity_task_current(r)&&turret_scope(l)&&state_entity_live(r,&l->entity)==1&&
        turret_scope(l)&&(!l->has_argument||state_entity_live(r,&l->argument)==1)&&
        turret_scope(l)&&entity_task_current(r)&&turret_scope(l);
    l->checking=0;return ok;
}
#include "gsc_vm_native_turret_events.inc"
static int turret_invoke(GscRuntime *r,const Value *receiver,int descriptor,
    const Value *args,int argc,int line,Value *out) {
    GscTurretRequest request,original;GscTurretReply reply;GscTurretHost host;
    R232TurretLease lease;Value staged;int kind=turret_method_kind(descriptor),ok;
    char error[384];GscEntityRef zero={0};
    if(r->native_turret_events_enabled&&kind==GSC_TURRET_SHOOT)
        return native_turret_shoot_invoke(r,receiver,argc,line,out);
    if(!r->turrets_enabled||!kind||!receiver||receiver->kind!=V_ENTITY||
       !entity_method_argc_valid(descriptor,argc)||(argc&&!args))
        return rfail(r,line,"turret capability, receiver or arity unavailable");
    if(r->entity_method_busy||r->entity_field_busy||r->entity_inheritance_busy||
       r->entity_prepare_busy||r->entity_certificate_busy)
        return rfail(r,line,"turret callback reentered");
    memset(&request,0,sizeof(request));memset(&reply,0,sizeof(reply));reply.kind=-1;
    memset(&staged,0,sizeof(staged));memset(&lease,0,sizeof(lease));
    request.kind=kind;request.now_ms=r->now_ms;request.entity=receiver->entity;
    if(kind==GSC_TURRET_SET_ACCURACY) {
        /* GAME 33830 resolves the gun before GetFloat(0). Keep a missing
         * or non-numeric argument pending until the host checks ownership. */
        if(argc&&args[0].kind==V_NUMBER){
            if(!scalar_float(r,&args[0],line,&request.accuracy.value))return 0;
            request.accuracy.valid=1;
        }
    } else if(kind==GSC_TURRET_SET_TEAM) {
        /* Native GetString(0) precedes +114. Digits and formatted vectors
         * cannot equal either accepted label. Unknown text is rejected by
         * the owner after it has validated the receiver. */
        if(!argc||(args[0].kind!=V_STRING&&args[0].kind!=V_NUMBER&&args[0].kind!=V_VECTOR)||
           (args[0].kind==V_STRING&&!memchr(args[0].str,0,sizeof(args[0].str))))
            return rfail(r,line,"setTurretTeam requires a string argument");
        if(args[0].kind==V_STRING)
            request.team=control_field_equal(args[0].str,"axis")?1:control_field_equal(args[0].str,"allies")?2:0;
    } else if(kind==GSC_TURRET_SET_MODE) {
        const char *end;
        if(args[0].kind!=V_STRING||!(end=memchr(args[0].str,0,sizeof(args[0].str)))||
           end==args[0].str||(size_t)(end-args[0].str)>=sizeof(request.mode))
            return rfail(r,line,"setmode requires a bounded nonempty plain string");
        memcpy(request.mode,args[0].str,(size_t)(end-args[0].str));
    } else if(kind==GSC_TURRET_SET_TARGET_ENTITY||kind==GSC_TURRET_USE) {
        if(args[0].kind!=V_ENTITY||args[0].entity.epoch!=request.entity.epoch)
            return rfail(r,line,"turret argument requires a current same-map entity");
        request.argument=args[0].entity;
    }
    original=request;host=r->turrets;
    lease.runtime=r;lease.task=r->executing_task;lease.serial=lease.task?lease.task->serial:0;
    lease.instance=r->array_token;lease.now_ms=r->now_ms;lease.host=host;
    lease.entity=request.entity;lease.argument=request.argument;
    lease.has_argument=kind==GSC_TURRET_SET_TARGET_ENTITY||kind==GSC_TURRET_USE;
if(r->program->map_turret_commands){
        Task*t=lease.task;
        if(!t||r->task_count<1||r->task_count>task_directory_limit(r)||!map_turret_command(kind))
            return rfail(r,line,"map Actor command requires its current task");
        /* Resolve membership once. Every subsequent check uses the slot,
         * pointer AND serial. The task directory may grow or reuse a slot. */
        while(lease.slot<r->task_count&&task_at(r,lease.slot)!=t)++lease.slot;
        if(lease.slot>=r->task_count||t->depth<1||t->depth>MAX_FRAMES)
            return rfail(r,line,"map Actor command requires its current frame");
        lease.request=&request;lease.seal=&original;lease.timeRoot=r237_owner_stamp(r);
        lease.program=r->program;lease.token=r->program->function_program_token;
        lease.depth=t->depth;lease.fn=t->frames[t->depth-1].fn;lease.pc=t->frames[t->depth-1].pc;
    }
    r->entity_method_busy=1;
    if(!turret_current(&lease)){r->entity_method_busy=0;return r->error[0]||map_command_retired(&lease)?0:rfail(r,line,"turret entity/task retired before invocation");}
    error[0]=0;ok=host.invoke(host.user,&request,&reply,error,sizeof(error),turret_current,&lease);
    error[sizeof(error)-1]=0;
    if(r->error[0]){r->entity_method_busy=0;return 0;}
    if(!turret_current(&lease)){r->entity_method_busy=0;return r->error[0]||map_command_retired(&lease)?0:rfail(r,line,"turret entity/task retired during callback");}
    if(ok!=1||memcmp(&request,&original,sizeof(request))||
       (kind==GSC_TURRET_SET_ACCURACY&&!original.accuracy.valid)) {
        r->entity_method_busy=0;return rfail(r,line,"turret refused: %s",error[0]?error:"host failed or changed its request");
    }
    if(kind==GSC_TURRET_USE||kind==GSC_TURRET_IS_FIRING) {
        if(reply.kind!=GSC_TURRET_RESULT_BOOL||(reply.boolean!=0&&reply.boolean!=1)||
           memcmp(&reply.entity,&zero,sizeof(zero)))goto invalid;
        scalar_integer(&staged,reply.boolean);
    } else if(kind==GSC_TURRET_GET||kind==GSC_TURRET_GET_OWNER||kind==GSC_TURRET_GET_TARGET) {
        if(reply.boolean)goto invalid;
        if(reply.kind==GSC_TURRET_RESULT_ENTITY) {
            if(!reply.entity.epoch||!reply.entity.generation||reply.entity.epoch!=original.entity.epoch||
               state_entity_live(r,&reply.entity)!=1||!turret_current(&lease))goto invalid;
            staged.kind=V_ENTITY;staged.entity=reply.entity;
        } else if(reply.kind!=GSC_TURRET_RESULT_UNDEFINED||
                  memcmp(&reply.entity,&zero,sizeof(zero)))goto invalid;
    } else if(kind==GSC_TURRET_STOP_USE && reply.kind==GSC_TURRET_RESULT_OWNER_RELEASED){
        if(reply.boolean || reply.entity.epoch!=original.entity.epoch || !reply.entity.generation ||
           state_entity_live(r,&reply.entity)!=1 || !turret_current(&lease))goto invalid;
        r->entity_method_busy=0;
        return entity_notify_internal(r,&reply.entity,"turretownerchange")>=0 && !r->error[0];
    } else if(reply.kind!=GSC_TURRET_RESULT_VOID||reply.boolean||
              memcmp(&reply.entity,&zero,sizeof(zero)))goto invalid;
    if(!turret_current(&lease))goto invalid;
    r->entity_method_busy=0;if(out)*out=staged;return 1;
invalid:
    r->entity_method_busy=0;return map_command_retired(&lease)?0:rfail(r,line,"turret host returned an invalid typed reply or retired entity");
}
