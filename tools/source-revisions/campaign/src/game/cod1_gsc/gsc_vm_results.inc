/* R94 private continuation machine. Syntax IR is never rewritten. One task
 * owns its bounded node stack and one pending statement per active call frame.
 * No pointer into a C evaluation stack survives a wait or a script call. */
#define RESULTS_EXPR_CAPACITY 48
#define RESULTS_CALL_WAIT 100
#define RESULTS_CALL_READY 101
typedef struct {
    int expression, frame, phase, argument, destination, receiver_guard, function_guard;
    Value a,b,receiver,args[MAX_PARAMS];
} ResultsNode;
/* Each capture is compared as an undefined/array identity. GC and COW
 * also inspect its ownership token and may remap its array number. The
 * complete value returned by an indexed read lives in ResultsPending.current. */
typedef struct {
    int kind;
    uint32_t array;
    uint64_t object_token;
} ResultsAncestor;
static ResultsAncestor results_capture_ancestor(const Value *value) {
    ResultsAncestor ref;
    ref.kind=value->kind;
    memcpy(&ref.array,&value->array,sizeof(ref.array));
    memcpy(&ref.object_token,&value->object_token,sizeof(ref.object_token));
    return ref;
}
static int results_same_ancestor(const Value *value,const ResultsAncestor *ref) {
    return value->kind==ref->kind && (value->kind==V_UNDEFINED ||
        (value->kind==V_ARRAY && value->array==ref->array));
}
typedef struct {
    int instruction, stage, argument, expression_active;
    int assignment_active, lhs,rhs,op,assign_phase,key_index,chain[48];
    int owner_guard, receiver_guard, path_ready, boundary, function_guard;
    Value owner,receiver,current,value,args[MAX_PARAMS];
    FlowLoop loop;
    ResultsAncestor ancestors[48];
    ArrayLvalue path;
} ResultsPending;
_Static_assert(RESULTS_EXPR_CAPACITY<=INT16_MAX,"expression depth must fit the continuation header");
struct ResultsTask {
    int16_t node_count;
    uint16_t completed_wait;
    /* Sole active flags, kept together for root and COW scans. The full
     * expression, argument and ancestor slots remain in their owning frame. */
    unsigned char active[MAX_FRAMES];
    /* Counts of the longest prefixes ever entered during this ownership.
     * Popping a node or yielding a frame never shortens either prefix. */
    unsigned char written_nodes, written_frames;
    /* Set only on a completed, inactive map suspension. The next
     * interpreter entry consumes both fields before any guard can run. */
    unsigned char suspended_nodes, suspended_frames;
    ResultsNode nodes[RESULTS_EXPR_CAPACITY];
    ResultsPending pending[MAX_FRAMES];
};

/* A synchronous method may consume its own receiver as its last
 * statement. After the death notification and proven free, the retired
 * allocation must not own the invoking level task. Drop just the expended
 * reference. Neither interpreter skips the implicit return, budget charge
 * or caller validation. There must be no code left to observe this self. */
static void delete_transaction_drop_final_self(const DeleteTransactionLease *l) {
    GscRuntime *r=l->runtime;
    const GscProgram *g=r->program;
    Task *t=l->task;
    Frame *f,*parent;
    const Func *fn;
    const Instr *call,*op;
    int k,n;
    if(!l->notified||!l->map.receipt||!r->state_enabled||!r->r237_frame_buckets_enabled||
       r->r243s_profile.enabled||r->executing_task!=t||t->serial!=l->serial||
       t->status!=TASK_READY||t->context_retired||t->initial_thread_result||t->initial_self.kind!=V_LEVEL||
       t->returned_body.serial||t->certificate.serial||t->depth<2||t->depth>MAX_FRAMES||
       memcmp(&t->map_certificate,&l->map,sizeof(l->map)))return;
    n=t->depth-1;
    for(k=0;k<n;k++)if(t->frames[k].self.kind!=V_LEVEL)return;
    f=t->frames+n;parent=f-1;
    if(f->self.kind!=V_ENTITY||!state_ref_equal(&f->self.entity,&l->owner)||f->loop_count||
       f->fn<0||f->fn>=g->func_count||f->pc<=0||f->pc>g->code_count||
       parent->pc<=0||parent->pc>g->code_count)return;
    fn=g->funcs+f->fn;
    if(f->pc!=fn->end||r243_postinit_return(r,fn))return;
    call=g->code+parent->pc-1;op=g->code+f->pc-1;
    if(call->kind!=I_METHOD||call->receiver_script_target!=f->fn||
       (call->receiver_binding_kind!=GSC_RECEIVER_TARGET_LOCAL_SCRIPT&&
        call->receiver_binding_kind!=GSC_RECEIVER_TARGET_QUALIFIED_SCRIPT)||
       op->kind!=I_METHOD||op->argc||op->line!=l->line||
       op->receiver_binding_kind!=GSC_RECEIVER_TARGET_ENTITY_NATIVE||
       op->receiver_native_target!=ENTITY_OP_DELETE||op->receiver<0||op->receiver>=g->expr_count||
       g->expr[op->receiver].kind!=E_VAR||strcmp(g->expr[op->receiver].name,"self"))return;
    if(t->stack){
        const StackFrame *top=t->stack->frames+n;
        const StackProgram *code=&r->stack_program;
        /* A statement can run beneath a pending expression in an older
         * frame. Match the other interpreter's whole-task node_count
         * check, including frames restored after a wait. */
        for(k=0;k<=n;k++)if(t->stack->frames[k].wants_result)return;
        if(t->results||top->pc<=0||top->pc>=code->count||!code->words||
           SB_OP(code->words[top->pc-1])!=SB_CALL_STMT||SB_ARG(code->words[top->pc-1])!=f->pc-1||
           SB_OP(code->words[top->pc])!=SB_RETURN||SB_ARG(code->words[top->pc]))return;
    }else{
        const ResultsTask *s=t->results;
        const ResultsPending *p;
        if(!s||s->node_count||!s->active[n]||s->active[n-1])return;
        p=s->pending+n;
        if(p->instruction!=f->pc-1||p->expression_active||!p->receiver_guard||
           p->receiver.kind!=V_ENTITY||!state_ref_equal(&p->receiver.entity,&l->owner))return;
    }
    memset(&f->self,0,sizeof(f->self));
}

static size_t results_task_bytes(void) {return sizeof(ResultsTask);}

/* While the placed actors are being initialized, the retained children
 * belong to an exact snapshot. Only a new child of this INIT can hand
 * storage back before that snapshot. Its parent and older continuations
 * keep their workspaces. Reuse never grants map storage or scheduling. */
static int results_sleep_owner(const GscRuntime *r,const Task *task) {
    if(!r->placed_cohort)return map_continuation_storage(r);
    return placed_cohort_init_open(r)&&r->r238_array_value_cow_enabled&&
        r->placed_return->bound&&!r->placed_return->popped&&r->placed_return->root&&
        r->placed_return->root!=task&&r->placed_return->root->status==TASK_READY&&
        r->placed_return->serial&&
        r->placed_return->root->serial==r->placed_return->serial&&
        task->serial>r->placed_return->serial&&task->serial<r->next_serial;
}
/* A clean wait has no borrowed expression or pending statement. Growth
 * of either prefix is recorded before its first write in results_node_push
 * and run_task_results. While suspended, GC can rewrite only live nodes
 * and active statements. Event payloads update Frame locals, not this block.
 * A resumed interpreter always revokes the suspension first. */
static int results_inactive_prefix(const GscRuntime *r,const Task *task,int depth) {
    const ResultsTask *s=task->results;
    int i;
    if(!s||!results_sleep_owner(r,task)||r->native_readonly_scan!=1||
       !r->map_actor_animations_enabled||r->r55_breakdown_scope||
       r->stack_program.words||r->error[0]||task->stack||task->wait_archive||
       !task->serial||depth<=0||depth>s->written_frames||s->written_frames>MAX_FRAMES||
       task->frame_sequence<s->written_frames||s->written_nodes>RESULTS_EXPR_CAPACITY||
       s->node_count)return 0;
    for(i=0;i<MAX_FRAMES;i++)if(s->active[i])return 0;
    return 1;
}
static void results_mark_suspension(const GscRuntime *r,Task *task) {
    ResultsTask *s=task->results;
    if(r->executing_task!=task||task->context_retired||
       (task->status!=TASK_SLEEP&&task->status!=TASK_EVENT)||
       !results_inactive_prefix(r,task,task->depth))return;
    s->suspended_nodes=s->written_nodes;
    s->suspended_frames=s->written_frames;
}
/* task_acquire reclaims cancelled work after retirement. Recheck both
 * high-water marks and inactivity before exposing zeroed storage. */
static void *results_reclaim_prefix(const GscRuntime *r,const Task *task,
                                    size_t *head,size_t *tail) {
    ResultsTask *s=task->results;
    if(task->depth||!task->context_retired||
       !results_inactive_prefix(r,task,task->retired_depth)||
       s->suspended_frames!=s->written_frames||s->suspended_nodes!=s->written_nodes)
        return NULL;
    *head=offsetof(ResultsTask,nodes)+(size_t)s->written_nodes*sizeof(*s->nodes);
    *tail=(size_t)s->written_frames*sizeof(*s->pending);
    return s->pending;
}

/* One running script plus the genuine nested thread starts observed
 * in this VM. No block is allocated to fill the reserve. Only a
 * verified empty suspension or a normal terminal dispatch can grow
 * it. Partial expressions remain owned in place by their tasks. */
static void results_note_depth(GscRuntime *r,const Task *task) {
    unsigned level=r->r243_thread_start_depth;
    if(level>r->results_pool.peak&&level<=R243_THREAD_DEPTH&&
       r->executing_task==task&&task->status==TASK_READY&&
       results_sleep_owner(r,task)&&r->native_readonly_scan==1&&
       r->map_actor_animations_enabled&&!r->r55_breakdown_scope&&
       !r->stack_program.words&&!r->error[0]) {
        r->results_pool.peak=level;
    }
}

/* Only terminal points which used to release storage can donate here.
 * Waits and cancelled tasks have separate eligibility checks. */
static void task_results_finish(GscRuntime *r,Task *task) {
    if(task->results && !task->stack && !task->wait_archive && results_pool_room(r) && r->lifetime_enabled && r->expand_map_tasks &&
       !r->error[0] && task->status==TASK_DEAD && !task->context_retired &&
       !task->retained_owner_refs && !task->retained_archive_refs) {
        ResultsTask *storage=task->results;
        unsigned nodes=storage->written_nodes, frames=storage->written_frames;
        task->results=NULL;
        /* Only results_node_push grows the node stack. All pending writes
         * are to a frame already entered by run_task_results. Trailing
         * slots were zero at acquisition and have not been touched. */
        if(nodes>RESULTS_EXPR_CAPACITY || frames>MAX_FRAMES || nodes<(unsigned)storage->node_count) {
            memset(storage,0,sizeof(*storage));
        } else {
            memset(storage,0,offsetof(ResultsTask,nodes)+nodes*sizeof(ResultsNode));
            if(frames)memset(storage->pending,0,frames*sizeof(ResultsPending));
        }
        results_push_empty(r,storage);
    }
    task_results_clear(task);
}

static void results_take_spare(GscRuntime *r,Task *task) {
    if(!task->results && r->results_pool.count) {
        task->results=results_pop_empty(r);
        controller_owners_extend(&r->task_owners,task->results,sizeof(*task->results));
    }
}
static int results_same_value(const Value *a,const Value *b) {
    if(a->kind!=b->kind)return 0;
    return a->kind==V_UNDEFINED?1:a->kind==V_ARRAY?a->array==b->array:0;
}
/* Captured write owners and method receivers remain guards throughout a
 * yielding child call. Validate BEFORE the child can emit its next effect. */
/* Called only with the bound native read-only validator. A refusal goes
 * through state_receiver again for its normal retirement/error handling. */
static int results_readonly_receiver(GscRuntime *r,const Value *v,int *read) {
    GscEntityRef original,borrowed;
    if(v->kind==V_LEVEL)return 1;
    if(v->kind!=V_ENTITY||!v->entity.epoch||!v->entity.generation)return 0;
    original=borrowed=v->entity;
    *read=1;
    return r->entities.validate(r->entities.user,&borrowed)==1 &&
        state_ref_equal(&original,&borrowed);
}
/* The caller has just checked the current task and every frame's self.
 * Only level references and pure allocation reads can occur in this pass.
 * Captured paths/functions are VM-owned reads; mismatches retain the ordered evaluator. */
/* A speculative, side-effect-free read of the same captured path used by
 * the ordered guard below. A mismatch falls back there for its original
 * error/retirement order. No failed speculative read may set r->error. */
static int results_readonly_path(GscRuntime *r,Task *task,int frame,const ResultsPending *p){
    const Value *root=NULL,*current,*next;const Expr *e;int k,index;
    if(p->path.root<0||p->path.root>=r->program->expr_count)return 0;
    e=&r->program->expr[p->path.root];
    /* This speculative path contains only VM-owned reads, no host callbacks.
     * NULL denotes the original zero-initialized V_UNDEFINED value. Borrow
     * only inside this check; never retain an address across evaluator calls. */
    if(e->kind==E_VAR){
        const Frame *f=&task->frames[frame];
        if(game_array_selected(r,e->name)){
            if(!game_array_value_valid(r,&r->game_array_root))return 0;
            root=&r->game_array_root;
        }else{
            k=frame_local_find55(f,e->name,1);
            if(k>=0)root=&f->classic->locals[k].value;
        }
    }else{
        index=state_field_index(r,&p->path.owner,e->name);
        if(index>=0)root=&r->state_fields[index].value;
    }
    if(root?!results_same_value(root,&p->path.base):p->path.base.kind!=V_UNDEFINED)return 0;
    current=&p->path.base;
    for(k=0;k<p->key_index&&k<p->path.count-1;k++){
        next=NULL;
        if(current&&current->kind==V_ARRAY){
            if(!array_value_valid(r,current->array))return 0;
            index=array_entry_find(r,current->array,&p->path.keys[k]);
            if(index>=0)next=&r->array_entries[index].value;
        }
        if(next?!results_same_ancestor(next,&p->ancestors[k]):p->ancestors[k].kind!=V_UNDEFINED)return 0;
        current=next;
    }
    return 1;
}
static int results_readonly_guards(GscRuntime *r,Task *task,int *read) {
    ResultsTask *state=task->results;
    int n,captured=0,functionCaptured=0;
    for(n=0;n<task->depth;n++) {
        ResultsPending *p=&state->pending[n];
        if(p->function_guard){if(!function_value_valid(r,&p->current))return 0;captured=functionCaptured=1;}
        if(p->path_ready && !results_readonly_path(r,task,n,p))return 0;
        if(p->path_ready)captured=1;
        if(p->owner_guard&&!results_readonly_receiver(r,&p->owner,read))return 0;
        if(p->receiver_guard&&!results_readonly_receiver(r,&p->receiver,read))return 0;
    }
    for(n=0;n<state->node_count;n++) {
        ResultsNode *p=&state->nodes[n];
        if(p->function_guard){if(!function_value_valid(r,&p->b))return 0;captured=functionCaptured=1;}
        if(p->receiver_guard&&!results_readonly_receiver(r,&p->receiver,read))return 0;
    }
    /* Captured paths retain both certificate fences. VM-local expression
     * reads do not assign roots or ancestors; pushing an empty node adds no
     * guards and popping a local result only removes guards. The evaluator
     * already discards its carry at every host-backed operation or return.
     * Function guards still prohibit carry: writing a parent b result can
     * replace their captured function value. */
    if(captured)*read=1;
    return functionCaptured?2:1;
}
/* Stronger authority than the existing local operand read is available only
 * in the live paired native lane. The actor validator, developer reply and
 * the complete guard pass must all succeed in the same synchronous call.
 * A substituted supplier can never return a run to its own caller. */
static GscActivationReader results_activation(const GscRuntime *r,const Task *task){
#if GSC_EVAL_RUN_ENABLED
    extern GscActivationReader gsc_session_actor_program_activation(const GscRuntime *,
        const GscReadOnlyContext *,void *,int (*)(void *,const GscEntityRef *),const GscEntityRef *);
    if(task->status==TASK_READY&&task->serial&&task->depth>0&&!task->context_retired&&
       r->executing_task==task&&!r->placed_cohort&&!r->stack_program.words&&
       task->map_certificate.receipt&&task->map_certificate.current&&
       r->r237_frame_buckets_enabled&&r->r243_controller_enabled&&
       !task->stack&&!task->wait_archive&&!r->error[0]&&
       !r->entity_field_busy&&!r->entity_method_busy&&!r->animation_namespace_busy&&
       actor_same_native_reader(r,task,&task->certificate.owner))
        return gsc_session_actor_program_activation(r,&r->readonly_context,r->entities.user,
            r->entities.validate,&task->certificate.owner);
#else
    (void)r;(void)task;
#endif
    return NULL;
}
static int results_guard_read(GscRuntime *r,Task *task,int line,int *nativeRead) {
    int n,k,read=0;ResultsTask *state=task->results;
    /* All reads in this scope use the bound Session allocation validator.
     * Fence once on each side, including when a read fails. Unbound callers,
     * unsupported captures use the original order. */
    if(r->state_enabled && task->status!=TASK_DEAD && r->readonly_context.frame_active &&
       !r->state_arena_busy && !r->entity_prepare_busy && !r->entity_certificate_busy &&
       readonly_context_selected(r,task)){
        int alive,eligible;
        int confirmed=0;
        GscActivationReader open=nativeRead?results_activation(r,task):NULL;
        if(!entity_certificate_read(r,task,open,open?&confirmed:NULL))return 0;
        alive=readonly_receivers_live(r,task,&read);
        if(r->error[0])return 0;
        eligible=alive ? results_readonly_guards(r,task,&read) : 0;
        /* On the native binding, the successful scan above read only VM
         * values and GAME allocations after the entry certificate. Nothing
         * dispatched an effect or changed an owner. Only a confirmed native
         * program reader may additionally advance the local expression run.
         * Failed/unsupported scans and generic hosts retain the exit call. */
        if(read && !(r->native_readonly_scan && alive && eligible) &&
           !entity_certificate_current(r,task))return 0;
        if(!alive){entity_task_retire(r,task);return 0;}
        if(eligible){
            if(nativeRead)*nativeRead=eligible==1;
            if(confirmed==1&&eligible==1&&nativeRead)*nativeRead=EVAL_RUN;
            return 1;
        }
    }else if(!refresh_state_context(r,task)||task->status==TASK_DEAD)return 0;

    for(n=0;n<task->depth;n++) {
        ResultsPending *p=&state->pending[n];
        if(p->function_guard&&!function_value_valid(r,&p->current))return rfail(r,line,"captured function reference is invalid");
        if(p->owner_guard&&!state_field_owner(r,&p->owner,line))return 0;
        if(p->receiver_guard&&!state_receiver(r,&p->receiver,line))return 0;
        if(task->status==TASK_DEAD)return 0;
        if(p->path_ready) {
            Value root,current,next;const Expr *e=&r->program->expr[p->path.root];
            memset(&root,0,sizeof(root));
            if(e->kind==E_VAR) {
                Frame *f=&task->frames[n];
                if(game_array_selected(r,e->name)) {
                    if(!game_array_read(r,line,&root))return 0;
                } else {
                    k=frame_local_find55(f,e->name,1);
                    if(k>=0)root=f->classic->locals[k].value;
                }
            } else {
                int field=state_field_index(r,&p->path.owner,e->name);
                if(field>=0)root=r->state_fields[field].value;
            }
            if(!results_same_value(&root,&p->path.base))
                return rfail(r,line,"captured array root changed during expression");
            current=p->path.base;
            for(k=0;k<p->key_index&&k<p->path.count-1;k++) {
                memset(&next,0,sizeof(next));
                if(current.kind==V_ARRAY&&!array_read_key(r,current.array,&p->path.keys[k],line,&next))return 0;
                if(!results_same_ancestor(&next,&p->ancestors[k]))
                    return rfail(r,line,"captured array ancestor changed during expression");
                current=next;
            }
        }
    }
    for(n=0;n<state->node_count;n++)if(state->nodes[n].function_guard&&!function_value_valid(r,&state->nodes[n].b))return rfail(r,line,"captured computed function reference is invalid");
    for(n=0;n<state->node_count;n++)if(state->nodes[n].receiver_guard&&
        !state_receiver(r,&state->nodes[n].receiver,line))return 0;
    return refresh_state_context(r,task)&&task->status!=TASK_DEAD;
}
static int results_guard(GscRuntime *r,Task *task,int line){
    return R55B_CALL(r,R55B_GUARD,results_guard_read(r,task,line,NULL));
}
/* Called at a boundary which formerly required the complete ordered guard.
 * Paths and functions captured inside the VM are not covered by the program
 * proof and must be checked afresh. Refusals go through the original path. */
