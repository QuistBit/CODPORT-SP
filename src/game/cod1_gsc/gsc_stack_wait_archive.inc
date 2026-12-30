/* Native467a20 archives operands/return positions and retains the local owner;
 * locals are not flattened into its12+5N byte payload. This first private unit
 * owns equivalent port continuation data in the SAME Runtime/Frame allocation.
 * Restore is bound to the same quiescent clock/queue checkpoint in this unit.
 * It is not a disk format or an automatically selected scheduler path. Arrays
 * own GC/COW roots; other opaque operand references still refuse atomically. */
/* Archive-held thread roots are separate from GAME retained MAIN handles.
 * Both classes pin slot reuse; the MAIN exclusivity guard counts external handles only. */
enum { STACK_WAIT_QUEUE_TIMED=1, STACK_WAIT_QUEUE_EVENTS=2 };
enum { STACK_ARCHIVE_PAYLOAD_EVENT=1, STACK_ARCHIVE_MATCH_EVENT=2 };
typedef struct { StackWaitArchive *owner; uint64_t identity; } StackWaitArchiveHandle;
/* Execution PCs and their independent local-owner seals have the same live
 * depth. Align each record for the operand cells which follow that depth;
 * no stored interior pointers or MAX_FRAMES-sized intermediate arrays. */
typedef struct {
    _Alignas(StackValue) StackFrame frame;
    uint64_t allocation;
    int fn;
    const StackLocalFrame *locals;
} StackArchiveFrame;
struct StackWaitArchive {
    StackWaitArchive *next;
    GscRuntime *runtime;
    const GscProgram *program;
    Task *task;
    uint64_t identity,task_serial,frame_sequence,array_token,insertion,time_root;
    size_t bytes;
    int depth,wake_ms,count,held,captured_ms,enqueued;
    /* Event registration owns no timed row. Delivery later commits this
     * archive to a fresh READY insertion; payload locals stay in their Frame. */
    int event_kind,event_delivered,event_frame,event_count;
    int event_slots[GSC_EVENT_PAYLOAD_CAPACITY];
    StackArchiveFrame frames[];
};
static int stack_archive_bytes(int depth,int count,size_t *out) {
    size_t bytes;
    if(depth<1||depth>MAX_FRAMES||count<0||
       (size_t)depth>(SIZE_MAX-sizeof(StackWaitArchive))/sizeof(StackArchiveFrame))return 0;
    bytes=sizeof(StackWaitArchive)+(size_t)depth*sizeof(StackArchiveFrame);
    if((size_t)count>(SIZE_MAX-bytes)/sizeof(StackValue))return 0;
    *out=bytes+(size_t)count*sizeof(StackValue);return 1;
}
static int stack_archive_shape(const StackWaitArchive *a) {
    size_t bytes;
    return a&&stack_archive_bytes(a->depth,a->count,&bytes)&&a->bytes==bytes&&
        a->held>=0&&a->held<=a->count;
}
/* Only constructor-owned immutable depth locates cells, including after the
 * pinned Task retires and clears its own depth. GC/restore validate shape
 * before traversal; release consumes only this private constructor's ledger. */
static StackValue *stack_archive_values(StackWaitArchive *a) {
    return (StackValue *)(a->frames+a->depth);
}
/* The archive owns cells independently of its pinned Task's liveness. Visit
 * this ledger once per root traversal, including after endon cancellation. */
