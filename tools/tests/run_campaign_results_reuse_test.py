"""Verify exclusive ResultsTask ownership in the resumable map VM."""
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
static void *tracked;
static size_t block;
static int allocs, frees, reject;
static void *allocate_block(size_t n,size_t size) {
    if(n*size==block) {
        ++allocs;
        if(reject)return NULL;
    }
    return calloc(n,size);
}
static void free_block(void *data) {
    if(tracked && data==tracked) {++frees;tracked=NULL;}
    free(data);
}
#define GSC_RUNTIME_CALLOC allocate_block
#define GSC_RUNTIME_FREE free_block
#include "gsc_fixture.c"
void G_Printf(const char*fmt,...) {(void)fmt;}
static GscProgram program;
static Task task,other;
static GscRuntime *vm;
static ResultsTask clean;
static int budget=512;

static void acquire(Task *t) {
    t->status=TASK_READY;
    assert(run_task_results(vm,t,&budget));
    assert(t->results && t->status==TASK_DEAD);
}

static void check(void) {
    ResultsTask *first;
    int i,old;
    block=sizeof(ResultsTask);
    vm=calloc(1,sizeof(*vm));assert(vm);
    vm->program=&program;
    vm->lifetime_enabled=vm->expand_map_tasks=1;
    acquire(&task);tracked=first=task.results;
    memset(first,0x55,block);
    task_results_finish(vm,&task);
    assert(!task.results && vm->results_spare==first && !memcmp(first,&clean,block));
    assert(runtime_private_overlap(vm,(char*)first+block-1,1));
    acquire(&other);
    assert(other.results==first&&!vm->results_spare&&allocs==1&&!frees);
    other.results->active[3]=1;
    other.results->node_count=2;
    other.results->nodes[0].phase=23;
    other.results->pending[3].argument=1;
    acquire(&task);
    assert(task.results!=first&&allocs==2);
    memset(task.results,0xab,block);
    task_results_finish(vm,&task);
    assert(vm->results_spare && vm->results_spare!=first);
    other.status=TASK_EVENT;
    results_take_spare(vm,&other);
    assert(other.results==first&&other.results->active[3]&&other.results->node_count==2);
    assert(other.results->nodes[0].phase==23&&other.results->pending[3].argument==1);
    other.status=TASK_DEAD;
    task_results_finish(vm,&other);
    assert(frees==1&&!other.results);
    acquire(&task);
    assert(!memcmp(task.results,&clean,block)&&!vm->results_spare);
    /* Dirty every byte of both prefixes, including inactive nodes, stale
     * argument tails, ancestors, the last frame and all popped operands. */
    for(i=0;i<=RESULTS_EXPR_CAPACITY;i++) {
        int f;
        for(f=0;f<=MAX_FRAMES;f++) {
            ResultsTask *s=task.results;
            memset(s->nodes,0x33,i*sizeof(*s->nodes));
            memset(s->pending,0x73,f*sizeof(*s->pending));
            s->written_nodes=(unsigned char)i;s->written_frames=(unsigned char)f;
            memset(s->active,1,f);
            task_results_finish(vm,&task);
            assert(!task.results&&vm->results_spare==s);
            acquire(&task);
            assert(task.results==s&&!memcmp(task.results,&clean,block));
        }
    }
    for(i=0;i<6;i++) {
        old=frees;
        tracked=task.results;
        vm->expand_map_tasks=i!=0;vm->lifetime_enabled=i!=1;
        task.retained_owner_refs=i==2;task.retained_archive_refs=i==3;
        task.context_retired=i==4;vm->error[0]=i==5?'e':0;
        task_results_finish(vm,&task);
        assert(!task.results&&!vm->results_spare&&frees==old+1);
        vm->expand_map_tasks=vm->lifetime_enabled=1;
        task.retained_owner_refs=task.retained_archive_refs=task.context_retired=0;vm->error[0]=0;
        acquire(&task);
    }
    tracked=task.results;old=frees;
    task_results_finish(vm,&task);
    assert(vm->results_spare==tracked);
    vm->origin_method_busy=1;
    gsc_runtime_free(vm);
    assert(vm->error[0]&&vm->results_spare==tracked&&frees==old);
    vm->origin_method_busy=0;vm->error[0]=0;
    gsc_runtime_free(vm);
    assert(!tracked&&frees==old+1);
    vm=calloc(1,sizeof(*vm));assert(vm);
    vm->program=&program;vm->lifetime_enabled=vm->expand_map_tasks=1;
    reject=1;
    assert(!run_task_results(vm,&task,&budget));
    assert(strstr(vm->error,"continuation allocation failed")&&!task.results&&!vm->results_spare);
    reject=0;
    gsc_runtime_free(vm);
}

