#include <stdlib.h>
static int fail_after,attempts,watched_frees;
static void *watched;
static void *archive_alloc(size_t n,size_t bytes){
    ++attempts;if(fail_after&&!--fail_after)return NULL;return calloc(n,bytes);
}
static void archive_free(void *p){if(p&&p==watched){watched_frees++;watched=NULL;}free(p);}
#define GSC_RUNTIME_CALLOC archive_alloc
#define GSC_RUNTIME_FREE archive_free
#include "gsc_fixture.c"
/* Reuse the existing production VM test's real public factories/hosts. */
#include "archive_trial.inc"
#define CHECK(x) do{if(!(x)){fprintf(stderr,"archive line %d: %s\n",__LINE__,#x);exit(1);}}while(0)
static const char script[]=
 "main(){level endon(\"stop\");report(7+outer(\"payload\",\"payload\"));}"
 "outer(a,b){return leaf(a,b)==\"payload\";}"
 "leaf(a,b){wait .05;if(a==b)return a;return \"bad\";}";
static Task *sleeping(Trial *t){
    Task *task;archive_trial_prepare(t,script,1);CHECK(gsc_start(t->vm));
    CHECK(!t->count && gsc_active_threads(t->vm)==1);
    task=task_at(t->vm,0);CHECK(task->serial==0&&task->status==TASK_SLEEP&&task->depth==3&&task->stack&&task->stack->count>0);
    return task;
}
static void natural_restore(void){
    Trial trial;Task *t=sleeping(&trial);GscRuntime *r=trial.vm;
    StackWaitArchiveHandle h={0},stale;StackTask *before=t->stack;Value unsupported={0};
    int count=t->stack->count,prior_attempts;unsigned pin=t->retained_archive_refs;
    uint64_t serial=t->serial,allocation=t->frames[1].allocation;
    StackWaitArchiveHandle sentinel;memset(&sentinel,0xa7,sizeof(sentinel));h=sentinel;
    fail_after=1;CHECK(!stack_wait_archive_capture(r,t,&h)&&!memcmp(&h,&sentinel,sizeof(h)));
    CHECK(!r->stack_wait_archives&&t->retained_archive_refs==pin&&t->stack==before);
    fail_after=0;
    if(!stack_wait_archive_capture(r,t,&h)){
        fprintf(stderr,"capture quiet=%d task=%d separate=%d open=%d results=%p error=%s count=%d\n",stack_wait_archive_quiet(r),stack_wait_archive_task(r,t),gsc_runtime_storage_separate(r,&h,sizeof(h)),r->r237_frame_open,(void*)t->results,r->error,t->stack->count);
        for(int n=0;n<t->depth;n++)fprintf(stderr,"frame %d fn=%d alloc=%llu compact=%p pc=%d bounds=%d..%d base=%d\n",n,t->frames[n].fn,(unsigned long long)t->frames[n].allocation,(void*)t->frames[n].compact,t->stack->frames[n].pc,r->stack_program.entry[t->frames[n].fn],r->stack_program.entry[t->frames[n].fn+1],t->stack->frames[n].base);
        exit(1);
    }stale=h;
    CHECK(h.owner&&h.identity&&t->retained_archive_refs==pin+1&&h.owner->depth==3);
    CHECK(!gsc_runtime_storage_separate(r,h.owner,h.owner->bytes));
    CHECK(!gsc_runtime_storage_separate(r,stack_archive_values(h.owner),(size_t)h.owner->count*sizeof(StackValue)));
    CHECK(stack_archive_shape(h.owner)&&!((uintptr_t)h.owner->frames%_Alignof(StackArchiveFrame))&&!((uintptr_t)stack_archive_values(h.owner)%_Alignof(StackValue)));
    size_t actual=h.owner->bytes,calculated=0;CHECK(stack_archive_bytes(3,count,&calculated)&&calculated==actual);
    CHECK(!stack_archive_bytes(0,count,&calculated)&&!stack_archive_bytes(MAX_FRAMES+1,count,&calculated)&&!stack_archive_bytes(3,-1,&calculated)&&!stack_archive_bytes(3,INT_MAX,&calculated));
    for(int bad=0;bad<5;bad++){int depth=h.owner->depth,cells=h.owner->count,held=h.owner->held;
      switch(bad){case 0:h.owner->bytes++;break;case 1:h.owner->depth=0;break;case 2:h.owner->depth=MAX_FRAMES+1;break;case 3:h.owner->count=-1;break;case 4:h.owner->held++;break;}
      CHECK(!stack_archive_shape(h.owner)&&!stack_archive_owners_current(r,h.owner)&&!stack_wait_archive_restore(r,h)&&t->stack==before);
      h.owner->bytes=actual;h.owner->depth=depth;h.owner->count=cells;h.owner->held=held;CHECK(stack_archive_shape(h.owner));
    }

    CHECK(!stack_wait_archive_capture(r,t,(StackWaitArchiveHandle*)t));
    CHECK(array_new(r,1,&unsupported)&&stack_push(r,t->stack,&unsupported,1));
    prior_attempts=attempts;CHECK(!stack_wait_archive_capture(r,t,&sentinel)&&attempts==prior_attempts);
    stack_truncate(t->stack,count);CHECK(t->retained_archive_refs==pin+1);
    r->entity_prepare_busy=1;CHECK(!stack_wait_archive_restore(r,h));r->entity_prepare_busy=0;
    t->serial++;CHECK(!stack_wait_archive_restore(r,h));t->serial=serial;
    t->frames[1].allocation++;CHECK(!stack_wait_archive_restore(r,h));t->frames[1].allocation=allocation;
    r->now_ms++;CHECK(!stack_wait_archive_restore(r,h));r->now_ms--;
    t->r237_insertion++;CHECK(!stack_wait_archive_restore(r,h));t->r237_insertion--;
    for(int n=1;n<=2;n++){
        fail_after=n;CHECK(!stack_wait_archive_restore(r,h));fail_after=0;
        CHECK(t->stack==before&&r->stack_wait_archives==h.owner&&t->retained_archive_refs==pin+1);
    }
    /* Owned archive remains after execution storage is actually retired. */
    stack_task_free(t);CHECK(!t->stack);watched=h.owner;watched_frees=0;
    CHECK(stack_wait_archive_restore(r,h)&&!r->stack_wait_archives);
    CHECK(t->retained_archive_refs==pin&&t->stack&&watched_frees==1);
    CHECK(!stack_wait_archive_restore(r,stale)&&!stack_wait_archive_free(r,stale));
    archive_trial_frame(&trial,51);archive_trial_expect(&trial,0,8);
    CHECK(trial.count==1);archive_trial_finish(&trial);
}
static void cancelled_and_teardown(void){
    Trial trial;Task *t=sleeping(&trial),*other,*reused;StackWaitArchiveHandle h={0};
    CHECK(stack_wait_archive_capture(trial.vm,t,&h));
    CHECK(gsc_notify(trial.vm,"stop") && t->status==TASK_DEAD);
    CHECK(!stack_wait_archive_restore(trial.vm,h));CHECK(t->depth==0&&h.owner->depth==3&&stack_archive_shape(h.owner)&&stack_wait_archive_handles(trial.vm,NULL,NULL));
    other=task_acquire(trial.vm,0);CHECK(other&&other!=t);other->status=TASK_DEAD;
    CHECK(stack_wait_archive_free(trial.vm,h)&&!trial.vm->stack_wait_archives);
    reused=task_acquire(trial.vm,0);CHECK(reused==t);reused->status=TASK_DEAD;
    gsc_runtime_free(trial.vm);gsc_program_free(trial.program);
    t=sleeping(&trial);CHECK(stack_wait_archive_capture(trial.vm,t,&h));watched=h.owner;watched_frees=0;
    gsc_runtime_free(trial.vm);CHECK(watched_frees==1);gsc_program_free(trial.program);
}
int main(void){
    natural_restore();cancelled_and_teardown();
    printf("PASS stack_archive nested_frames=3 live_operands=owned natural_wait_resume=8 capture_OOM=atomic restore_OOM=2_atomic stale_task_frame_handle=refused clock_queue_rewind=refused opaque_operand=preallocation_refused privacy=PASS endon_cancel=refused_restore slot_reuse=pinned_then_released runtime_teardown=owned queue_deadline_unchanged=1\n");
    return 0;
}
