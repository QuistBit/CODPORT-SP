/* Observe shared budget addresses in actual calls. No test code in GAME. */
#include "gsc_fixture.c"
#include <assert.h>
static GscRuntime *bound;
static int *shared;
extern int composed,calls;
extern int edges[12],remaining[12];
static int hook_count;
int trial(GscRuntime*r,const GscMapExecutionCertificate*c,int(*current)(void*),void*ctx){
    int ok;
    assert(!r->map_start_loop_count&&!r->map_start_loop_limit&&!r->started);
    bound=r;shared=NULL;hook_count=0;
    if(composed){
        GscResourceBootstrapEntry in={0};
        GscResourceBootstrapResult out;
        char buf[192]={0};
        strcpy(in.module,"maps/bounds");strcpy(in.function,"begin");in.certificate=*c;
        ok=gsc_start_resource_hooks(r,&in,1,&out,buf,sizeof(buf));
        if(!ok)fprintf(stderr,"bootstrap refused %s %s\n",buf,r->error);
        assert(ok&&out.attempted==1&&r->bootstrap_returned&&r->bootstrap_started);
        assert(!r->map_start_loop_count&&!r->map_start_loop_limit&&!r->advancing);
        ++hook_count;
        ok=gsc_start_composed_map_after_bootstrap(r,c,current,ctx);
    }else ok=gsc_start_with_map(r,c,current,ctx);
    shared=NULL;
    assert(!r->map_start_loop_count&&!r->map_start_loop_limit&&!r->advancing&&!r->execution_budget);
    assert(!r->map_model_start_root&&!r->map_model_start_stamp&&hook_count==!!composed);
    return ok;
}
void observe(void){
    GscRuntime*r=bound;
    assert(r&&r->advancing&&r->executing_task&&r->execution_budget&&calls<12);
    if(r->map_start_loop_limit){
        assert(composed&&r->map_start_loop_limit==100000&&r->map_model_start_root);
        assert(r->r237_start_draining&&!r->r237_frame_open&&r->now_ms==0);
        if(!shared)shared=r->execution_budget;
        assert(shared==r->execution_budget);
    }else assert(!r->map_start_loop_count&&!r->map_model_start_root&&*r->execution_budget<=100000);
    edges[calls]=r->map_start_loop_limit?r->map_start_loop_count:-1;
    remaining[calls++]=*r->execution_budget;
}
void compare_cells(void){
    static GscRuntime r;
    int a=5,b=5;
    assert(MAX_STEPS==100000&&MAP_START_WORK==524288);
    assert(flow_map_edge(&r,NULL,0)&&!r.map_start_loop_count);
    r.advancing=r.r237_start_draining=1;r.executing_task=r.map_model_start_root=r.tasks;
    r.execution_budget=&a;r.map_start_loop_limit=MAX_STEPS;
    r.map_start_loop_count=MAX_STEPS-1;
    assert(flow_map_edge(&r,&a,0)&&r.map_start_loop_count==MAX_STEPS);
    assert(!flow_map_edge(&r,&a,0)&&strstr(r.error,"map initial loop budget exceeded"));
    r.error[0]=0;r.map_start_loop_count=1;
    assert(!flow_map_edge(&r,&b,0)&&strstr(r.error,"outside shared initial dispatch"));
    assert(r.map_start_loop_count==1&&a==5&&b==5);
    puts("composed 524288 loops 100000 ordinary 100000");
}
