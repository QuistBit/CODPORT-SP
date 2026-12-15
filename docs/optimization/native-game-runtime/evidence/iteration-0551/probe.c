/* Test-only selector and storage checks. */
#include "gsc_fixture.c"
#include <assert.h>
void compare_cells(void){
    static GscProgram p;
    static GscRuntime r;
    static R238ArrayStage s;
    Task*t=r.tasks;
    int budget=99,checks=0;
    uint32_t child=0;
    r.program=&p;
    for(int bits=0;bits<4;bits++){
        r.r238_array_value_cow_enabled=!!(bits&1);r.r243_thread_start_enabled=!!(bits&2);
        assert(array_container_scan_threshold(&r)==(bits==3?128:192));
    }
    assert(GSC_ARRAY_CONTAINER_CAPACITY==256&&GSC_ARRAY_ENTRY_CAPACITY==4096);
    r.arrays_enabled=1;r.array_token=17;r.game_array_enabled=1;
    r.game_array_root.kind=V_ARRAY;r.game_array_root.array=80;r.game_array_root.object_token=17;
    r.arrays[79].count=r.arrays[98].count=r.arrays[124].count=1;
    r.array_entries[0].owner=80;r.array_entries[0].value.kind=V_ARRAY;
    r.array_entries[0].value.array=99;r.array_entries[0].value.object_token=17;
    r.array_entries[1].owner=125;r.array_entries[1].value.kind=V_VECTOR;
    r.array_entries[2].owner=99;r.array_entries[2].value.kind=V_VECTOR;
    r.array_count=128;r.array_entry_count=3;
    r.advancing=1;r.execution_budget=&budget;r.executing_task=r.array_dispatch_root=t;
    t->serial=1;t->status=TASK_READY;r.task_count=1;
    t[1].serial=2;t[1].status=TASK_SLEEP;
#define HELD(before,after) do{before;assert(array_collect_at_boundary(&r,t)); \
 assert(r.array_count==128&&r.array_entry_count==3&&r.game_array_root.array==80&&r.array_entries[0].value.array==99&&!r.error[0]); \
 after;++checks;}while(0)
    HELD(r.r243_thread_start_depth=1,r.r243_thread_start_depth=0);
    HELD(t->host_entry_pins=1,t->host_entry_pins=0);
    HELD(r.task_count=2;t[1].host_entry_pins=1,r.task_count=1;t[1].host_entry_pins=0);
    HELD(r.entity_entry_depth=1,r.entity_entry_depth=0);
    HELD(r.entity_certificate_busy=1,r.entity_certificate_busy=0);
    HELD(r.entity_sequence_busy=1,r.entity_sequence_busy=0);
    HELD(r.entity_prepare_busy=1,r.entity_prepare_busy=0);
    HELD(r.entity_method_busy=1,r.entity_method_busy=0);
    HELD(r.entity_field_busy=1,r.entity_field_busy=0);
    HELD(r.entity_inheritance_busy=1,r.entity_inheritance_busy=0);
    HELD(r.hud_elements_busy=1,r.hud_elements_busy=0);
    HELD(r.array_dispatch_root=NULL,r.array_dispatch_root=t);
    HELD(r.executing_task=NULL,r.executing_task=t);
    HELD(r.execution_budget=NULL,r.execution_budget=&budget);
    HELD(r.advancing=0,r.advancing=1);
    HELD(t->initial_thread_result=&r.game_array_root,t->initial_thread_result=NULL);
    r.array_entries[0].value.object_token=12;
    assert(!array_collect_at_boundary(&r,t)&&r.error[0]);
    assert(r.array_count==128&&r.game_array_root.array==80&&r.array_entries[0].value.array==99);
    r.error[0]=0;r.array_entries[0].value.object_token=17;
    assert(array_collect_at_boundary(&r,t)&&r.array_count==2&&r.array_entry_count==2);
    assert(r.game_array_root.array==1&&r.array_entries[0].owner==1&&r.array_entries[0].value.array==2);
    assert(r.array_entries[1].owner==2&&r.array_entries[1].value.kind==V_VECTOR&&budget==99);
    s.arrays=256;s.entries=3;
    assert(!r238_stage_new(&r,&s,37,&child)&&strstr(r.error,"R238 array COW container capacity"));
    assert(s.arrays==256&&s.entries==3&&!child&&r.array_count==2);
    printf("threshold 128 guards %d remapped %d entries %d\n",checks,r.array_count,r.array_entry_count);
}
