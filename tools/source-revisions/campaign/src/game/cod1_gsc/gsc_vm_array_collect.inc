/* R218 selected training safe-point collection. Handles are private to the
 * runtime: public host/event schemas never export raw array Values. Compact
 * only after the ready-task drain, with no evaluator or borrowed host entry.
 * The existing live-container/entry limits and fail-closed allocation remain.
 * Other profiles keep their previous bounded-arena lifetime. */
/* The root walker visits real mutable slots. Keep their addresses only
 * within this callback-free collection, through the remap of a sparse
 * live graph. An oversized set uses the original complete second walk. */
enum { ARRAY_ROOT_LOG_CAPACITY=1024 };
typedef struct {
    struct { uint32_t *id; const uint64_t *token; } slots[ARRAY_ROOT_LOG_CAPACITY];
    int count;
} ArrayRootLog;
typedef struct {
    ArrayRootLog *record;
    unsigned char marked[GSC_ARRAY_CONTAINER_STORAGE];
    uint32_t queue[GSC_ARRAY_CONTAINER_STORAGE];
    uint32_t map[GSC_ARRAY_CONTAINER_STORAGE+1];
    int count,failed,remap;
} ArrayCollection;
/* Locals and suspended operands own their cells. Visit just array handles,
 * by address, so collection rewrites the actual slot and COW sees each alias. */
typedef int (*ArrayTaskHandleVisit)(GscRuntime *,uint32_t *,const uint64_t *,void *);
static int stack_wait_archive_handles(GscRuntime *,ArrayTaskHandleVisit,void *);
static int array_task_handles(GscRuntime *r,Task *t,ArrayTaskHandleVisit visit,void *context) {
    int f,k;
    for(f=0;f<t->depth;f++) {
        Frame *frame=t->frames+f;
        if(frame->self.kind==V_ARRAY&&!visit(r,&frame->self.array,&frame->self.object_token,context))return 0;
        if(!frame->local_count)continue;
        if(frame->compact) {
            for(k=0;k<frame->local_count;k++) {
                StackValue *v=frame->compact->values+k;
                if(v->kind==V_ARRAY&&!visit(r,&v->u.reference.id,&v->u.reference.token,context))return 0;
            }
        } else {
            /* A newly constructed or unindexed frame has no exclusions.
             * GC rewrites only the ID of an existing array. Both classic
             * value writers update the mask before the next callback. */
            uint32_t candidates=~frame->classic_nonarrays;
            if((unsigned)frame->local_count<32u)
                candidates&=((uint32_t)1<<frame->local_count)-1u;
            if(!candidates&&frame->local_count<=32)continue;
            for(k=0;k<frame->local_count;k++) {
                if(k<32&&(frame->classic_nonarrays&((uint32_t)1<<k)))continue;
                Value *v=&frame->classic->locals[k].value;
                if(v->kind==V_ARRAY&&!visit(r,&v->array,&v->object_token,context))return 0;
            }
        }
    }
    if(t->stack)for(k=0;k<t->stack->count;k++) {
        StackValue *v=t->stack->values+k;
        if(v->kind==V_ARRAY&&!visit(r,&v->u.reference.id,&v->u.reference.token,context))return 0;
    }
    return 1;
}
/* Only the results interpreter writes its pending operands and revokes
 * this mask before running. Event delivery and task reuse revoke it too.
 * Collection can remap an existing array ID but never changes a kind.
 * Inspect every member at suspension, including unused argument and
 * ancestor slots. Any array kind, even with an invalid ID or token,
 * keeps its entire group on both ordered walks. Never save an address,
 * an ID or a token. Locals and event filters stay on their own walkers. */
