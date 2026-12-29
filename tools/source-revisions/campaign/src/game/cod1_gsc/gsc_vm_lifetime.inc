/* R106 task storage policy. Legacy modes keep 32 monotonic slots.
 * Lifetime mode starts with 128 lazy slots. Authenticated map starts
 * can grow the directory. Tasks, frames and continuations stay in place.
 * Physical slot order is unrelated to scheduling. Serial is birth order.
 * These storage choices do not imply a limit in the original VM. */
static Task *task_at(const GscRuntime *r,int n) {
    if(!r->lifetime_enabled)return (Task *)&r->tasks[n];
    if(n<GSC_LIFETIME_TASK_CAPACITY)return r->lifetime_tasks[n];
    return r->extra_tasks[n-GSC_LIFETIME_TASK_CAPACITY];
}
/* Only waiters with no array anywhere can be absent from the root walk.
 * Invalidate before any writer, including a foreign local store. A dead
 * waiter is still safe to omit until task_acquire clears its physical bit.
 * Unindexed tasks never set a bit, including tasks past NOTIFY_SLOTS. */
static void array_task_dirty(GscRuntime *r,Task *t){
    unsigned n;
    t->wait_result_arrays=0;
    if(!t->wait_without_arrays)return;
    n=(unsigned)t->notify_slot-1u;
    if(n<NOTIFY_SLOTS)r->array_empty_wait[n>>5]&=~((uint32_t)1<<(n&31));
    t->wait_without_arrays=0;
}
static void array_task_ready(GscRuntime *r,Task *t){
    array_task_dirty(r,t);
    t->status=TASK_READY;
}
/* The interpreter normally stores only to the executing task. Cover an
 * array written to another frame before its next root walk as well. The
 * event payload writer invalidates its known destination directly. */
static void array_task_store(GscRuntime *r,const Frame *f){
    Task *t;int n;
    if(!r||r->native_readonly_scan!=1)return;
    t=r->executing_task;
    if(t&&(uintptr_t)f-(uintptr_t)t->frames<sizeof(t->frames)){
        array_task_dirty(r,t);return;
    }
    for(n=0;n<r->task_count;n++){
        t=task_at(r,n);
        if((t->wait_without_arrays||t->wait_result_arrays)&&(uintptr_t)f-(uintptr_t)t->frames<sizeof(t->frames)){
            array_task_dirty(r,t);return;
        }
    }
}
/* Compare pointer values only: never dereference a borrowed Task until
 * membership is established. Stable directories, no persistent index. */
static int task_member(const GscRuntime *r,const Task *task) {
    int n, count=r->task_count;
    if(!r->lifetime_enabled) {
        for(n=0;n<count;n++)if(&r->tasks[n]==task)return 1;
    } else {
        int embedded=count<GSC_LIFETIME_TASK_CAPACITY?count:GSC_LIFETIME_TASK_CAPACITY;
        for(n=0;n<embedded;n++)if(r->lifetime_tasks[n]==task)return 1;
        for(n=0;n<count-embedded;n++)if(r->extra_tasks[n]==task)return 1;
    }
    return 0;
}
static void task_results_clear(Task *task) {
    task->wait_without_arrays=task->wait_result_arrays=0;
    task_frames_clear(task);
    if(task->results)GSC_RUNTIME_FREE(task->results);
    task->results=NULL;
#if RESULTS_WAIT_CALL
    /* Cancellation can retire the event while the execution workspace
     * is already in use by another task. Only the Task owns this data. */
    if(task->waiting_call.serial)memset(&task->waiting_call,0,sizeof(task->waiting_call));
#endif
    if (task->stack) stack_task_free(task);
}
/* Grow only the directory. Tasks, frames and controller ownership stay
 * at stable addresses. The legacy lifetime selection retains its ceiling. */
static int task_reserve_next(GscRuntime *r,int line){
    int count=r->extra_capacity;
    Task **directory;size_t bytes;
    if(r->task_count<task_directory_limit(r))return 1;
    if(!task_directory_can_grow(r))return rfail(r,line,"task limit");
    if(count>(INT_MAX-GSC_LIFETIME_TASK_CAPACITY)/2)return rfail(r,line,"task directory overflow");
    count=count?count*2:GSC_LIFETIME_TASK_CAPACITY;
    bytes=task_directory_bytes(count);
    if(!bytes)return rfail(r,line,"task directory overflow");
    directory=GSC_RUNTIME_CALLOC(1,bytes);
    if(!directory)return rfail(r,line,"task directory allocation failed");
    if(r->extra_capacity)memcpy(directory,r->extra_tasks,(size_t)r->extra_capacity*sizeof(*directory));
    if(r->retire_first)
        memcpy(directory+count,task_retirement_bits(r),task_retirement_bytes(r->extra_capacity));
    GSC_RUNTIME_FREE(r->extra_tasks);r->extra_tasks=directory;r->extra_capacity=count;
    return 1;
}
static void results_reset_suspension(ResultsTask *,size_t,size_t);
static void *results_reclaim_prefix(const GscRuntime *,const Task *,size_t *,size_t *);
/* A sleeping task may be cancelled before its turn. The queue visits
 * READY/SLEEP only. Its journal records a physical slot and birth key,
 * never a ResultsTask pointer. Check even the obsolete key against the
 * active root before accepting storage from the selected DEAD slot. */