static int results_resume_run(GscRuntime *r,Task *task,int line,int *read) {
    int inspected=0;
    *read=0;
    if(r->executing_task!=task||task->status!=TASK_READY||r->error[0]||
       r->r55_breakdown_scope||task->context_retired||
       !readonly_receivers_live(r,task,&inspected)||r->error[0]||
       results_readonly_guards(r,task,&inspected)!=1)
        return results_guard_read(r,task,line,read);
#if GSC_EVAL_VERIFY
    if(!results_guard_read(r,task,line,NULL))
        return rfail(r,line,"local expression lost its task before resuming");
#endif
    *read=EVAL_RUN;
    return 1;
}
/* ResultsTask is zero-allocated. Only a completed expression can release
 * a node for reuse. At that point argument is the entire populated prefix,
 * even for calls that evaluate right to left. Suspended calls still own
 * their slot. GC and COW continue to inspect all MAX_PARAMS values. */
static size_t results_argument_bytes(int count) {
    return ((unsigned)count<=MAX_PARAMS?(size_t)count:MAX_PARAMS)*sizeof(Value);
}
/* Called only on detached storage after results_reclaim_prefix. A clean
 * interpreter wait has no active slot. Every statement (including a
 * returned frame) passed results_clear_statement, and indexed commits
 * already cleared the path. Popped nodes can retain operands. Once a
 * call completes, even right-to-left evaluation has populated exactly
 * args[0..argument). Partial calls stay live and cannot take this path.
 * GC only remaps active slots. A fresh entry revokes completed_wait. */
static void results_reset_suspension(ResultsTask *state,size_t head,size_t tail) {
    unsigned i;
    if(state->completed_wait==1) {
        for(i=0;i<state->written_nodes;i++)
            if((unsigned)state->nodes[i].argument>MAX_PARAMS)break;
        if(i==state->written_nodes) {
            for(i=0;i<state->written_nodes;i++) {
                ResultsNode *node=state->nodes+i;
                size_t used=offsetof(ResultsNode,args)+results_argument_bytes(node->argument);
                memset(node,0,used);
            }
            memset(state,0,offsetof(ResultsTask,nodes));
            return;
        }
    }
    memset(state,0,head);
    memset(state->pending,0,tail);
}
#if RESULTS_WAIT_CALL
/* This entry is a root of a direct script expression assigned to a
 * local. The callee already owns its parameters. A return writes a,
 * then the regular dispatcher delivers it to the waiting assignment. */
static int results_waiting_site(const GscProgram *g,const Task *t,int frame,
                               int instruction,int expression,int count){
    const Frame *caller,*callee;
    const Expr *e;
    if(!g||frame<0||frame>MAX_FRAMES-2||frame+2!=t->depth||
       instruction<0||instruction>=g->code_count||
       expression<0||expression>=g->expr_count||(unsigned)count>MAX_PARAMS)return 0;
    caller=t->frames+frame;callee=caller+1;
    e=g->expr+expression;
    return caller->classic&&callee->classic&&!caller->compact&&!callee->compact&&
        caller->allocation&&caller->allocation<callee->allocation&&
        callee->allocation<=t->frame_sequence&&caller->pc==instruction+1&&
        g->code[instruction].kind==I_SET&&g->code[instruction].expr==expression&&
        (e->kind==E_SCOPED_CALL||
         (e->kind==E_NATIVE_CALL&&e->call_binding==GSC_EXPR_TARGET_LOCAL_SCRIPT))&&
        e->target>=0&&e->target<g->func_count&&e->target==callee->fn&&e->argc==count;
}
static int results_pause_event_call(const GscRuntime *r,Task *t,const ResultsTask *s){
    static const ResultsPending empty;
    static const ResultsNode zero;
    const ResultsPending *p;
    const ResultsNode *node;
    ResultsWaitingCall *w=&t->waiting_call;
    int k,frame;
    size_t bytes;
    /* task_results_suspend checked pins, retention, serial, pool room and
     * dispatcher roots. This second form of transfer is EVENT only, after
     * a completed interpreter entry, outside INIT and sealed cohorts. */
    if(t->status!=TASK_EVENT||t->r237_enqueued||!t->event[0]||
       t->depth<2||t->depth>MAX_FRAMES||t->event_frame!=t->depth-1||
       t->stack||t->wait_archive||w->serial||r->placed_cohort||
       !map_continuation_storage(r)||r->native_readonly_scan!=1||
       !r->map_actor_animations_enabled||r->r55_breakdown_scope||
       r->stack_program.words||r->error[0]||
       (t->wait_without_arrays!=TASK_EVENT&&t->wait_result_arrays!=TASK_EVENT)||
       s->node_count!=1||s->completed_wait||s->suspended_nodes||s->suspended_frames||
       !s->written_nodes||s->written_nodes>RESULTS_EXPR_CAPACITY||
       s->written_frames<t->depth||s->written_frames>MAX_FRAMES||
       s->written_frames>t->frame_sequence)return 0;
    frame=t->depth-2;p=s->pending+frame;node=s->nodes;
    for(k=0;k<MAX_FRAMES;k++)if(s->active[k]!=(k==frame))return 0;
    if(node->frame!=frame||node->destination||node->phase!=RESULTS_CALL_WAIT||
       node->function_guard||node->receiver_guard||
       p->stage||p->argument||p->expression_active!=1||
       !results_waiting_site(r->program,t,frame,p->instruction,node->expression,node->argument))
        return 0;
    /* Require the exact untouched suffix, including paths, captures,
     * arguments beyond arity and slot padding. The wait mask is never
     * authority to omit even one live GC/COW root. Frame locals and
     * event filters remain in their normal storage and root walks. */
    bytes=(size_t)node->argument*sizeof(Value);
    if(memcmp((const unsigned char*)p+offsetof(ResultsPending,assignment_active),
              (const unsigned char*)&empty+offsetof(ResultsPending,assignment_active),
              sizeof(empty)-offsetof(ResultsPending,assignment_active))||
       memcmp((const unsigned char*)node+offsetof(ResultsNode,a),
              (const unsigned char*)&zero+offsetof(ResultsNode,a),
              offsetof(ResultsNode,args)-offsetof(ResultsNode,a))||
       memcmp((const unsigned char*)node->args+bytes,
              (const unsigned char*)zero.args+bytes,sizeof(zero.args)-bytes))return 0;
    for(k=0;k<node->argument;k++)if(node->args[k].kind==V_ARRAY)return 0;
    /* Non-array operands in this spent list have no GC or COW edges.
     * The callee may already have overwritten a parameter. Do not copy
     * the original actuals into the callee again on resumption. */
    /* There is no fallible operation between publishing this frame
     * record and resetting both written prefixes in the pool handoff. */
    w->sequence=t->frame_sequence;w->frame=frame;
    w->caller=t->frames[frame].allocation;w->callee=t->frames[frame+1].allocation;
    w->target=t->frames[frame+1].fn;w->pc=t->frames[frame+1].pc;
    w->instruction=p->instruction;w->expression=node->expression;
    w->count=node->argument;w->written_nodes=s->written_nodes;w->written_frames=s->written_frames;
    w->serial=t->serial;
    return 1;
}
static int results_resume_event_call(GscRuntime *r,Task *t,ResultsTask *s){
    ResultsWaitingCall *w=&t->waiting_call;
    const int frame=w->frame;
    ResultsNode *node=s->nodes;
    /* The scheduler has rechecked the wait owner. Restore into an empty
     * workspace before the first instruction guard. No source expression
     * is replayed, and no permission is restored. */
    if(!w->serial||w->serial!=t->serial||w->sequence!=t->frame_sequence||
       r->executing_task!=t||t->status!=TASK_READY||t->context_retired||
       t->stack||t->wait_archive||s->node_count||s->written_nodes||s->written_frames||
       !w->written_nodes||w->written_nodes>RESULTS_EXPR_CAPACITY||
       w->written_frames<t->depth||w->written_frames>MAX_FRAMES||
       w->written_frames>w->sequence||
       !results_waiting_site(r->program,t,frame,w->instruction,w->expression,w->count)||
       t->frames[frame].allocation!=w->caller||t->frames[frame+1].allocation!=w->callee||
       t->frames[frame+1].fn!=w->target||t->frames[frame+1].pc!=w->pc)
        return rfail(r,0,"event continuation changed its call frame");
    s->written_frames=w->written_frames;s->written_nodes=w->written_nodes;
    s->active[frame]=1;s->pending[frame].instruction=w->instruction;
    s->pending[frame].expression_active=1;
    s->node_count=1;node->frame=frame;node->phase=RESULTS_CALL_WAIT;
    node->argument=w->count;node->expression=w->expression;
    /* push_frame_core already consumed these operands. The only exit
     * from CALL_WAIT writes a and switches to CALL_READY. That branch
     * delivers a without consulting args. Retain the cursor for the
     * normal prefix reset. No original array root is elided here. */
    memset(w,0,sizeof(*w));
    return 1;
}
#endif
/* Frames, locals, wait payloads, notification subscriptions and the queue
 * key belong to Task. An expression-free wait needs none of the much larger
 * Results workspace. Only the scheduler can hand it back, after the source
 * stack and all child borrows have unwound. A wake enters run_task_results
 * through its normal zeroed workspace acquisition. A suspended parent
 * retains its original workspace unless its entire live assignment
 * and closed call have been transferred into the owning Task. */
static void task_results_suspend(GscRuntime *r,Task *task,uint64_t serial) {
    ResultsTask *s;
    size_t head,tail;
    if(!serial||task->serial!=serial||task==r->executing_task||
       (task->status!=TASK_SLEEP&&task->status!=TASK_EVENT)||
       task->host_entry_pins||task->context_retired||task->retired_depth||
       task->retained_owner_refs||task->retained_archive_refs||
       task->initial_thread_result||task->delivery_next||
       task==r->array_dispatch_root||task==r->map_model_start_root||
       !results_pool_room(r)||!task->results)return;
    s=task->results;
    if(s->completed_wait!=1||s->suspended_frames!=s->written_frames||
       s->suspended_nodes!=s->written_nodes||
       !results_inactive_prefix(r,task,task->depth)){
#if RESULTS_WAIT_CALL
        if(!results_pause_event_call(r,task,s))return;
#else
        return;
#endif
    }
    /* A transferred parent keeps completed_wait zero. Its workspace uses
     * the full written-prefix reset, never the clean-wait shortcut.
     * No callback, allocation or collector runs during this transfer. */
    head=offsetof(ResultsTask,nodes)+(size_t)s->written_nodes*sizeof(*s->nodes);
    tail=(size_t)s->written_frames*sizeof(*s->pending);
    task->results=NULL;
    results_reset_suspension(s,head,tail);
    results_push_empty(r,s);
}
/* A complete statement owns a contiguous argument prefix. Keep every
 * operand live through a yield. At completion reset the prefix, loop
 * and captured ancestors, leaving only bytes that are already zero. */
static void results_clear_statement(ResultsTask *state,int frame,int freshKind) {
    ResultsPending *p=state->pending+frame;
    state->active[frame]=0;
    /* A fresh statement starts with a zeroed slot. Only the instruction
     * number is stored by a local control transfer. SET and JZ also write
     * value, and delivery already cleared expression_active. Restore the
     * complete zero image. A loop boundary, return, resumed expression or
     * observer always uses the ordinary prefix reset below. */
    switch(freshKind){
      case I_SET:case I_JZ:
        memset(&p->value,0,sizeof(p->value));
        /* fall through */
      case I_EMPTY:case I_JUMP:case I_BREAK:case I_CONTINUE:
        p->instruction=0;
        return;
    }
    size_t end=offsetof(ResultsPending,ancestors)+(size_t)p->key_index*sizeof(p->ancestors[0]);
    memset(p,0,offsetof(ResultsPending,args)+results_argument_bytes(p->argument));
    memset((unsigned char*)p+offsetof(ResultsPending,loop),0,end-offsetof(ResultsPending,loop));
}
#ifndef COD1_GSC_RESULTS_RESET
#define COD1_GSC_RESULTS_RESET 1
#endif
/* An inactive node belongs to this task and this linked program until
 * results_reset_suspension (or the full pool reset). Use only the previous
 * completed node's writes. The new expression has not started yet.
 * A short reset leaves exactly the same all-zero image, including Value
 * tails visible to the GC, COW and suspended-call checks. */
static void results_reset_node(const GscRuntime *r,ResultsNode *node){
    int argc=node->argument;
    if(!node->phase&&!argc){
        memset(node,0,offsetof(ResultsNode,a));
        return;
    }
    if(COD1_GSC_RESULTS_RESET&&!node->function_guard&&!node->receiver_guard&&
       r->program->linked&&!r->placed_cohort&&!r->r55_breakdown_scope&&
       r->program->expr&&r->program->expr_count>0&&
       (unsigned)node->expression<(unsigned)r->program->expr_count){
        const Expr *old=r->program->expr+node->expression;
        if(!argc&&node->phase==1&&
           (old->kind==E_FIELD||old->kind==E_CAST||old->kind==E_UNARY||
            old->kind==E_ISDEFINED||old->kind==E_BINARY)){
            /* Success at phase one of a binary is short-circuit. A
             * reversed index, a method and a script return cannot enter. */
            memset(node,0,offsetof(ResultsNode,b));
            return;
        }
        if(!argc&&node->phase==2&&(old->kind==E_BINARY||old->kind==E_INDEX)){
            memset(node,0,offsetof(ResultsNode,receiver));
            return;
        }
        if(!node->phase&&argc>0&&argc<=MAX_PARAMS&&
           (old->kind==E_VECTOR||old->kind==E_NATIVE_CALL)){
            /* Args are populated right to left but only a complete call
             * can release this slot. A callee result uses CALL_READY. */
            memset(node,0,offsetof(ResultsNode,a));
            memset(node->args,0,(size_t)argc*sizeof(Value));
            return;
        }
    }
    memset(node,0,offsetof(ResultsNode,args)+results_argument_bytes(argc));
}
static int results_node_push(GscRuntime *r,Task *task,int frame,int expression,int destination,int line) {
    ResultsNode *node;ResultsTask *state=task->results;
    if(expression<0||expression>=r->program->expr_count||
       state->node_count>=RESULTS_EXPR_CAPACITY)
        return rfail(r,line,"resumable expression nesting limit");
    node=&state->nodes[state->node_count++];
    if(state->node_count>state->written_nodes)state->written_nodes=(unsigned char)state->node_count;
    results_reset_node(r,node);
#if defined(COD1_VERIFY_RESULTS_RESET) && COD1_VERIFY_RESULTS_RESET
    {
        static const ResultsNode zero={0};
        if(memcmp(node,&zero,sizeof(zero)))return rfail(r,line,"expression slot not clean on reuse");
    }
#endif
    node->expression=expression;node->frame=frame;node->destination=destination;return 1;
}
static int results_operator(GscRuntime *r,const Expr *e,Value a,Value b,int line,Value *out) {
    int k;memset(out,0,sizeof(*out));
    if(a.kind==V_UNDEFINED)return undefined_left_result(r,e,&b,line,out);
    if(e->kind!=E_UNARY&&(a.kind==V_STRUCT||b.kind==V_STRUCT||
       ((e->op==T_EQ||e->op==T_NE)&&(a.kind==V_ARRAY||b.kind==V_ARRAY))))
        return object_reference_compare(r,e->op,&a,&b,line,out);
    if(animation_namespace_kind(a.kind)||animation_namespace_kind(b.kind))return animation_namespace_compare(r,e->op,&a,&b,line,out);
    if(a.kind==V_ANIMATION||b.kind==V_ANIMATION)return animation_compare(r,e->op,&a,&b,line,out);
    if(a.kind==V_HUDELEM||b.kind==V_HUDELEM)return hud_compare(r,e->op,&a,&b,line,out);
    if(localized_token_equal(r,e->op,&a,&b,out))return 1;
    if(a.kind==V_VEHICLE_NODE||b.kind==V_VEHICLE_NODE)return vehicle_node_compare(r,e->op,&a,&b,line,out);
    if(a.kind==V_NODE||b.kind==V_NODE)return node_compare(r,e->op,&a,&b,line,out);
    if(e->kind==E_UNARY) {
        if(e->op=='~')return integer_bitwise_unary(r,&a,line,out);
        if(e->op=='!') {
            if(a.kind>V_STRING)return rfail(r,line,"vector/entity boolean semantics are unsupported");
            out->kind=V_NUMBER;out->integer=1;out->number=(float)!truth(a);return 1;
        }
        if(r->vector_arithmetic_enabled&&a.kind==V_VECTOR)
            return vector_arithmetic_unary(r,e->op,&a,line,out);
        if(a.kind!=V_NUMBER)return rfail(r,line,"numeric unary operator requires number");
        if(r->scalar_switch_enabled)return scalar_unary(r,&a,line,out);
        *out=a;out->number=-a.number;return 1;
    }
    if(b.kind==V_UNDEFINED&&!console_append_missing(r,e,&a,&b))
        return rfail(r,line,"undefined value in expression");
    if(r->integer_bitwise_enabled&&(e->op=='|'||e->op=='^'||e->op=='&'))
        return integer_bitwise_binary(r,e->op,&a,&b,line,out);
    /* R96 event payload filters compare opaque complete identities. This
     * bounded port policy does not dereference or validate an entity, and is
     * selected only by the explicit payload runtime. Older modes stay strict. */
    if(r->event_payloads_enabled&&a.kind==V_ENTITY&&b.kind==V_ENTITY&&
       (e->op==T_EQ||e->op==T_NE)) {
        return object_reference_compare(r,e->op,&a,&b,line,out);
    }
    if(e->op=='+'&&string_vector_concat_pair(r,&a,&b))return string_vector_concat(r,&a,&b,line,out);
    if(r->vector_arithmetic_enabled&&(a.kind==V_VECTOR||b.kind==V_VECTOR)&&
       e->op!=T_EQ&&e->op!=T_NE)
        return vector_arithmetic_binary(r,e->op,&a,&b,line,out);
    if(a.kind==V_VECTOR&&b.kind==V_VECTOR&&(e->op=='+'||e->op==T_EQ||e->op==T_NE)) {
        if(e->op=='+') {
            out->kind=V_VECTOR;
            for(k=0;k<3;k++) {
                out->vector[k]=a.vector[k]+b.vector[k];
                if(!isfinite(out->vector[k]))return rfail(r,line,"nonfinite vector sum");
            }
        } else {
            k=a.vector[0]==b.vector[0]&&a.vector[1]==b.vector[1]&&a.vector[2]==b.vector[2];
            out->kind=V_NUMBER;out->integer=1;out->number=(float)(e->op==T_EQ?k:!k);
        }
        return 1;
    }
    if((e->op==T_EQ||e->op==T_NE||e->op==T_AND||e->op==T_OR)&&
       (a.kind>V_STRING||b.kind>V_STRING))
        return rfail(r,line,"vector/entity comparison semantics are unsupported");
    if(r239_mixed_scalar_pair(r,e->op,&a,&b))return r239_mixed_scalar_compare(r,e->op,&a,&b,line,out);
    if(r->scalar_switch_enabled)return scalar_binary_selected(r,e->float_arithmetic,e->op,&a,&b,line,out);
    out->kind=V_NUMBER;out->integer=1;
    switch(e->op) {
      case T_EQ:case T_NE:
        if(a.kind!=b.kind)return rfail(r,line,"equality type mismatch");
        k=a.kind==V_STRING?strcmp(a.str,b.str)==0:a.number==b.number;
        out->number=(float)(e->op==T_EQ?k:!k);return 1;
      case T_AND:out->number=(float)(truth(a)&&truth(b));return 1;
      case T_OR:out->number=(float)(truth(a)||truth(b));return 1;
      default:break;
    }
    if(a.kind!=V_NUMBER||b.kind!=V_NUMBER)return rfail(r,line,"numeric operator requires numbers");
    switch(e->op) {
      case '<':out->number=(float)(a.number<b.number);break;
      case '>':out->number=(float)(a.number>b.number);break;
      case T_LE:out->number=(float)(a.number<=b.number);break;
      case T_GE:out->number=(float)(a.number>=b.number);break;
      case '+':out->number=a.number+b.number;out->integer=a.integer&&b.integer;break;
      case '-':out->number=a.number-b.number;out->integer=a.integer&&b.integer;break;
      case '*':out->number=a.number*b.number;out->integer=a.integer&&b.integer;break;
      case '/':
        if(b.number==0)return rfail(r,line,"division by zero");
        out->number=a.number/b.number;out->integer=0;break;
      default:return rfail(r,line,"unsupported operator");
    }
    return isfinite(out->number)?1:rfail(r,line,"nonfinite expression");
}
#include "gsc_vm_results_binary56.inc"
/* 1: result delivered, 2: callee pushed; 0: refusal/cancellation. No expression
 * is restarted on resume. Parent destination and already computed values live
 * in the task-owned nodes. All node transitions share the scheduler budget. */
