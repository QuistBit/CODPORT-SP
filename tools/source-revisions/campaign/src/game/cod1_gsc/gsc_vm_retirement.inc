/* Physical slots have stable identities even when a map expands its directory.
 * The queue and the reclamation set are independent. In particular a cancelled
 * sleeper keeps its queue key until the previous birth has actually gone away.
 *
 * One bit per physical slot belongs to the directory. Keep the initial set
 * inline. A larger set follows the array of Task pointers in the same private
 * allocation. Growth copies both sections before replacing the old directory.
 * There is no separate allocation or new failure at cancellation time. */
static size_t task_retirement_bytes(int extra) {
    return (((size_t)GSC_LIFETIME_TASK_CAPACITY+(size_t)extra+31u)/32u)*sizeof(uint32_t);
}
static size_t task_directory_bytes(int extra) {
    size_t bits=task_retirement_bytes(extra);
    if((size_t)extra>(SIZE_MAX-bits)/sizeof(Task *))return 0;
    return (size_t)extra*sizeof(Task *)+bits;
}
static uint32_t *task_retirement_bits(GscRuntime *r) {
    return r->extra_capacity?(uint32_t *)(r->extra_tasks+r->extra_capacity):r->retire_inline;
}
static void task_retirement_mark(GscRuntime *r,Task *t) {
    unsigned n,word;
    if(!r->endon_enabled)return;
    n=t->directory_slot-1u;
    if(n>=(unsigned)r->task_count||task_at(r,(int)n)!=t){
        /* An unindexed owner cannot authorize a different slot. Recover
         * membership from the actual directory at a safe boundary. */
        r->retire_rescan=1;
        return;
    }
    word=n>>5;
    task_retirement_bits(r)[word]|=(uint32_t)1<<(n&31u);
    if(!r->retire_first||word+1u<r->retire_first)r->retire_first=word+1u;
    if(word+1u>r->retire_end)r->retire_end=word+1u;
}
static void task_retirement_reuse(GscRuntime *r,unsigned n) {
    /* Called only on an unpinned reusable slot. Invalidate the previous
     * birth before making any part of the next task visible. A stale
     * bound can cost one empty word check, never a visit to a new task. */
    if(r->retire_first)
        task_retirement_bits(r)[n>>5]&=~((uint32_t)1<<(n&31u));
}