enum {
    WAIT_ARRAY_STATUS=3, WAIT_NODE_VALUES=4, WAIT_NODE_ARGS=8,
    WAIT_PENDING_VALUES=16, WAIT_PENDING_ARGS=32, WAIT_PENDING_ANCESTORS=64,
    WAIT_NODE_ARRAYS=WAIT_NODE_VALUES|WAIT_NODE_ARGS,
    WAIT_PENDING_ARRAYS=WAIT_PENDING_VALUES|WAIT_PENDING_ARGS|WAIT_PENDING_ANCESTORS,
    WAIT_RESULT_ARRAYS=WAIT_NODE_ARRAYS|WAIT_PENDING_ARRAYS
};
_Static_assert(TASK_SLEEP==1 && TASK_EVENT==2,"waiting status bits");
static unsigned array_wait_result_groups(const Task *t){
    const unsigned groups=t->wait_result_arrays;
    return groups && (groups&WAIT_ARRAY_STATUS)==(unsigned)t->status ?
        groups&WAIT_RESULT_ARRAYS : WAIT_RESULT_ARRAYS;
}
static int array_task_reject_handle(GscRuntime *r,uint32_t *id,const uint64_t *token,void *context){
    (void)r;(void)id;(void)token;(void)context;return 0;
}
static void array_task_suspend(GscRuntime *r,Task *t){
    int i,j,frame_arrays;unsigned groups=0;ResultsTask *s=t->results;
    array_task_dirty(r,t);
    if(!map_continuation_storage(r)||r->native_readonly_scan!=1||
       !r->map_actor_animations_enabled||r->r55_breakdown_scope||r->placed_cohort||
       r->executing_task!=t||r->error[0]||
       (t->status!=TASK_SLEEP&&t->status!=TASK_EVENT)||
       t->wait_archive||t->initial_self.kind==V_ARRAY||
       (unsigned)t->depth>MAX_FRAMES||
       (unsigned)t->event_filter_count>GSC_EVENT_PAYLOAD_CAPACITY)return;
    for(i=0;i<t->event_filter_count;i++)if(t->event_filters[i].kind==V_ARRAY)return;
    /* A suspended bytecode task has no Results pending groups. Its actual
     * roots are the frame receivers, both kinds of local storage and the
     * live operands. Read all of them before marking an empty waiter. No
     * address or handle survives this check. Archive restore is a separate
     * mutable owner and keeps the original walk. */
    if(r->stack_program.words){
        if(!t->stack||s||r->stack_wait_queue_enabled||
           !array_task_handles(r,t,array_task_reject_handle,NULL))return;
        goto empty;
    }
    if(!s||t->stack||(unsigned)s->node_count>RESULTS_EXPR_CAPACITY)return;
    for(i=0;i<t->depth;i++)if(t->frames[i].compact)return;
    frame_arrays=!array_task_handles(r,t,array_task_reject_handle,NULL);
    for(i=0;i<s->node_count;i++){
        const ResultsNode *node=s->nodes+i;
        if(node->a.kind==V_ARRAY||node->b.kind==V_ARRAY||node->receiver.kind==V_ARRAY)groups|=WAIT_NODE_VALUES;
        for(j=0;j<MAX_PARAMS;j++)if(node->args[j].kind==V_ARRAY)groups|=WAIT_NODE_ARGS;
    }
    for(i=0;i<t->depth;i++)if(s->active[i]){
        const ResultsPending *p=s->pending+i;
        if(p->owner.kind==V_ARRAY||p->receiver.kind==V_ARRAY||p->current.kind==V_ARRAY||
           p->value.kind==V_ARRAY||p->path.owner.kind==V_ARRAY||p->path.base.kind==V_ARRAY)groups|=WAIT_PENDING_VALUES;
        for(j=0;j<MAX_PARAMS;j++)if(p->args[j].kind==V_ARRAY)groups|=WAIT_PENDING_ARGS;
        for(j=0;j<48;j++)if(p->ancestors[j].kind==V_ARRAY)groups|=WAIT_PENDING_ANCESTORS;
    }
    if(frame_arrays||groups){
        t->wait_result_arrays=(uint8_t)(groups|(unsigned)t->status);
        return;
    }
empty:
    t->wait_without_arrays=(uint8_t)t->status;
    i=(int)t->notify_slot-1;
    if((unsigned)i<NOTIFY_SLOTS&&r->lifetime_enabled&&r->expand_map_tasks&&
       i<r->task_count&&task_at(r,i)==t)
        r->array_empty_wait[i>>5]|=(uint32_t)1<<(i&31);
}
/* Preserve ascending root order. Skip only proven empty waiters or the
 * same slots after retirement and before physical reuse. No callbacks
 * occur between advancing this cursor and reading the selected task. */
