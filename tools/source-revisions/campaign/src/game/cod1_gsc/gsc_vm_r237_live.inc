/* A single mutation barrier covers offer/reoffer, take, cancellation and
 * physical reuse. No callers may publish a READY/SLEEP row or change its
 * key outside those transitions. New births are included by R54D_Begin
 * even if their directory_slot has not been initialized yet. The bytewise
 * reset on reuse happens after this barrier. A cancelled row retains its
 * old key for task_cancelled_queue_key until the slot is actually reused. */
static void r54_dirty_mark_task(GscRuntime *r,const Task *t){
    R54Dirty *d=&r->live_queue.changes;
    size_t slot;
    if(r->r54_dirty_scope)r54_dirty_observe_task(r,t);
    if(d->state!=R54D_READY)return;
    if(!t||r->task_count<0)goto invalid;
    if(!t->directory_slot){
        /* task_acquire marks a newly appended slot before the first reset. */
        if((size_t)r->task_count>d->slots&&task_at(r,r->task_count-1)==t)return;
        goto invalid;
    }
    slot=(size_t)t->directory_slot-1;
    if(slot>=(size_t)r->task_count||task_at(r,(int)slot)!=t)goto invalid;
    /* A larger directory is legal. The selector always scans its tail. */
    if(slot<NOTIFY_SLOTS)(void)R54D_Mark(d,slot);
    return;
invalid:
    R54D_Invalidate(d);
}

static void r237_queue_take(GscRuntime *r,Task *chosen){
    r54_dirty_mark_task(r,chosen);
    chosen->r237_enqueued=0;
    chosen->r237_insertion=0;
    chosen->r243_time_root_incarnation=0;
}

/* Validate all new identities on a full seed or a batch of insertions.
 * Unchanged keys were already unique. New keys are at least the previous
 * high-water mark, so cannot duplicate an untouched queue entry. The table
 * is temporary, bounded and at most half full. No external allocation. */
static int r237_fresh_unique(const R54Dirty *d,uint64_t floor){
    uint16_t entries[2*NOTIFY_SLOTS]={0};
    size_t i,pos,h;
    for(i=0;i<d->count;i++){
        uint64_t key;
        pos=d->queue.position[d->dirty[i]];
        if(!pos)continue;
        key=d->queue.heap[pos-1].insertion;
        if(key<floor)continue;
        h=(size_t)(key%(2*NOTIFY_SLOTS));
        while(entries[h]){
            if(d->queue.heap[entries[h]-1].insertion==key)return 0;
            h=(h+1)%(2*NOTIFY_SLOTS);
        }
        entries[h]=(uint16_t)pos;
    }
    return 1;
}

/* Revalidate the physical queue root at the caller before each choice.
 * No borrowed view crosses dispatch. Only changed and newly appended slots
 * are fed after a complete seed. On any uncertainty the original linear
 * selector still owns the precise error, tie handling and dispatch order. */
static int r237_live_choice(GscRuntime *r,uint64_t stamp,uint64_t issued,int bucket,
                            Task **chosen,int *next,int *visits){
    R237LiveQueue *q=&r->live_queue;
    R54Dirty *d=&q->changes;
    R54QEntry head;
    uint64_t floor;
    size_t slot,pos;
    unsigned fresh=0;
    if(!stamp||!issued||!r->lifetime_enabled||!r->expand_map_tasks||
       r->frame_cadence_enabled||!r->r237_frame_buckets_enabled||
       r->task_count<0||r->r54_dirty_scope)goto fallback;
    if(d->queue.heap!=q->heap||d->queue.position!=q->positions||
       d->dirty!=q->dirty||d->marked!=q->marked||d->queue.capacity!=NOTIFY_SLOTS){
        if(!R54D_Init(d,q->heap,q->positions,q->dirty,q->marked,NOTIFY_SLOTS))goto fallback;
    }
    if(!R54D_Begin(d,stamp,bucket,r->task_count>NOTIFY_SLOTS?NOTIFY_SLOTS:(size_t)r->task_count))goto fallback;
    floor=d->full?1:q->next;
    if(!floor||issued<floor)goto fallback;
    while(R54D_Next(d,&slot)){
        const Task *t=task_at(r,(int)slot);
        int pending;
        ++*visits;
        if(!t||t->directory_slot!=slot+1)goto fallback;
        pending=t->status==TASK_READY||t->status==TASK_SLEEP;
        if(pending){
            if(t->r237_insertion>=issued)goto fallback;
            if(t->r237_insertion<floor){
                R54QEntry row={slot,t->serial,t->r237_insertion,t->wake_ms};
                pos=d->queue.position[slot];
                if(!pos||pos>d->queue.count||!R54Q_Equal(d->queue.heap[pos-1],row))goto fallback;
            }else ++fresh;
        }
        if(!R54D_Row(d,slot,pending,t->r237_enqueued,t->r243_time_root_incarnation,
                     t->serial,t->r237_insertion,t->wake_ms))goto fallback;
    }
    if(fresh>1&&!r237_fresh_unique(d,floor))goto fallback;
    if(!R54D_End(d))goto fallback;
    q->next=issued;
    if(R54Q_Peek(&d->queue,stamp,&head)){
        Task *t;
        if(head.slot>=d->slots)goto fallback;
        t=task_at(r,(int)head.slot);
        ++*visits;
        if(!t||t->directory_slot!=head.slot+1||
           (t->status!=TASK_READY&&t->status!=TASK_SLEEP)||
           !R54D_VerifyRow(d,head.slot,1,t->r237_enqueued,t->r243_time_root_incarnation,
                           t->serial,t->r237_insertion,t->wake_ms))goto fallback;
        if(head.deadline==bucket)*chosen=t;
        else *next=head.deadline;
    }
    return 1;
fallback:
    R54D_Invalidate(d);
    return 0;
}