static int task_cancelled_queue_key(const GscRuntime *r,const Task *task) {
    int bucket;
    if(task->r237_enqueued!=1||!task->r237_insertion||
       !task->serial||task->serial>=r->next_serial||
       task==r->executing_task||task->host_entry_pins||
       task->retained_owner_refs||task->retained_archive_refs||
       !task->r243_time_root_incarnation||
       !r237_owner_current(r,task->r243_time_root_incarnation)||
       task->r237_insertion>=r237_insertion_next(r))return 0;
    bucket=r237_bucket(r);
    return bucket>=0&&task->wake_ms>=bucket&&task->wake_ms<=INT32_C(0xffffff);
}
static Task *task_acquire(GscRuntime *r,int line) {
    Task *task=NULL;int n=0;
    ResultsTask *cancelled=NULL;
    if(!r->lifetime_enabled) {
        if(r->task_count>=MAX_THREADS) {rfail(r,line,"task limit");return NULL;}
        task=&r->tasks[r->task_count++];
    } else {
        /* Reserve serial UINT64_MAX as the deterministic exhaustion sentinel.
         * Never wrap to an earlier birth order, including after a slot dies. */
        if(r->next_serial==UINT64_MAX) {rfail(r,line,"task serial exhausted");return NULL;}
        /* Both directories contain stable task pointers. Scan each contiguous
         * range directly, retaining the lowest eligible physical slot. No
         * persistent free list: callbacks may change pins and both retained owner classes. */
        {
            int embedded_count=r->task_count<GSC_LIFETIME_TASK_CAPACITY?r->task_count:GSC_LIFETIME_TASK_CAPACITY;
            for(n=0;n<embedded_count;n++) {
                Task *candidate=r->lifetime_tasks[n];
                if(candidate->status==TASK_DEAD&&candidate!=r->executing_task&&!candidate->host_entry_pins&&!candidate->retained_owner_refs&&!candidate->retained_archive_refs) {
                    task=candidate;break;
                }
            }
            if(!task)for(n=0;n<r->task_count-embedded_count;n++) {
                Task *candidate=r->extra_tasks[n];
                if(candidate->status==TASK_DEAD&&candidate!=r->executing_task&&!candidate->host_entry_pins&&!candidate->retained_owner_refs&&!candidate->retained_archive_refs) {
                    task=candidate;n+=embedded_count;break;
                }
            }
        }
        if(!task) {
            if(!task_reserve_next(r,line))return NULL;
            n=r->task_count;
            task=GSC_RUNTIME_CALLOC(1,sizeof(*task));
            if(!task) {rfail(r,line,"task allocation failed");return NULL;}
            if(r->task_count<GSC_LIFETIME_TASK_CAPACITY)r->lifetime_tasks[r->task_count]=task;
            else r->extra_tasks[r->task_count-GSC_LIFETIME_TASK_CAPACITY]=task;
            controller_owners_extend(&r->task_owners,task,sizeof(*task));
            if(r->task_owners.tracked==r->task_count)++r->task_owners.tracked;
            ++r->task_count;
        }
        /* Clear ResultsTask first, then every owner/payload/frame/self/flow
         * field. DEAD task memory cannot deliver a prior wait into a new birth. */
        /* At physical reuse even a cancelled continuation may be discarded.
         * The selection above excludes live, executing, pinned and retained
         * tasks. An interrupted or unverified run needs the full reset. */
        if(task->results && !r->results_pool.count && r->expand_map_tasks && !r->error[0] &&
           task->status==TASK_DEAD && !task->stack && !task->wait_archive &&
           !task->initial_thread_result && !task->delivery_next &&
           task!=r->array_dispatch_root && task!=r->map_model_start_root) {
            ResultsTask *released=task->results;
            size_t head,tail;
            int queued=task->r237_enqueued;
            int detached=queued&&task_cancelled_queue_key(r,task);
            void *pending=(!queued||detached)?results_reclaim_prefix(r,task,&head,&tail):NULL;
            /* An unproven queue or suspension keeps the original free.
             * Nonqueued slots retain their ordinary full reset fallback. */
            if(!queued||pending){
                task->results=NULL;
                if(pending){
                    results_reset_suspension(released,head,tail);
                }else{
                    memset(released,0,results_task_bytes());
                }
                if(queued)cancelled=released;
                else results_push_empty(r,released);
            }
        }
        task_retirement_reuse(r,(unsigned)n);
        task_results_clear(task);
    }
    r54_dirty_mark_task(r,task);
    memset(task,0,sizeof(*task));
    task->directory_slot=r->lifetime_enabled?(unsigned)n+1u:(unsigned)r->task_count;
    /* Publish only after the old frames, queue metadata and serial are gone.
     * No script, provider or queue dispatch intervenes. */
    if(cancelled)results_push_empty(r,cancelled);
    if(r->lifetime_enabled&&r->expand_map_tasks&&n<NOTIFY_SLOTS) {
        unsigned i;
        /* Reuse is possible only for an unpinned dead slot. */
        r->array_empty_wait[n>>5]&=~((uint32_t)1<<(n&31));
        task->notify_slot=(uint16_t)(n+1);
        for(i=0;i<NOTIFY_GROUPS;i++)r->notify_sources[i][n/32]&=~(1u<<(n%32));
    }
    if(r->frame_cadence_enabled){task->wake_ms=r->executing_task?r->cadence_drain_ms:r->now_ms;
        if(r->executing_task)task->cadence_event_resume=r->executing_task->cadence_event_resume;}
    return task;
}