static int array_task_next(const GscRuntime *r,int n){
    while(n<r->task_count&&n<NOTIFY_SLOTS){
        const uint32_t bits=~r->array_empty_wait[n>>5]>>(n&31);
        if(bits){
            n+=(int)notify_first_bit(bits);
            break;
        }
        n=(n|31)+1;
    }
    return n<r->task_count?n:r->task_count;
}
static int array_task_wait_empty(const Task *t){
    return (t->status==TASK_SLEEP||t->status==TASK_EVENT)&&t->wait_without_arrays==t->status;
}
typedef struct {uint32_t owner; int count;} ArrayAliasCount;
static int array_unshared_handle(GscRuntime *r,uint32_t *id,const uint64_t *token,void *context) {
    ArrayAliasCount *alias=context;
    (void)r;(void)token;
    return *id!=alias->owner||++alias->count<=1;
}
/* Native 4603C0 copies a referenced container before indexed mutation.
 * Until that path is reconstructed, the new sparse lane must not silently use
 * the legacy shared-DAG mutation. Conservatively include all persistent and
 * suspended roots, excluding only the current lvalue's borrowed captures. */
static int array_sparse_unshared(GscRuntime *r,uint32_t owner,const ArrayLvalue *path) {
    ArrayAliasCount alias={owner,0};
    int n,f,k,j;Task *task;ResultsTask *s;
#define R233_ARRAY_REF(v) do{if((v)->kind==V_ARRAY&&(v)->array==owner&&++alias.count>1)return 0;}while(0)
    if(r->game_array_enabled)R233_ARRAY_REF(&r->game_array_root);
    for(n=0;n<r->state_field_capacity;n++)if(r->state_fields[n].used)R233_ARRAY_REF(&r->state_fields[n].value);
    for(n=0;n<r->array_entry_count;n++)R233_ARRAY_REF(&r->array_entries[n].value);
    for(n=0;n<r->task_count;n++) {
        task=task_at(r,n);if(task->status==TASK_DEAD)continue;
        R233_ARRAY_REF(&task->initial_self);
        for(k=0;k<task->event_filter_count;k++)R233_ARRAY_REF(&task->event_filters[k]);
        if(!array_task_handles(r,task,array_unshared_handle,&alias))return 0;
        s=task->results;if(!s)continue;
        for(k=0;k<s->node_count;k++) {
            ResultsNode *node=&s->nodes[k];R233_ARRAY_REF(&node->a);R233_ARRAY_REF(&node->b);R233_ARRAY_REF(&node->receiver);
            for(j=0;j<MAX_PARAMS;j++)R233_ARRAY_REF(&node->args[j]);
        }
        for(f=0;f<task->depth;f++)if(s->active[f]) {
            ResultsPending *p=&s->pending[f];
            R233_ARRAY_REF(&p->owner);R233_ARRAY_REF(&p->receiver);R233_ARRAY_REF(&p->value);R233_ARRAY_REF(&p->path.owner);
            if(&p->path!=path) {
                R233_ARRAY_REF(&p->current);R233_ARRAY_REF(&p->path.base);
                for(j=0;j<48;j++)R233_ARRAY_REF(&p->ancestors[j]);
            }
            for(j=0;j<MAX_PARAMS;j++)R233_ARRAY_REF(&p->args[j]);
        }
    }
#undef R233_ARRAY_REF
    if(!stack_wait_archive_handles(r,array_unshared_handle,&alias))return 0;
    return 1;
}
static int r238_array_reference_valid(const GscRuntime *r,uint32_t id,uint64_t token) {
    return array_value_valid(r,id) &&
        (r->game_array_enabled ? r->array_token && token==r->array_token : !token);
}
/* Both representations provide the mutable handle slot. Token validation
 * and marking precede remapping in precisely the same order for every root. */
