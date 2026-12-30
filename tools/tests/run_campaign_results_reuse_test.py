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
static void check_free(void *data);
static void free_block(void *data) {
    check_free(data);
    if(tracked && data==tracked) {++frees;tracked=NULL;}
    free(data);
}
#define GSC_RUNTIME_CALLOC allocate_block
#define GSC_RUNTIME_FREE free_block
#include "gsc_fixture.c"
/* These fixtures do not enter nested R243 dispatch. Retain the exact
 * single-block checks including a null slot after a transfer. */
static ResultsTask *single_empty(const GscRuntime *r){
    const ResultsPool *pool=&r->results_pool;
    assert(pool->count<=1 && (pool->empty[0]!=NULL)==(pool->count!=0));
    return pool->empty[0];
}
void G_Printf(const char*fmt,...) {(void)fmt;}
static GscProgram program;
static Task task,other;
static GscRuntime *vm;
static ResultsTask clean;
static int budget=512;

static ResultsTask *held[R243_THREAD_DEPTH+1];
static int retiring;
static void check_free(void *data) {
    unsigned i;
    if(!retiring || !data)return;
    for(i=0;i<=R243_THREAD_DEPTH;i++)if(data==held[i]){
        /* The allocator must no longer see this block or a stale slot.
         * All remaining blocks still belong to the same VM. */
        assert(retiring==(int)i+1 && vm->results_pool.count==i);
        assert(!vm->results_pool.empty[i] && !results_pool_overlap(vm,data,1));
        if(i)assert(results_pool_overlap(vm,(char*)held[0]+block-1,1));
        held[i]=NULL;--retiring;
        return;
    }
}
static void shutdown_full_pool(void){
    unsigned i;
    vm=calloc(1,sizeof(*vm));assert(vm);
    vm->program=&program;
    vm->lifetime_enabled=vm->expand_map_tasks=1;
    vm->results_pool.peak=R243_THREAD_DEPTH;
    for(i=0;i<=R243_THREAD_DEPTH;i++){
        held[i]=calloc(1,block);assert(held[i]);
        assert(results_pool_room(vm));
        results_push_empty(vm,held[i]);
    }
    assert(!results_pool_room(vm));
    retiring=R243_THREAD_DEPTH+1;
    gsc_runtime_free(vm);
    assert(!retiring);
    for(i=0;i<=R243_THREAD_DEPTH;i++)assert(!held[i]);
    puts("PASS 33 private slots retired before their allocator callbacks");
}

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
    assert(!task.results && single_empty(vm)==first && !memcmp(first,&clean,block));
    assert(runtime_private_overlap(vm,(char*)first+block-1,1));
    acquire(&other);
    assert(other.results==first&&!single_empty(vm)&&allocs==1&&!frees);
    other.results->active[3]=1;
    other.results->node_count=2;
    other.results->nodes[0].phase=23;
    other.results->pending[3].argument=1;
    acquire(&task);
    assert(task.results!=first&&allocs==2);
    memset(task.results,0xab,block);
    task_results_finish(vm,&task);
    assert(single_empty(vm) && single_empty(vm)!=first);
    other.status=TASK_EVENT;
    results_take_spare(vm,&other);
    assert(other.results==first&&other.results->active[3]&&other.results->node_count==2);
    assert(other.results->nodes[0].phase==23&&other.results->pending[3].argument==1);
    other.status=TASK_DEAD;
    task_results_finish(vm,&other);
    assert(frees==1&&!other.results);
    acquire(&task);
    assert(!memcmp(task.results,&clean,block)&&!single_empty(vm));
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
            assert(!task.results&&single_empty(vm)==s);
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
        assert(!task.results&&!single_empty(vm)&&frees==old+1);
        vm->expand_map_tasks=vm->lifetime_enabled=1;
        task.retained_owner_refs=task.retained_archive_refs=task.context_retired=0;vm->error[0]=0;
        acquire(&task);
    }
    tracked=task.results;old=frees;
    task_results_finish(vm,&task);
    assert(single_empty(vm)==tracked);
    vm->origin_method_busy=1;
    gsc_runtime_free(vm);
    assert(vm->error[0]&&single_empty(vm)==tracked&&frees==old);
    vm->origin_method_busy=0;vm->error[0]=0;
    gsc_runtime_free(vm);
    assert(!tracked&&frees==old+1);
    vm=calloc(1,sizeof(*vm));assert(vm);
    vm->program=&program;vm->lifetime_enabled=vm->expand_map_tasks=1;
    reject=1;
    assert(!run_task_results(vm,&task,&budget));
    assert(strstr(vm->error,"continuation allocation failed")&&!task.results&&!single_empty(vm));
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
        assert(next && next!=slot && !single_empty(vm) && slot->results==tracked);
        assert(((unsigned char*)p)[block-1]==0x55);
        next->status=TASK_DEAD;
    }
    slot->status=TASK_DEAD;
    old=frees;prior=allocs;
    assert(task_acquire(vm,0)==slot);
    assert(!slot->results && p==single_empty(vm) && tracked==p && frees==old);
    assert(!memcmp(p,&clean,block));
    assert(runtime_private_overlap(vm,p,1));
    assert(runtime_private_overlap(vm,(char*)p+block-1,1));
    slot->status=TASK_READY;
    owner=task_acquire(vm,0);assert(owner && owner!=slot);
    reject=1;
    acquire(owner);reject=0;
    assert(owner->results==p && !single_empty(vm) && allocs==prior);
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
        spare=i==7?calloc(1,block):NULL;
        if(i==7){assert(spare);results_push_empty(vm,spare);}
        assert(i!=7 || spare);
        assert(task_acquire(vm,0)==slot);
        assert(!tracked && old+1==frees && !slot->results && single_empty(vm)==spare);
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
    assert(task_acquire(vm,0)==slot && single_empty(vm)==p);
    assert(!memcmp(p,&clean,block) && owner->results->active[0]==1);
    gsc_runtime_free(vm);
    assert(!tracked && old+1==frees);
    puts("PASS physical slot reuse, pins, references, nested consumption, dirty cancellation, directory growth");
}