static int stack_wait_archive_handles(GscRuntime *r,ArrayTaskHandleVisit visit,void *context) {
    StackWaitArchive *a;int n;
    for(a=r->stack_wait_archives;a;a=a->next) {
        if(!stack_archive_shape(a)||a->program!=r->program||a->array_token!=r->array_token||a->held!=a->count)return 0;
        for(n=0;n<a->held;n++) {
            StackValue *v=stack_archive_values(a)+n;
            if(v->kind==V_ARRAY&&!visit(r,&v->u.reference.id,&v->u.reference.token,context))return 0;
        }
    }
    return 1;
}
static int stack_wait_archive_value_valid(const GscRuntime *r,const StackValue *v) {
    switch(v->kind) {
      case V_UNDEFINED:case V_NUMBER:case V_VECTOR:case V_LEVEL:return 1;
      /* Program IR and level state already belong to this Runtime. Preserve
       * the full committed function identity; no separate GC edge or heap. */
      case V_FUNCTION:return function_identity_valid(r,&v->u.function);
      /* Unlike native reusable object IDs, this port's complete entity
       * incarnation is an owned value, not a pointer/arena edge. Runtime
       * fields and provider/Task authority have their own owners. Preserve
       * stale identities too: deletion must not turn a held old Value into
       * the next entity in that slot, or become an archive-time host call. */
      case V_ENTITY:
        return r->entities_enabled&&v->u.entity.epoch&&v->u.entity.generation;
      /* Read-only map nodes retain a complete provider epoch/index/generation,
       * not a pointer into its registry. Preserve stale identity too; existing
       * query/dereference/definedness paths still validate the live provider. */
      case V_NODE:
        return node_identity_valid(r,&v->u.node);
      /* Class3 vehicle nodes have their own external catalog and full tuple.
       * Retain the identity without borrowing a row or consulting its live
       * provider; existing use-time checks reject retired catalog epochs. */
      case V_VEHICLE_NODE:
        return vehicle_node_identity_valid(r,&v->u.vehicle_node);
      case V_STRING:case V_LOCALIZED_STRING:
        return stack_string_atom(&r->stack_strings,v->u.string)!=NULL;
      /* Structure IDs and their field records belong to this Runtime until
       * it ends. They are not array-container handles or a native heap loan.
       * Preserve the complete issued identity without provider/refcount work. */
      case V_STRUCT:
        return struct_identity_valid(r,v->u.reference.id,v->u.reference.token);
      /* A supported field mutation can hold the Runtime-owned anim singleton
       * as its destination across a script wait. Preserve its ID/token, not a
       * snapshot of its mutable fields. Those fields already own their array
       * roots; whole-anim binding/export restrictions remain independent. */
      case V_ANIM:
        return anim_data_identity_valid(r,v->u.reference.id,v->u.reference.token);
      /* These are immutable declarations copied into this Runtime, not a
       * borrowed loaded clip or actor state. Keep the same namespace token,
       * Program/Runtime scope and typed bounds as ordinary Value validation;
       * external map currentness stays at the existing execution boundary. */
      case V_ANIMATION_TREE:case V_NAMESPACED_ANIMATION:
        return animation_namespace_identity_valid(r,v->kind,v->u.reference.id,v->u.reference.token);
      /* This lane copies catalog bindings into its Runtime before execution.
       * Its Value holds an issued entry/token, not a loaded clip pointer.
       * Existing map/anim-data certificates still guard execution on use. */
      case V_ANIMATION:
        return animation_identity_valid(r,v->u.reference.id,v->u.reference.token);
      case V_ARRAY:
        return gsc_runtime_r238_array_value_cow_selected(r)&&r->sparse_numeric_arrays_enabled&&
            r238_array_reference_valid(r,v->u.reference.id,v->u.reference.token);
      default:return 0;
    }
}
static int stack_wait_archive_private(const GscRuntime *r,const void *p,size_t bytes) {
    const StackWaitArchive *a;
    if(!r)return 0;
    for(a=r->stack_wait_archives;a;a=a->next)
        if(Cod1ModelStringOverlap(p,bytes,a,a->bytes))return 1;
    return 0;
}
static int stack_wait_archive_quiet(const GscRuntime *r) {
    return r&&r->started&&r->program&&r->stack_program.words&&!r->error[0]&&
        !r->advancing&&!r->executing_task&&!r->execution_budget&&!r->entity_entry_depth&&
        !r->r243_thread_start_depth&&!r->r237_frame_open&&!r->entity_sequence_busy&&
        !r->entity_prepare_busy&&!r->entity_certificate_busy&&!r->entity_inheritance_busy&&
        !r->entity_field_busy&&!r->entity_method_busy&&!r->hud_elements_busy&&
        !r->state_arena_busy&&!r->r243_time_root_teardown&&
        !r->placed_cohort&&!r->placed_cohort_post&&!r->placed_return;
}
static int stack_archive_task_frames(const GscRuntime *r,const Task *t) {
    int n;
    if(!task_member(r,t)||t->context_retired||t->retired_depth||
       t->depth<1||t->depth>MAX_FRAMES||t->host_entry_pins||t->initial_thread_result||
       t->results)return 0;
    for(n=0;n<t->depth;n++)
        if(!t->frames[n].allocation||!t->frames[n].compact||
           t->frames[n].fn<0||t->frames[n].fn>=r->stack_program.function_count)return 0;
    return 1;
}
static int stack_wait_archive_task(const GscRuntime *r,const Task *t) {
    return stack_archive_task_frames(r,t)&&t->status==TASK_SLEEP;
}
/* A planned profile can be selected before the genuine zero-time bootstrap
 * allocates its physical root. Suspension/delivery require active authority. */