static void array_collect_reference(GscRuntime *r,ArrayCollection *c,uint32_t *handle,const uint64_t *token) {
    uint32_t id=*handle;
    if(r->r238_array_value_cow_enabled&&!r238_array_reference_valid(r,id,*token)){c->failed=1;return;}
    if(!id||id>(uint32_t)r->array_count){c->failed=1;return;}
    if(c->remap){if(!c->map[id])c->failed=1;else *handle=c->map[id];return;}
    if(c->record){
        ArrayRootLog *log=c->record;
        if(log->count==ARRAY_ROOT_LOG_CAPACITY){log->count=-1;c->record=NULL;}
        else {
            log->slots[log->count].id=handle;
            log->slots[log->count++].token=token;
        }
    }
    if(!c->marked[id-1]){c->marked[id-1]=1;c->queue[c->count++]=id;}
}
static void array_collect_value(GscRuntime *r,ArrayCollection *c,Value *v) {
    if(v->kind==V_ARRAY)array_collect_reference(r,c,&v->array,&v->object_token);
}
static int array_collect_handle(GscRuntime *r,uint32_t *id,const uint64_t *token,void *context) {
    ArrayCollection *c=context;
    array_collect_reference(r,c,id,token);
    return !c->failed;
}
static void array_collect_roots(GscRuntime *r,ArrayCollection *c) {
    int n,f,k,j;Task *task;ResultsTask *s;
    if(r->game_array_enabled)array_collect_value(r,c,&r->game_array_root);
    /* Conservative metadata roots also retain fields of allocated structures.
     * Structure lifetime is independent; do not infer its retirement here. */
    /* A recording pass and its remap have a stable private directory.
     * Keep the reference COW walker on the original physical scan. */
    const int fast=c->record!=NULL||c->remap;
    const int indexed=fast&&state_fields_indexed(r);
    const int end=indexed?state_fields_scan_end(r):r->state_field_capacity;
    for(n=indexed?state_array_field_next(r,0,end):0;n<end;n=indexed?state_array_field_next(r,n+1,end):n+1){
        if(r->state_fields[n].used)array_collect_value(r,c,&r->state_fields[n].value);
    }
    for(n=fast?array_task_next(r,0):0;n<r->task_count;n=fast?array_task_next(r,n+1):n+1) {
        task=task_at(r,n);if(task->status==TASK_DEAD)continue;
        if(array_task_wait_empty(task))continue;
        array_collect_value(r,c,&task->initial_self);
        for(k=0;k<task->event_filter_count;k++)array_collect_value(r,c,&task->event_filters[k]);
        if(!array_task_handles(r,task,array_collect_handle,c))return;
        const unsigned groups=fast?array_wait_result_groups(task):WAIT_RESULT_ARRAYS;
        if(!groups)continue;
        s=task->results;if(!s)continue;
        if(groups&WAIT_NODE_ARRAYS){
            for(k=0;k<s->node_count;k++) {
                ResultsNode *node=&s->nodes[k];
                if(groups&WAIT_NODE_VALUES){
                    array_collect_value(r,c,&node->a);array_collect_value(r,c,&node->b);
                    array_collect_value(r,c,&node->receiver);
                }
                if(groups&WAIT_NODE_ARGS)
                    for(j=0;j<MAX_PARAMS;j++)array_collect_value(r,c,&node->args[j]);
            }
        }
        if(!(groups&WAIT_PENDING_ARRAYS))continue;
        for(f=0;f<task->depth;f++)if(s->active[f]) {
            ResultsPending *p=&s->pending[f];
            if(groups&WAIT_PENDING_VALUES){
                array_collect_value(r,c,&p->owner);array_collect_value(r,c,&p->receiver);
                array_collect_value(r,c,&p->current);array_collect_value(r,c,&p->value);
                array_collect_value(r,c,&p->path.owner);array_collect_value(r,c,&p->path.base);
            }
            if(groups&WAIT_PENDING_ARGS)
                for(j=0;j<MAX_PARAMS;j++)array_collect_value(r,c,&p->args[j]);
            if(groups&WAIT_PENDING_ANCESTORS)for(j=0;j<48;j++) {
                ResultsAncestor *ref=&p->ancestors[j];
                if(ref->kind==V_ARRAY)array_collect_reference(r,c,&ref->array,&ref->object_token);
            }
        }
    }
    /* Leave archive validation, including shape and owner, on both passes. */
    c->record=NULL;
    if(!stack_wait_archive_handles(r,array_collect_handle,c))c->failed=1;
}
/* Every active slot in an indexed arena must occur once, in increasing
 * order within its owner chain. Owner equality excludes a duplicate in
 * another chain. The final count excludes omissions. Verify those facts
 * while walking roots, without rebuilding a directory on every yield.
 * No host callback or allocator runs during this walk. */