static int thread_expression_bound(const GscProgram *g,const Expr *e){
    if(e->argc<0 || e->argc>MAX_PARAMS)return 0;
    if(e->op==GSC_THREAD_EXPR_COMPUTED)return g->function_ref_mode && e->a>=0 && e->a<g->expr_count;
    if(e->op!=GSC_THREAD_EXPR_NAMED)return 0;
    if(e->b<0)return e->target>=0 && e->target<g->func_count;
    return (e->receiver_binding_kind==GSC_RECEIVER_TARGET_LOCAL_SCRIPT ||
            e->receiver_binding_kind==GSC_RECEIVER_TARGET_QUALIFIED_SCRIPT) &&
           e->receiver_script_target>=0 && e->receiver_script_target<g->func_count;
}
/* Only the native scan can prove that adjacent continuation operations
 * are local. A profiler clock is itself a callback. Never carry a read
 * across that observer, a new capture or a suspension. Crossing a local
 * statement additionally requires results_actor_statement. */
static int results_local_read(const GscRuntime *r,int checked) {
    return (checked==EVAL_LOCAL||eval_run(checked))&&
        r->native_readonly_scan==1&&!r->r55_breakdown_scope ? checked : 0;
}
/* A successful native guard can supply the opening task certificate
 * for a local step. No proof survives capturing the receiver,
 * dispatch, re-entry or a yield. A new receiver always goes through
 * state_receiver_after_entry, including its allocation/retirement checks.
 * Non-entity classes (including WORLD) keep their own field authority. */
static int results_native_entry(GscRuntime *r,Task *task,int checked) {
    return results_local_read(r,checked)&&r->executing_task==task&&task->status==TASK_READY&&
        r->state_enabled&&r->readonly_context.frame_active&&!task->returned_body.serial&&
        !r->error[0]&&!r->state_arena_busy&&!r->entity_prepare_busy&&!r->entity_certificate_busy;
}
static int results_receiver_entry(GscRuntime *r,Task *task,const Value *receiver,int checked) {
    return results_native_entry(r,task,checked)&&(receiver->kind==V_ENTITY||receiver->kind==V_LEVEL);
}
static int results_capture_receiver(GscRuntime *r,Task *task,const Value *receiver,int line,int checked) {
    return results_receiver_entry(r,task,receiver,checked)?
        state_receiver_after_entry(r,receiver,line,NULL):state_receiver(r,receiver,line);
}
static int results_actor_statement(GscRuntime *,Task *,const ResultsTask *,int);
#if GSC_EVAL_RUN_ENABLED && defined(COD1_GSC_EXEC_VALUES) && COD1_GSC_EXEC_VALUES
#define RESULTS_VM_VALUES 1
#else
#define RESULTS_VM_VALUES 0
#endif
/* Earlier VM-local steps cannot manufacture EVAL_RUN. This observation
 * starts at an actual paired native certificate, not a pointer match.
 * Require the original lexical run and recheck all live namespace and
 * time identities. An inactive namespace, observer, new Task or any
 * callback forces the ordinary entry and exit paths. */
static int results_vm_namespace(GscRuntime *r,Task *task,const ResultsTask *state,int entry){
    if(!RESULTS_VM_VALUES||!eval_run(entry)||!results_actor_statement(r,task,state,entry)||
       r->placed_cohort||r->animation_namespace_busy||r->entity_field_busy||
       r->entity_method_busy||task->context_retired||!task->serial||
       !animation_namespace_scope(r))return 0;
    return r237_owner_current(r,r237_owner_stamp(r));
}
/* A receiver is a new guard. Validate it in full. Only a fresh allocation
 * read of this task's own Actor adds a guard covered by the same native
 * scan. No provider, argument, mutation or suspension intervenes here.
 * As for local statements, a returned body, active observer, unpaired
 * program or captured function must go through the next ordered guard. */
static int results_actor_capture(GscRuntime *r,Task *task,const Value *receiver,int line,int *checked){
    int entry=*checked,allocation=0,now=r->now_ms;
    const ResultsTask *state=task->results;
    *checked=0;
    if(!results_receiver_entry(r,task,receiver,entry))
        return state_receiver(r,receiver,line);
    if(!state_receiver_after_entry(r,receiver,line,&allocation))return 0;
    if(allocation&&r->now_ms==now&&!task->context_retired&&
       actor_same_native_reader(r,task,&receiver->entity)&&
       results_actor_statement(r,task,state,entry)){
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
        /* In a campaign build require the actual GAME and Session
         * providers as well as the private scan contract above. */
        extern int gsc_session_actor_receiver_read(const GscRuntime *,const GscReadOnlyContext *,
            void *,int (*)(void *,const GscEntityRef *),const GscEntityRef *);
        if(!gsc_session_actor_receiver_read(r,&r->readonly_context,r->entities.user,
            r->entities.validate,&receiver->entity))return 1;
#endif
        *checked=entry;
    }
    return 1;
}
/* Classify before evaluating. Selected floating-point arithmetic
 * validates the execution context and can call a provider. Comparisons
 * in the source arithmetic profile use only the two numeric payloads. */
static int results_binary_data(const GscRuntime *r,const Expr *e,const Value *a,const Value *b,int nativeRead){
    if(e->kind==E_INDEX)return 1;
    /* Both the legacy and the selected scalar evaluator use strcmp for
     * equality of two owned strings. No cast, resolver or host is involved.
     * Keep the ordered exit guard for observers and every mixed pair. */
    if(a->kind==V_STRING&&b->kind==V_STRING&&e->kind==E_BINARY&&
       (e->op==T_EQ||e->op==T_NE))return results_local_read(r,nativeRead);
    if(a->kind!=V_NUMBER||b->kind!=V_NUMBER)return 0;
    if(a->integer&&b->integer)return 1;
    if(!results_local_read(r,nativeRead))return 0;
    if(!r->scalar_switch_enabled||!e->float_arithmetic)return 1;
    return e->float_arithmetic==2&&(e->op==T_EQ||e->op==T_NE||e->op=='<'||e->op=='>'||
        e->op==T_LE||e->op==T_GE);
}
/* On the four plain kinds the private predicate performs a tagged read
 * and updates its counters. Decide BEFORE dispatch, while the actual
 * callback and its context are known. An entity may call a validator.
 * The native call, its checks and its result conversion always run. */
static int results_plain_definition(const GscRuntime *r,int id,const Value *args,int argc,int checked){
    return argc==1&&id>=0&&id<BUILTIN_COUNT&&builtins[id].expression==builtin_isdefined&&
        (args->kind==V_UNDEFINED||args->kind==V_STRING||args->kind==V_VECTOR||args->kind==V_NUMBER)&&
        results_local_read(r,checked)&&gsc_native_registry_matches_global(r->native_registry,
            r->native_isdefined_import,bridge_isdefined_callback,r);
}
/* On success these exact R232 map operations finish with
 * r232_source_context -> console_context -> refresh_state_context.
 * Both the scalar operands and the selected operation must be known
 * before dispatch. Comparisons, other profiles and providers keep their
 * own evaluation rules. This selection is not an owner check. */
static int results_source_refresh(const GscRuntime *r,const Expr *e,const ResultsNode *node) {
    if(e->float_arithmetic!=2||!r->map_source_float_enabled||!r->program->map_source_float_selected||
       node->a.kind!=V_NUMBER)return 0;
    if(e->kind==E_CAST)return e->op==GSC_CAST_FLOAT||e->op==GSC_CAST_INT;
    return e->kind==E_BINARY&&r->scalar_switch_enabled&&node->b.kind==V_NUMBER&&
        (!node->a.integer||!node->b.integer)&&
        (e->op=='+'||e->op=='-'||e->op=='*'||e->op=='/');
}
/* Keep the first use of every stack slot on the regular path. Once an
 * inactive slot exists, an already checked root that cannot call the host
 * or suspend needs no temporary node. The same eval_inner owns all payload
 * rules. Never admit the animation namespace, game root or compact locals. */
static int results_local_atom(const GscRuntime *r,const Frame *f,const Expr *e){
    if(e->kind==E_VAR)
        return f->classic&&!f->compact&&(!r->anim_data_enabled||strcmp(e->name,"anim"))&&
            !game_array_selected(r,e->name);
    return e->kind==E_NUMBER||e->kind==E_STRING||
        (e->kind==E_LOCALIZED_STRING&&r->objectives_enabled);
}
/* The synchronous reducer owns only an already selected VM atom.
 * It carries no authority across a host, frame change, callback, wait
 * or capture. A deferred child still owns its full continuation. */
#if defined(COD1_GSC_RESULTS_LINEAR) && COD1_GSC_RESULTS_LINEAR
#define RESULTS_LINEAR 1
#else
#define RESULTS_LINEAR 0
#endif
enum { RESULTS_ATOM_READY=4 };
#if (defined(COD1_GSC_RESULTS_PLAN) && COD1_GSC_RESULTS_PLAN) || RESULTS_CLOSED_BUILD
/* A plan contains symbols and an operand schedule only. Never save a
 * variable address, allocation identity, native read or computed result.
 * Variable bindings retain the original reverse lookup and missing value.
 * The caller owns scratch until the last VM-only operation below. */
static const Value *results_plan_source(const Frame *f,const Expr *e,Value *scratch){
    static const Value missing={0},yes={V_NUMBER,1,1.0f},no={V_NUMBER,1},world={V_LEVEL};
    int slot;
    switch(e->results_plan){
    case RP_LOCAL:
        slot=frame_classic_find55(f->classic->locals,f->local_count,e->name,1);
        return slot<0?&missing:&f->classic->locals[slot].value;
    case RP_SELF:return &f->self;
    case RP_LEVEL:return &world;
    case RP_TRUE:return &yes;
    case RP_FALSE:return &no;
    case RP_UNDEFINED:return &missing;
    case RP_NUMBER:
        if(e->integer)scalar_integer(scratch,e->integer_value);
        else {memset(scratch,0,sizeof(*scratch));scratch->kind=V_NUMBER;scratch->number=e->number;}
        return scratch;
    case RP_STRING:
        memset(scratch,0,sizeof(*scratch));scratch->kind=V_STRING;
        str_copy(scratch->str,sizeof(scratch->str),e->name);return scratch;
    }
    return NULL;
}
static int results_plan_load(const Frame *f,const Expr *e,Value *dst){
    const Value *src=results_plan_source(f,e,dst);
    if(!src)return 0;
    if(src!=dst)*dst=*src;
    return 1;
}
#endif
#if defined(COD1_GSC_RESULTS_PLAN) && COD1_GSC_RESULTS_PLAN
enum { RP_MISS=-1, RP_FAILED=0, RP_DELIVER=1, RP_MATERIALIZED=2 };
/* No transition can leave this register pair live. An unsupported type
 * materializes its operands before the original operator, including the
 * provider's own guard. A local error also retains the original active
 * node and budget. Neither path retries a failed helper. */
static int results_plan_pair(GscRuntime *r,Task *task,Frame *f,int frame,int expression,
    int destination,Value *out,int line,int *budget,int checked){
    const Expr *e=&r->program->expr[expression];
    const Expr *table=r->program->expr;
    Value va,vb,result;
    const Value *a,*b=NULL;
    int status=RP_MISS;
    int pair=e->results_plan==RP_PAIR;
    if(e->kind==E_INDEX&&array_source_active(r)){
        b=results_plan_source(f,table+e->b,&vb);
        a=results_plan_source(f,table+e->a,&va);
    }else{
        a=results_plan_source(f,table+e->a,&va);
        /* Leave an undefined left operand at phase one. Equality still
         * needs the right expression, which can suspend or fail. */
        if(pair&&a&&(a->kind!=V_UNDEFINED||e->kind==E_INDEX))
            b=results_plan_source(f,table+e->b,&vb);
    }
    if(!a||(pair&&!b&&(e->kind==E_INDEX||a->kind!=V_UNDEFINED)))return RP_MISS;
    if(e->kind==E_INDEX){
        status=array_index_read(r,a,b,line,&result);
    }else if(e->kind==E_FIELD&&(a->kind==V_ARRAY||string_size_field(a,e->name))){
        status=array_field_read(r,a,e->name,line,&result);
    }else if(e->kind==E_BINARY&&b&&results_binary_data(r,e,a,b,checked)){
        status=results_binary56(r,e,a,b,line,&result);
    }else if(e->kind==E_UNARY&&e->op=='-'&&a->kind==V_NUMBER){
        status=scalar_unary(r,a,line,&result);
    }else if(e->kind==E_UNARY&&e->op=='!'&&(a->kind==V_NUMBER||a->kind==V_STRING)){
        static const Value empty={0};
        status=results_operator(r,e,*a,empty,line,&result);
    }
#if !GSC_EVAL_VERIFY
    /* The selected source helpers are local only when the exact lexical
     * run enters their PC53 map branch. The verification build calls
     * console_context, so it must have a fully materialized continuation. */
    else if(eval_run(checked)&&e->float_arithmetic==2&&a->kind==V_NUMBER&&
            r->map_source_float_enabled&&r->program->map_source_float_selected&&
            results_native_entry(r,task,checked)){
        if(e->kind==E_CAST&&(e->op==GSC_CAST_FLOAT||e->op==GSC_CAST_INT))
            status=r232_source_float_cast_read(r,e->op,a,line,&result,checked);
        else if(e->kind==E_BINARY&&b&&b->kind==V_NUMBER&&(!a->integer||!b->integer)&&
                (e->op=='+'||e->op=='-'||e->op=='*'||e->op=='/'))
            status=r232_source_float_value_read(r,e->op,a,b,line,&result,checked);
    }
#endif
    if(status==1){
        *budget-=pair?5:3;
        *out=result;
        return RP_DELIVER;
    }
    if(!results_node_push(r,task,frame,expression,destination,line))return RP_FAILED;
    ResultsTask *s=task->results;
    ResultsNode *node=&s->nodes[s->node_count-1];
    s->pending[frame].expression_active=1;
    node->a=*a;node->phase=1;
    if(b){node->b=*b;node->phase=2;}
    *budget-=2*node->phase+(status==0);
    return status==0?RP_FAILED:RP_MATERIALIZED;
}
/* Install the same frame and root set as the regular interpreter just
 * before the first potentially observable action. The receiver comes
 * after the reversed argument list. Its allocation and guard are still
 * handled by the original dispatch, never by the loader. */
static int results_plan_call(GscRuntime *r,Task *task,Frame *f,int frame,int expression,
    int destination,int line,int *budget){
    const Expr *table=r->program->expr,*e=table+expression;
    ResultsTask *s=task->results;
    ResultsNode *node;
    int k;
    if(!results_node_push(r,task,frame,expression,destination,line))return RP_FAILED;
    node=&s->nodes[s->node_count-1];
    s->pending[frame].expression_active=1;
    for(k=e->argc-1;k>=0;k--){
        if(!results_plan_load(f,table+e->args[k],node->args+k))break;
    }
    node->argument=e->argc-1-k;
    if(k<0&&e->results_plan==RP_METHOD&&results_plan_load(f,table+e->a,&node->receiver))
        node->phase=1;
    *budget-=2*(node->argument+node->phase);
    return RP_MATERIALIZED;
}
/* The ordinary machine charges one transition for an atom and two for
 * each consumed child, plus the final reduction. If ANY transition might
 * exhaust the budget or extend physical stack usage, enter it unchanged.
 * Only an inactive slot beyond all live roots may disappear. The largest
 * linked fragment here is a parent with atom children, depth two. */
static int results_plan_enter(GscRuntime *r,Task *task,Frame *f,int frame,int expression,
    int destination,Value *out,int line,int *budget,int checked){
    ResultsTask *s=task->results;
    const Expr *e;
    if((unsigned)expression>=(unsigned)r->program->expr_count)return RP_MISS;
    e=r->program->expr+expression;
    if(!e->results_plan||e->results_plan>RP_METHOD||*budget<1+2*e->results_loads||
       !results_local_read(r,checked)||r->placed_cohort||!r->state_enabled||
       !r->flow_enabled||!r->scalar_switch_enabled||!r->program->linked||
       !f->classic||f->compact||r->executing_task!=task||task->status!=TASK_READY||
       task->returned_body.serial||r->error[0]||!s->active[frame]||
       (unsigned)s->node_count>=s->written_nodes||s->written_nodes>RESULTS_EXPR_CAPACITY||
       (e->results_loads&&s->node_count+1>=s->written_nodes))return RP_MISS;
    if(out){
        if(s->pending[frame].expression_active||
           (s->node_count&&s->nodes[s->node_count-1].frame>=frame))return RP_MISS;
    }else{
        ResultsNode *parent;
        if(!s->pending[frame].expression_active||!s->node_count)return RP_MISS;
        parent=s->nodes+s->node_count-1;
        if(parent->frame!=frame)return RP_MISS;
        if(destination==-1)out=&parent->a;
        else if(destination==-2)out=&parent->b;
        else if(destination==-3&&!parent->receiver_guard)out=&parent->receiver;
        else if((unsigned)destination<MAX_PARAMS)out=parent->args+destination;
        else return RP_MISS;
    }
    if(e->results_plan<RP_SINGLE){
        if(!results_plan_load(f,e,out))return RP_MISS;
        --*budget;
        return RP_DELIVER;
    }
    if(e->results_plan<=RP_PAIR)
        return results_plan_pair(r,task,f,frame,expression,destination,out,line,budget,checked);
    return results_plan_call(r,task,f,frame,expression,destination,line,budget);
}
#endif
#if RESULTS_CLOSED_BUILD
#define RESULTS_CLOSED 1
/* These are exactly the runtime choices in eval_inner for the linked
 * RP_* leaves. No namespace, compact frame, game cell, validator or
 * provider is admitted by results_link_leaf. Never borrow a pointer
 * between leaves. The only persisted information is the immutable tag. */
static int results_closed_mode(const GscRuntime *r,const Frame *f){
    return r->program->linked&&r->state_enabled&&r->flow_enabled&&
        r->scalar_switch_enabled&&f->classic&&!f->compact&&
        (unsigned)f->local_count<=MAX_LOCALS;
}
static int results_closed_load(const Frame *f,const Expr *table,
    int parent,int child,Value *dst){
    /* A refused child stays unstarted. The original parent can still
     * issue its ordinary invalid-expression error, with the old cursor. */
    return (unsigned)child<(unsigned)parent&&results_plan_load(f,table+child,dst);
}
/* The current node and its opening budget step already exist. A leaf
 * skips the temporary child node iff results_operand would do so as well.
 * Consequently each committed leaf costs one child step plus the next
 * parent step. Leave every boundary case to the ordinary interpreter.
 * All roots (including the old inactive prefix) keep their exact bytes. */