static int stack_event_archive_profile(const GscRuntime *r) {
    return r&&r->event_payloads_enabled&&!r->frame_cadence_enabled&&
        (!r->owned_wait_delivery_enabled||r243_controller_lane_selected(r));
}
/* The existing owner predicate never downgrades a missing/closing required
 * physical root to the genuine inline namespace whose seal is zero. */
static int stack_event_archive_scope(const GscRuntime *r) {
    return stack_event_archive_profile(r)&&r237_owner_current(r,r237_owner_stamp(r));
}
/* A matcher owns copied finite filters in its pinned Task, not output local
 * slots or borrowed operands. Keep that live registration through nonmatches;
 * only actual matched notify clears it before publishing the READY receipt. */
static int stack_event_archive_registration(const GscRuntime *r,const Task *t) {
    int n;
    if(!t->event_match_active)return t->event_filter_count==0;
    if(t->event_match_active!=1||!r->waittillmatch_enabled||!r->program->waittillmatch_selected||
       t->event_count||t->event_filter_count<1||t->event_filter_count>GSC_EVENT_PAYLOAD_CAPACITY)return 0;
    for(n=0;n<t->event_filter_count;n++)
        if(!waittillmatch_value_valid(&t->event_filters[n]))return 0;
    return 1;
}
static int stack_event_archive_task(const GscRuntime *r,const Task *t) {
    int n;
    if(!stack_event_archive_scope(r)||!stack_archive_task_frames(r,t)||
       t->status!=TASK_EVENT||t->r237_enqueued||t->r237_insertion||
       t->r243_time_root_incarnation||!stack_event_archive_registration(r,t)||
       (r->owned_wait_delivery_enabled&&(!t->map_certificate.receipt||!t->map_certificate.current))||
       !t->event[0]||t->event_frame<0||t->event_frame>=t->depth||
       t->event_count<0||t->event_count>GSC_EVENT_PAYLOAD_CAPACITY)return 0;
    for(n=0;n<t->event_count;n++)if(t->event_slots[n]<0||
       t->event_slots[n]>=t->frames[t->event_frame].local_count)return 0;
    return 1;
}
static StackWaitArchive *stack_wait_archive_find(const GscRuntime *r,StackWaitArchiveHandle h) {
    StackWaitArchive *a;
    if(!r||!h.owner||!h.identity)return NULL;
    for(a=r->stack_wait_archives;a;a=a->next)
        if(a==h.owner)return a->identity==h.identity?a:NULL;
    return NULL;
}
static void stack_wait_archive_release(GscRuntime *r,StackWaitArchive *a) {
    StackWaitArchive **link=&r->stack_wait_archives;int n;
    while(*link!=a)link=&(*link)->next;
    *link=a->next;
    if(a->task->wait_archive==a)a->task->wait_archive=NULL;
    for(n=0;n<a->held;n++)stack_value_clear(&r->stack_strings,stack_archive_values(a)+n);
    --a->task->retained_archive_refs;
    GSC_RUNTIME_FREE(a);
}
static void stack_wait_archive_clear(GscRuntime *r) {
    while(r->stack_wait_archives)stack_wait_archive_release(r,r->stack_wait_archives);
}
static int stack_wait_archive_free(GscRuntime *r,StackWaitArchiveHandle h) {
    StackWaitArchive *a;
    if(!stack_wait_archive_quiet(r)||(a=stack_wait_archive_find(r,h))==NULL)return 0;
    if(a->task->wait_archive==a)return 0;
    stack_wait_archive_release(r,a);return 1;
}
static int stack_archive_capture_owned(GscRuntime *r,Task *t,StackWaitArchiveHandle *out,int event) {
    static uint64_t identity;
    StackWaitArchive *a;const StackTask *s;int n;size_t bytes;uint64_t event_root=0;
    if(!out||!gsc_runtime_r243_controller_storage_separate(r,out,sizeof(*out))||
       !(event?stack_event_archive_task(r,t):stack_wait_archive_task(r,t))||
       t->retained_archive_refs==UINT_MAX||identity==UINT64_MAX||
       !(s=t->stack)||s->strings!=&r->stack_strings||s->count<0||s->capacity<s->count||
       (s->count&&!s->values)||!stack_archive_bytes(t->depth,s->count,&bytes))return 0;
    if(event){event_root=r237_owner_stamp(r);if(!r237_owner_current(r,event_root))return 0;}
    for(n=0;n<t->depth;n++) {
        int fn=t->frames[n].fn;
        if(s->frames[n].pc<r->stack_program.entry[fn]||s->frames[n].pc>=r->stack_program.entry[fn+1]||
           s->frames[n].base<0||s->frames[n].base>s->count)return 0;
    }
    /* Reject the complete unsupported domain before allocation or retention. */
    for(n=0;n<s->count;n++)if(!stack_wait_archive_value_valid(r,s->values+n))return 0;
    a=GSC_RUNTIME_CALLOC(1,bytes);if(!a)return 0;
    a->bytes=bytes;a->runtime=r;a->program=r->program;a->task=t;a->task_serial=t->serial;
    a->frame_sequence=t->frame_sequence;a->array_token=r->array_token;
    a->depth=t->depth;a->wake_ms=t->wake_ms;a->count=s->count;
    a->captured_ms=r->now_ms;a->enqueued=t->r237_enqueued;
    a->insertion=t->r237_insertion;
    /* A pending event owns no queue row. Seal its ambient namespace now;
     * actual delivery later issues a row in this same immutable namespace.
     * Timed archives continue to seal their already existing queue row. */
    a->time_root=event?event_root:t->r243_time_root_incarnation;
    a->event_kind=event?(t->event_match_active?STACK_ARCHIVE_MATCH_EVENT:STACK_ARCHIVE_PAYLOAD_EVENT):0;
    if(event){a->event_frame=t->event_frame;a->event_count=t->event_count;
        memcpy(a->event_slots,t->event_slots,(size_t)t->event_count*sizeof(t->event_slots[0]));}
    for(n=0;n<t->depth;n++) {
        a->frames[n].frame=s->frames[n];
        a->frames[n].allocation=t->frames[n].allocation;a->frames[n].fn=t->frames[n].fn;
        a->frames[n].locals=t->frames[n].compact;
    }
    for(n=0;n<s->count;n++) {
        if(!stack_value_copy(&r->stack_strings,stack_archive_values(a)+n,s->values+n)) {
            while(a->held)stack_value_clear(&r->stack_strings,stack_archive_values(a)+--a->held);
            GSC_RUNTIME_FREE(a);return 0;
        }
        ++a->held;
    }
    a->identity=++identity;a->next=r->stack_wait_archives;r->stack_wait_archives=a;
    ++t->retained_archive_refs;out->owner=a;out->identity=a->identity;return 1;
}
static int stack_wait_archive_capture_owned(GscRuntime *r,Task *t,StackWaitArchiveHandle *out) {
    return stack_archive_capture_owned(r,t,out,0);
}
static int stack_wait_archive_capture(GscRuntime *r,Task *t,StackWaitArchiveHandle *out) {
    return stack_wait_archive_quiet(r)&&stack_wait_archive_capture_owned(r,t,out);
}
/* Caller establishes either a quiescent checkpoint or actual queue authority.
 * This shared transaction retains the exact local allocation/birth checks. */