static int array_collect_existing_graph(GscRuntime *r,ArrayCollection *c){
    int seen=0,k,start=c->count,owner;
    unsigned slot,last;
    const unsigned entries=(unsigned)r->array_entry_count;
    if(r->array_lookup_entries!=r->array_entry_count||
       r->array_lookup_owners!=r->array_count||c->record||c->remap)return 0;
    for(k=0;k<c->count;k++){
        owner=(int)c->queue[k];
        last=0;
        for(slot=r->array_lookup_head[owner-1];slot;slot=r->array_lookup_next[slot-1]){
            ArrayEntry *e;
            if(slot<=last||slot>entries)goto stale;
            e=r->array_entries+slot-1;
            if(e->owner!=owner)goto stale;
            last=slot;
            seen++;
            array_collect_value(r,c,&e->value);
            if(c->failed)goto stale;
        }
        if(last!=r->array_lookup_tail[owner-1])goto stale;
    }
    /* A sparse graph can hide entries that are not roots. Validate their
     * owner and order. The collector does not follow unreachable values. */
    if(c->count<r->array_count)for(owner=1;owner<=r->array_count;owner++){
        if(c->marked[owner-1])continue;
        last=0;
        for(slot=r->array_lookup_head[owner-1];slot;slot=r->array_lookup_next[slot-1]){
            if(slot<=last||slot>entries||r->array_entries[slot-1].owner!=owner)goto stale;
            last=slot;
            seen++;
        }
        if(last!=r->array_lookup_tail[owner-1])goto stale;
    }
    if(seen==r->array_entry_count)return 1;
stale:
    /* Only the appended suffix and its marks have been changed. Replay
     * from the physical store for stale links and invalid references. */
    while(c->count>start)c->marked[c->queue[--c->count]-1]=0;
    c->failed=0;
    return 0;
}
/* Link every physical member once in source order. The collector needs
 * the same per-owner chains as regular indexed lookup. Build a private
 * candidate and publish it only if the graph is valid and ALL containers
 * survive. This also repairs a missing or stale directory. Sparse remaps
 * still rebuild from the compacted arena. No incoming cache is trusted.
 * With no roots the commit gate retains the original owner diagnostic. */