static void results_closed_operands(GscRuntime *r,Frame *f,ResultsTask *state,
    ResultsNode *node,const Expr *e,int frame,int *budget,int checked){
    const Expr *table=r->program->expr;
    int k,argc,loads=e->results_loads;
    if(!loads||node->phase||node->argument||node->receiver_guard||node->function_guard||
       *budget<2*loads||!results_local_read(r,checked)||r->placed_cohort||
       !state->active[frame]||state->node_count<=0||
       state->node_count>=state->written_nodes||state->written_nodes>RESULTS_EXPR_CAPACITY||
       !results_closed_mode(r,f)||node->expression<0||node->expression>=r->program->expr_count||
       e!=table+node->expression)return;
    switch(e->results_plan){
    case RP_SINGLE:
        if(!results_closed_load(f,table,node->expression,e->a,&node->a))return;
        node->phase=1;*budget-=2;
        return;
    case RP_PAIR:{
        int reverse=e->kind==E_INDEX&&array_source_active(r);
        if(!results_closed_load(f,table,node->expression,reverse?e->b:e->a,reverse?&node->b:&node->a))return;
        node->phase=1;*budget-=2;
        /* The linker excludes && and ||. Preserve the undefined-left
         * diagnostic before even looking up the right local variable. */
        if(e->kind==E_BINARY&&node->a.kind==V_UNDEFINED&&e->op!=T_EQ&&e->op!=T_NE)return;
        if(!results_closed_load(f,table,node->expression,reverse?e->a:e->b,reverse?&node->a:&node->b))return;
        node->phase=2;*budget-=2;
        return;
    }
    case RP_METHOD:case RP_ARGUMENTS:
        argc=e->argc;
        if((unsigned)argc>MAX_PARAMS||loads>argc+(e->results_plan==RP_METHOD))return;
        for(k=argc-1;k>=0&&node->argument<loads;--k){
            if(!results_closed_load(f,table,node->expression,e->args[k],node->args+k))return;
            ++node->argument;*budget-=2;
        }
        if(e->results_plan==RP_METHOD&&node->argument==argc&&loads==argc+1){
            if(!results_closed_load(f,table,node->expression,e->a,&node->receiver))return;
            node->phase=1;*budget-=2;
        }
        return;
    }
}
#else
#define RESULTS_CLOSED 0
#endif
/* Only replace a child whose caller carries a native read across the
 * push. The parent phase and argument cursor have already advanced. A
 * plain local child cannot suspend, call the host or fail with a positive
 * budget. Charge its own instruction here, then let the parent resume
 * through its usual loop (and budget check). Preserve the high-water
 * prefix: first use, observed calls and refused pushes take the old path. */
static int results_operand(GscRuntime *r,Task *task,Frame *f,int frame,int expression,
                           int destination,int line,int *budget,int checked){
    ResultsTask *s=task->results;
#if defined(COD1_GSC_RESULTS_PLAN) && COD1_GSC_RESULTS_PLAN
    int planned=results_plan_enter(r,task,f,frame,expression,destination,NULL,line,budget,checked);
    if(planned!=RP_MISS){
        if(planned==RP_FAILED)return 0;
        return planned==RP_DELIVER&&RESULTS_LINEAR?RESULTS_ATOM_READY:1;
    }
#endif
    if(results_local_read(r,checked)&&!r->placed_cohort&&s->active[frame]&&*budget>0&&
       s->node_count>0&&s->node_count<s->written_nodes&&s->written_nodes<=RESULTS_EXPR_CAPACITY&&
       expression>=0&&expression<r->program->expr_count&&
       results_local_atom(r,f,&r->program->expr[expression])){
        ResultsNode *parent=&s->nodes[s->node_count-1];
        if(parent->frame==frame&&(destination==-1||destination==-2||
           (destination==-3&&!parent->receiver_guard)||(unsigned)destination<MAX_PARAMS)){
            Value *slot=destination==-1?&parent->a:destination==-2?&parent->b:
                destination==-3?&parent->receiver:&parent->args[destination];
            const Value *source=slot;
#if RESULTS_CLOSED_BUILD
            if(RESULTS_CLOSED&&r->program->expr[expression].results_plan>RP_NONE&&
               r->program->expr[expression].results_plan<RP_SINGLE&&
               results_closed_mode(r,f)&&results_plan_load(f,&r->program->expr[expression],slot)){
                --*budget;
                return 1;
            }
#endif
            if(!flow_budget(r,budget,line)||
               !eval_inner(r,f,expression,0,slot,line,NULL,&source))return 0;
            if(source!=slot)*slot=*source;
            return RESULTS_LINEAR?RESULTS_ATOM_READY:1;
        }
    }
    return results_node_push(r,task,frame,expression,destination,line);
}
/* Re-entering this parent used to go through the outer dispatch loop.
 * Successful direct operands kept the same frame and native read. Charge
 * the parent AFTER committing the child, even for the final operand.
 * On refusal the phase, argument cursor and every stored byte are the
 * same as at the old top-of-loop budget check. */
static int results_reduce(GscRuntime *r,Task *task,Frame *f,int frame,int expression,
                          int destination,int line,int *budget,int checked){
    int step=results_operand(r,task,f,frame,expression,destination,line,budget,checked);
    if(RESULTS_LINEAR&&step==RESULTS_ATOM_READY&&!flow_budget(r,budget,line))return 0;
    return step;
}
/* A run belongs to a single native Task. Only transfer to the same self or
 * level, and only through ordinary local parameter binding. A different
 * receiver, hidden validator, observer, allocation, or a fresh closure walk
 * requires a complete entry guard on the next iteration. */
enum { RESULTS_CALL_TRANSFER=3 };
static int results_local_binding(const GscRuntime *r,const char *name,const Value *v){
    return (v->kind==V_UNDEFINED||v->kind==V_NUMBER||v->kind==V_STRING||
        v->kind==V_LOCALIZED_STRING||v->kind==V_VECTOR||
        v->kind==V_ENTITY||v->kind==V_LEVEL)&&!game_array_selected(r,name);
}
/* A local COW array is a VM handle. Passing it to an ordinary local,
 * or returning its value to a waiting expression, cannot dispatch identity
 * providers. Keep script_return_value_valid and all assignment checks. */
static int results_vm_array(const GscRuntime *r,const Value *v){
    return RESULTS_VM_VALUES&&v->kind==V_ARRAY&&r->r238_array_value_cow_enabled&&
        r238_array_value_valid(r,v);
}
static int results_push_frame(GscRuntime *r,Task *task,int fn,const Value *args,
    int argc,const Value *self,int line,int read,int *next){
    int i,transfer=0;
    if(eval_run(read)&&r->executing_task==task&&task->status==TASK_READY&&
       !r->error[0]&&argc>=0&&argc<=MAX_PARAMS&&fn>=0&&fn<r->program->func_count&&
       (self->kind==V_LEVEL||(self->kind==V_ENTITY&&actor_same_native_reader(r,task,&self->entity)))){
        const Func *function=&r->program->funcs[fn];
        if(argc<=function->argc&&function->argc<=MAX_PARAMS){
            for(i=0;i<argc;i++)
                if(!results_local_binding(r,function->params[i],&args[i])&&
                   !(results_vm_array(r,&args[i])&&!game_array_selected(r,function->params[i])))break;
            if(i==argc){
                if(!push_frame_core(r,task,fn,args,NULL,argc,self,line,&transfer))return 0;
                if(transfer)*next=EVAL_RESUME;
                return 1;
            }
        }
    }
    return push_frame(r,task,fn,args,argc,self,line);
}
/* A fresh, ordinary root is either delivered synchronously or installed
 * once in the task's real expression stack. A miss must never restart the
 * root, a callback or the cursor of a suspended statement. */