static int stack_archive_owners_current(GscRuntime *r,const StackWaitArchive *a) {
    Task *t=a->task;int n;
    if(!stack_archive_shape(a)||a->runtime!=r||a->program!=r->program||a->array_token!=r->array_token||
       !stack_archive_task_frames(r,t)||t->serial!=a->task_serial||
       t->frame_sequence!=a->frame_sequence||t->depth!=a->depth||!t->retained_archive_refs)return 0;
    for(n=0;n<t->depth;n++)if(t->frames[n].allocation!=a->frames[n].allocation||
        t->frames[n].fn!=a->frames[n].fn||t->frames[n].compact!=a->frames[n].locals)return 0;
    if(a->count<0||a->held!=a->count)return 0;
    for(n=0;n<a->count;n++)if(!stack_wait_archive_value_valid(r,stack_archive_values((StackWaitArchive *)a)+n))return 0;
    return 1;
}
/* Only authenticated timed or event consumers call this storage transaction.
 * It never snapshots/restores mutable Frame locals or consumes a queue row. */
static int stack_archive_restore_storage(GscRuntime *r,StackWaitArchive *a) {
    StackTask *fresh;Task *t=a->task;int n,held=0;
    if(!stack_archive_owners_current(r,a))return 0;
    fresh=GSC_RUNTIME_CALLOC(1,sizeof(*fresh));if(!fresh)return 0;
    fresh->strings=&r->stack_strings;fresh->capacity=fresh->count=a->count;
    if(a->count) {
        fresh->values=GSC_RUNTIME_CALLOC((size_t)a->count,sizeof(*fresh->values));
        if(!fresh->values){GSC_RUNTIME_FREE(fresh);return 0;}
        for(n=0;n<a->count;n++) {
            if(!stack_value_copy(&r->stack_strings,fresh->values+n,stack_archive_values(a)+n))goto fail;
            ++held;
        }
    }
    for(n=0;n<a->depth;n++)fresh->frames[n]=a->frames[n].frame;
    /* All fallible work completed. Local owners/queue/deadline remain live;
     * replace only execution operands/return PCs, then consume this archive. */
    stack_task_free(t);t->stack=fresh;
    stack_owners_track(r,fresh,sizeof(*fresh));
    if(fresh->values)stack_owners_track(r,fresh->values,(size_t)fresh->capacity*sizeof(*fresh->values));
    stack_wait_archive_release(r,a);return 1;
fail:
    while(held)stack_value_clear(&r->stack_strings,fresh->values+--held);
    GSC_RUNTIME_FREE(fresh->values);GSC_RUNTIME_FREE(fresh);return 0;
}

