"""Cross-check controller storage guards against complete live directory walks."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import stage


TEST = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include "gsc_fixture.c"
/* These fixtures do not enter nested R243 dispatch. Retain the exact
 * single-block checks including a null slot after a transfer. */
static ResultsTask *single_empty(const GscRuntime *r){
    const ResultsPool *pool=&r->results_pool;
    assert(pool->count<=1 && (pool->empty[0]!=NULL)==(pool->count!=0));
    return pool->empty[0];
}
void G_Printf(const char*fmt,...) {(void)fmt;}

static GscProgram *program;
static GscRuntime *vm;
static char source[MAX_SOURCE];
static int checks;
static volatile int sink;

static void check(const void *p,size_t n,int wanted) {
    int a,b;
    int functions=program->parameter_owners.tracked,tasks=vm->task_owners.tracked;
    a=gsc_runtime_r243_controller_storage_separate(vm,p,n);
    program->parameter_owners.tracked=vm->task_owners.tracked=-1;
    b=gsc_runtime_r243_controller_storage_separate(vm,p,n);
    program->parameter_owners.tracked=functions;
    vm->task_owners.tracked=tasks;
    assert(a==b && (wanted<0||a==wanted));
    checks++;
}
static void span(const void *p,size_t n) {
    uintptr_t a=(uintptr_t)p;
    assert(p&&n>0);
    check(p,1,0);check((const void*)(a+n-1),1,0);
    check((const void*)(a-3),4,0);check((const void*)(a-1),1,-1);
    check((const void*)(a+n),1,-1);
}
static void measure(int full) {
    int i,oldp=program->parameter_owners.tracked,oldt=vm->task_owners.tracked;
    char data[2048];
    LARGE_INTEGER hz,begin,end;
    if(full)program->parameter_owners.tracked=vm->task_owners.tracked=-1;
    QueryPerformanceFrequency(&hz);
    QueryPerformanceCounter(&begin);
    for(i=0;i<2000;i++)
        sink+=gsc_runtime_r243_controller_storage_separate(vm,data+(i&1023),128);
    QueryPerformanceCounter(&end);
    printf("storage=%s calls=2000 us=%.1f\n",full?"full":"bounds",
        1e6*(end.QuadPart-begin.QuadPart)/hz.QuadPart);
    program->parameter_owners.tracked=oldp;
    vm->task_owners.tracked=oldt;
}
int main(void) {
    char error[512],fresh[128];
    ControllerOwners owners={0};
    int i,len=0,budget=512;
    Task *t,*other;
    ResultsTask *held;
#ifdef __SANITIZE_ADDRESS__
    const int functions=257,tasks=131;
#else
    const int functions=4096,tasks=604;
#endif
    controller_owners_extend(&owners,(void*)256,22);
    controller_owners_extend(&owners,(void*)128,8);
    assert(controller_owners_may_overlap(&owners,0,(void*)200,1));
    assert(!controller_owners_may_overlap(&owners,0,(void*)127,1));
    assert(!controller_owners_may_overlap(&owners,0,(void*)278,1));
    assert(controller_owners_may_overlap(&owners,0,(void*)277,1));
    assert(controller_owners_may_overlap(&owners,1,(void*)278,1));
    assert(controller_owners_may_overlap(&owners,0,(void*)(UINTPTR_MAX-3),16));
    controller_owners_extend(&owners,(void*)(UINTPTR_MAX-1),4);
    assert(controller_owners_may_overlap(&owners,0,(void*)1,1));
    program=gsc_program_create();assert(program);
    for(i=0;i<functions;i++) {
        len+=snprintf(source+len,sizeof(source)-len,"f%d(a,b,c,d,e){}\n",i);
        assert(len<sizeof(source));
    }
    if(!gsc_module_compile(program,"maps/storage",source,error,sizeof(error))) {
        fprintf(stderr,"%s\n",error);return 1;
    }
    assert(program->func_count==functions&&program->parameter_owners.tracked==functions);
    vm=calloc(1,sizeof(*vm));assert(vm);
    vm->program=program;
    vm->lifetime_enabled=vm->expand_map_tasks=1;
    for(i=0;i<tasks;i++) {
        t=task_acquire(vm,0);assert(t);t->status=TASK_READY;
    }
    assert(vm->task_count==tasks&&vm->task_owners.tracked==tasks);
    check(fresh,sizeof(fresh),1);
    check(NULL,10,-1);check(fresh,0,-1);
    check((void*)(UINTPTR_MAX-2),4,0);
    span(program,sizeof(*program));span(program->funcs,sizeof(*program->funcs)*program->func_capacity);
    for(i=0;i<functions;i++)
        span(program->funcs[i].params,(size_t)program->funcs[i].params_capacity*sizeof(*program->funcs[i].params));
    for(i=0;i<tasks;i++)span(task_at(vm,i),sizeof(Task));
    t=task_at(vm,0);other=task_at(vm,tasks-1);
    assert(run_task_results(vm,t,&budget));held=t->results;
    span(held,sizeof(*held));
    task_results_finish(vm,t);assert(!t->results&&single_empty(vm)==held);
    span(held,sizeof(*held));
    assert(run_task_results(vm,other,&budget)&&other->results==held);
    span(held,sizeof(*held));
    assert(task_acquire(vm,0)==t);
    {
        StackLocalLayout layout={0};
        Task *legacy=vm->tasks;
        int saved=vm->task_count;
        layout.names=calloc(1,sizeof(*layout.names));assert(layout.names);layout.capacity=1;
        vm->stack_program.function_count=1;vm->stack_program.locals=&layout;
        span(layout.names,sizeof(*layout.names));
        vm->stack_program.function_count=0;vm->stack_program.locals=NULL;
        free(layout.names);
        vm->lifetime_enabled=0;vm->task_count=1;
        span(legacy,sizeof(*legacy));
        vm->task_count=saved;vm->lifetime_enabled=1;
    }
    /* Fake overlap in a conservative envelope is not a rejection. */
    owners=vm->task_owners;
    vm->task_owners.low=1;vm->task_owners.high=UINTPTR_MAX;
    check(fresh,sizeof(fresh),1);
    vm->task_owners=owners;
    printf("PASS storage ranges checks=%d tasks=%d functions=%d\n",checks,tasks,functions);
#ifndef __SANITIZE_ADDRESS__
    for(i=0;i<7;i++){measure(i&1);measure(!(i&1));}
    assert(sink==28000);
#endif
    gsc_runtime_free(vm);gsc_program_free(program);return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "ranges.c").write_text(TEST, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "ranges.c", "src/game/cod1_gsc/gsc_session.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "ranges.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
