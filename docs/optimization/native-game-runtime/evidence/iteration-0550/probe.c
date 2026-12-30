/* Test-only refusal checks inside the real VM. */
#include "gsc_fixture.c"
#include <assert.h>
void compare_cells(void){
    static GscProgram p;
    static GscRuntime r;
    static R238ArrayStage s;
    static ArrayContainer old[GSC_ARRAY_CONTAINER_CAPACITY];
    static ArrayEntry entries[3];
    uint32_t child=0;
    r.program=&p;r.arrays_enabled=r.r238_array_value_cow_enabled=1;
    r.array_count=s.arrays=256;r.array_entry_count=s.entries=3;
    r.array_token=17;r.game_array_enabled=1;
    r.game_array_root.kind=V_ARRAY;r.game_array_root.array=3;r.game_array_root.object_token=17;
    r.arrays[2].count=r.arrays[5].count=r.arrays[8].count=1;
    r.array_entries[0].owner=3;r.array_entries[0].value.kind=V_ARRAY;
    r.array_entries[0].value.array=6;r.array_entries[0].value.object_token=17;
    r.array_entries[1].owner=6;r.array_entries[1].value.kind=V_VECTOR;
    r.array_entries[2].owner=9;r.array_entries[2].value.kind=V_VECTOR;
    memcpy(old,r.arrays,sizeof(old));memcpy(entries,r.array_entries,sizeof(entries));
    assert(!r238_stage_new(&r,&s,37,&child));
    printf("isolated %s\n",r.error);
    assert(strstr(r.error,"a=2/256/256 m=2/3/3 root=1 owners=2/0/0 kinds=1/1 event=0 barrier=0/0/1"));
    assert(!child&&!memcmp(old,r.arrays,sizeof(old))&&!memcmp(entries,r.array_entries,sizeof(entries)));
    assert(s.arrays==256&&s.entries==3&&r.array_count==256&&r.array_entry_count==3);
    r.error[0]=0;r.array_entries[0].value.object_token=12;
    assert(!r238_stage_new(&r,&s,38,&child)&&strstr(r.error,"invalid census"));
    assert(!child&&r.array_entries[0].value.object_token==12&&r.game_array_root.array==3);
}