static int results_open_root(GscRuntime *r,Task *task,Frame *f,int expression,Value *out,
                             int line,int *budget,int entryChecked){
    int frame=task->depth-1;
    ResultsTask *state=task->results;
    /* Preserve the original stack and error image on budget/depth
     * refusal. An older frame may be waiting below this root. Leave
     * every such capture and the inactive high-water prefix intact.
     * Placed cohort witnesses retain a byte image of the entire block. */
    if(results_local_read(r,entryChecked)&&!r->placed_cohort&&state->active[frame]&&*budget>0&&
       (unsigned)state->node_count<state->written_nodes&&state->written_nodes<=RESULTS_EXPR_CAPACITY&&
       (!state->node_count||state->nodes[state->node_count-1].frame<frame)&&
       expression>=0&&expression<r->program->expr_count&&
       results_local_atom(r,f,&r->program->expr[expression])){
        const Value *source=out;
#if RESULTS_CLOSED_BUILD
        if(RESULTS_CLOSED&&r->program->expr[expression].results_plan>RP_NONE&&
           r->program->expr[expression].results_plan<RP_SINGLE&&
           results_closed_mode(r,f)&&results_plan_load(f,&r->program->expr[expression],out)){
            --*budget;
            return RESULTS_ATOM_READY;
        }
#endif
        if(!flow_budget(r,budget,line)||
           !eval_inner(r,f,expression,0,out,line,NULL,&source))return 0;
        if(source!=out)*out=*source;
        return RESULTS_ATOM_READY;
    }
    if(!results_node_push(r,task,frame,expression,0,line))return 0;
    state->pending[frame].expression_active=1;
    return 1;
}
static int results_eval_continuation(GscRuntime *r,Task *task,Frame *f,int expression,Value *out,int line,int *budget,int entryChecked,int *exitRead) {
    ResultsTask *state=task->results;int frame=task->depth-1,k,target,argc,script;
    ResultsPending *pending=&state->pending[frame];
    /* Only the bound read-only context can carry a guard across a local
     * expression-stack change. Host results always take a fresh guard before
     * delivery. The proof is local to this evaluation and this task. */
    int parentChecked;
    int continuationChecked=entryChecked;
    if(!pending->expression_active) {
        int root=results_open_root(r,task,f,expression,out,line,budget,entryChecked);
        if(!root)return 0;
        if(root==RESULTS_ATOM_READY){parentChecked=entryChecked;goto deliver;}
    }
    while(state->node_count) {
        ResultsNode *node=&state->nodes[state->node_count-1];
        const Expr *e=&r->program->expr[node->expression];Value value;
        const Value *delivery=&value;
        int done=0,nativeRead=0,localOnly=0,fieldRead=0,sourceRefresh=0;
        int scriptRead=0,step=RESULTS_ATOM_READY;
        if(node->frame!=frame)return rfail(r,line,"invalid expression continuation frame");
        if(!flow_budget(r,budget,line))return 0;
        if(continuationChecked==EVAL_RESUME){
            continuationChecked=0;
            if(!results_resume_run(r,task,line,&nativeRead))return 0;
        }else if(continuationChecked){
            nativeRead=continuationChecked;continuationChecked=0;
        }else if(!R55B_CALL(r,R55B_GUARD,results_guard_read(r,task,line,&nativeRead)))return 0;
#if RESULTS_CLOSED_BUILD
        if(RESULTS_CLOSED&&e->results_loads)
            results_closed_operands(r,f,state,node,e,frame,budget,nativeRead);
#endif
        /* Scratch is not a continuation root. Clear it only on paths that
         * can produce a value; child pushes do not use or publish it. */
        switch(e->kind) {
          case E_NUMBER:case E_STRING:case E_LOCALIZED_STRING:case E_VAR:case E_EMPTY_ARRAY:case E_FUNC_REF:case E_ANIM_REF:case E_ANIMTREE_VALUE:
            /* Neither an anim owner nor an ordinal copied from this VM
             * calls a live provider after the namespace guard. The original
             * task budget, node, operand order and lookup stay in place. */
            if(RESULTS_VM_VALUES&&(e->kind==E_ANIM_REF||e->kind==E_ANIMTREE_VALUE||
               (e->kind==E_VAR&&e->name[0]=='a'&&!strcmp(e->name,"anim")))&&
               results_vm_namespace(r,task,state,nativeRead)){
#if GSC_EVAL_VERIFY
                if(!anim_data_current(r,task))return 0;
#endif
                if(e->kind==E_VAR)anim_data_owner_copy(r,&value);
                else if(!animation_namespace_copy_atom(r,node->expression,line,&value))return 0;
                done=localOnly=1;break;
            }
            /* A reference can come only from self or a classic local under
             * the carried native read. Both imply localOnly, so before the
             * store below there is no callback, suspension, frame pop or GC. */
            if(!eval_inner(r,f,node->expression,0,&value,line,&localOnly,
                e->kind==E_VAR&&results_local_read(r,nativeRead)?&delivery:NULL))return 0;
            done=1;break;
          case E_UNARY:case E_CAST:case E_FIELD:case E_ISDEFINED:
            if(e->kind==E_ISDEFINED&&e->call_binding==GSC_EXPR_TARGET_LOCAL_SCRIPT)goto script_call;
            if(node->phase==0) {
                node->phase=1;
                step=results_reduce(r,task,f,frame,e->a,-1,line,budget,nativeRead);
                if(!step)return 0;
                if(!RESULTS_LINEAR||step!=RESULTS_ATOM_READY){continuationChecked=nativeRead;continue;}
            }
            memset(&value,0,sizeof(value));
            if(e->kind==E_CAST) {
                sourceRefresh=results_source_refresh(r,e,node)&&results_native_entry(r,task,nativeRead);
                if(sourceRefresh&&eval_run(nativeRead)){
                    if(!r232_source_float_cast_read(r,e->op,&node->a,line,&value,nativeRead))return 0;
                    localOnly=1;sourceRefresh=0;
                }else if(e->float_arithmetic==2){if(!r232_source_float_cast(r,e->op,&node->a,line,&value))return 0;}
                else if(e->float_arithmetic==1){if(!r->timed_arithmetic_enabled)return rfail(r,line,"selected module numeric casts are unsupported");if(!float_arithmetic_cast(r,e->op,&node->a,line,&value))return 0;}
                else
                if(!r->scalar_switch_enabled||!scalar_cast(r,e->op,&node->a,line,&value))return 0;
            } else if(e->kind==E_UNARY) {
                /* Exact integer negation uses no foreign type adapter.
                 * Keep snapshots for all other unary operand families. */
                if(e->op=='-'&&r->scalar_switch_enabled&&node->a.kind==V_NUMBER&&
                   node->a.integer==1&&node->b.kind==V_UNDEFINED) {
                    if(!scalar_unary(r,&node->a,line,&value))return 0;
                } else if(!results_operator(r,e,node->a,node->b,line,&value))return 0;
                localOnly=node->a.kind==V_NUMBER || e->op=='!';
            } else if(e->kind==E_FIELD) {
                localOnly=node->a.kind==V_ARRAY || string_size_field(&node->a,e->name);
                if(localOnly) {
                    if(!array_field_read(r,&node->a,e->name,line,&value))return 0;
                } else if(RESULTS_VM_VALUES&&node->a.kind==V_ANIM&&
                          results_vm_namespace(r,task,state,nativeRead)&&
                          anim_data_value_valid(r,&node->a)){
                    /* V_ANIM is never an entity field. Its value belongs
                     * to the private VM table. Never retain the value or
                     * a pointer to a field across the next operation. */
#if GSC_EVAL_VERIFY
                    if(!state_field_receiver(r,&node->a,e->name,line))return 0;
#endif
                    int property=control_property_descriptor(r->program,e->name);
                    if(!state_field_value(r,&node->a,e->name,line,&value,property,NULL))return 0;
                    localOnly=1;
                } else if(results_receiver_entry(r,task,&node->a,nativeRead)) {
                    int property=control_property_descriptor(r->program,e->name);
                    /* The native classifier can retain the run only for
                     * dynamic fields read directly from the VM table. */
                    localOnly=node->a.kind==V_LEVEL;
                    if(!state_receiver_after_entry(r,&node->a,line,NULL)||
                       !state_field_value_read(r,&node->a,e->name,line,&value,property,
                           &fieldRead,nativeRead))return 0;
                } else if(!state_expression_field(r,&node->a,e,line,&value))return 0;
            } else {
                localOnly=results_plain_definition(r,e->target,&node->a,1,nativeRead);
                if(!R55B_CALL(r,R55B_NATIVE_EXPR,invoke_builtin_expression(r,e->target,&node->a,1,line,&value)))return 0;
            }
            done=1;break;
          case E_BINARY:case E_INDEX:
            if(node->phase==0) {
                node->phase=1;
                int reverse=e->kind==E_INDEX&&array_source_active(r);
                step=results_reduce(r,task,f,frame,reverse?e->b:e->a,reverse?-2:-1,line,budget,nativeRead);
                if(!step)return 0;
                if(!RESULTS_LINEAR||step!=RESULTS_ATOM_READY){continuationChecked=nativeRead;continue;}
            }
            if(node->phase==1) {
                if(e->kind==E_BINARY) {
                    if(node->a.kind==V_UNDEFINED&&e->op!=T_EQ&&e->op!=T_NE)
                        return rfail(r,line,"undefined value in expression");
                    if((e->op==T_AND||e->op==T_OR)&&node->a.kind>V_STRING)
                        return rfail(r,line,"vector/entity boolean semantics are unsupported");
                    if(e->float_arithmetic&&(e->op==T_AND||e->op==T_OR)&&node->a.kind==V_NUMBER&&!node->a.integer)return rfail(r,line,"selected module float boolean operation is unsupported");
                    if((e->op==T_AND&&!truth(node->a))||(e->op==T_OR&&truth(node->a))) {
                        memset(&value,0,sizeof(value));
                        value.kind=V_NUMBER;value.integer=1;value.number=(float)(e->op==T_OR);localOnly=1;done=1;break;
                    }
                }
                node->phase=2;
                int reverse=e->kind==E_INDEX&&array_source_active(r);
                step=results_reduce(r,task,f,frame,reverse?e->a:e->b,reverse?-1:-2,line,budget,nativeRead);
                if(!step)return 0;
                if(!RESULTS_LINEAR||step!=RESULTS_ATOM_READY){continuationChecked=nativeRead;continue;}
            }
            memset(&value,0,sizeof(value));
            localOnly=results_binary_data(r,e,&node->a,&node->b,nativeRead);
            sourceRefresh=!localOnly&&results_source_refresh(r,e,node)&&results_native_entry(r,task,nativeRead);
            /* results_source_refresh selects precisely the numeric source
             * branch of scalar_binary_selected. Both operands are numbers,
             * at least one is a float, and the original operation still
             * applies its PC53, rounding and finite-domain checks. */
            if(sourceRefresh&&eval_run(nativeRead)){
                if(!r232_source_float_value_read(r,e->op,&node->a,&node->b,line,&value,nativeRead))return 0;
                localOnly=1;sourceRefresh=0;
            }else if(!(e->kind==E_INDEX?array_index_read(r,&node->a,&node->b,line,&value):
                results_binary56(r,e,&node->a,&node->b,line,&value)))return 0;
            done=1;break;
          case E_THREAD_CALL:
            if(!r->r243_thread_start_enabled || !thread_expression_bound(r->program,e))
                return rfail(r,line,"thread expression requires a bound script and native thread entry");
            /* Arguments, receiver and optional function pointer follow the
             * same evaluation order as the other script calls below. */
          case E_DYNAMIC_CALL:
            if((e->kind==E_DYNAMIC_CALL || e->op==GSC_THREAD_EXPR_COMPUTED) && !r->function_refs_enabled)return rfail(r,line,"computed call mode is unavailable");
            if(node->phase==RESULTS_CALL_READY){memset(&value,0,sizeof(value));value=node->a;done=1;break;}
            if(node->phase==RESULTS_CALL_WAIT)return rfail(r,line,"computed callee result is unavailable");
            if(node->phase==0) {
                /* Original script compiler emits the reversed argument list
                 * before the receiver and then the computed function value. */
                if(node->argument<e->argc) {
                    k=e->argc-1-node->argument++;
                    if(!results_operand(r,task,f,frame,e->args[k],k,line,budget,nativeRead))return 0;
                    continuationChecked=nativeRead;continue;
                }
                node->phase=1;
                if(e->b>=0){if(!results_node_push(r,task,frame,e->b,-3,line))return 0;continue;}
            }
            if(node->phase==1) {
                if(e->b>=0) {
                    if(!results_capture_receiver(r,task,&node->receiver,line,nativeRead))return 0;
                    node->receiver_guard=1;
                }
                if(e->kind==E_THREAD_CALL && e->op==GSC_THREAD_EXPR_NAMED){
                    target=e->b>=0?e->receiver_script_target:e->target;
                    goto enter_thread_expression;
                }
                node->phase=2;if(!results_node_push(r,task,frame,e->a,-1,line))return 0;continue;
            }
            if(node->phase==2) {
                if(!function_value_valid(r,&node->a))return rfail(r,line,"computed target requires a current script function reference");
                node->b=node->a;node->function_guard=1;node->phase=3;
            }
            if(!function_target(r,&node->b,e->argc,line,&target))return 0;
            if(e->kind==E_THREAD_CALL){
enter_thread_expression:
                if(!results_guard(r,task,line))return 0;
                memset(&value,0,sizeof(value));
                if(!r243_spawn_initial(r,target,node->args,e->argc,e->b>=0?&node->receiver:&f->self,line,&value))return 0;
                if(task->status==TASK_DEAD || !results_guard(r,task,line))return 0;
                done=1;break;
            }
            node->phase=RESULTS_CALL_WAIT;
            {Value self=e->b>=0?node->receiver:f->self;
             if(!push_frame(r,task,target,node->args,e->argc,&self,line))return 0;}
            return 2;
          case E_VECTOR:case E_NATIVE_CALL:case E_SCOPED_CALL:case E_METHOD_CALL:
script_call:
            script=e->kind==E_SCOPED_CALL||e->call_binding==GSC_EXPR_TARGET_LOCAL_SCRIPT||
                (e->kind==E_METHOD_CALL&&(e->receiver_binding_kind==GSC_RECEIVER_TARGET_LOCAL_SCRIPT||
                 e->receiver_binding_kind==GSC_RECEIVER_TARGET_QUALIFIED_SCRIPT));
            if(node->phase==RESULTS_CALL_READY) {
                /* Entry validated the resumed caller. An ordinary scalar
                 * pop can carry the last read covering this same caller. */
                memset(&value,0,sizeof(value));value=node->a;
                localOnly=results_local_read(r,nativeRead);
                done=1;break;
            }
            if(node->phase==RESULTS_CALL_WAIT)return rfail(r,line,"callee result is unavailable");
            /* 45717C (0x22), 457447 (0x23) and 457AEC (vector, 0x56)
             * emit the reversed expression list. Reserve the source slot
             * before descending. Methods evaluate the receiver after all
             * operands, including those which suspend. */
            argc=e->kind==E_ISDEFINED?1:e->argc;
            if(argc<0||argc>MAX_PARAMS)return rfail(r,line,"invalid expression arity");
            while(node->argument<argc) {
                k=argc-1-node->argument++;
                step=results_reduce(r,task,f,frame,e->kind==E_ISDEFINED?e->a:e->args[k],k,line,budget,nativeRead);
                if(!step)return 0;
                if(!RESULTS_LINEAR||step!=RESULTS_ATOM_READY)break;
            }
            if(step!=RESULTS_ATOM_READY) {
                continuationChecked=(e->kind!=E_METHOD_CALL||results_local_read(r,nativeRead))?nativeRead:0;
                continue;
            }
            if(e->kind==E_METHOD_CALL) {
                if(node->phase==0) {
                    node->phase=1;
                    step=results_reduce(r,task,f,frame,e->a,-3,line,budget,nativeRead);
                    if(!step)return 0;
                    if(!RESULTS_LINEAR||step!=RESULTS_ATOM_READY){continuationChecked=results_local_read(r,nativeRead);continue;}
                }
                if(!node->receiver_guard) {
                    if(script) {
                        /* A script method evaluates its receiver last. Only
                         * a new allocation read of this same Actor can cover
                         * the transfer. Never reuse a suspended capture. */
                        if(RESULTS_VM_VALUES&&eval_run(nativeRead)&&node->receiver.kind==V_ENTITY&&
                           actor_same_native_reader(r,task,&node->receiver.entity)){
                            scriptRead=nativeRead;
                            if(!results_actor_capture(r,task,&node->receiver,line,&scriptRead))return 0;
                        }else if(!results_capture_receiver(r,task,&node->receiver,line,nativeRead))return 0;
                        node->receiver_guard=1;
                    } else if(r->actor_spawners_enabled&&
                              e->receiver_binding_kind==GSC_RECEIVER_TARGET_ENTITY_NATIVE&&
                              actor_spawn_native_descriptor(e->receiver_native_target)&&node->receiver.kind!=V_ENTITY) {
                        /* The selected spawn method owns its nonentity diagnostic. */
                        nativeRead=0;
                    } else {
                        if(!results_actor_capture(r,task,&node->receiver,line,&nativeRead))return 0;
                        node->receiver_guard=1;
                    }
                }
            }
            memset(&value,0,sizeof(value));
            if(e->kind==E_VECTOR) {
                value.kind=V_VECTOR;
                for(k=0;k<3;k++) {
                    if(node->args[k].kind!=V_NUMBER||!isfinite(node->args[k].number))
                        return rfail(r,line,"vector component must be a finite number");
                    value.vector[k]=node->args[k].number;
                }
                localOnly=results_local_read(r,nativeRead);
            } else if(e->kind==E_METHOD_CALL&&
                      e->receiver_binding_kind==GSC_RECEIVER_TARGET_ENTITY_NATIVE) {
                if(R243ActorFloatMask(e->receiver_native_target)){
                    if(e->receiver_script_target!=-1||e->receiver_event_target!=-1||e->module[0]||entity_method_descriptor(r->program,e->name)!=e->receiver_native_target||!R55B_CALL(r,R55B_NATIVE_EXPR,r243_actor_float_call(r,&node->receiver,e->receiver_native_target,argc,line,&value)))return 0;
                }else if(e->receiver_native_target==R243_ANIMTIME_METHOD){
                    if(e->receiver_script_target!=-1||e->receiver_event_target!=-1||e->module[0]||entity_method_descriptor(r->program,e->name)!=R243_ANIMTIME_METHOD||!R55B_CALL(r,R55B_NATIVE_EXPR,r243_animtime_call(r,&node->receiver,node->args,argc,line,&value)))return 0;
                }else if(e->receiver_native_target==R243_STANCE_METHOD){
                    if(e->receiver_script_target!=-1||e->receiver_event_target!=-1||e->module[0]||entity_method_descriptor(r->program,e->name)!=R243_STANCE_METHOD||!R55B_CALL(r,R55B_NATIVE_EXPR,r243_stance_call(r,&node->receiver,node->args,argc,line,&value)))return 0;                }else if(actor_look_kind(e->receiver_native_target)){
                    if(e->receiver_script_target!=-1||e->receiver_event_target!=-1||e->module[0]||actor_look_descriptor(r->program,e->name)!=e->receiver_native_target||!R55B_CALL(r,R55B_NATIVE_EXPR,actor_look_invoke(r,&node->receiver,e->receiver_native_target,node->args,argc,line,&value)))return 0;
                } else if(actor_method_kind(e->receiver_native_target)&&entity_method_has_result(e->receiver_native_target)) {
                    if(e->receiver_script_target!=-1||e->receiver_event_target!=-1||e->module[0]||
                       actor_method_descriptor(r->program,e->name)!=e->receiver_native_target||
                       !R55B_CALL(r,R55B_NATIVE_EXPR,actor_method_vm_invoke(r,&node->receiver,
                           e->receiver_native_target,node->args,argc,line,&value)))return 0;
                } else if(turret_method_kind(e->receiver_native_target)) {
                    if(e->receiver_script_target!=-1||e->receiver_event_target!=-1||e->module[0]||
                       turret_method_descriptor(r->program,e->name)!=e->receiver_native_target||
                       !R55B_CALL(r,R55B_NATIVE_EXPR,turret_invoke(r,&node->receiver,e->receiver_native_target,node->args,argc,line,&value)))return 0;
                } else if(attachment_query_kind(e->receiver_native_target)) {
                    if(e->receiver_script_target!=-1||e->receiver_event_target!=-1||e->module[0]||
                       attachment_query_descriptor(r->program,e->name)!=e->receiver_native_target||
                       !R55B_CALL(r,R55B_NATIVE_EXPR,attachment_query_invoke(r,&node->receiver,e->receiver_native_target,node->args,argc,line,&value)))return 0;
                } else if(spatial_method_kind(e->receiver_native_target)) {
                    if(e->receiver_script_target!=-1||e->receiver_event_target!=-1||e->module[0]||
                       spatial_method_descriptor(r->program,e->name)!=e->receiver_native_target||
                       !R55B_CALL(r,R55B_NATIVE_EXPR,spatial_native_invoke(r,&node->receiver,e->receiver_native_target,node->args,argc,line,&value)))return 0;
                } else if(entity_coordinate(e->receiver_native_target)) {
                    if(e->receiver_script_target!=-1||e->receiver_event_target!=-1||e->module[0]||
                       entity_coordinate_descriptor(r->program,e->name)!=e->receiver_native_target||
                       !R55B_CALL(r,R55B_NATIVE_EXPR,entity_coordinate_invoke(r,&node->receiver,e->receiver_native_target,node->args,argc,line,&value)))return 0;
                } else if(entity_operation(e->receiver_native_target)) {
                    if(e->receiver_script_target!=-1||e->receiver_event_target!=-1||e->module[0]||
                       entity_operation_descriptor(r->program,e->name)!=e->receiver_native_target||
                       !R55B_CALL(r,R55B_NATIVE_EXPR,entity_operation_invoke(r,&node->receiver,e->receiver_native_target,node->args,argc,line,&value)))return 0;
                } else if(vehicle_method_read(e->receiver_native_target)) {
                    if(e->receiver_script_target!=-1||e->receiver_event_target!=-1||e->module[0]||
                       vehicle_method_descriptor(r->program,e->name)!=e->receiver_native_target||
                       !R55B_CALL(r,R55B_NATIVE_EXPR,vehicle_read_invoke(r,&node->receiver,e->receiver_native_target,node->args,argc,line,&value)))return 0;
                } else if(player_method_kind(e->receiver_native_target)) {
                    if(e->receiver_script_target!=-1||e->receiver_event_target!=-1||e->module[0]||
                       player_method_descriptor(r->program,e->name)!=e->receiver_native_target||
                       !R55B_CALL(r,R55B_NATIVE_EXPR,player_native_invoke(r,&node->receiver,e->receiver_native_target,node->args,argc,line,&value)))return 0;
                } else if(e->receiver_native_target==ENTITY_METHOD_ISCRITICAL) {
                    if(e->receiver_script_target!=-1||e->receiver_event_target!=-1||e->module[0]||
                       !callable_name_equal(r->program,e->name,"isincriticalsection")||
                       !R55B_CALL(r,R55B_NATIVE_EXPR,actor_critical_invoke(r,&node->receiver,ENTITY_METHOD_ISCRITICAL,node->args,argc,line,&value)))return 0;
                } else if(e->receiver_native_target==ENTITY_METHOD_GETNUMBER) {
                    if(!r->native_queries_enabled||e->receiver_script_target!=-1||e->receiver_event_target!=-1||e->module[0]||
                       (!callable_name_equal(r->program,e->name,"getentitynumber")&&!callable_name_equal(r->program,e->name,"getentnum"))||
                       !R55B_CALL(r,R55B_NATIVE_EXPR,native_entity_number(r,&node->receiver,argc,line,&value)))return 0;
                } else if(!r->actor_spawners_enabled||!actor_spawn_native_descriptor(e->receiver_native_target)||
                   e->receiver_script_target!=-1||e->receiver_event_target!=-1||e->module[0]||
                   !callable_name_equal(r->program,e->name,actor_spawn_native_name(e->receiver_native_target))||
                   !R55B_CALL(r,R55B_NATIVE_EXPR,actor_spawn_expression(r,e->receiver_native_target,&node->receiver,node->args,argc,line,&value)))return 0;
            } else if(e->kind==E_SCOPED_CALL||e->kind==E_METHOD_CALL||
                      e->call_binding==GSC_EXPR_TARGET_LOCAL_SCRIPT) {
                Value self=e->kind==E_METHOD_CALL?node->receiver:f->self;
                target=e->kind==E_METHOD_CALL?e->receiver_script_target:e->target;
                if(target<0||target>=r->program->func_count)return rfail(r,line,"invalid script result target");
                int next=0;
                node->phase=RESULTS_CALL_WAIT;
                /* This iteration's own same-Actor capture or inherited
                 * self. push_frame_core alone permits a transfer. */
                if(!results_push_frame(r,task,target,node->args,argc,&self,line,
                    e->kind==E_METHOD_CALL?scriptRead:nativeRead,&next))return 0;
                return next==EVAL_RESUME?RESULTS_CALL_TRANSFER:2;
            } else if(e->call_binding==GSC_EXPR_TARGET_BULLET_TRACE_NATIVE){if(!r->bullet_trace_enabled||e->module[0]||e->kind!=E_NATIVE_CALL||e->target!=1||find_func(r->program,e->owner_module,e->name)>=0||!bullet_trace_descriptor(r->program,e->name)||bullet_trace_issues(r->program,e->args,e->argc))return rfail(r,line,"invalid bulletTrace binding");
 if(!bullet_trace_call(r,node->args,e->argc,line,&value))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_VEHICLE_SPAWN_NATIVE){if(!r->vehicle_spawn_enabled||e->module[0]||e->kind!=E_NATIVE_CALL||e->target!=1||find_func(r->program,e->owner_module,e->name)>=0||!vehicle_spawn_descriptor(r->program,e->name)||vehicle_spawn_issues(r->program,e->args,e->argc))return rfail(r,line,"invalid spawnVehicle binding");
 if(!vehicle_spawn_call(r,node->args,e->argc,line,&value))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_VEHICLE_PRECACHE_NATIVE){
                if(!r->vehicle_precache_enabled||e->module[0]||e->kind!=E_NATIVE_CALL||e->target!=1||
                   find_func(r->program,e->owner_module,e->name)>=0||!vehicle_precache_descriptor(r->program,e->name)||
                   vehicle_precache_issues(r->program,e->args,e->argc))return rfail(r,line,"invalid precacheVehicle binding");
                if(!resource_precache_call(r,node->args,e->argc,line,&value,1))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_TURRET_PRECACHE_NATIVE){if(!r->turret_precache_enabled||e->module[0]||e->kind!=E_NATIVE_CALL||e->target!=1||find_func(r->program,e->owner_module,e->name)>=0||!turret_precache_descriptor(r->program,e->name)||turret_precache_issues(r->program,e->args,e->argc))return rfail(r,line,"invalid precacheTurret binding");
 if(!resource_precache_call(r,node->args,e->argc,line,&value,0))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_TURRET_SPAWN_NATIVE){if(!r->turret_spawn_enabled||e->module[0]||e->kind!=E_NATIVE_CALL||e->target!=1||find_func(r->program,e->owner_module,e->name)>=0||!turret_spawn_descriptor(r->program,e->name)||turret_spawn_issues(r->program,e->args,e->argc))return rfail(r,line,"invalid spawnTurret binding");
 if(!turret_spawn_call(r,node->args,e->argc,line,&value))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_HUDELEM_NATIVE) {
                if(!r->hud_elements_enabled||e->module[0]||e->kind!=E_NATIVE_CALL||e->argc||e->target!=GSC_HUDELEM_CREATE||find_func(r->program,e->owner_module,e->name)>=0||!hud_elem_global(r->program,e->name))return rfail(r,line,"invalid HUD expression binding");
                if(!hud_create(r,e->argc,line,&value))return 0;
            } else if(e->call_binding==R243_EXPR_TARGET_MOVE_DELTA){if(!r->move_delta_enabled||e->module[0]||e->kind!=E_NATIVE_CALL||e->target!=1||find_func(r->program,e->owner_module,e->name)>=0||!move_delta_descriptor(r->program,e->name)||move_delta_static_issues(r->program,e->args,e->argc)||!R55B_CALL(r,R55B_NATIVE_EXPR,move_delta_call(r,node->args,e->argc,line,&value)))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_START_ORIGIN_NATIVE) {
                if((!r->start_origin_enabled&&!r->namespace_start_origin_enabled)||e->module[0]||e->kind!=E_NATIVE_CALL||e->target!=start_origin_descriptor(r->program,e->name)||
                   find_func(r->program,e->owner_module,e->name)>=0||!start_origin_descriptor(r->program,e->name)||
                   start_origin_static_issues(r->program,e->target,e->args,e->argc)||!R55B_CALL(r,R55B_NATIVE_EXPR,start_origin_selected_call(r,node->args,e->argc,line,e->target,&value)))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_AI_ARRAY_NATIVE) {
                if(!r->ai_arrays_enabled||e->module[0]||e->kind!=E_NATIVE_CALL||e->target!=1||
                   find_func(r->program,e->owner_module,e->name)>=0||!ai_array_descriptor(r->program,e->name)||
                   ai_array_static_issues(r->program,e->args,e->argc)||!R55B_CALL(r,R55B_NATIVE_EXPR,ai_array_call(r,node->args,e->argc,line,&value)))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_NODE_QUERY_NATIVE) {
                if(!node_query_capability(r,e->target)||e->module[0]||e->kind!=E_NATIVE_CALL||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   node_query_descriptor(r->program,e->name)!=e->target||
                   node_query_static_issues(r->program,e->target,e->args,e->argc)||
                   !R55B_CALL(r,R55B_NATIVE_EXPR,node_query_call(r,e->target,node->args,e->argc,line,&value)))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_VECTOR_MATH_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->vector_math_enabled||e->module[0]||
                   vector_math_descriptor(r->program,e->name)!=e->target||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !vector_math_call(r,e->target,node->args,e->argc,line,&value))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_ENTITY_QUERY_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->entity_queries_enabled||e->module[0]||
                   entity_query_descriptor(r->program,e->name)!=e->target||
                   entity_query_static_issues(r->program,e->target,e->args,e->argc)||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !R55B_CALL(r,R55B_NATIVE_EXPR,entity_query_call(r,e->target,node->args,e->argc,line,&value)))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_STRUCT_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->structs_enabled||e->module[0]||
                   struct_descriptor(r->program,e->name)!=e->target||
                   struct_static_issues(e->target,e->argc)||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !struct_call(r,node->args,e->argc,line,&value))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_KEYBINDING_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->keybinding_enabled||e->module[0]||
                   keybinding_descriptor(r->program,e->name,e->args,e->argc)!=e->target||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !keybinding_call(r,e->target,node->args,e->argc,line,&value))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_R232_RANDOM_RANGE){if(e->kind!=E_NATIVE_CALL||e->module[0]||e->target!=1||find_func(r->program,e->owner_module,e->name)>=0||!random_range_descriptor(r->program,e->name)||random_range_issues(r->program,e->args,e->argc)||!random_range_call(r,node->args,e->argc,line,&value))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_RANDOMFLOAT_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->randomfloat_enabled||e->module[0]||
                   randomfloat_descriptor(r->program,e->name,e->args,e->argc)!=e->target||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !randomfloat_call_selected(r,e->target,node->args,e->argc,e->float_arithmetic,line,&value))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_RANDOMINT_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->randomint_enabled||e->module[0]||
                   randomint_descriptor(r->program,e->name,e->args,e->argc)!=e->target||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !randomint_call(r,e->target,node->args,e->argc,line,&value))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_SPAWNER_ARRAY_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->spawner_arrays_enabled||e->module[0]||
                   spawner_array_descriptor(r->program,e->name)!=e->target||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !spawner_array_call(r,e->target,node->args,e->argc,line,&value))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_ANIMATION_LENGTH_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||e->module[0]||!animation_length_descriptor(r->program,e->name)||
                   find_func(r->program,e->owner_module,e->name)>=0||!R55B_CALL(r,R55B_NATIVE_EXPR,animation_length_call(r,node->args,e->argc,e->float_arithmetic,line,&value)))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_MODEL_PART_NATIVE){
                if(e->kind!=E_NATIVE_CALL||e->module[0]||!model_part_descriptor(r->program,e->name)||find_func(r->program,e->owner_module,e->name)>=0||!model_part_call(r,node->args,e->argc,line,&value))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_WEAPON_CLASSNAME_NATIVE){
                if(e->kind!=E_NATIVE_CALL||e->module[0]||!weapon_classname_descriptor(r->program,e->name)||find_func(r->program,e->owner_module,e->name)>=0||!weapon_classname_call(r,node->args,e->argc,line,&value))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_WEAPON_MODEL_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||e->module[0]||!weapon_model_descriptor(r->program,e->name)||
                   find_func(r->program,e->owner_module,e->name)>=0||!weapon_model_call(r,node->args,e->argc,line,&value))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_NATIVE_QUERY) {
                if(e->kind!=E_NATIVE_CALL||!r->native_queries_enabled||e->module[0]||
                   native_query_descriptor(r->program,e->name)!=e->target||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !R55B_CALL(r,R55B_NATIVE_EXPR,native_query_call(r,e->target,node->args,e->argc,line,&value)))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_TAG_FX_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->tag_fx_enabled||e->module[0]||
                   tag_fx_descriptor(r->program,e->name)!=e->target||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !tag_fx_call(r,e->target,node->args,e->argc,line,&value))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_SAVE_GAME_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->save_game_enabled||e->module[0]||
                   save_game_descriptor(r->program,e->name)!=e->target||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !save_game_call(r,e->target,node->args,e->argc,line,&value))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_PRECACHE_ITEM_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->precache_item_enabled||e->module[0]||
                   precache_item_descriptor(r->program,e->name)!=e->target||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !precache_item_call(r,e->target,node->args,e->argc,line,&value))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_AMBIENT_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->ambient_enabled||e->module[0]||
                   ambient_descriptor(r->program,e->name)!=e->target||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !ambient_call(r,e->target,node->args,e->argc,line,&value))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_DEBUG_LINE_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->debug_line_enabled||e->module[0]||
                   debug_line_descriptor(r->program,e->name)!=e->target||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !debug_line_call(r,e->target,node->args,e->argc,line,&value))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_DEBUG_TEXT_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->debug_text_enabled||e->module[0]||
                   debug_text_descriptor(r->program,e->name)!=e->target||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !debug_text_call(r,e->target,node->args,e->argc,line,&value))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_SHELLSHOCK_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->shellshock_enabled||e->module[0]||
                   shellshock_descriptor(r->program,e->name)!=e->target||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !shellshock_call(r,e->target,node->args,e->argc,line,&value))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_CVAR_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->cvars_enabled||e->module[0]||
                   cvar_descriptor(r->program,e->name)!=e->target||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !cvar_call(r,e->target,node->args,e->argc,line,&value))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_FX_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->fx_enabled||e->module[0]||
                   fx_descriptor(r->program,e->name)!=e->target||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !fx_call(r,e->target,node->args,e->argc,line,&value))return 0;
            } else if(e->call_binding==GSC_EXPR_TARGET_QUAKE_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->quake_enabled||e->module[0]||
                   quake_descriptor(r->program,e->name)!=e->target||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !quake_statement(r,e->target,node->args,e->argc,line))return 0;
                memset(&value,0,sizeof(value));
            } else if(e->call_binding==GSC_EXPR_TARGET_BLAST_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->blast_enabled||e->module[0]||
                   blast_descriptor(r->program,e->name)!=e->target||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !blast_statement(r,e->target,node->args,e->argc,line))return 0;
                memset(&value,0,sizeof(value));
            } else if(e->call_binding==GSC_EXPR_TARGET_MISSION_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->mission_enabled||e->module[0]||
                   mission_descriptor(r->program,e->name)!=e->target||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !mission_statement(r,e->target,node->args,e->argc,line))return 0;
                memset(&value,0,sizeof(value));
            } else if(e->call_binding==GSC_EXPR_TARGET_HUD_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->hud_enabled||e->module[0]||
                   hud_descriptor(r->program,e->name)!=e->target||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !hud_statement(r,e->target,NULL,node->args,e->argc,line))return 0;
                memset(&value,0,sizeof(value));
            } else if(e->call_binding==GSC_EXPR_TARGET_CONSOLE_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->console_enabled||e->module[0]||
                   console_descriptor(r->program,e->name)!=e->target||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !console_statement(r,e->target,node->args,e->argc,line))return 0;
                memset(&value,0,sizeof(value));
            } else if(e->call_binding==GSC_EXPR_TARGET_OBJECTIVE_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->objectives_enabled||e->module[0]||
                   objective_descriptor(r->program,e->name)!=e->target||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !objective_statement(r,e->target,node->args,e->argc,line))return 0;
                memset(&value,0,sizeof(value));
            } else if(e->call_binding==GSC_EXPR_TARGET_RESOURCE_NATIVE) {
                if(e->kind!=E_NATIVE_CALL||!r->resources_enabled||e->module[0]||
                   resource_descriptor(r->program,e->name)!=e->target||
                   find_func(r->program,e->owner_module,e->name)>=0||
                   !resource_statement(r,e->target,node->args,e->argc,line))return 0;
                memset(&value,0,sizeof(value));
            } else if(e->call_binding==GSC_EXPR_TARGET_ENTITY_NATIVE) {
                if(!entity_global_expression_binding(r,e))
                    return rfail(r,line,"invalid entity expression binding");
                if(!(e->target==ENTITY_GLOBAL_SPAWN?R55B_CALL(r,R55B_NATIVE_EXPR,bridge_spawn(r,node->args,e->argc,
                         e->argc==3?e->args[2]:-1,line,&value)):
                     e->target==ENTITY_GLOBAL_GETENTARRAY?R55B_CALL(r,R55B_NATIVE_EXPR,array_getentarray(r,node->args,e->argc,line,&value)):
                     e->target==ENTITY_GLOBAL_ISAI?R55B_CALL(r,R55B_NATIVE_EXPR,actor_presence_expression(r,node->args,e->argc,line,&value)):
                     e->target==ENTITY_GLOBAL_ISALIVE||e->target==ENTITY_GLOBAL_ISSENTIENT?
                         R55B_CALL(r,R55B_NATIVE_EXPR,predicate_expression(r,e->target,node->args,e->argc,line,&value)):
                     R55B_CALL(r,R55B_NATIVE_EXPR,bridge_getent(r,node->args,e->argc,line,&value))))return 0;
            } else {
                if(e->call_binding!=GSC_EXPR_TARGET_BUILTIN)return 0;
                localOnly=results_plain_definition(r,e->target,node->args,e->argc,nativeRead);
                if(!R55B_CALL(r,R55B_NATIVE_EXPR,invoke_builtin_expression(r,e->target,node->args,e->argc,line,&value)))return 0;
            }
            done=1;break;
          default:return rfail(r,line,"unsupported resumable expression kind");
        }
        if(done) {
            int destination=node->destination;
            parentChecked=localOnly?nativeRead:0;
            /* No provider, not even a successful callback returning scalar
             * data, can grant a run by returning a previously local result. */
            if(eval_run(parentChecked)&&(e->kind==E_NATIVE_CALL||
               e->kind==E_ISDEFINED||e->kind==E_EMPTY_ARRAY))
                parentChecked=EVAL_LOCAL;
            state->node_count--;
#if RESULTS_VM_VALUES && GSC_EVAL_VERIFY
            if(localOnly&&eval_run(parentChecked)&&
               (e->kind==E_ANIM_REF||e->kind==E_ANIMTREE_VALUE||
                (e->kind==E_VAR&&!strcmp(e->name,"anim"))||
                (e->kind==E_FIELD&&node->a.kind==V_ANIM))&&
               !results_guard_read(r,task,line,NULL))return 0;
#endif
            /* A field has already checked the task and self chain after
             * its last callback. A source number refreshes the task before
             * publishing the scalar. Reconfirm the binding and all frame
             * receivers for that refresh. Neither path validates captured
             * values, so scan every capture at the original boundary.
             * Any unsupported result takes the ordered guard below. */
            if((fieldRead||sourceRefresh)&&results_native_entry(r,task,1)&&task->results==state){
                int read=0;
                if(fieldRead||(readonly_context_selected(r,task)&&
                              readonly_receivers_live(r,task,&read)&&!r->error[0]))
                    parentChecked=results_readonly_guards(r,task,&read)==1?
                        (eval_run(fieldRead)?EVAL_RUN:EVAL_LOCAL):0;
            }
            if(!parentChecked && !R55B_CALL(r,R55B_GUARD,results_guard_read(r,task,line,&parentChecked)))return 0;
            if(!state->node_count||state->nodes[state->node_count-1].frame!=frame) {
                *out=*delivery;pending->expression_active=0;
                /* The final node either used only local values or has
                 * just taken the ordered post-call guard above. */
                goto deliver;
            }
            node=&state->nodes[state->node_count-1];
            if(destination>=0)node->args[destination]=*delivery;
            else if(destination==-1)node->a=*delivery;
            else if(destination==-2)node->b=*delivery;
            else node->receiver=*delivery;
            /* args, a and b do not replace a guarded receiver. A successful
             * read-only carry excludes captured function guards; captured array
             * roots/ancestors are unchanged by these node result stores. */
            /* An unguarded receiver slot can take its first value here.
             * The next state_receiver still captures it in order. */
            continuationChecked=(destination>=-2||
                (destination==-3&&!node->receiver_guard&&results_local_read(r,parentChecked)))?parentChecked:0;
        }
    }
    return rfail(r,line,"lost expression continuation");