/* Simulate a previous high-water mark with all nodes popped, all statements
 * complete and every byte in the two visited ranges dirty. */
static void suspended_slot(Task *slot,int nodes,int frames) {
    ResultsTask *s;
    acquire(slot);s=slot->results;
    assert(!memcmp(s,&clean,block));
    slot->serial=vm->next_serial++;
    slot->status=nodes&1?TASK_SLEEP:TASK_EVENT;
    slot->depth=1;slot->frame_sequence=frames+4;
    s->written_nodes=(unsigned char)nodes;s->written_frames=(unsigned char)frames;
    memset(s->nodes,0x33,nodes*sizeof(s->nodes[0]));
    memset(s->pending,0x55,frames*sizeof(s->pending[0]));
    vm->executing_task=slot;
    results_mark_suspension(vm,slot);
    vm->executing_task=NULL;
    assert(s->suspended_nodes==nodes&&s->suspended_frames==frames);
    slot->status=TASK_DEAD;
    task_retire_frames(slot);
    slot->context_retired=1;
}
static void suspension_check(void) {
    typedef struct {
        int count;
        unsigned char active[MAX_FRAMES],nodes,frames;
        ResultsNode first;
    } OriginalHeader;
    Task *slot;ResultsTask *s;int n,f,i;size_t first,last;
    _Static_assert(offsetof(OriginalHeader,first)==offsetof(ResultsTask,nodes),"same node offset");
    vm=calloc(1,sizeof(*vm));assert(vm);
    vm->program=&program;
    vm->lifetime_enabled=vm->expand_map_tasks=vm->results_enabled=1;
    vm->r237_frame_buckets_enabled=vm->r243_thread_start_enabled=vm->r238_array_value_cow_enabled=1;
    vm->native_readonly_scan=vm->map_actor_animations_enabled=1;vm->next_serial=1;
    slot=task_acquire(vm,0);assert(slot);
    for(n=0;n<=RESULTS_EXPR_CAPACITY;++n)for(f=1;f<=MAX_FRAMES;++f){
        suspended_slot(slot,n,f);s=slot->results;
        assert(results_reclaim_prefix(vm,slot,&first,&last)==s->pending);
        assert(first==offsetof(ResultsTask,nodes)+n*sizeof(s->nodes[0]));
        assert(last==f*sizeof(s->pending[0]));
        assert(task_acquire(vm,0)==slot&&single_empty(vm)==s);
        assert(!memcmp(s,&clean,block));
    }
    for(i=0;i<16;++i){
        suspended_slot(slot,4,2);s=slot->results;
        switch(i){
            case 0:s->suspended_frames=0;break;
            case 1:s->suspended_nodes++;break;
            case 2:s->written_frames++;break;
            case 3:s->node_count=1;break;
            case 4:s->active[MAX_FRAMES-1]=1;break;
            case 5:vm->native_readonly_scan=0;break;
            case 6:slot->retired_depth=0;break;
            case 7:slot->depth=1;break;
            case 8:slot->context_retired=0;break;
            case 9:vm->map_actor_animations_enabled=0;break;
            case 10:slot->serial=0;break;
            case 11:slot->frame_sequence=1;break;
            case 12:s->written_nodes=s->suspended_nodes=RESULTS_EXPR_CAPACITY+1;break;
            case 13:s->written_frames=s->suspended_frames=MAX_FRAMES+1;break;
            case 14:vm->r237_frame_buckets_enabled=0;break;
            case 15:
                /* A fresh entry must revoke its old suspension before using
                 * its first frame, even when the frame has already gone. */
                slot->status=TASK_READY;slot->context_retired=0;
                assert(run_task_results(vm,slot,&budget));
                assert(!s->suspended_nodes&&!s->suspended_frames);
                slot->context_retired=1;break;
        }
        ((unsigned char*)s)[block-1]=0x7d;
        assert(!results_reclaim_prefix(vm,slot,&first,&last));
        assert(task_acquire(vm,0)==slot&&single_empty(vm)==s);
        assert(!memcmp(s,&clean,block));
        vm->native_readonly_scan=vm->map_actor_animations_enabled=vm->r237_frame_buckets_enabled=1;
    }
    /* A yield inside a script expression, or a suspended loop condition,
     * must not issue a receipt in the first place. */
    acquire(slot);s=slot->results;slot->frame_sequence=2;slot->depth=1;slot->serial=vm->next_serial++;
    s->written_nodes=1;s->written_frames=1;
    slot->status=TASK_EVENT;vm->executing_task=slot;
    s->node_count=1;results_mark_suspension(vm,slot);assert(!s->suspended_frames);
    s->node_count=0;s->active[0]=1;results_mark_suspension(vm,slot);assert(!s->suspended_frames);
    s->active[0]=0;slot->status=TASK_READY;results_mark_suspension(vm,slot);assert(!s->suspended_frames);
    slot->status=TASK_SLEEP;vm->executing_task=NULL;
    results_mark_suspension(vm,slot);assert(!s->suspended_frames);
    slot->status=TASK_DEAD;task_retire_frames(slot);slot->context_retired=1;
    assert(task_acquire(vm,0)==slot&&single_empty(vm)==s);
    assert(!memcmp(s,&clean,block));
    gsc_runtime_free(vm);
    puts("PASS interrupted vs completed suspension, all high-water marks and final bytes");
}

