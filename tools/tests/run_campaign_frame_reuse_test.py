"""Verify exclusive reuse of the classic local bank after ordinary VM returns."""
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
static void *allocate_block(size_t n,size_t size){
    if(n*size==block){
        ++allocs;
        if(reject)return NULL;
    }
    return calloc(n,size);
}
static void free_block(void *data){
    if(tracked&&data==tracked){++frees;tracked=NULL;}
    free(data);
}
#define GSC_RUNTIME_CALLOC allocate_block
#define GSC_RUNTIME_FREE free_block
#include "gsc_fixture.c"
void G_Printf(const char*fmt,...){(void)fmt;}

static GscProgram program;
static Func fn;
static ClassicFrameStorage zero;
static GscRuntime *vm;
static Task *task;

static void start(void){
    vm=calloc(1,sizeof(*vm));assert(vm);
    vm->program=&program;
    vm->lifetime_enabled=vm->expand_map_tasks=vm->results_enabled=1;
    vm->r237_frame_buckets_enabled=vm->r243_thread_start_enabled=vm->r238_array_value_cow_enabled=1;
    vm->native_readonly_scan=vm->map_actor_animations_enabled=1;
    vm->next_serial=1;
    task=task_acquire(vm,0);assert(task);
    task->serial=vm->next_serial++;
    task->results=calloc(1,sizeof(*task->results));assert(task->results);
    vm->executing_task=task;
}
static void finish(void){
    vm->executing_task=NULL;
    gsc_runtime_free(vm);
    vm=NULL;
}
static void guard(ClassicFrameStorage *base){
    char *tail=(char*)base+sizeof(*base)-1;
    assert(runtime_private_overlap(vm,base,1)&&runtime_private_overlap(vm,tail,1));
    assert(!gsc_runtime_r243_controller_storage_separate(vm,base,1));
    assert(!gsc_runtime_r243_controller_storage_separate(vm,tail,1));
}
static Frame *push(void){
    assert(push_frame(vm,task,0,NULL,0,NULL,0));
    Frame *f=&task->frames[task->depth-1];
    assert(f->classic&&!f->compact&&!f->local_count&&!f->loop_count);
    assert(f->allocation==task->frame_sequence&&!memcmp(f->classic,&zero,block));
    guard(f->classic);
    return f;
}
static void populate(Frame *f,int count){
    int i;char name[64];
    Value value;
    memset(&value,0x55,sizeof(value));
    value.kind=V_STRING;strcpy(value.str,"ready");
    for(i=0;i<count;++i){
        sprintf(name,"local_%02d",i);
        assert(frame_local_reserve(vm,f,name,0)==i);
        frame_classic_value_store(f,i,&value);
        assert(frame_local_reserve(vm,f,name,0)==i);
    }
    memset(f->classic->loops,0x57,sizeof(f->classic->loops));
    f->loop_count=count%MAX_CONTROL_DEPTH;
}
static void pop(void){
    const int depth=task->depth;
    const uint64_t serial=task->frame_sequence;
    assert(r243_pop_normal_frame(vm,task,0));
    assert(task->depth==depth-1&&!task->frames[depth-1].classic);
    assert(task->frame_sequence==serial&&!task->frames[depth-1].allocation);
}
static void reuse(void){
    int n,m;Frame *base,*child;
    start();
    base=push();populate(base,MAX_LOCALS);
    for(n=0;n<=MAX_LOCALS;++n){
        for(m=0;m<=MAX_LOCALS;++m){
            child=push();
            assert(child->classic!=base->classic&&!vm->classic_spare);
            if(!tracked)tracked=child->classic;
            assert(tracked==child->classic&&allocs==2&&!frees);
            populate(child,n);pop();
            assert(vm->classic_spare==tracked&&!memcmp(tracked,&zero,block));
            guard(tracked);
            reject=1;
            child=push();assert(child->classic==tracked&&!vm->classic_spare);
            populate(child,m);pop();
            reject=0;
            assert(!memcmp(tracked,&zero,block)&&!frees&&allocs==2);
            assert(!strcmp(base->classic->locals[31].value.str,"ready"));
        }
    }
    pop();
    assert(vm->classic_spare==tracked&&!frees);
    finish();
    assert(!tracked&&frees==1);
}
static void fallback(void){
    int i;
    for(i=0;i<5;i++){
        int was=frees;
        start();tracked=push()->classic;
        if(i==0)vm->native_readonly_scan=0;
        if(i==1)vm->expand_map_tasks=0;
        if(i==2)vm->map_actor_animations_enabled=0;
        if(i==3)vm->executing_task=NULL;
        if(i==4)task->frames[0].local_count=MAX_LOCALS+1;
        pop();assert(!vm->classic_spare&&frees==was+1&&!tracked);
        finish();
    }
    start();tracked=push()->classic;
    task_retire_frames(task);assert(!task->depth&&task->retired_depth==1);
    guard(tracked);assert(!vm->classic_spare);
    task_frames_clear(task);assert(!tracked&&!vm->classic_spare);finish();

    start();tracked=push()->classic;pop();
    vm->native_readonly_scan=0;reject=1;
    assert(!push_frame(vm,task,0,NULL,0,NULL,0));
    assert(!task->depth&&vm->error[0]&&vm->classic_spare==tracked);
    reject=0;
    finish();assert(!tracked);
}
int main(void){
    program.funcs=&fn;program.func_count=program.func_capacity=1;program.linked=1;
    block=sizeof(ClassicFrameStorage);
    reuse();fallback();
    printf("PASS 1089 classic local counts, nested returns, privacy, retirement, refusal and release, bytes=%zu\n",block);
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
        (path / "local_bank.c").write_text(TEST, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "local_bank.c", "src/game/cod1_gsc/gsc_session.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "local_bank.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