deliver:
    if(exitRead)*exitRead=results_local_read(r,parentChecked);
    return 1;
}
static int results_eval_checked(GscRuntime *r,Task *task,Frame *f,int expression,Value *out,int line,int *budget,int entryChecked) {
    return results_eval_continuation(r,task,f,expression,out,line,budget,entryChecked,NULL);
}
/* The default entry always establishes its own guard. The checked entry
 * is used only immediately after a successful bound read-only guard, before
 * any host call or guard-changing VM mutation. It consumes that proof on
 * its first iteration; all existing post-host and result fences remain. */
static int results_eval(GscRuntime *r,Task *task,Frame *f,int expression,Value *out,int line,int *budget){
 return R55B_CALL(r,R55B_EVAL,results_eval_checked(r,task,f,expression,out,line,budget,0));
}
/* A receiver, function or loop condition consumes the read unconditionally.
 * Their callers may acquire a new guard or change execution state. */
static int results_eval_first56(GscRuntime *r,Task *task,Frame *f,int expression,Value *out,int line,int *budget,int *entryRead){
    int checked=*entryRead;
    *entryRead=0;
    return R55B_CALL(r,R55B_EVAL,results_eval_checked(r,task,f,expression,out,line,budget,checked));
}
/* For an argument or ordinary pending value, the result store cannot
 * replace a guarded owner, receiver, function or captured array path.
 * A yield/error leaves no proof. Only this invocation's caller sees it. */
static int results_eval_data(GscRuntime *r,Task *task,Frame *f,int expression,Value *out,int line,int *budget,int *entryRead){
    int checked=*entryRead;
    if(r->r55_breakdown_scope||r->native_readonly_scan!=1)
        return results_eval_first56(r,task,f,expression,out,line,budget,entryRead);
    *entryRead=0;
#if defined(COD1_GSC_RESULTS_PLAN) && COD1_GSC_RESULTS_PLAN
    int planned=results_plan_enter(r,task,f,task->depth-1,expression,0,out,line,budget,checked);
    if(planned==RP_DELIVER){*entryRead=checked;return 1;}
    if(planned==RP_FAILED)return 0;
#endif
    if(RESULTS_LINEAR||RESULTS_CLOSED){
        ResultsTask *state=task->results;
        int frame=task->depth-1;
        ResultsPending *pending=&state->pending[frame];
        if(!pending->expression_active){
            int root=results_open_root(r,task,f,expression,out,line,budget,checked);
            if(!root)return 0;
            if(root==RESULTS_ATOM_READY){
                *entryRead=results_local_read(r,checked);
                return 1;
            }
        }
    }
    return results_eval_continuation(r,task,f,expression,out,line,budget,checked,entryRead);
}
/* Script identity policy shared by the two interpreters. These are local
 * checks, not a proof of live self or of a receiver's allocation. A value
 * returned to a statement is discarded. Animation owners and metadata
 * have additional restrictions even when the caller ignores the result. */
static int script_return_value_valid(GscRuntime *r,const Value *value,int consumed,int line) {
    if(animation_namespace_kind(value->kind)&&!animation_namespace_value_valid(r,value))return rfail(r,line,"invalid returned animation metadata");
    if(value->kind==V_ANIMATION&&!animation_value_valid(r,value))return rfail(r,line,"invalid returned animation reference");
    if(consumed&&value->kind==V_FUNCTION&&!function_value_valid(r,value))return rfail(r,line,"invalid returned function reference");
    if(consumed&&value->kind==V_ARRAY&&!array_value_valid(r,value->array))return rfail(r,line,"invalid returned array");
    if(consumed&&value->kind==V_STRUCT&&!struct_value_valid(r,value))return rfail(r,line,"invalid returned structure");
    if(consumed&&value->kind==V_HUDELEM&&!hud_value_valid(r,value))return rfail(r,line,"invalid returned HUD element");
    if(consumed&&value->kind==V_VEHICLE_NODE&&!vehicle_node_value_valid(r,value))return rfail(r,line,"invalid returned vehicle-node identity");
    if(consumed&&value->kind==V_NODE&&!node_value_valid(r,value))return rfail(r,line,"invalid returned node identity");
    if(value->kind==V_ANIM)return rfail(r,line,"whole anim owner return is unsupported");
    if(consumed&&value->kind==V_LEVEL)return rfail(r,line,"whole level result is unsupported");
    return 1;
}
static int results_return(GscRuntime *r,Task *task,const Value *value,int line,int entryRead,int *nextRead) {
    int ordinary;
    *nextRead=0;
    ResultsTask *state=task->results;int frame=task->depth-1,consumed;Value returned=*value;
    int recycle=eval_run(entryRead)&&!r->classic_spare&&task->frames[frame].classic;
    consumed=frame>0&&state->node_count&&
        state->nodes[state->node_count-1].frame==frame-1&&
        state->nodes[state->node_count-1].phase==RESULTS_CALL_WAIT;
    if(frame==0 && task->initial_thread_result)consumed=1;
    /* Scalar returns perform no identity lookup between entry and pop.
     * Complex values retain both fences around their type validators. */
    int local=results_local_read(r,entryRead) &&
        (returned.kind==V_UNDEFINED||returned.kind==V_NUMBER||
         returned.kind==V_STRING||returned.kind==V_VECTOR);
    int array=eval_run(entryRead)&&results_vm_array(r,&returned);
    int fence=!local&&(!array||GSC_EVAL_VERIFY);
    if(fence&&!results_guard(r,task,line))return 0;
    if(!script_return_value_valid(r,&returned,consumed,line))return 0;
    if(fence&&!results_guard(r,task,line))return 0;
    if(array)local=1;
    /* A new pending slot starts zeroed by ResultsTask allocation. On
     * normal return clear it here before any pop callback. A later push
     * at this depth can reuse it directly. Retirement discards the whole
     * continuation before a task slot is acquired again. */
    results_clear_statement(state,frame,-1);
    if(!r243_pop_with_scope(r,task,line,&ordinary))return 0;
    if(frame==0 && task->initial_thread_result && !task->context_retired)*task->initial_thread_result=returned;
    if(task->depth&&state->node_count) {
        ResultsNode *node=&state->nodes[state->node_count-1];
        if(node->frame==task->depth-1&&node->phase==RESULTS_CALL_WAIT) {
            node->a=returned;node->phase=RESULTS_CALL_READY;
        }
    }
    /* The final native read already checked each caller, including all
     * receivers and ancestor paths. The ordinary pop only removes its
     * own frame. The scalar goes to a, never to the guarded b or receiver.
     * A captured function, observer or postinit always requires a new read. */
    /* The original local operand rule also accepts an ordinary release.
     * Reserve the stronger transfer for storage retained inside this VM. */
    if(eval_run(entryRead)&&(!recycle||!r->classic_spare))entryRead=EVAL_LOCAL;
    if(frame>0&&ordinary&&local)
        *nextRead=results_actor_statement(r,task,state,entryRead);
    /* A returned handle becomes a caller root. Reconcile all captures
     * only after a fully internal pop. A release must reacquire. */
    if(array)*nextRead=eval_run(*nextRead)?EVAL_RESUME:0;
    return 1;
}
static int results_mutation(GscRuntime *r,int lhs,int op,const Value *current,const Value *arg,int line,Value *out) {
    int k;memset(out,0,sizeof(*out));
    if(r->integer_bitwise_enabled&&integer_bitwise_mutation_op(op))
        return integer_bitwise_mutation(r,op,current,arg,line,out);
    if(op==GSC_MUT_ADD&&string_vector_concat_pair(r,current,arg))return string_vector_concat(r,current,arg,line,out);
    if(r->vector_arithmetic_enabled&&(current->kind==V_VECTOR||arg->kind==V_VECTOR))
        return vector_arithmetic_mutation(r,op,current,arg,line,out);
    if(current->kind==V_VECTOR&&arg->kind==V_VECTOR&&op==GSC_MUT_ADD&&
       r->program->expr[lhs].kind==E_FIELD&&control_field_equal(r->program->expr[lhs].name,"origin")) {
        out->kind=V_VECTOR;
        for(k=0;k<3;k++) {
            out->vector[k]=current->vector[k]+arg->vector[k];
            if(!isfinite(out->vector[k]))return rfail(r,line,"nonfinite origin sum");
        }
        return 1;
    }
    if(!(r->scalar_switch_enabled&&op==GSC_MUT_ADD&&
         current->kind==V_STRING&&arg->kind==V_STRING)&&
       !(op==GSC_MUT_ADD&&string_int_concat_pair(r,current,arg))&&
       (current->kind!=V_NUMBER||arg->kind!=V_NUMBER||!isfinite(current->number)||!isfinite(arg->number)))
        return rfail(r,line,"numeric mutation requires finite numbers");
    if(r->scalar_switch_enabled)return scalar_mutation(r,op,current,arg,line,out);
    out->kind=V_NUMBER;out->integer=current->integer&&arg->integer;
    switch(op) {
      case GSC_MUT_ADD:case GSC_MUT_INC:out->number=current->number+arg->number;break;
      case GSC_MUT_SUB:case GSC_MUT_DEC:out->number=current->number-arg->number;break;
      case GSC_MUT_MUL:out->number=current->number*arg->number;break;
      case GSC_MUT_DIV:
        if(arg->number==0)return rfail(r,line,"division by zero");
        out->number=current->number/arg->number;out->integer=0;break;
      default:return rfail(r,line,"invalid numeric mutation");
    }
    return isfinite(out->number)?1:rfail(r,line,"nonfinite mutation");
}
/* Lvalue preparation, keys, current value and RHS are independently resumable.
 * The write occurs only at the final phase. Ancestor replacement while yielded
 * refuses rather than retargeting a captured nested array path. */