static int stack_wait_archive_restore_owned(GscRuntime *r,StackWaitArchive *a) {
    if(a->event_kind||!stack_wait_archive_task(r,a->task)||a->task->wake_ms!=a->wake_ms)return 0;
    return stack_archive_restore_storage(r,a);
}
static int stack_wait_archive_restore(GscRuntime *r,StackWaitArchiveHandle h) {
    StackWaitArchive *a;Task *t;
    if(!stack_wait_archive_quiet(r)||(a=stack_wait_archive_find(r,h))==NULL)return 0;
    t=a->task;
    if(t->wait_archive==a||r->now_ms!=a->captured_ms||t->r237_enqueued!=a->enqueued||
       t->r237_insertion!=a->insertion||t->r243_time_root_incarnation!=a->time_root)return 0;
    return stack_wait_archive_restore_owned(r,a);
}
/* Private opt-in stage. GAME/Session do not select this until the remaining
 * opaque operand owners and the full integration contract are accepted. */
static int stack_wait_queue_select(GscRuntime *r) {
    if(!r||r->started||r->task_count||r->stack_wait_queue_enabled||!r->stack_program.words||
       !gsc_runtime_r237_frame_buckets_selected(r))return 0;
    r->stack_wait_queue_enabled=STACK_WAIT_QUEUE_TIMED;return 1;
}
/* Private explicit composition; GAME/Session never select event archives. */
static int stack_event_queue_select(GscRuntime *r) {
    if(!r||r->started||r->task_count||r->stack_wait_queue_enabled!=STACK_WAIT_QUEUE_TIMED||
       !stack_event_archive_profile(r)||r->bootstrap_started||r->advancing||r->executing_task||
       r->entity_sequence_busy||r243_time_root_find(r)||r->r243_time_root||r->r243_time_root_teardown)return 0;
    r->stack_wait_queue_enabled|=STACK_WAIT_QUEUE_EVENTS;return 1;
}
static void stack_wait_queue_retire(Task *t) {
    StackWaitArchive *a=t->wait_archive;
    if(a)stack_wait_archive_release(a->runtime,a);
}
/* These calls are confined to actual R237 dispatch or a released owned
 * actor entry, after source borrows unwind or before a queue row is consumed. */
