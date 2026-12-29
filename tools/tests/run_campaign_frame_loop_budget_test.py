"""Campaign R237 frame work vs. backward branches, with the Results and Stack VMs."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import CAMPAIGN, ROOT, stage

# A names-profile test runtime has no BSP hook host. Only synthesize the three
# flags set on successful hook return. Keep actual composed startup, child
# execution, scheduler, state, map certificates and phase 6 in the real VM.
PRIVATE = r"""
#include <assert.h>
#include "gsc_fixture.c"

void hook_return(GscRuntime *r) {
    assert(!r->started && !r->task_count && !r->configured_main_attempted);
    assert(!r->expand_map_tasks && !flow_frame_domain(r));
    r->started=r->bootstrap_started=r->bootstrap_returned=1;
}
void check_new(GscRuntime *r,int composed) {
    assert(r->r237_frame_open && !r->execution_budget && !r->map_start_loop_limit);
    assert(!r->map_start_loop_count && !r->r237_frame_loop_count);
    assert(flow_frame_domain(r)==composed);
    assert(r->r237_frame_loop_limit==(composed?MAX_STEPS:0));
    assert(r->r237_frame_budget==(composed?MAP_START_WORK:MAX_STEPS));
}
int work(GscRuntime *r,int count) {
    assert(r->r237_frame_loop_limit==MAX_STEPS && r->r237_frame_loop_count==count);
    assert(!r->execution_budget && !r->executing_task && !r->advancing);
    assert(!r->r243_actor_script_scope && r->r237_frame_budget>0);
    return MAP_START_WORK-r->r237_frame_budget;
}
int check_old_bound(int spent) { return spent>MAX_STEPS && spent<MAP_START_WORK; }
void almost_spent(GscRuntime *r,int limit_edges) {
    check_new(r,1);
    if(limit_edges)r->r237_frame_loop_count=MAX_STEPS-1;
    else r->r237_frame_budget=1;
}
void check_stop(GscRuntime *r,int limit_edges) {
    assert(!r->advancing && !r->executing_task && !r->execution_budget);
    if(limit_edges) {
        assert(r->r237_frame_loop_count==MAX_STEPS && r->r237_frame_budget>0);
    } else assert(!r->r237_frame_loop_count && r->r237_frame_budget<0);
}
int run_actor(GscRuntime *r,uint64_t gen,const GscEntityScriptEntry *entry,
              const GscEntityExecutionCertificate *cert,GscEntityScriptRun *out) {
    return r243_actor_script_phase6(r,gen,entry,cert,NULL,NULL,out);
}
"""

CHECK = r"""
#define main standalone_main
#include "gsc_stack_compare.c"
#undef main

void hook_return(GscRuntime *);
void check_new(GscRuntime *,int);
int work(GscRuntime *,int);
int check_old_bound(int);
void almost_spent(GscRuntime *,int);
void check_stop(GscRuntime *,int);
int run_actor(GscRuntime *,uint64_t,const GscEntityScriptEntry *,
              const GscEntityExecutionCertificate *,GscEntityScriptRun *);

static const char matrix[] =
    "main(){wait .001;level thread tally();report(0);}"
    "tally(){k=0;for(i=0;i<26;i++){for(j=0;j<149;j++){"
    "v=i+j+i+j+i+j+i+j;if(v>=0){k++;}}}report(k);}"
    "motion(){for(i=0;i<3;i++){v=i+2;}report(v);}";