static int results_assign(GscRuntime *r,Task *task,Frame *f,int lhs,int rhs,int op,int line,int *budget,int entryChecked,int *nextRead) {
    ResultsPending *p=&task->results->pending[task->depth-1];
    const Expr *e=&r->program->expr[lhs];int status,n,index;Value key,next,result;
    int ordered=e->kind==E_INDEX&&!op&&array_source_active(r);
    if(!p->assignment_active) {
        p->assignment_active=1;p->lhs=lhs;p->rhs=rhs;p->op=op;p->assign_phase=0;
        if(e->kind==E_INDEX) {
            /* The ordered form first records expression indices only.
             * Until path_ready, neither an owner nor a path has been
             * captured. The guard cannot read chain[] or unbound keys. */
            if(!ordered||p->path_ready||p->path.count||p->owner_guard||p->receiver_guard||
               !results_local_read(r,entryChecked))
                entryChecked=0;
            if(!array_lvalue_valid(r->program,lhs))return rfail(r,line,"unsupported array lvalue");
            index=lhs;while(r->program->expr[index].kind==E_INDEX) {
                p->chain[p->path.count++]=index;index=r->program->expr[index].a;
            }
            p->path.root=index;p->key_index=0;
        } else if(!flow_lvalue_valid(r->program,lhs))return rfail(r,line,"invalid assignment lvalue");
    }
    while(p->assign_phase<6) {
        int entryRead=entryChecked;
        const Expr *root=e->kind==E_INDEX?&r->program->expr[p->path.root]:e;
        /* Each phase consumes its entry proof. A successful native data
         * evaluation may supply a fresh one only across local stores.
         * A yield always returns to an independent statement guard. */
        entryChecked=0;
        if(!flow_budget(r,budget,line)||
           (entryRead==EVAL_RESUME ? !results_resume_run(r,task,line,&entryRead) :
           !entryRead&&!R55B_CALL(r,R55B_GUARD,results_guard_read(r,task,line,&entryRead))))return 0;
        /* ENGINE 4584E5/456806: evaluate the value (except bare CLEAR),
         * then subscripts outside in. Only now resolve the current owner.
         * The pending value is a GC/COW root throughout a yielding key. */
        if(ordered&&p->assign_phase==0) {
            if(array_assignment_clear(r->program,rhs,op))memset(&p->value,0,sizeof(p->value));
            else {
                status=results_eval_data(r,task,f,rhs,&p->value,line,budget,&entryRead);
                if(status!=1)return status;
            }
            if(!p->path_ready)entryChecked=results_local_read(r,entryRead);
            p->assign_phase=1;continue;
        }
        if(ordered&&p->assign_phase==1&&p->key_index<p->path.count) {
            n=p->key_index;
            status=results_eval_data(r,task,f,r->program->expr[p->chain[n]].b,&key,line,budget,&entryRead);
            if(status!=1)return status;
            array_source_key(&key,&p->path.keys[p->path.count-1-n]);
            if(!p->path_ready)entryChecked=results_local_read(r,entryRead);
            p->key_index++;continue;
        }
        if(p->assign_phase==0||(ordered&&p->assign_phase==1)) {
            if(root->kind==E_FIELD) {
                status=results_eval_data(r,task,f,root->a,&p->owner,line,budget,&entryRead);
                if(status!=1)return status;
                if(p->owner.kind==V_ARRAY)return rfail(r,line,"array size field is read-only");
                if(results_receiver_entry(r,task,&p->owner,entryRead)) {
                    /* Only a direct store proceeds to the value phase
                     * without first reading a field or capturing a path. */
                    if(e->kind==E_FIELD&&!op){
                        int capture=entryRead;
                        if(!results_actor_capture(r,task,&p->owner,line,&capture))return 0;
                        entryChecked=capture;
                    }else if(!state_receiver_after_entry(r,&p->owner,line,NULL))return 0;
                } else if(!state_field_receiver(r,&p->owner,root->name,line))return 0;
                p->owner_guard=1;
                if(e->kind==E_INDEX) {
                    p->path.owner=p->owner;
                    if(!state_field_read(r,&p->owner,root->name,line,&p->path.base))return 0;
                    p->current=p->path.base;
                } else if(op&&!state_field_read(r,&p->owner,root->name,line,&p->current))return 0;
            } else if(e->kind==E_INDEX||op) {
                if(e->kind==E_VAR&&!p->function_guard){
                    status=results_eval_data(r,task,f,lhs,&p->current,line,budget,&entryRead);
                    entryChecked=entryRead;
                }else status=R55B_CALL(r,R55B_EVAL,results_eval_checked(r,task,f,e->kind==E_INDEX?p->path.root:lhs,&p->current,line,budget,entryRead));
                if(status!=1)return status;
                if(e->kind==E_INDEX)p->path.base=p->current;
            } else if(e->kind==E_VAR)entryChecked=results_local_read(r,entryRead);
            if(ordered) {
                for(n=0;n<p->path.count;n++) {
                    if(!array_source_key_valid(r,&p->path.keys[n],line))return 0;
                    if(p->current.kind!=V_UNDEFINED&&!r238_array_value_valid(r,&p->current))
                        return rfail(r,line,"indexed write requires array containers");
                    if(n+1==p->path.count)break;
                    memset(&next,0,sizeof(next));
                    if(p->current.kind==V_ARRAY&&!array_read_key(r,p->current.array,&p->path.keys[n],line,&next))return 0;
                    p->ancestors[n]=results_capture_ancestor(&next);p->current=next;
                }
                /* Re-read every captured ancestor of a plain local.
                 * The subsequent commit requires its own separate proof. */
                if(eval_run(entryRead)&&root->kind==E_VAR&&results_local_atom(r,f,root))
                    entryChecked=EVAL_RESUME;
                p->path_ready=1;p->assign_phase=4;continue;
            }
            if(e->kind==E_INDEX)p->path_ready=1;
            p->assign_phase=e->kind==E_INDEX?1:3;
        } else if(p->assign_phase==1) {
            if(p->key_index>=p->path.count) {p->path_ready=1;p->assign_phase=3;continue;}
            if(p->current.kind!=V_UNDEFINED&&p->current.kind!=V_ARRAY)
                return rfail(r,line,"indexed write requires array containers");
            n=p->key_index;
            status=R55B_CALL(r,R55B_EVAL,results_eval_checked(r,task,f,r->program->expr[p->chain[p->path.count-1-n]].b,&key,line,budget,entryRead));
            if(status!=1)return status;
            if(!results_guard(r,task,line)||!array_key(r,&key,line,&p->path.keys[n]))return 0;
            memset(&next,0,sizeof(next));
            if(p->current.kind==V_UNDEFINED) {
                if(!r->sparse_numeric_arrays_enabled&&p->path.keys[n].kind==V_NUMBER&&p->path.keys[n].number!=0)
                    return rfail(r,line,"sparse numeric array writes are unsupported");
            } else {
                if(!array_value_valid(r,p->current.array))return rfail(r,line,"invalid array handle");
                if(!r->sparse_numeric_arrays_enabled&&p->path.keys[n].kind==V_NUMBER&&
                   p->path.keys[n].number>r->arrays[p->current.array-1].numeric_count)
                    return rfail(r,line,"sparse numeric array writes are unsupported");
                if(!array_read_key(r,p->current.array,&p->path.keys[n],line,&next))return 0;
            }
            p->ancestors[n]=results_capture_ancestor(&next);p->current=next;p->key_index++;
        } else if(p->assign_phase==3) {
            memset(&p->value,0,sizeof(p->value));p->value.kind=V_NUMBER;p->value.integer=1;p->value.number=1;
            if(rhs>=0) {
                status=results_eval_data(r,task,f,rhs,&p->value,line,budget,&entryRead);
                if(status!=1)return status;
            }
            if(e->kind!=E_INDEX)entryChecked=results_local_read(r,entryRead);
            p->assign_phase=4;
        } else if(p->assign_phase==4) {
            /* This phase has already checked any captured path. A
             * plain copy and integer scalar arithmetic cannot dispatch
             * a provider or alter a guard. Classify before dispatch. */
            int local=!op;
            if(op) {
                local=e->kind==E_VAR&&p->current.kind==V_NUMBER&&p->value.kind==V_NUMBER&&
                    p->current.integer==1&&p->value.integer==1&&
                    (op==GSC_MUT_INC||op==GSC_MUT_DEC||op==GSC_MUT_ADD||
                     op==GSC_MUT_SUB||op==GSC_MUT_MUL||op==GSC_MUT_DIV);
                if(!results_mutation(r,lhs,op,&p->current,&p->value,line,&result))return 0;
            } else result=p->value;
            if((!local||!results_local_read(r,entryRead))&&!results_guard(r,task,line))return 0;
            if(local&&eval_run(entryRead)&&e->kind==E_VAR&&f->classic&&!f->compact&&
               results_local_binding(r,e->name,&result))*nextRead=EVAL_RESUME;
            /* Reuse the checked entry for the two refreshes *inside* the
             * existing COW transaction. Restrict it to a direct statement
             * writing a classic local, fresh path, VM data and a preowned
             * stage. No entity validation, dynamic fields, game arrays,
             * CLEAR, allocations, loop continuation or compact storage. */
            int cow=0;
#if GSC_EVAL_RUN_ENABLED && defined(COD1_GSC_EXEC_ARRAYS) && COD1_GSC_EXEC_ARRAYS
            if(ordered&&eval_run(entryRead)&&root->kind==E_VAR&&results_local_atom(r,f,root)&&
               p->lhs==lhs&&p->rhs==rhs&&!p->op&&p->path_ready&&
               p->key_index==p->path.count&&p->key_index>0&&p->key_index<=48&&
               !p->owner_guard&&!p->receiver_guard&&!p->function_guard&&!p->boundary&&
               p->instruction>=0&&p->instruction<r->program->code_count&&
               r->program->code[p->instruction].kind==I_GAME_SET&&
               !array_assignment_clear(r->program,p->rhs,p->op)&&
               (result.kind==V_NUMBER||result.kind==V_VECTOR||result.kind==V_STRING||
                result.kind==V_LOCALIZED_STRING||result.kind==V_UNDEFINED||
                (result.kind==V_ARRAY&&r238_array_value_valid(r,&result)))&&
               r->r329_cow_scratch&&!r->state_scratch&&!r->placed_cohort&&
               !task->context_retired&&results_actor_statement(r,task,task->results,entryRead)){
                cow=entryRead;
                /* Successful COW can change paths in suspended callers.
                 * Recheck their current roots and all captures on entry. */
                *nextRead=EVAL_RESUME;
            }
#endif
            if(!(e->kind==E_INDEX?array_lvalue_commit_read(r,task,f,&p->path,&result,array_assignment_clear(r->program,p->rhs,p->op),line,cow):
                e->kind==E_VAR?assignment(r,f,e->name,result,line):
                state_field_commit(r,&p->owner,e->name,&result,line,
                !op&&p->owner_guard&&eval_run(entryRead)&&results_local_binding(r,e->name,&result)&&
                (p->owner.kind==V_LEVEL||(p->owner.kind==V_ENTITY&&
                actor_same_native_reader(r,task,&p->owner.entity)))?EVAL_RUN:0)))return 0;
            p->assign_phase=6;
        } else return rfail(r,line,"invalid assignment continuation");
    }
    p->assignment_active=0;p->assign_phase=0;p->owner_guard=0;p->path_ready=0;
    /* Only an indexed assignment writes the path. On successful commit
     * both evaluation orders have filled exactly count keys. */
    if(p->path.count) {
        size_t keys=(size_t)p->path.count;
        if(keys>sizeof(p->path.keys)/sizeof(p->path.keys[0]))keys=sizeof(p->path.keys)/sizeof(p->path.keys[0]);
        memset(&p->path,0,offsetof(ArrayLvalue,keys)+keys*sizeof(p->path.keys[0]));
    }
    return 1;
}
static int results_condition(GscRuntime *r,const Value *value,int line,int *passes) {
    if(value->kind==V_UNDEFINED)return rfail(r,line,"undefined condition");
    if(value->kind>V_STRING)return rfail(r,line,"vector/entity condition semantics are unsupported");
    *passes=truth(*value);return 1;
}
static int results_loop(GscRuntime *r,Task *task,Frame *f,ResultsPending *p,int line,int *budget,int entryChecked,int *nextRead) {
    const GscProgram *g=r->program;int status,passes=1;
    if(p->stage==0) {
        if(p->boundary)p->loop=f->classic->loops[f->loop_count-1];
        else if(!flow_loop_record(g,p->instruction,&p->loop)||f->loop_count>=MAX_CONTROL_DEPTH)
            return rfail(r,line,"invalid loop context");
        p->stage=1;
    }
    if(p->loop.kind==I_SWITCH) {
        if(!p->boundary)return rfail(r,line,"invalid switch boundary");
        f->loop_count--;f->pc=p->loop.end;p->stage=3;return 1;
    }
    if(p->stage==1) {
        if(p->loop.kind==I_FOR) {
            const ForNode *node=&g->loops[p->loop.index];int lhs,rhs,op;
            lhs=p->boundary?node->step_target:node->init_target;
            rhs=p->boundary?node->step_expr:node->init_expr;op=0;
            if(p->boundary) {
                if(node->step_kind==FOR_NO_STEP)lhs=-1;
                else if(node->step_kind!=FOR_ASSIGN)op=node->step_kind==FOR_INCREMENT?GSC_MUT_INC:
                    node->step_kind==FOR_DECREMENT?GSC_MUT_DEC:node->step_op;
            }
            if(lhs>=0) {
                int after=0;
                status=results_assign(r,task,f,lhs,rhs,op,line,budget,entryChecked,&after);
                entryChecked=after;
                if(status!=1)return status;
            }
        }
        /* Exactly once, after a possibly suspended for-step. */
        if(p->boundary&&p->loop.kind!=I_DO_WHILE&&!flow_map_edge(r,budget,line))return 0;
        p->stage=2;
    }
    if(p->stage==2) {
        if((p->boundary||p->loop.kind!=I_DO_WHILE)&&p->loop.cond>=0) {
            int run=GSC_EVAL_RUN_ENABLED&&r->native_readonly_scan==1&&!r->r55_breakdown_scope;
            if(run)
                status=results_eval_data(r,task,f,p->loop.cond,&p->value,line,budget,&entryChecked);
            else status=entryChecked?
                results_eval_first56(r,task,f,p->loop.cond,&p->value,line,budget,&entryChecked):
                results_eval(r,task,f,p->loop.cond,&p->value,line,budget);
            if(status!=1)return status;
            if(!results_condition(r,&p->value,line,&passes))return 0;
            if(run&&eval_run(entryChecked))
                *nextRead=EVAL_RESUME;
        }else if(eval_run(entryChecked)||entryChecked==EVAL_RESUME)*nextRead=EVAL_RESUME;
        if(passes) {
            if(p->boundary&&p->loop.kind==I_DO_WHILE&&!flow_map_edge(r,budget,line))return 0;
            if(!p->boundary)f->classic->loops[f->loop_count++]=p->loop;
            f->pc=p->loop.start;
        } else {
            if(p->boundary)f->loop_count--;
            f->pc=p->loop.end;
        }
        p->stage=3;
    }
    return 1;
}
/* An immediate child can fill a whole nested graph before the next
 * scheduler boundary. At existing safe statements use the collector's
 * half-arena threshold for that lane. Keep rescan spacing and all guards. */
static int array_container_scan_threshold(const GscRuntime *r) {
    return r->r238_array_value_cow_enabled && r->r243_thread_start_enabled
        ? GSC_ARRAY_CONTAINER_CAPACITY / 2 : GSC_ARRAY_CONTAINER_CAPACITY * 3 / 4;
}
static int array_collect_at_boundary(GscRuntime *,Task *);
static void array_task_suspend(GscRuntime *,Task *);
/* A successful native read may cover the next dispatch in this same
 * loop. Successful GAME checks can populate private BSP proofs and
 * cvar lookup caches. They do not change game state, VM ownership or
 * event queues. No other entity provider, observer, callback or
 * suspended continuation can inherit the read. Only local PC and loop
 * changes, statement cleanup and plain current-frame stores intervene. */