static int stack_wait_queue_boundary(const GscRuntime *r,uint64_t stamp) {
    return r->advancing&&r->execution_budget&&!r->executing_task&&!r->error[0]&&
        !r->entity_entry_depth&&!r->r243_thread_start_depth&&!r->entity_sequence_busy&&
        !r->entity_prepare_busy&&!r->entity_certificate_busy&&!r->entity_inheritance_busy&&
        !r->entity_field_busy&&!r->entity_method_busy&&!r->hud_elements_busy&&
        !r->state_arena_busy&&!r->r243_time_root_teardown&&
        !r->placed_cohort&&!r->placed_cohort_post&&!r->placed_return&&
        r237_owner_current(r,stamp);
}
/* Caller authenticates its distinct released-storage boundary. */
static int stack_wait_queue_suspend_commit(GscRuntime *r,Task *t,uint64_t stamp) {
    StackWaitArchiveHandle h={0};
    if(t->wait_archive||!t->r237_enqueued||!t->r237_insertion||
       t->r243_time_root_incarnation!=stamp||t->wake_ms<r237_bucket(r)||
       !stack_wait_archive_capture_owned(r,t,&h))return rfail(r,0,"timed-wait archive capture refused");
    t->wait_archive=h.owner;stack_task_free(t);return 1;
}
static int stack_wait_queue_suspend_at(GscRuntime *r,Task *t,uint64_t stamp,int quiet) {
    if(!r->stack_wait_queue_enabled||t->status!=TASK_SLEEP)return 1;
    if(!(quiet?(stack_wait_archive_quiet(r)&&r237_owner_current(r,stamp)):
         stack_wait_queue_boundary(r,stamp)))return rfail(r,0,"timed-wait archive capture refused");
    return stack_wait_queue_suspend_commit(r,t,stamp);
}
/* Distinct real caller shapes; never synthesize an advancing scheduler scope. */
static int stack_wait_queue_suspend(GscRuntime *r,Task *t,uint64_t stamp) {
    return stack_wait_queue_suspend_at(r,t,stamp,0);
}
static int stack_wait_queue_suspend_quiet(GscRuntime *r,Task *t,uint64_t stamp) {
    return stack_wait_queue_suspend_at(r,t,stamp,1);
}
/* The actual child interpreter has returned and cleared its result borrow.
 * Its parent interpreter remains live; authenticate that caller rather than
 * pretending the Runtime is quiescent or retiring the parent's storage. */
static int stack_wait_queue_suspend_child(GscRuntime *r,Task *t,uint64_t serial,
    Task *parent,uint64_t parent_serial,uint64_t stamp) {
    if(!r->stack_wait_queue_enabled)return 1;
    if(!task_member(r,t)||t->serial!=serial)return rfail(r,0,"timed-wait child identity retired");
    if(t->status!=TASK_SLEEP)return 1;
    if(t==parent||!task_member(r,parent)||parent->serial!=parent_serial||
       r->executing_task!=parent||!r->advancing||!r->execution_budget||r->error[0]||
       (r->entity_sequence_busy&&!prepared_entry_script_scope_current(r,parent))||r->entity_prepare_busy||r->entity_certificate_busy||
       r->entity_inheritance_busy||r->entity_field_busy||r->entity_method_busy||
       r->hud_elements_busy||r->state_arena_busy||r->r243_time_root_teardown||
       r->placed_cohort||r->placed_cohort_post||r->placed_return||
       !r237_owner_current(r,stamp))return rfail(r,0,"timed-wait child release refused");
    return stack_wait_queue_suspend_commit(r,t,stamp);
}
/* The released dispatcher owns no active interpreter storage borrow. */
static int stack_event_queue_suspend(GscRuntime *r,Task *t,uint64_t stamp) {
    StackWaitArchiveHandle h={0};
    if(!(r->stack_wait_queue_enabled&STACK_WAIT_QUEUE_EVENTS)||t->status!=TASK_EVENT||
       !stack_event_archive_scope(r))return 1;
    if(!stack_wait_queue_boundary(r,stamp)||t->wait_archive||
       !stack_archive_capture_owned(r,t,&h,1))return rfail(r,0,"event archive capture refused");
    t->wait_archive=h.owner;stack_task_free(t);return 1;
}
/* The causal R243 helper has released this newborn's C-result/host/bytecode
 * borrows and restored its actual parent. The parent's own interpreter and
 * ancestor result borrows remain live; retire only the child's storage. */
