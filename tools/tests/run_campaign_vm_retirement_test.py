"""Differential checks for physical task retirement in the campaign VM (MSVC x86)."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import stage


TEST = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
static void *release_order[4096];
static size_t refuse_size;
static int observing,expected,released,passes,total;
static void *checked_alloc(size_t count,size_t size) {
    if(refuse_size&&count*size==refuse_size){refuse_size=0;return NULL;}
    return calloc(count,size);
}
static void checked_free(void *p) {
    if(observing&&p){
        assert(released<expected&&release_order[released]==p);
        ++released;
    }
    free(p);
}
#define GSC_RUNTIME_CALLOC checked_alloc
#define GSC_RUNTIME_FREE checked_free
#include "gsc_fixture.c"
void G_Printf(const char *fmt,...) {(void)fmt;}
static GscProgram program;
static GscRuntime *vm;
static uint32_t seed=0x5be23d01u;
static uint32_t next_random(void) {
    seed=1664525u*seed+1013904223u;
    return seed;
}
static GscRuntime *setup(void) {
    GscRuntime *r=calloc(1,sizeof(*r));
    assert(r);r->program=&program;
    r->lifetime_enabled=r->endon_enabled=r->results_enabled=1;
    r->next_serial=1;
    return r;
}
static Task *born(int index) {
    Task *t=task_acquire(vm,0);
    assert(t&&t->directory_slot==(unsigned)index+1u&&t==task_at(vm,index));
    assert(!t->context_retired&&!t->depth&&!t->retired_depth&&!t->serial);
    t->serial=vm->next_serial++;
    t->status=TASK_READY;
    return t;
}
static void attach(Task *t,int result) {
    Frame *f=&t->frames[0];
    assert(t->status!=TASK_DEAD&&!t->depth&&!f->classic&&!t->results);
    f->classic=calloc(1,sizeof(*f->classic));
    assert(f->classic);
    f->allocation=7;t->depth=1;t->wait_result_arrays=1;
    if(result){t->results=calloc(1,sizeof(*t->results));assert(t->results);}
}
static void expect_free(void *p) {
    assert(p&&expected<4096);
    release_order[expected++]=p;
}
static void drain(void) {
    int i,eligible,held=0;
    int safe=vm->endon_enabled&&!vm->executing_task&&!vm->entity_entry_depth;
    /* Independent reference based only on lifecycle and physical order.
     * Include dead slots cleared earlier and pinned owners carried over. */
    expected=released=0;
    for(i=0;i<vm->task_count;i++){
        Task *t=task_at(vm,i);
        eligible=t->status==TASK_DEAD&&t->context_retired;
        if(!eligible)continue;
        if(t->host_entry_pins)++held;
        if(!safe||t->host_entry_pins)continue;
        if(t->retired_depth)expect_free(t->frames[0].classic);
        if(t->results)expect_free(t->results);
    }
    observing=1;endon_collect_retired(vm);observing=0;
    assert(released==expected);++passes;total+=released;
    if(!safe)return;
    for(i=0;i<vm->task_count;i++){
        Task *t=task_at(vm,i);
        if(t->status!=TASK_DEAD||!t->context_retired||t->host_entry_pins)continue;
        assert(!t->wait_without_arrays&&!t->wait_result_arrays&&!t->retired_depth);
        assert(!t->depth&&!t->frames[0].classic&&!t->results);
    }
    if(!held)assert(!vm->retire_first&&!vm->retire_end&&!vm->retire_rescan);
}
static void growth_and_pins(void) {
    unsigned i;
    Task *t,*last,*low,*boundary;
    vm=setup();
    for(i=0;i<GSC_LIFETIME_TASK_CAPACITY;i++){
        t=born((int)i);
        assert(!t->notify_slot);
    }
    low=task_at(vm,0);boundary=task_at(vm,GSC_LIFETIME_TASK_CAPACITY-1);
    attach(low,1);attach(boundary,0);
    low->host_entry_pins=2;
    boundary->retained_owner_refs=1;
    entity_task_retire(vm,boundary);
    entity_task_retire(vm,low);
    entity_task_retire(vm,low);
    vm->expand_map_tasks=1;
    vm->executing_task=task_at(vm,2);drain();
    vm->executing_task=NULL;vm->entity_entry_depth=1;drain();vm->entity_entry_depth=0;
    assert(low->results&&boundary->retired_depth==1);
    refuse_size=task_directory_bytes(GSC_LIFETIME_TASK_CAPACITY);
    assert(!task_acquire(vm,0)&&vm->error[0]&&!refuse_size&&!vm->extra_capacity);
    assert(vm->task_count==GSC_LIFETIME_TASK_CAPACITY&&vm->retire_first);
    vm->error[0]=0;
    for(i=GSC_LIFETIME_TASK_CAPACITY;i<1031;i++){
        t=born((int)i);
        if(i==128||i==255||i==512||i==1023||i==1024||i==1030){
            attach(t,0);t->retained_owner_refs=1;
            entity_task_retire(vm,t);
        }
    }
    assert(vm->extra_tasks);
    assert(runtime_private_overlap(vm,(char*)vm->extra_tasks+task_directory_bytes(vm->extra_capacity)-1u,1));
    last=task_at(vm,1030);
    assert(!last->notify_slot&&last->directory_slot==1031u);
    drain();assert(released==7&&low->results&&low->retired_depth==1);
    drain();assert(!released);
    --low->host_entry_pins;drain();assert(!released);
    --low->host_entry_pins;drain();assert(released==2);
    drain();assert(!released);
    for(i=0;i<1031;i++)task_at(vm,(int)i)->retained_owner_refs=0;
    gsc_runtime_free(vm);
}
static void reuse_and_cancel(void) {
    int i;
    uint64_t previous;
    Task *a,*b,*c;
    vm=setup();vm->expand_map_tasks=1;
    for(i=0;i<36;i++)born(i);
    a=task_at(vm,3);b=task_at(vm,5);c=task_at(vm,32);
    attach(a,0);attach(b,1);attach(c,0);
    previous=a->serial;
    vm->executing_task=b;
    assert(endon_register(vm,b,NULL,"kill",0,0));
    assert(endon_register(vm,b,NULL,"kill",0,0)&&b->endon_count==1);
    vm->executing_task=c;
    assert(endon_register(vm,c,NULL,"kill",0,0));
    c->status=TASK_SLEEP;
    c->r237_enqueued=1;c->r237_insertion=91;c->wake_ms=50;
    vm->executing_task=NULL;
    entity_task_retire(vm,a);
    assert(born(3)==a&&a->serial>previous);
    attach(a,0);
    b->host_entry_pins=1;endon_cancel(vm,NULL,"other");
    assert(b->status==TASK_READY&&c->status==TASK_SLEEP);
    endon_cancel(vm,NULL,"kill");
    assert(!b->endon_count&&!c->endon_count);
    drain();assert(released==1&&b->results&&c->r237_enqueued&&c->r237_insertion==91);
    assert(a->depth==1&&a->frames[0].classic&&!a->context_retired);
    b->host_entry_pins=0;drain();assert(released==2);
    /* A foreign slot identity cannot authorize a different task. */
    a->directory_slot=5;entity_task_retire(vm,a);
    assert(vm->retire_rescan);drain();assert(released==1);
    assert(task_at(vm,4)->status==TASK_READY);
    a->directory_slot=4;
    assert(born(3)==a&&born(5)==b&&born(32)==c);
    /* A live interpreter consuming its own subscription has no parked
     * stack. It stays runnable and must never enter the reclamation set. */
    attach(a,0);
    vm->executing_task=a;vm->advancing=1;vm->r237_frame_buckets_enabled=1;
    assert(endon_register(vm,a,NULL,"cancel-self",0,0));
    endon_cancel(vm,NULL,"cancel-self");
    assert(a->status==TASK_READY&&a->depth==1&&!a->endon_count&&!a->context_retired);
    vm->executing_task=NULL;vm->advancing=0;drain();assert(!released);
    entity_task_retire(vm,a);
    task_results_clear(a);drain();assert(!released);
    gsc_runtime_free(vm);
}
static void mixed_order(void) {
    enum { COUNT=165, STEPS=3072 };
    int i,step;
    vm=setup();vm->expand_map_tasks=1;
    for(i=0;i<COUNT;i++)born(i);
    for(step=0;step<STEPS;step++){
        unsigned pick=next_random()%COUNT;
        Task *t=task_at(vm,(int)pick);
        if(t->context_retired){
            if(t->host_entry_pins)t->host_entry_pins=0;
            else if(next_random()&1u)entity_task_retire(vm,t);
        }else{
            attach(t,0);
            t->host_entry_pins=(step%9==0);
            entity_task_retire(vm,t);
        }
        if(!(step%7)){
            vm->entity_entry_depth=step%4==0;
            drain();vm->entity_entry_depth=0;
        }
        if(!(step%11)){
            for(i=0;i<COUNT;i++){
                t=task_at(vm,i);
                if(t->context_retired&&!t->host_entry_pins){
                    uint64_t before=t->serial;
                    assert(born(i)==t&&t->serial>before);
                }
            }
        }
    }
    for(i=0;i<COUNT;i++)task_at(vm,i)->host_entry_pins=0;
    drain();drain();
    assert(total>300&&passes>420);
    gsc_runtime_free(vm);
}
int main(void) {
    growth_and_pins();
    reuse_and_cancel();
    mixed_order();
    printf("PASS physical retirement: %d boundaries, %d ordered frees, 1031 slots, Task=%zu ResultsTask=%zu StackTask=%zu\n",
           passes,total,sizeof(Task),sizeof(ResultsTask),sizeof(StackTask));
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "retirement.c").write_text(TEST, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "retirement.c", "src/game/cod1_gsc/gsc_session.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "retirement.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