static uint64_t begin_trial(Trial *t,const char *source,int stack,int composed) {
    GscMapExecutionCertificate pin={1,map_current};
    uint64_t gen;
    prepare_profile(t,source,stack,1);
    if(composed){
        hook_return(t->vm);
        require(t,gsc_start_composed_map_after_bootstrap(t->vm,&pin,trial_current,t),"start composed");
    }else require(t,gsc_start_with_map(t->vm,&pin,trial_current,t),"ordinary map");
    require(t,!t->count && gsc_r237_frame_begin(t->vm,2,&gen),"begin");
    check_new(t->vm,composed);
    require(t,gsc_r237_run_current_bucket(t->vm,gen),"initial bucket");
    return gen;
}
static int expire_once(void){return 1;}
static int actor_current(const GscEntityRef *q,uint64_t serial) {
    return serial==7 && validate(NULL,q);
}
static void large_frame(int stack) {
    Trial t;
    uint64_t gen=begin_trial(&t,matrix,stack,1),next;
    GscEntityScriptEntry entry={{1,3,7},"probe","motion"};
    GscEntityExecutionCertificate cert={{1,3,7},7,actor_current};
    GscEntityScriptRun out;
    int spent;
    require(&t,gsc_r237_frame_phase_slice(t.vm,gen,1,expire_once)==2,"split after task");
    expect(&t,0,3874);expect(&t,1,0);
    spent=work(t.vm,26*149+26);
    require(&t,stack || check_old_bound(spent),"finite work exceeds the old mixed guard");
    require(&t,!gsc_r237_frame_begin(t.vm,3,&next),"active generation cannot restart");
    require(&t,gsc_r237_advance_exclusive(t.vm,gen),"resume");
    require(&t,work(t.vm,3900)==spent && t.count==2,"no reset or replay");
    require(&t,gsc_execute_entity_entry(t.vm,&entry,&out) &&
            out.status==GSC_ENTITY_ENTRY_RETURNED,"private budget");
    require(&t,work(t.vm,3900)==spent,"independent entry changed the frame budget");
    require(&t,run_actor(t.vm,gen,&entry,&cert,&out) &&
            out.status==GSC_ENTITY_ENTRY_RETURNED,"phase 6");
    require(&t,work(t.vm,3903)>spent && t.count==4,"shared phase 6 counter");
    expect(&t,2,4);expect(&t,3,4);
    require(&t,gsc_r237_frame_begin(t.vm,3,&next) && next==gen+1,"next generation");
    check_new(t.vm,1);
    require(&t,gsc_r237_run_current_bucket(t.vm,next) &&
            gsc_r237_advance_exclusive(t.vm,next),"close next generation");
    finish(&t);
}
static void stopped_trial(int stack,int composed,int edges) {
    Trial t;
    const char *source=composed?"main(){wait .001;for(i=0;i<2;i++){k=i;}report(9);}":matrix;
    uint64_t gen=begin_trial(&t,source,stack,composed);
    if(composed)almost_spent(t.vm,edges);
    require(&t,!gsc_r237_advance_exclusive(t.vm,gen),"guard must reject");
    require(&t,!t.count && strstr(gsc_runtime_error(t.vm),edges?
            "map frame loop budget exceeded":"instruction budget exceeded")!=NULL,"wrong refusal");
    if(composed)check_stop(t.vm,edges);
    gsc_runtime_free(t.vm);gsc_program_free(t.program);
}
int main(void) {
    int stack;
    stopped_trial(0,0,0);
    for(stack=0;stack<=1;stack++){
        large_frame(stack);
        stopped_trial(stack,1,1);
        stopped_trial(stack,1,0);
    }
    puts("R237 frame loop/work guards OK");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        stage(path)
        for name in ("tools/tests/gsc_stack_compare.c", "tools/tests/gsc_stack_roots.inc",
                     "src/game/g_cod1_trigger_queue.h"):
            target = path / name
            target.parent.mkdir(parents=True, exist_ok=True)
            source = CAMPAIGN / name
            target.write_bytes((source if source.is_file() else ROOT / name).read_bytes())
        (path / "tools/tests/check.c").write_text(CHECK, encoding="utf-8")
        (path / "src/game/cod1_gsc/private_budget.c").write_text(PRIVATE, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "tools/tests/check.c", "src/game/cod1_gsc/private_budget.c",
                        "src/game/cod1_gsc/gsc_native_imports.c", "src/game/cod1_gsc/gsc_session.c",
                        "/link", "/opt:ref", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "check.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