static int stack_event_queue_suspend_child(GscRuntime *r,Task *t,uint64_t serial,
    Task *parent,uint64_t parent_serial,uint64_t stamp) {
    StackWaitArchiveHandle h={0};
    if(!(r->stack_wait_queue_enabled&STACK_WAIT_QUEUE_EVENTS)||!stack_event_archive_scope(r))return 1;
    if(!task_member(r,t)||t->serial!=serial)return rfail(r,0,"event child identity retired");
    if(t->status!=TASK_EVENT)return 1;
    /* Authenticate the actual parent before the typed scope reads it. Only
     * that first-level prepared script releases this child's storage; deeper
     * or other sequence/Actor/placed owners keep their live event stacks. */
    if(!task_member(r,parent)||parent->serial!=parent_serial)
        return rfail(r,0,"event child parent identity retired");
    if(((r->entity_entry_depth||r->entity_sequence_busy)&&
        !prepared_entry_script_scope_current(r,parent))||r->r243_actor_script_scope||
       r->placed_cohort||r->placed_cohort_post||r->placed_return)return 1;
    if(t==parent||
       r->executing_task!=parent||!r->advancing||!r->execution_budget||r->error[0]||
       r->entity_prepare_busy||r->entity_certificate_busy||r->entity_inheritance_busy||
       r->entity_field_busy||r->entity_method_busy||r->hud_elements_busy||
       r->state_arena_busy||r->r243_time_root_teardown||!r237_owner_current(r,stamp)||
       t->wait_archive||!stack_archive_capture_owned(r,t,&h,1))
        return rfail(r,0,"event child release refused");
    t->wait_archive=h.owner;stack_task_free(t);return 1;
}
/* Called after the real delivery callbacks and before any payload commit.
 * Event metadata still owns its reserved slots here; no allocation/callback. */
static int stack_event_delivery_validate(GscRuntime *r,Task *t) {
    StackWaitArchive *a=t->wait_archive;
    if(!a)return 1;
    return a->event_kind&&!a->event_delivered&&!t->stack&&
        (r->stack_wait_queue_enabled&STACK_WAIT_QUEUE_EVENTS)&&
        stack_event_archive_task(r,t)&&stack_archive_owners_current(r,a)&&
        r237_owner_current(r,a->time_root)&&
        t->event_match_active==(a->event_kind==STACK_ARCHIVE_MATCH_EVENT)&&
        t->event_frame==a->event_frame&&t->event_count==a->event_count&&
        !memcmp(t->event_slots,a->event_slots,(size_t)a->event_count*sizeof(t->event_slots[0]));
}
/* Actual queue/local publication completed. No fallible work or callback
 * occurs between validated registration and this internal delivery receipt.
 * Do not retain event_name/receiver metadata after its owner consumes it. */
static void stack_event_delivery_commit(GscRuntime *r,Task *t) {
    StackWaitArchive *a=t->wait_archive;(void)r;
    if(a&&a->event_kind){a->enqueued=t->r237_enqueued;a->insertion=t->r237_insertion;
        /* Queue offer used the validated capture namespace; retain its seal. */
        a->wake_ms=t->wake_ms;a->event_delivered=1;}
}
static int stack_event_queue_resume(GscRuntime *r,Task *t,uint64_t stamp) {
    StackWaitArchive *a=t->wait_archive;
    if(!(r->stack_wait_queue_enabled&STACK_WAIT_QUEUE_EVENTS)||
       !stack_event_archive_scope(r)||!stack_wait_queue_boundary(r,stamp)||
       !a||!a->event_kind||!a->event_delivered||a->task!=t||
       (a->event_kind==STACK_ARCHIVE_MATCH_EVENT&&(t->event_match_active||t->event_filter_count))||
       t->status!=TASK_READY||t->stack||!a->enqueued||!a->insertion||
       !t->r237_enqueued||t->r237_insertion!=a->insertion||
       t->r243_time_root_incarnation!=a->time_root||a->time_root!=stamp||
       t->wake_ms!=a->wake_ms||r237_bucket(r)!=a->wake_ms||
       !stack_archive_restore_storage(r,a))return rfail(r,0,"event archive queue resume refused");
    return 1;
}
static int stack_wait_queue_resume(GscRuntime *r,Task *t,uint64_t stamp) {
    StackWaitArchive *a=t->wait_archive;
    if(!a)return 1;
    if(a->event_kind)return stack_event_queue_resume(r,t,stamp);
    if(!r->stack_wait_queue_enabled||!stack_wait_queue_boundary(r,stamp)||a->runtime!=r||
       a->task!=t||!a->enqueued||!a->insertion||a->time_root!=stamp||t->stack||
       !t->r237_enqueued||t->r237_insertion!=a->insertion||t->r243_time_root_incarnation!=stamp||
       t->wake_ms!=a->wake_ms||r237_bucket(r)!=a->wake_ms||
       !stack_wait_archive_restore_owned(r,a))return rfail(r,0,"timed-wait archive queue resume refused");
    return 1;
}
