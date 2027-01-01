"""Exercise map notify's conservative source directory against physical scans."""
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
void G_Printf(const char*fmt,...) {(void)fmt;}
static GscProgram program;
static GscRuntime *vm;
static volatile int sink;
static int checks;
static VmEventSource entity(unsigned slot) {
    GscEntityRef ref={0};ref.slot=slot;ref.epoch=7;ref.generation=3;
    return event_source(&ref,0);
}
static void setup_vm(void) {
    vm=calloc(1,sizeof(*vm));assert(vm);vm->program=&program;
    vm->lifetime_enabled=vm->expand_map_tasks=vm->r237_frame_buckets_enabled=1;
    vm->waittillmatch_enabled=vm->endon_enabled=1;
    vm->next_serial=vm->next_blast_wait_serial=vm->r237_next_insertion=1;
}
static Task *fresh(void) {
    Task *t=task_acquire(vm,0);assert(t);
    t->serial=vm->next_serial++;t->status=TASK_READY;t->depth=1;
    assert(t->notify_slot>0&&task_at(vm,t->notify_slot-1)==t);
    return t;
}
static void wait_for(Task *t,const VmEventSource *s,const char *event) {
    event_store_waiter(t,s);str_copy(t->event,sizeof(t->event),event);
    t->blast_wait_serial=vm->next_blast_wait_serial++;
    event_wait_commit(vm,t);
}
static void subscribe(Task *t,const VmEventSource *s,const char *event) {
    vm->executing_task=t;
    assert(endon_register_source(vm,t,s,event,0));
    vm->executing_task=NULL;
}
static void check(const VmEventSource *s,const char *event) {
    int i,k=notify_next(vm,s,0),count=0;
    for(i=0;i<vm->task_count;i++){
        Task *t=task_at(vm,i);
        int hit=payload_matches_source(t,s,event)||endon_position(vm,t,s,event)>=0;
        if(hit)assert(i==k);
        if(k==i){k=notify_next(vm,s,i+1);count++;}
        assert(k>i);
        checks++;
    }
    assert(k==vm->task_count);
    if(vm->notify_untracked||!vm->r237_frame_buckets_enabled)assert(count==vm->task_count);
}
static int fence(void *context) {
    Task *t=context;
    assert(t->status==TASK_EVENT);t->status=TASK_DEAD;
    return 1;
}
static void dispatch(int walk) {
    int i,n;
    VmEventSource a=entity(45),b=entity(106);
    Task *p,*q,*z,*cancel,*late;
    setup_vm();p=fresh();q=fresh();z=fresh();cancel=fresh();
    for(i=4;i<140;i++)wait_for(fresh(),&b,"arrive");
    late=fresh();wait_for(q,&a,"arrive");wait_for(p,&a,"arrive");
    wait_for(z,&a,"keep");subscribe(cancel,&a,"arrive");wait_for(cancel,&a,"arrive");
    wait_for(late,&a,"arrive");
    assert(!vm->notify_untracked);
    vm->notify_untracked=walk;
    n=payload_deliver_source(vm,&a,"arrive",NULL,0,1,NULL,fence,late);
    assert(n==2&&q->status==TASK_READY&&p->status==TASK_READY);
    assert(q->r237_enqueued&&p->r237_enqueued&&p->r237_insertion<q->r237_insertion);
    assert(z->status==TASK_EVENT&&cancel->status==TASK_DEAD&&late->status==TASK_DEAD);
    for(i=4;i<140;i++)assert(task_at(vm,i)->status==TASK_EVENT);
    assert(!vm->error[0]);
    gsc_runtime_free(vm);
}
static void filtered(int walk) {
    VmEventSource s=entity(45);
    Task *p,*q,*z,*path;
    Value value={0};
    setup_vm();p=fresh();q=fresh();z=fresh();path=fresh();
    vm->executing_task=p;value.kind=V_NUMBER;value.number=5;
    assert(waittillmatch_register(vm,p,p->frames,&s,"filter",&value,1,1));
    vm->executing_task=q;
    assert(payload_register(vm,q,q->frames,&s,"filter",NULL,1,1));
    vm->executing_task=z;s.scope=EVENT_VEHICLE_NODE;
    assert(payload_register(vm,z,z->frames,&s,"filter",NULL,1,1));
    vm->executing_task=path;s.scope=EVENT_PATH_NODE;
    s.node=(GscNodeRef){s.vehicle.epoch,s.vehicle.index,s.vehicle.generation};
    assert(payload_register(vm,path,path->frames,&s,"filter",NULL,1,1));
    vm->executing_task=NULL;
    assert(!vm->notify_untracked);
    vm->notify_untracked=walk;
    check(&s,"filter");
    s.node.generation++;
    assert(payload_deliver_source(vm,&s,"filter",NULL,0,1,NULL,NULL,NULL)==0);
    s.node.generation--;
    assert(payload_deliver_source(vm,&s,"filter",NULL,0,1,NULL,NULL,NULL)==1);
    assert(path->r237_enqueued&&z->status==TASK_EVENT&&p->status==TASK_EVENT&&q->status==TASK_EVENT);
    s=entity(45);s.scope=EVENT_VEHICLE_NODE;
    check(&s,"filter");
    assert(payload_deliver_source(vm,&s,"filter",NULL,0,1,NULL,NULL,NULL)==1);
    assert(z->r237_enqueued&&p->status==TASK_EVENT&&q->status==TASK_EVENT);
    s=entity(45);value.number=7;
    assert(payload_deliver_source(vm,&s,"filter",&value,1,1,NULL,NULL,NULL)==1);
    assert(q->r237_enqueued&&p->status==TASK_EVENT);
    value.number=5;
    assert(payload_deliver_source(vm,&s,"filter",&value,1,1,NULL,NULL,NULL)==1);
    assert(p->r237_enqueued);
    assert(!vm->error[0]);
    gsc_runtime_free(vm);
}
static void measure(int full) {
    int i;VmEventSource src;
    LARGE_INTEGER hz,begin,end;
    vm->notify_untracked=full;
    QueryPerformanceFrequency(&hz);
    QueryPerformanceCounter(&begin);
    for(i=0;i<2000;i++){
        src=entity(200+i%120);
        sink+=payload_deliver_source(vm,&src,"unregistered",NULL,0,1,NULL,NULL,NULL);
    }
    QueryPerformanceCounter(&end);
    assert(!sink&&!vm->error[0]);
    printf("delivery=%s calls=2000 us=%.1f\n",full?"full":"index",
        1e6*(end.QuadPart-begin.QuadPart)/hz.QuadPart);
    vm->notify_untracked=0;
}
int main(void) {
    int i;
    Task *t,*prior;
    VmEventSource s,level=event_source(NULL,0),object=event_source(NULL,9);
    setup_vm();
    for(i=0;i<32;i++)assert(notify_first_bit(1u<<i)==(unsigned)i);
    for(i=0;i<604;i++) {
        t=fresh();s=entity(i%91+80);
        if(i%3==0)subscribe(t,&s,"quit");
        if(i%7==0)subscribe(t,&object,"quit");
        if(i%9==0)subscribe(t,&level,"quit");
        if(i%13==0)subscribe(t,&s,"go");
        s=entity((i*5)%109+80);
        wait_for(t,i%10==0?&level:i%11==0?&object:&s,"go");
    }
    assert(vm->task_count==604&&!vm->notify_untracked);
    for(i=0;i<350;i++){
        s=entity(i);check(&s,"go");check(&s,"quit");
        s.entity.generation++;check(&s,"go");
    }
    check(&level,"go");check(&level,"quit");check(&object,"quit");
    s.scope=EVENT_VEHICLE_NODE;check(&s,"go");
    s=entity(93);vm->r237_frame_buckets_enabled=0;check(&s,"go");vm->r237_frame_buckets_enabled=1;
    vm->task_owners.tracked--;
    assert(notify_next(vm,&s,0)==0&&notify_next(vm,&s,128)==128);
    vm->task_owners.tracked++;
    for(i=0;i<604;i+=31) {
        prior=task_at(vm,i);prior->status=TASK_DEAD;
        t=fresh();assert(t==prior&&t->notify_slot==i+1);
        s=entity(604-i);subscribe(t,&s,"quit");wait_for(t,&s,"go");
        check(&s,"go");
    }
    assert(!vm->notify_untracked);
#ifndef __SANITIZE_ADDRESS__
    for(i=0;i<7;i++){measure(i&1);measure(!(i&1));}
#endif
    t=task_at(vm,10);t->notify_slot=4;wait_for(t,&s,"go");
    assert(vm->notify_untracked);check(&s,"go");
    gsc_runtime_free(vm);
    dispatch(0);dispatch(1);filtered(0);filtered(1);
    printf("PASS physical comparisons=%d slot reuse, collisions, endon, queue order and fence cancellation\n",checks);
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
        (path / "events.c").write_text(TEST, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "events.c", "src/game/cod1_gsc/gsc_session.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "events.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