static void reclaim_check(void) {
    Task *slot,*next,*owner;
    ResultsTask *p,*spare;
    Value output={0};
    int i,old,prior;
    vm=calloc(1,sizeof(*vm));assert(vm);
    vm->program=&program;
    vm->lifetime_enabled=vm->expand_map_tasks=vm->results_enabled=1;
    vm->next_serial=1;
    slot=task_acquire(vm,0);assert(slot);
    acquire(slot);slot->context_retired=1;
    tracked=p=slot->results;
    memset(p,0x55,block);
    p->written_nodes=p->written_frames=0;
    /* Nested spawns must skip all non-exclusive slots, even if marked DEAD. */
    for(i=0;i<5;i++){
        slot->host_entry_pins=i==0;
        slot->retained_owner_refs=i==1;
        slot->retained_archive_refs=i==2;
        vm->executing_task=i==3?slot:NULL;
        slot->status=i==4?TASK_EVENT:TASK_DEAD;
        next=task_acquire(vm,0);
        assert(next && next!=slot && !vm->results_spare && slot->results==tracked);
        assert(((unsigned char*)p)[block-1]==0x55);
        next->status=TASK_DEAD;
    }
    slot->status=TASK_DEAD;
    old=frees;prior=allocs;
    assert(task_acquire(vm,0)==slot);
    assert(!slot->results && p==vm->results_spare && tracked==p && frees==old);
    assert(!memcmp(p,&clean,block));
    assert(runtime_private_overlap(vm,p,1));
    assert(runtime_private_overlap(vm,(char*)p+block-1,1));
    slot->status=TASK_READY;
    owner=task_acquire(vm,0);assert(owner && owner!=slot);
    reject=1;
    acquire(owner);reject=0;
    assert(owner->results==p && !vm->results_spare && allocs==prior);
    owner->results->active[0]=1;owner->status=TASK_EVENT;
    acquire(slot);
    assert(slot->results!=p && owner->results->active[0]==1);
    /* At ineligible releases preserve normal frees and any prior spare. */
    for(i=0;i<8;i++){
        tracked=slot->results;old=frees;
        vm->expand_map_tasks=i!=0;
        if(i==1)vm->error[0]='e';
        slot->initial_thread_result=i==2?&output:NULL;
        slot->r237_enqueued=i==3;
        slot->delivery_next=i==4?owner:NULL;
        vm->array_dispatch_root=i==5?slot:NULL;
        vm->map_model_start_root=i==6?slot:NULL;
        spare=vm->results_spare=i==7?calloc(1,block):NULL;
        assert(i!=7 || spare);
        assert(task_acquire(vm,0)==slot);
        assert(!tracked && old+1==frees && !slot->results && vm->results_spare==spare);
        vm->error[0]=0;vm->expand_map_tasks=1;
        vm->array_dispatch_root=vm->map_model_start_root=NULL;
        acquire(slot);
        if(spare)assert(slot->results==spare);
    }
    /* Exercise the secondary directory and runtime teardown with a spare. */
    slot->status=TASK_READY;
    for(i=2;i<=GSC_LIFETIME_TASK_CAPACITY;i++) {
        slot=task_acquire(vm,0);assert(slot);
        slot->status=TASK_READY;
    }
    assert(vm->extra_tasks && slot==vm->extra_tasks[0]);
    acquire(slot);
    tracked=p=slot->results;old=frees;
    memset(p,0xa5,block);
    slot->context_retired=1;
    assert(task_acquire(vm,0)==slot && vm->results_spare==p);
    assert(!memcmp(p,&clean,block) && owner->results->active[0]==1);
    gsc_runtime_free(vm);
    assert(!tracked && old+1==frees);
    puts("PASS physical slot reuse, pins, references, nested consumption, dirty cancellation, directory growth");
}

static void bench(int reuse) {
    LARGE_INTEGER hz, start, end;
    int i;
    vm=calloc(1,sizeof(*vm));assert(vm);
    vm->program=&program;vm->lifetime_enabled=vm->expand_map_tasks=1;
    allocs=0;
    QueryPerformanceFrequency(&hz);
    QueryPerformanceCounter(&start);
    for(i=0;i<1000;i++) {
        acquire(&task);
        task.results->active[1]=1;
        task.results->written_nodes=4;
        task.results->written_frames=2;
        task.results->nodes[3].phase=7;
        if(reuse)task_results_finish(vm,&task);else task_results_clear(&task);
    }
    QueryPerformanceCounter(&end);
    assert(allocs==(reuse?1:1000));
    printf("release=%s operations=1000 allocs=%d us=%.1f\n",
       reuse?"reuse":"fresh",allocs,1e6*(end.QuadPart-start.QuadPart)/hz.QuadPart);
    gsc_runtime_free(vm);
}

int main(void) {
    int i;
    check();
    reclaim_check();
    puts("PASS map continuation ownership, dirty frames, nested tasks, refused teardown, allocation failure");
#ifndef __SANITIZE_ADDRESS__
    for(i=0;i<7;i++){bench(i&1);bench(!(i&1));}
#endif
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "results.c").write_text(TEST, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "results.c", "src/game/cod1_gsc/gsc_session.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "results.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