static void queue_cancelled_slot(Task *slot,int wake) {
    ResultsTask *s;
    acquire(slot);s=slot->results;
    assert(!memcmp(s,&clean,block));
    slot->serial=vm->next_serial++;
    slot->status=TASK_SLEEP;slot->depth=1;slot->frame_sequence=4;
    s->written_nodes=3;s->written_frames=2;
    memset(s->nodes,0x33,3*sizeof(s->nodes[0]));
    memset(s->pending,0x55,2*sizeof(s->pending[0]));
    vm->executing_task=slot;
    results_mark_suspension(vm,slot);
    vm->executing_task=NULL;
    assert(s->suspended_nodes==3&&s->suspended_frames==2);
    assert(r237_queue_offer(vm,slot,wake,0));
    entity_task_retire(vm,slot);
    assert(slot->status==TASK_DEAD&&slot->context_retired&&slot->retired_depth==1);
    assert(slot->r237_enqueued&&slot->r237_insertion&&slot->r243_time_root_incarnation);
}
static void queue_check(void) {
    Task *slot,*peer,*nested;
    int i,old,prior,next;
    uint64_t stamp,insertion;
    vm=calloc(1,sizeof(*vm));assert(vm);
    vm->program=&program;program.linked=1;
    vm->lifetime_enabled=vm->expand_map_tasks=vm->results_enabled=1;
    vm->r237_frame_buckets_enabled=vm->r243_thread_start_enabled=vm->r238_array_value_cow_enabled=1;
    vm->native_readonly_scan=vm->map_actor_animations_enabled=vm->r243_controller_enabled=1;
    vm->next_serial=1;vm->entity_sequence_busy=vm->advancing=1;
    assert(r243_time_root_construct(vm));
    vm->entity_sequence_busy=vm->advancing=0;
    stamp=r237_owner_stamp(vm);assert(stamp);
    slot=task_acquire(vm,0);assert(slot);
    peer=task_acquire(vm,0);assert(peer&&peer!=slot);
    peer->serial=vm->next_serial++;
    peer->status=TASK_SLEEP;
    assert(r237_queue_offer(vm,peer,123,0));
    insertion=peer->r237_insertion;
    for(i=0;i<24;i++){
        ResultsTask *released,*occupied=NULL;
        uint64_t previous,issued;
        queue_cancelled_slot(slot,i==0?0:i==1?0xffffff:41);
        previous=slot->serial;issued=slot->r237_insertion;
        released=tracked=slot->results;old=frees;
        next=-1;
        assert(r237_drain_bucket_core54(vm,&budget,NULL,&next,NULL)&&next==123);
        switch(i){
            case 0:case 1:case 2:break; /* current, latest and future key */
            case 3:slot->r237_enqueued=2;break;
            case 4:slot->serial=0;break;
            case 5:slot->serial=vm->next_serial;break;
            case 6:slot->r237_insertion=0;break;
            case 7:slot->r237_insertion=r237_insertion_next(vm);break;
            case 8:slot->r243_time_root_incarnation=0;break;
            case 9:slot->r243_time_root_incarnation++;break;
            case 10:vm->r243_time_root->closing=1;break;
            case 11:vm->r243_time_root->bucket=42;break;
            case 12:slot->wake_ms=-1;break;
            case 13:slot->wake_ms=0x1000000;break;
            case 14:released->suspended_frames=0;break;
            case 15:released->suspended_nodes++;break;
            case 16:released->active[0]=1;break;
            case 17:slot->delivery_next=peer;break;
            case 18:vm->array_dispatch_root=slot;break;
            case 19:vm->map_model_start_root=slot;break;
            case 20:vm->native_readonly_scan=0;break;
            case 21:slot->context_retired=0;break;
            case 22:vm->r243_thread_start_enabled=0;break;
            case 23:occupied=calloc(1,block);assert(occupied);results_push_empty(vm,occupied);break;
        }
        assert(task_acquire(vm,0)==slot);
        assert(!slot->results&&!slot->serial&&!slot->r237_enqueued&&
               !slot->r237_insertion&&!slot->r243_time_root_incarnation);
        vm->r243_time_root->closing=vm->r243_time_root->bucket=0;
        vm->array_dispatch_root=vm->map_model_start_root=NULL;
        vm->native_readonly_scan=vm->r243_thread_start_enabled=1;
        if(i<3){
            assert(tracked==released&&frees==old&&single_empty(vm)==released);
            assert(!memcmp(released,&clean,block));
        }else assert(!tracked&&frees==old+1&&single_empty(vm)==occupied);
        /* Its new birth takes a different deadline. The live peer must
         * retain its own queue identity across both the old and new birth. */
        slot->status=TASK_SLEEP;slot->serial=vm->next_serial++;
        assert(slot->serial!=previous&&r237_queue_offer(vm,slot,109,0));
        assert(slot->r237_insertion>issued&&slot->r243_time_root_incarnation==stamp);
        next=-1;
        assert(r237_drain_bucket_core54(vm,&budget,NULL,&next,NULL)&&next==109);
        assert(peer->r237_insertion==insertion&&peer->r237_enqueued&&peer->wake_ms==123);
        if(i<3){
            nested=task_acquire(vm,0);assert(nested&&nested!=slot&&nested!=peer);
            prior=allocs;reject=1;acquire(nested);reject=0;
            assert(nested->results==released&&allocs==prior&&!single_empty(vm)&&!slot->results);
            task_results_clear(nested);assert(!tracked&&frees==old+1);
        }
        entity_task_retire(vm,slot);assert(task_acquire(vm,0)==slot);
    }
    assert(!vm->error[0]);
    gsc_runtime_free(vm);program.linked=0;
    puts("PASS cancelled queue, 3 transfers, 21 refusals, live peer and new birth");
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
    suspension_check();
    queue_check();
    shutdown_full_pool();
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
