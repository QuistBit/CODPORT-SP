/* Internal checks of the candidate VM with a real post-bootstrap entry. */
#include "gsc_fixture.c"
#include <assert.h>
extern int route;
static int refused(void*p){(void)p;return 0;}
int trial(GscRuntime*r,const GscMapExecutionCertificate*c,int(*current)(void*),void*ctx){
    int ok;
    assert(r&&!r->started&&r->lifetime_enabled&&!r->expand_map_tasks&&task_directory_limit(r)==128);
    assert(array_container_limit(r)==256);
    if(route){
        GscResourceBootstrapEntry in={0};
        GscResourceBootstrapResult out;
        char buf[192]={0};
        strcpy(in.module,"maps/bounds");strcpy(in.function,"begin");in.certificate=*c;
        ok=gsc_start_resource_hooks(r,&in,1,&out,buf,sizeof(buf));
        if(!ok)fprintf(stderr,"bootstrap refused %s %s\n",buf,r->error);
        assert(ok&&out.attempted==1&&r->bootstrap_returned&&r->bootstrap_started);
        assert(!r->expand_map_tasks&&!r->advancing);
        if(route==1)ok=gsc_start_configured_main_after_bootstrap(r,c);
        else ok=gsc_start_composed_map_after_bootstrap(r,c,route==6?refused:current,ctx);
    }else ok=gsc_start_with_map(r,c,current,ctx);
    assert(!r->map_start_loop_count&&!r->map_start_loop_limit&&!r->advancing&&!r->execution_budget);
    assert(!r->map_model_start_root&&!r->map_model_start_stamp);
    assert(r->expand_map_tasks==(route==2));
    assert(array_container_limit(r)==(route==2?4352:256));
    return ok;
}
static GscRuntime r;
static GscProgram program;
static R238ArrayStage s;
static void graph(int base,int n){
    memset(r.arrays,0,sizeof(r.arrays));memset(r.array_entries,0,sizeof(r.array_entries));
    r.array_count=base+n;r.array_entry_count=n;r.error[0]=0;
    r.game_array_enabled=1;r.array_token=17;
    r.game_array_root.kind=V_ARRAY;r.game_array_root.array=base;r.game_array_root.object_token=17;
    r.arrays[base-1].count=r.arrays[base-1].numeric_count=n;
    for(int k=0;k<n;k++){
        ArrayEntry*e=r.array_entries+k;
        e->owner=base;e->key.kind=V_NUMBER;e->key.number=k;
        e->value.kind=V_ARRAY;e->value.object_token=17;e->value.array=base+1+k;
    }
    array_index_rebuild55(&r);
    s.arrays=r.array_count;s.entries=n;
    memcpy(s.containers,r.arrays,sizeof(r.arrays));
    memcpy(s.members,r.array_entries,n*sizeof(ArrayEntry));
}
static void copying(void){
    const int sizes[]={1,3,78,127,128,255,256,257,511,512,1024,2048};
    uint32_t dst=0;int sum=0;
    for(int q=0;q<sizeof(sizes)/sizeof(sizes[0]);q++){
        int n=sizes[q];graph(1,n);
        assert(r238_stage_clone(&r,&s,1,1,&dst));
        assert(dst==n+2&&s.arrays==2*n+2&&s.entries==2*n);
        assert(s.containers[dst-1].count==n&&s.containers[dst-1].numeric_count==n);
        for(int k=0;k<n;k++){
            const ArrayEntry*e=s.members+n+k;
            assert(e->owner==dst&&e->key.kind==V_NUMBER&&e->key.number==k);
            assert(e->value.kind==V_ARRAY&&e->value.array==dst+k+1&&e->value.object_token==17);
            assert(!s.containers[e->value.array-1].count);
        }
        assert(!memcmp(s.members,r.array_entries,n*sizeof(ArrayEntry)));
        assert(!memcmp(s.containers,r.arrays,(n+1)*sizeof(ArrayContainer)));
        sum+=n;
    }
    assert(sum==5200);
    graph(1,2049);
    assert(!r238_stage_clone(&r,&s,1,2,&dst)&&strstr(r.error,"entry capacity"));
    assert(r.array_count==2050&&r.array_entry_count==2049&&s.entries==4096);
    graph(300,1);r.array_entries[0].value.array=300;
    assert(!r238_stage_clone(&r,&s,300,3,&dst)&&strstr(r.error,"cycle refused"));
    graph(300,1);r.array_entries[0].value.array=302;
    assert(!r238_stage_clone(&r,&s,300,4,&dst)&&strstr(r.error,"nested handle invalid"));
    graph(300,2);r.array_entries[1].value.array=301;
    assert(r238_stage_clone(&r,&s,300,5,&dst)&&dst==303&&s.arrays==305);
    assert(s.members[2].value.array==304&&s.members[3].value.array==305);
    printf("copy rows 12 nested %d max 4098 entries 4096 denied 3 DAG 1\n",sum);
}
static void transfer(void){
    char msg[192]={0};
    GscGameArrayOwner *owner=gsc_game_array_owner_new();assert(owner);
    graph(4351,1);
    assert(gsc_game_array_owner_capture(owner,&r,msg,sizeof(msg)));
    assert(owner->graph->array_count==2&&owner->graph->entry_count==1);
    assert(owner->graph->entries[0].value.array==2);
    assert(array_collect_at_boundary(&r,NULL));
    assert(r.game_array_root.array==1&&r.array_count==2&&r.array_entry_count==1);
    assert(r.array_entries[0].owner==1&&r.array_entries[0].value.array==2);
    graph(4097,255);
    assert(gsc_game_array_owner_capture(owner,&r,msg,sizeof(msg)));
    assert(owner->graph->array_count==256&&owner->graph->entry_count==255);
    GamePortableGraph *saved=owner->graph;
    graph(4096,256);
    assert(!gsc_game_array_owner_capture(owner,&r,msg,sizeof(msg))&&strstr(msg,"array capacity exceeded"));
    assert(owner->graph==saved);
    r.array_entries[0].value.object_token=18;
    assert(!gsc_game_array_owner_capture(owner,&r,msg,sizeof(msg))&&strstr(msg,"ownership"));
    assert(owner->graph==saved);
    assert(!array_collect_at_boundary(&r,NULL)&&r.game_array_root.array==4096&&r.array_count==4352);
    r.array_entries[0].value.object_token=17;r.error[0]=0;
    assert(array_collect_at_boundary(&r,NULL)&&r.array_count==257&&r.game_array_root.array==1);
    for(int k=0;k<256;k++){
        ArrayEntry*e=r.array_entries+k;Value value;
        assert(e->owner==1&&e->value.array==k+2&&e->value.object_token==17);
        assert(array_read_key(&r,1,&e->key,0,&value)&&value.array==k+2);
    }
    memset(&r,0,sizeof(r));r.program=&program;
    r.array_token=44;r.state_enabled=r.arrays_enabled=r.scalar_switch_enabled=r.names_enabled=1;
    assert(gsc_runtime_restore_game_array(&r,owner,msg,sizeof(msg)));
    assert(r.array_count==256&&r.array_entry_count==255&&r.game_array_root.object_token==44);
    for(int k=0;k<255;k++){
        ArrayEntry*e=r.array_entries+k;
        assert(e->owner==1&&e->key.number==k&&e->value.array==k+2&&e->value.object_token==44);
    }
    assert(!gsc_runtime_restore_game_array(&r,owner,msg,sizeof(msg)));
    gsc_game_array_owner_free(owner);
    puts("portable snapshots 2 denied 3 restored 255 remapped 257 rejected stale 1");
}
void compare_cells(void){
    Value out;uint32_t dst=0;
    program.linked=1;r.program=&program;
    r.arrays_enabled=r.r238_array_value_cow_enabled=r.r243_thread_start_enabled=1;
    r.r237_frame_buckets_enabled=r.lifetime_enabled=r.expand_map_tasks=1;
    assert(array_container_limit(&r)==4352);
#define LIMIT_GUARD(f) do { \
    r.f=0;r.array_count=s.arrays=256;r.error[0]=0; \
    assert(array_container_limit(&r)==256&&!array_new(&r,6,&out)); \
    r.error[0]=0;assert(!r238_stage_new(&r,&s,6,&dst)&&!dst&&s.arrays==256); \
    r.f=1;r.error[0]=0; \
}while(0)
    LIMIT_GUARD(expand_map_tasks);LIMIT_GUARD(lifetime_enabled);
    LIMIT_GUARD(r237_frame_buckets_enabled);LIMIT_GUARD(r243_thread_start_enabled);
    LIMIT_GUARD(r238_array_value_cow_enabled);
    r.array_count=s.arrays=4351;
    assert(array_new(&r,7,&out)&&out.array==4352);
    assert(r238_stage_new(&r,&s,7,&dst)&&dst==4352);
    assert(!array_new(&r,7,&out)&&r.array_count==4352);
    r.error[0]=0;assert(!r238_stage_new(&r,&s,7,&dst)&&s.arrays==4352);
    printf("limit guards 10 full 2 runtime %zu stage %zu\n",sizeof(r),sizeof(s));
    copying();transfer();
}