static int results_actor_statement(GscRuntime *r,Task *task,const ResultsTask *state,int checked){
    const GscReadOnlyContext *c=&r->readonly_context;
    return results_native_entry(r,task,checked)&&task->results==state&&
        r->entities_enabled&&r->entities.user==r->readonly_entity_user&&
        r->entities.validate==r->readonly_entity_validate&&r->anim_data_enabled&&
        r->animation_namespace_enabled&&!r->animation_refs_enabled&&
        task->certificate.serial&&task->certificate.current&&
        task->certificate.current==c->actor_current&&c->developer_after_program&&
        r->map_actor_animations_enabled&&!r->program->developer_value_only&&
        readonly_developer_selected(r,c)&&
        readonly_certificate_matches(&r->anim_data,&c->developer_program)&&
        readonly_certificate_matches(&r->anim_data,&c->animation)&&
        (!task->map_certificate.receipt||
         readonly_certificate_matches(&task->map_certificate,&c->map)||
         readonly_certificate_matches(&task->map_certificate,&c->animation))?checked:0;
}
static int results_plain_local(const GscRuntime *r,const Frame *f,const Instr *i,const Value *v){
    /* assignment validates some identity types through a provider.
     * Only these classic stores leave all other frames' captures alone.
     * The current statement has ended and cannot own a pending path. */
    return f->classic&&!f->compact&&results_local_binding(r,i->name,v);
}
static int run_task_results(GscRuntime *r,Task *task,int *budget) {
    const GscProgram *g=r->program;const Instr *i;const Func *fun;
    ResultsTask *state;ResultsPending *p;Frame *f;int status,n,target,delay,passes;
    double ms;
    int nextRead=0;
    array_task_dirty(r,task);
    results_note_depth(r,task);
    results_take_spare(r,task);
    if(!task->results) {
        task->results=GSC_RUNTIME_CALLOC(1,sizeof(*task->results));
        if(!task->results)return rfail(r,0,"expression continuation allocation failed");
        controller_owners_extend(&r->task_owners,task->results,sizeof(*task->results));
    }
    state=task->results;
#if RESULTS_WAIT_CALL
    if(task->waiting_call.serial&&!results_resume_event_call(r,task,state))return 0;
#endif
    state->completed_wait=0;
    state->suspended_frames=state->suspended_nodes=0;
    while(task->status==TASK_READY&&task->depth) {
        int entryRead=nextRead,statementFrame,freshKind=-1;
        nextRead=0;
        if(!flow_budget(r,budget,0)||
           (entryRead==EVAL_RESUME ? !results_resume_run(r,task,0,&entryRead) :
           !entryRead&&!R55B_CALL(r,R55B_GUARD,results_guard_read(r,task,0,&entryRead))))return 0;
        statementFrame=task->depth-1;
        if(task->depth>state->written_frames)state->written_frames=(unsigned char)task->depth;
        f=&task->frames[statementFrame];fun=&g->funcs[f->fn];p=&state->pending[statementFrame];
        if(!state->active[statementFrame]) {
            /* Only enumerated continuations at fresh statement boundaries
             * may move handles. A native or result-bearing call still pins. */
            if((task==r->array_dispatch_root||task==r->array_dispatch_child) &&
               ((r->array_count>=array_container_scan_threshold(r) && r->array_count>=r->array_next_scan) ||
                (r->array_entry_count>=GSC_ARRAY_ENTRY_CAPACITY*3/4 && r->array_entry_count>=r->array_next_entry_scan))){
                entryRead=0; /* Collection rewrites VM-owned handles. */
                if(!array_collect_at_boundary(r,task))return 0;
                /* Leave room for the largest getentarray result. Rescan less often
                 * when most objects survive, but always revisit a nearly full pool. */
                r->array_next_scan=r->array_count+GSC_ARRAY_CONTAINER_CAPACITY/32;
                if(r->array_next_scan>=array_container_limit(r))
                    r->array_next_scan=array_container_limit(r)-1;
                r->array_next_entry_scan=r->array_entry_count+GSC_ARRAY_CONTAINER_CAPACITY;
                if(r->array_next_entry_scan>=GSC_ARRAY_ENTRY_CAPACITY-GSC_ARRAY_CONTAINER_CAPACITY)
                    r->array_next_entry_scan=GSC_ARRAY_ENTRY_CAPACITY-GSC_ARRAY_CONTAINER_CAPACITY;
            }
            if(f->loop_count&&f->pc>=f->classic->loops[f->loop_count-1].end) {
                if(f->pc>f->classic->loops[f->loop_count-1].end)return rfail(r,0,"escaped active loop body");
                state->active[statementFrame]=1;p->boundary=1;p->instruction=f->classic->loops[f->loop_count-1].owner;
            } else if(f->pc>=fun->end) {
                Value undefined;memset(&undefined,0,sizeof(undefined));
                if(!results_return(r,task,&undefined,0,entryRead,&nextRead))return 0;
                continue;
            } else {
                int next_pc=developer_skip_region(g,f->pc);
                if(next_pc!=f->pc){
                    nextRead=results_actor_statement(r,task,state,entryRead);
                    f->pc=next_pc;continue;
                }
                state->active[statementFrame]=1;p->instruction=f->pc++;
                freshKind=g->code[p->instruction].kind;
            }
        }
        i=&g->code[p->instruction];status=1;
        if(p->boundary)status=results_loop(r,task,f,p,i->line,budget,entryRead,&nextRead);
        else switch(i->kind) {
          case I_EMPTY:break;
          case I_SET:
            status=results_eval_data(r,task,f,i->expr,&p->value,i->line,budget,&entryRead);
            /* Classify the actual RHS before assignment. An identity
             * validator of a different type may call back into the host. */
            if(RESULTS_VM_VALUES&&status==1&&eval_run(entryRead)&&!p->boundary&&
               f->classic&&!f->compact&&results_vm_array(r,&p->value)&&
               !game_array_selected(r,i->name)&&results_actor_statement(r,task,state,entryRead))
                nextRead=EVAL_RESUME;
            if(status==1&&!assignment(r,f,i->name,p->value,i->line))return 0;
            break;
          case I_GAME_SET:case I_MUTATE:
            status=results_assign(r,task,f,i->dest,i->expr,i->kind==I_MUTATE?i->op:0,i->line,budget,entryRead,&nextRead);break;
          case I_SWITCH:
            if(!r->scalar_switch_enabled)return rfail(r,i->line,"unsupported switch runtime semantics");
            status=R55B_CALL(r,R55B_EVAL,results_eval_checked(r,task,f,i->expr,&p->value,i->line,budget,entryRead));
            if(status==1&&!flow_switch_select(r,f,p->instruction,&p->value,i->line))return 0;
            break;
          case I_FOR:case I_WHILE:case I_DO_WHILE:
            status=results_loop(r,task,f,p,i->line,budget,entryRead,&nextRead);break;
          case I_RETURN:
            if(i->expr>=0)status=results_eval_data(r,task,f,i->expr,&p->value,i->line,budget,&entryRead);
            if(status==1) {
                if(!results_return(r,task,&p->value,i->line,entryRead,&nextRead))return 0;
                continue;
            }
            break;
          case I_BREAK:case I_CONTINUE:
            if(!flow_transfer(r,f,i))return 0;
            break;
          case I_JUMP:f->pc=i->dest;break;
          case I_JZ:case I_WAIT:case I_WAITER:case I_NOTIFY:
            if(r->event_payloads_enabled&&(i->kind==I_WAITER||i->kind==I_NOTIFY)) {
                int evaluated=i->kind==I_WAITER?1:i->argc;
                while(p->argument<evaluated) {
                    n=p->argument;
                    status=results_eval_data(r,task,f,i->args[n],&p->args[n],i->line,budget,&entryRead);
                    if(status!=1)break;
                    p->argument++;
                }
                if(status==1&&!run_payload_event(r,task,f,
                    i->kind==I_WAITER?ENTITY_EVENT_WAITTILL:ENTITY_EVENT_NOTIFY,
                    NULL,p->args,i->args,i->argc,i->line))return 0;
                break;
            }
            if(i->kind==I_JZ){
                status=results_eval_data(r,task,f,i->expr,&p->value,i->line,budget,&entryRead);
            }else status=R55B_CALL(r,R55B_EVAL,results_eval_checked(r,task,f,i->expr,&p->value,i->line,budget,entryRead));
            if(status!=1)break;
            if(i->kind==I_JZ) {
                if(!results_condition(r,&p->value,i->line,&passes))return 0;
                if(!passes)f->pc=i->dest;
            } else if(i->kind==I_WAIT) {
                if(p->value.kind!=V_NUMBER||!(p->value.number>=0))
                    return rfail(r,i->line,"wait requires nonnegative seconds");
                if(r->r237_frame_buckets_enabled){if(!r237_timed_wait(r,task,&p->value,i->line))return 0;}
                else if(r->frame_cadence_enabled&&float_arithmetic_active(r)) {
                    if(task->cadence_event_resume)return rfail(r,i->line,"selected cadence event-to-timed-wait queue base is held");
                    if(!frame_cadence_wait_delay(r,&p->value,i->line,&delay))return 0;
                    task->wake_ms=r->cadence_drain_ms+delay;
                } else {
                    ms=(double)p->value.number*1000.0;
                    if(ms>INT_MAX-r->now_ms)return rfail(r,i->line,"wait time overflow");
                    delay=(int)floor(ms+0.5);if(delay<1)delay=1;
                    task->wake_ms=r->now_ms+delay;
                }
                task->status=TASK_SLEEP;if(r->precache_string_enabled)precache_string_wait_boundary(r,task);
            } else {
                if(!event_string(r,p->value,task->event,sizeof(task->event),i->line))return 0;
                if(i->kind==I_WAITER) {
                    task->event_scope=EVENT_LEVEL;memset(&task->event_owner,0,sizeof(task->event_owner));
                    event_wait_commit(r,task);if(r->precache_string_enabled)precache_string_wait_boundary(r,task);
                } else {if(!notify_internal(r,task->event)&&r->r237_frame_buckets_enabled)return 0;task->event[0]=0;}
            }
            break;
          case I_DYNAMIC_CALL:case I_DYNAMIC_THREAD:
            if(!r->function_refs_enabled)return rfail(r,i->line,"computed call mode is unavailable");
            if(p->stage==0) {
                while(p->argument<i->argc) {
                    n=i->argc-1-p->argument;
                    status=results_eval_data(r,task,f,i->args[n],&p->args[n],i->line,budget,&entryRead);
                    if(status!=1)break;
                    p->argument++;
                }
                if(status!=1)break;
                if(i->receiver>=0) {
                    int receiverRead=entryRead;
                    entryRead=0;
                    status=results_eval_data(r,task,f,i->receiver,&p->receiver,i->line,budget,&receiverRead);
                    if(status!=1)break;
                    if(!results_capture_receiver(r,task,&p->receiver,i->line,receiverRead))return 0;
                    p->receiver_guard=1;
                }
                p->stage=1;
            }
            if(p->stage==1) {
                status=results_eval_first56(r,task,f,i->expr,&p->current,i->line,budget,&entryRead);
                if(status!=1)break;
                if(!function_value_valid(r,&p->current))return rfail(r,i->line,"computed target requires a current script function reference");
                p->function_guard=1;p->stage=2;
            }
            if(!results_guard(r,task,i->line)||!function_target(r,&p->current,i->argc,i->line,&target))return 0;
            {Value self=i->receiver>=0?p->receiver:f->self;
             if(i->kind==I_DYNAMIC_THREAD) {
                if(!spawn(r,target,p->args,i->argc,&self,i->line))return 0;
             } else {
                if(!push_frame(r,task,target,p->args,i->argc,&self,i->line))return 0;
             }}
            break;
          case I_METHOD:case I_METHOD_THREAD:case I_CALL:case I_THREAD:
            /* Both free and receiver calls consume the argument list
             * right to left. The statement cursor advances on completion.
             * Event instructions retain their own operand and output slots. */
            if(i->kind==I_CALL||i->kind==I_THREAD||
               i->receiver_binding_kind==GSC_RECEIVER_TARGET_LOCAL_SCRIPT||
               i->receiver_binding_kind==GSC_RECEIVER_TARGET_QUALIFIED_SCRIPT||
               (i->kind==I_METHOD&&
                (i->receiver_binding_kind==GSC_RECEIVER_TARGET_ENTITY_NATIVE||
                 i->receiver_binding_kind==GSC_RECEIVER_TARGET_HUDELEM_NATIVE))) {
                while(p->argument<i->argc) {
                    n=i->argc-1-p->argument;
                    status=results_eval_data(r,task,f,i->args[n],&p->args[n],i->line,budget,&entryRead);
                    if(status!=1)break;
                    p->argument++;
                }
                if(status!=1)break;
            }
            if(i->kind==I_METHOD||i->kind==I_METHOD_THREAD) {
                if(p->stage==0) {
                    int defer;
                    int receiverRead=entryRead;
                    entryRead=0;
                    status=results_eval_data(r,task,f,i->receiver,&p->receiver,i->line,budget,&receiverRead);
                    if(status!=1)break;
                    defer=r->actor_spawners_enabled&&i->kind==I_METHOD&&
                        i->receiver_binding_kind==GSC_RECEIVER_TARGET_ENTITY_NATIVE&&
                        actor_spawn_native_descriptor(i->receiver_native_target)&&p->receiver.kind!=V_ENTITY;
                    if(!defer) {
                        if(!results_actor_capture(r,task,&p->receiver,i->line,&receiverRead))return 0;
                        p->receiver_guard=1;
                        entryRead=receiverRead;
                    }
                    p->stage=1;
                }
            }
            while(p->argument<(r->event_payloads_enabled&&i->kind==I_METHOD&&
                  i->receiver_binding_kind==GSC_RECEIVER_TARGET_ENTITY_EVENT&&
                  i->receiver_event_target==ENTITY_EVENT_WAITTILL?1:i->argc)) {
                n=p->argument;
                status=results_eval_data(r,task,f,i->args[n],&p->args[n],i->line,budget,&entryRead);
                if(status!=1)break;
                p->argument++;
            }
            if(status!=1)break;
            /* No host call or capture follows the last successful data
             * read before dispatch. A receiver consumes the proof until a
             * fresh read covers it, including on the zero-argument path. */
            if(!results_local_read(r,entryRead)&&!results_guard(r,task,i->line))return 0;
            if(i->kind==I_CALL&&i->target<0) {
                if(!R55B_CALL(r,R55B_NATIVE_STMT,invoke_builtin_statement(r,-1-i->target,p->args,i->argc,i->line)))return 0;
            } else if(i->kind==I_METHOD&&i->receiver_binding_kind==GSC_RECEIVER_TARGET_HUDELEM_NATIVE) {
                if(!R55B_CALL(r,R55B_NATIVE_STMT,hud_method_invoke(r,&p->receiver,i->receiver_native_target,p->args,i->argc,i->line)))return 0;
            } else if(i->kind==I_METHOD&&i->receiver_binding_kind==GSC_RECEIVER_TARGET_ENTITY_EVENT) {
                if(r->event_payloads_enabled) {
                    if(!run_payload_event(r,task,f,i->receiver_event_target,&p->receiver,
                        p->args,i->args,i->argc,i->line))return 0;
                } else if(!run_entity_event(r,task,i->receiver_event_target,&p->receiver,&p->args[0],i->line))return 0;
            } else if(i->kind==I_METHOD&&i->receiver_binding_kind==GSC_RECEIVER_TARGET_ENTITY_NATIVE) {
                int descriptor=i->receiver_native_target;
                Value ignored;
                if(!(entity_normal_method(descriptor)?R55B_CALL(r,R55B_NATIVE_STMT,entity_tree_invoke(r,&p->receiver,descriptor,p->args,i->argc,i->line)):descriptor==ENTITY_METHOD_SCRIPTED_START?R55B_CALL(r,R55B_NATIVE_STMT,r243_scripted_start_invoke(r,&p->receiver,p->args,i->argc,i->line)):descriptor==ENTITY_METHOD_SCRIPT_STATE?R55B_CALL(r,R55B_NATIVE_STMT,r243_script_state_invoke(r,&p->receiver,p->args,i->argc,i->line)):descriptor==ENTITY_METHOD_SCRIPTED_PREFIX?R55B_CALL(r,R55B_NATIVE_STMT,r243_scripted_prefix_invoke(r,&p->receiver,p->args,i->argc,i->line)):R243ActorFloatMask(descriptor)?R55B_CALL(r,R55B_NATIVE_STMT,r243_actor_float_call(r,&p->receiver,descriptor,i->argc,i->line,&ignored)):descriptor==COD1_ALLOWED_STANCES_METHOD?R55B_CALL(r,R55B_NATIVE_STMT,cod1_stance_invoke(r,&p->receiver,p->args,i->argc,i->line,NULL,1)):descriptor==R243_STANCE_METHOD?R55B_CALL(r,R55B_NATIVE_STMT,r243_stance_call(r,&p->receiver,p->args,i->argc,i->line,&ignored)):descriptor==R243_ANIMTIME_METHOD?R55B_CALL(r,R55B_NATIVE_STMT,r243_animtime_call(r,&p->receiver,p->args,i->argc,i->line,&ignored)):descriptor==ENTITY_METHOD_ACTOR_DROP?R55B_CALL(r,R55B_NATIVE_STMT,actor_drop_invoke(r,&p->receiver,p->args,i->argc,i->line)):actor_method_kind(descriptor)?R55B_CALL(r,R55B_NATIVE_STMT,actor_method_vm_invoke(r,&p->receiver,descriptor,p->args,i->argc,i->line,NULL)):actor_look_kind(descriptor)?R55B_CALL(r,R55B_NATIVE_STMT,actor_look_invoke(r,&p->receiver,descriptor,p->args,i->argc,i->line,&ignored)):actor_animation_kind(descriptor)?R55B_CALL(r,R55B_NATIVE_STMT,actor_animation_invoke(r,&p->receiver,descriptor,p->args,i->argc,i->line)):turret_animation_kind(descriptor)?R55B_CALL(r,R55B_NATIVE_STMT,turret_animation_invoke(r,&p->receiver,descriptor,p->args,i->argc,i->line)):turret_method_kind(descriptor)?R55B_CALL(r,R55B_NATIVE_STMT,turret_invoke(r,&p->receiver,descriptor,p->args,i->argc,i->line,&ignored)):
                     attachment_query_kind(descriptor)?R55B_CALL(r,R55B_NATIVE_STMT,attachment_query_invoke(r,&p->receiver,descriptor,p->args,i->argc,i->line,&ignored)):
                     descriptor==ENTITY_METHOD_DO_DAMAGE?R55B_CALL(r,R55B_NATIVE_STMT,entity_damage_invoke(r,&p->receiver,p->args,i->argc,i->line)):
                     descriptor==ENTITY_METHOD_MAP_HINT?R55B_CALL(r,R55B_NATIVE_STMT,entity_hint_invoke(r,&p->receiver,p->args,i->argc,i->line)):
                     descriptor==504?R55B_CALL(r,R55B_NATIVE_STMT,entity_method_invoke(r,&p->receiver,descriptor,p->args,i->argc,i->line)):
                 (descriptor==503||descriptor==COD1_SET_GOAL_POS_METHOD||descriptor==COD1_SET_GOAL_ENTITY_METHOD)?R55B_CALL(r,R55B_NATIVE_STMT,actor_goal_invoke(r,descriptor,&p->receiver,p->args,i->argc,i->line)):
                     entity_motion_command(descriptor)?R55B_CALL(r,R55B_NATIVE_STMT,yaw_motion_invoke(r,descriptor,&p->receiver,p->args,i->argc,i->line)):
                     descriptor==GSC_USE_BY_METHOD?R55B_CALL(r,R55B_NATIVE_STMT,entity_use_by_invoke(r,&p->receiver,p->args,i->argc,i->line)):
                     entity_world_action_method(descriptor)?R55B_CALL(r,R55B_NATIVE_STMT,entity_collision_invoke(r,descriptor,&p->receiver,i->argc,i->line)):
                     spatial_method_kind(descriptor)?R55B_CALL(r,R55B_NATIVE_STMT,spatial_native_invoke(r,&p->receiver,descriptor,p->args,i->argc,i->line,&ignored)):
                     entity_coordinate(descriptor)?R55B_CALL(r,R55B_NATIVE_STMT,entity_coordinate_invoke(r,&p->receiver,descriptor,p->args,i->argc,i->line,&ignored)):
                     entity_link_method(descriptor)?R55B_CALL(r,R55B_NATIVE_STMT,entity_link_invoke(r,&p->receiver,descriptor,p->args,i->argc,i->line)):
                     vehicle_method_kind(descriptor)?R55B_CALL(r,R55B_NATIVE_STMT,vehicle_method_invoke(r,&p->receiver,descriptor,p->args,i->argc,i->line)):
                     entity_operation(descriptor)?R55B_CALL(r,R55B_NATIVE_STMT,entity_operation_invoke(r,&p->receiver,descriptor,p->args,i->argc,i->line,&ignored)):
                     player_method_kind(descriptor)?R55B_CALL(r,R55B_NATIVE_STMT,player_native_invoke(r,&p->receiver,descriptor,p->args,i->argc,i->line,&ignored)):
                     entity_callback_method(descriptor)?
                     R55B_CALL(r,R55B_NATIVE_STMT,entity_method_invoke(r,&p->receiver,descriptor,p->args,i->argc,i->line)):
                     actor_spawn_native_descriptor(descriptor)?
                     R55B_CALL(r,R55B_NATIVE_STMT,actor_spawn_expression(r,descriptor,&p->receiver,p->args,i->argc,i->line,&ignored)):
                     descriptor==ENTITY_METHOD_GETNUMBER?R55B_CALL(r,R55B_NATIVE_STMT,native_entity_number(r,&p->receiver,i->argc,i->line,&ignored)):
                     descriptor==ENTITY_METHOD_SETMODEL?R55B_CALL(r,R55B_NATIVE_STMT,bridge_setmodel(r,&p->receiver,p->args,i->argc,i->line)):
                     descriptor==ENTITY_METHOD_HIDE||descriptor==ENTITY_METHOD_SHOW?
                     R55B_CALL(r,R55B_NATIVE_STMT,bridge_setvisible(r,&p->receiver,descriptor,i->argc,i->line)):
                     R55B_CALL(r,R55B_NATIVE_STMT,bridge_setorigin(r,&p->receiver,p->args,i->argc,i->line))))return 0;
            } else {
                Value self=(i->kind==I_METHOD||i->kind==I_METHOD_THREAD)?p->receiver:f->self;
                target=(i->kind==I_METHOD||i->kind==I_METHOD_THREAD)?i->receiver_script_target:i->target;
                if(target<0||target>=g->func_count)return rfail(r,i->line,"invalid script call target");
                if(i->kind==I_THREAD||i->kind==I_METHOD_THREAD) {
                    if(!spawn(r,target,p->args,i->argc,&self,i->line))return 0;
                } else {
                    if(!results_push_frame(r,task,target,p->args,i->argc,&self,i->line,entryRead,&nextRead))return 0;
                }
            }
            break;
          default:return rfail(r,i->line,"unsupported resumable instruction");
        }
        if(!status)return 0;
        if(status==RESULTS_CALL_TRANSFER){nextRead=EVAL_RESUME;continue;}
        if(status==2)continue;
        /* p still identifies the original caller even after a statement call
         * pushed a frame. Its completed statement is cleared exactly once. */
        /* A completed assignment has cleared path. Only ancestors below
         * key_index have been written. Keep them as roots through a yielding
         * loop condition, then clear them with the rest of this statement. */
        /* I_JZ and I_SET use the final read after expression evaluation.
         * Local calls and control transfers have to opt into EVAL_RESUME,
         * which checks captures again. Every other effect consumes the read. */
        if(!p->boundary&&entryRead&&
           (i->kind==I_EMPTY||i->kind==I_JUMP||i->kind==I_BREAK||i->kind==I_CONTINUE||
            i->kind==I_JZ||(i->kind==I_SET&&results_plain_local(r,f,i,&p->value))))
            nextRead=results_actor_statement(r,task,state,entryRead);
        results_clear_statement(state,statementFrame,nextRead&&nextRead!=EVAL_RESUME?freshKind:-1);
    }
    if(!task->depth)task->status=TASK_DEAD;
    else array_task_suspend(r,task);
    results_mark_suspension(r,task);
    /* Only the interpreter can attest that every statement reached its
     * clearing epilogue. Never infer this solely from a zero active mask. */
    if(state->suspended_frames)state->completed_wait=1;
    return 1;
}
