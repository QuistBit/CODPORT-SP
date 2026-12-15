/* VM-local predicates. This is never compiled into GAME. */
#include "gsc_fixture.c"
#include <assert.h>
void compare_cells(void){
    static GscProgram p;
    static GscRuntime r;
    Task*t=r.tasks;
    int budget=99,checks=0;
    assert(!gsc_program_select_configured_precache_interval(&p));
    p.r243_thread_start_selected=1;
    assert(!gsc_program_select_configured_precache_interval(&p));
    p.precache_string_syntax=1;
    assert(gsc_program_select_configured_precache_interval(&p));
    assert(!gsc_program_select_configured_precache_interval(&p));
    r.program=&p;p.linked=p.precache_string_mode=1;
    assert(!gsc_runtime_select_configured_precache_interval(&r));
    r.r243_thread_start_enabled=r.r237_frame_buckets_enabled=r.lifetime_enabled=1;
    r.results_enabled=r.state_enabled=r.precache_string_enabled=1;
    assert(gsc_runtime_select_configured_precache_interval(&r));
    assert(!gsc_runtime_select_configured_precache_interval(&r));
    r.started=1;r.array_token=17;r.lifetime_tasks[0]=t;r.lifetime_tasks[1]=t+1;
    r.task_count=2;r.next_serial=2;
    for(int k=0;k<2;k++){
        t[k].serial=k;t[k].status=TASK_READY;t[k].depth=1;t[k].map_certificate.receipt=77;
    }
    assert(configured_precache_arm(&r,t));
    assert(!gsc_runtime_precache_string_startup(&r,0));
    r.advancing=1;r.execution_budget=&budget;r.executing_task=t;
    configured_precache_dispatch_begin(&r,t);
    assert(gsc_runtime_precache_string_startup(&r,0));
    unsigned joined=configured_precache_child_begin(&r,t,t+1);
    assert(joined==2);r.executing_task=t+1;
    assert(gsc_runtime_precache_string_startup(&r,0));
#define BLOCK(chg,reset) do { chg;assert(!gsc_runtime_precache_string_startup(&r,0)); \
    reset;assert(gsc_runtime_precache_string_startup(&r,0));checks++; } while(0)
    BLOCK(t->serial=2,t->serial=0);
    BLOCK(t[1].serial=0,t[1].serial=1);
    BLOCK(t->context_retired=1,t->context_retired=0);
    BLOCK(t[1].depth=0,t[1].depth=1);
    BLOCK(t[1].map_certificate.receipt++,t[1].map_certificate.receipt--);
    BLOCK(t->map_certificate.receipt++,t->map_certificate.receipt--);
    BLOCK(r.configured_precache_checking=1,r.configured_precache_checking=0);
    BLOCK(r.execution_budget=NULL,r.execution_budget=&budget);
    BLOCK(r.executing_task=t,r.executing_task=t+1);
    BLOCK(r.configured_precache_time_root++,r.configured_precache_time_root--);
    BLOCK(r.array_token++,r.array_token--);
    BLOCK(r.now_ms++,r.now_ms--);
    BLOCK(r.task_count=1,r.task_count=2);
    BLOCK(p.entry_fn++,p.entry_fn--);
    BLOCK(r.entity_certificate_busy=1,r.entity_certificate_busy=0);
    BLOCK(r.entity_prepare_busy=1,r.entity_prepare_busy=0);
#undef BLOCK
    precache_string_wait_boundary(&r,t+1);t[1].status=TASK_SLEEP;
    configured_precache_child_end(&r,t+1,joined);
    r.executing_task=t;configured_precache_unwind(&r);
    assert(gsc_runtime_precache_string_startup(&r,0));
    precache_string_wait_boundary(&r,t);
    configured_precache_dispatch_begin(&r,t);
    assert(!gsc_runtime_precache_string_startup(&r,0));
    printf("guards %d phase %d depth %u\n",checks,r.configured_precache_phase,r.configured_precache_depth);
}