#if defined(_MSC_VER)
__declspec(noinline)
#elif defined(__GNUC__)
__attribute__((noinline))
#endif
static void array_collect_mark_graph(GscRuntime *r,ArrayCollection *c){
    uint16_t head[GSC_ARRAY_CONTAINER_STORAGE],tail[GSC_ARRAY_CONTAINER_STORAGE];
    uint16_t next[GSC_ARRAY_ENTRY_CAPACITY],slot;
    int n,k,owner;
    if(c->failed||!c->count)return;
    const size_t active=(size_t)r->array_count*sizeof(head[0]);
    memset(head,0,active);memset(tail,0,active);
    for(n=r->array_entry_count-1;n>=0;n--){
        owner=r->array_entries[n].owner;
        if(owner<1||owner>r->array_count){c->failed=1;return;}
        slot=(uint16_t)(n+1);
        next[n]=head[owner-1];
        if(!next[n])tail[owner-1]=slot;
        head[owner-1]=slot;
    }
    for(k=0;k<c->count&&!c->failed;k++)
        for(slot=head[c->queue[k]-1];slot;slot=next[slot-1])
            array_collect_value(r,c,&r->array_entries[slot-1].value);
    if(!c->failed&&c->count==r->array_count){
        /* The mark queue holds each valid ID once. Every reachable
         * token and every owner has been validated before this write.
         * As in array_index_rebuild55, preserve the unused next suffix. */
        /* Publish only the validated prefix. Entries above this bound
         * are not part of the index, even if a later array_new grows
         * the arena. The first append prepares any newly visible slots. */
        memcpy(r->array_lookup_head,head,active);
        memcpy(r->array_lookup_tail,tail,active);
        r->array_lookup_owners=r->array_count;
        memcpy(r->array_lookup_next,next,(size_t)r->array_entry_count*sizeof(next[0]));
        r->array_lookup_entries=r->array_entry_count;
    }
}
static int array_collect_selected(GscRuntime *r,Task *root,const int *hook_budget) {
    ArrayCollection c;ArrayRootLog log;int n,live=0,entries=0,old_arrays,old_entries;
    if(!(r->program->grenade_items_selected||r->program->carbine_items_selected||r->r238_array_value_cow_enabled)||!r->arrays_enabled)return 1;
    /* A larger query must not postpone collection of ordinary arrays. */
    if(r->array_count<GSC_ARRAY_CONTAINER_CAPACITY/2&&r->array_entry_count<GSC_ARRAY_WORKING_ENTRIES/2)return 1;
    const int child=root&&root==r->array_dispatch_child;
    if(hook_budget){
        /* The bootstrap dispatcher still owns the sequence. Its previous
         * root has returned, dropped its results and pin, and completed
         * the host callback. Do not clear the sequence lock for a sweep. */
        if(root||!r->r238_array_value_cow_enabled||!r->started||!r->bootstrap_started||
           !r->advancing||!r->entity_sequence_busy||r->executing_task||r->array_dispatch_root||
           r->execution_budget!=hook_budget||!r->resources_closed||r->precache_item_initial_window||
           r->r243_thread_start_depth||r->entity_inheritance_busy||r->error[0]||
           r->placed_cohort||gsc_active_threads(r))return 1;
    }else if(root){
        if(root!=r->executing_task||!r->advancing||!r->execution_budget||
           root->initial_thread_result||r->entity_inheritance_busy)return 1;
        if(child){
            Task *parent=r->array_dispatch_root;
            if(!parent||parent==root||parent->status!=TASK_READY||parent->context_retired||
               parent->initial_thread_result||r->r243_thread_start_depth!=1||
               parent->host_entry_pins!=1||root->host_entry_pins!=1)return 1;
        }else if(root!=r->array_dispatch_root||r->r243_thread_start_depth)return 1;
    }else if(r->advancing || r->executing_task || r->execution_budget)return 1;
    if(r->entity_entry_depth||
       (!hook_budget&&r->entity_sequence_busy)||r->entity_prepare_busy||r->entity_certificate_busy||
       r->entity_field_busy||r->entity_method_busy||r->hud_elements_busy)return 1;
    for(n=0;n<r->task_count;n++){
        Task *t=task_at(r,n);
        if(t->host_entry_pins&&(!child||(t!=root&&t!=r->array_dispatch_root)))return 1;
    }
    if(r->array_count<0||r->array_count>array_container_limit(r)||
       r->array_entry_count<0||r->array_entry_count>GSC_ARRAY_ENTRY_CAPACITY)
        return rfail(r,0,"selected array collector arena invalid");
    /* The queue is append-only. A read of queue[k] is bounded by the
     * number of marked IDs and map is never consulted while marking.
     * Reserve its initialization for an actual remap. */
    memset(c.marked,0,(size_t)r->array_count);
    c.count=c.failed=c.remap=0;log.count=0;c.record=&log;
    array_collect_roots(r,&c);c.record=NULL;
    if(!c.failed&&c.count&&!array_collect_existing_graph(r,&c))array_collect_mark_graph(r,&c);
    if(c.failed)return rfail(r,0,"selected array collector root invalid");
    /* A nonempty root walk checked every owner, including those of
     * unreachable entries, without crossing a callback or allocation.
     * With all IDs marked, the physical directory is already current. */
    if(c.count==r->array_count&&c.count)return 1;
    if(!c.count){
        for(n=0;n<r->array_entry_count;n++)if(r->array_entries[n].owner<1||r->array_entries[n].owner>r->array_count)
            return rfail(r,0,"selected array collector entry owner invalid");
    }
    c.map[0]=0;
    for(n=1;n<=r->array_count;n++)c.map[n]=c.marked[n-1]?(uint32_t)++live:0;
    old_arrays=r->array_count;old_entries=r->array_entry_count;c.remap=1;
    if(live&&c.map[live]!=(uint32_t)live){
        if(log.count<0)array_collect_roots(r,&c);
        else {
            /* No host call, allocation or root change since marking.
             * Replay every occurrence in order, rechecking ID and token. */
            for(n=0;n<log.count;n++)
                array_collect_reference(r,&c,log.slots[n].id,log.slots[n].token);
            if(!stack_wait_archive_handles(r,array_collect_handle,&c))c.failed=1;
        }
    }
    for(n=0;n<old_entries;n++) {
        /* Survivors move only toward lower slots. Keep an existing
         * prefix in place, but still remap every owner and live value. */
        ArrayEntry *source=r->array_entries+n,*dest;
        int owner=(int)c.map[source->owner];
        if(!owner)continue;
        dest=r->array_entries+entries++;
        if(dest!=source)*dest=*source;
        if(dest->owner!=owner)dest->owner=owner;
        array_collect_value(r,&c,&dest->value);
    }
    for(n=1;n<=old_arrays;n++)if(c.map[n])r->arrays[c.map[n]-1]=r->arrays[n-1];
    memset(r->arrays+live,0,(size_t)(old_arrays-live)*sizeof(r->arrays[0]));
    memset(r->array_entries+entries,0,(size_t)(old_entries-entries)*sizeof(r->array_entries[0]));
    r->array_count=live;r->array_entry_count=entries;array_index_rebuild55(r);
    return 1;
}

static int array_collect_at_boundary(GscRuntime *r,Task *root) {
    return array_collect_selected(r,root,NULL);
}
static int array_collect_safe_point(GscRuntime *r) {
    return array_collect_at_boundary(r,NULL);
}
