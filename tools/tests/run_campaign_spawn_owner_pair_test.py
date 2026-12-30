"""Compare campaign spawn queries with independent source and owner storage checks."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import stage


SESSION = r"""
#include <assert.h>
#include <stdlib.h>
#include "gsc_session.c"

/* Preserve the pre-fusion order as an independent Session reference. */
static uint64_t reference_entry_program(const GscSession *s,uint64_t id,const GscEntityRef *source) {
    if(!s||!source||!gsc_session_spawn_entry_storage_separate(s,source,sizeof(*source))||
       !id||id!=s->view.session_id||!s->busy||!s->runtime||!s->actor_spawn_preparing||
       !s->actor_spawners_enabled||s->abort_requested||s->view.error[0]||
       s->view.state!=GSC_SESSION_RUNNING)return 0;
    return gsc_projected_spawn_entry_program(s->runtime,source);
}

static uint64_t reference_issued_owner_program(const GscSession *s,uint64_t id,
    const GscEntityRef *source,const GscEntityRef *owner,uint64_t serial) {
    if(!s||!source||!owner||
       !gsc_session_spawn_entry_storage_separate(s,source,sizeof(*source))||
       !gsc_session_spawn_entry_storage_separate(s,owner,sizeof(*owner))||
       !id||id!=s->view.session_id||!s->busy||!s->runtime||!s->actor_spawn_preparing||
       !s->actor_spawners_enabled||s->abort_requested||s->view.error[0]||
       s->view.state!=GSC_SESSION_RUNNING)return 0;
    return gsc_spawn_issued_owner_program(s->runtime,source,owner,serial);
}

uint64_t run_session_case(GscRuntime *r,const GscEntityRef *a,const GscEntityRef *b,
                          int issued,int mode,int reference) {
    static GscSession *s;
    uint64_t id=29,serial=47;
    const GscSession *active;
    if(!s){s=calloc(1,sizeof(*s));assert(s);}
    if(mode<0){free(s);s=NULL;return 0;}
    active=s;
    s->view.state=GSC_SESSION_RUNNING;
    s->runtime=r;
    s->busy=s->actor_spawn_preparing=s->actor_spawners_enabled=1;
    s->abort_requested=s->view.error[0]=0;
    s->view.session_id=id;
    switch(mode){
        case 0:break;
        case 1:active=NULL;break;
        case 2:id=0;break;
        case 3:++id;break;
        case 4:s->busy=0;break;
        case 5:s->runtime=NULL;break;
        case 6:s->actor_spawn_preparing=0;break;
        case 7:s->actor_spawners_enabled=0;break;
        case 8:s->abort_requested=1;break;
        case 9:s->view.error[0]='x';break;
        case 10:s->view.state=GSC_SESSION_RUNNING+1;break;
        case 11:a=&s->actor_graph_source;break;
        case 12:a=NULL;break;
        case 13:b=NULL;break;
        case 14:b=&s->actor_graph_row;break;
        case 15:serial=0;break;
        case 16:++serial;break;
        case 17:a=(const GscEntityRef*)r;break;
        case 18:b=(const GscEntityRef*)r;break;
        case 19:b=a;break;
        case 20:a=b;break;
        default:assert(0);
    }
    if(issued)return reference?reference_issued_owner_program(active,id,a,b,serial):
        gsc_session_spawn_issued_owner_program(active,id,a,b,serial);
    return reference?reference_entry_program(active,id,a):
        gsc_session_spawn_entry_program(active,id,a);
}
"""

TEST = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
static unsigned walks,queries,refusals,pairs,session_cases,shallow,frame_hits;
#include "gsc_fixture.c"
void G_Printf(const char*fmt,...){(void)fmt;}
uint64_t run_session_case(GscRuntime*,const GscEntityRef*,const GscEntityRef*,int,int,int);

static GscRuntime *vm;
static GscProgram program;
static Func fn;
static Task *task,*last;
static const GscEntityRef source={71,1,29},owner={71,2,43};
static int budget=99;
static unsigned owner_calls;
/* A pure identity query never dispatches the issued execution certificate. */
static int owner_current(const GscEntityRef *ref,uint64_t serial) {
    ++owner_calls;
    return serial==47&&state_ref_equal(ref,&owner);
}

static int original_stack_private(const GscRuntime*r,const void*p,size_t size){
 uintptr_t start=(uintptr_t)p;int n,f;
 if(!p||!size)return 0;
 if(stack_wait_archive_private(r,p,size))return 1;
 if(stack_strings_private(&r->stack_strings,p,size))return 1;
 if(start>UINTPTR_MAX-size)return 1;
 if(!r->stack_owners_lo||start>r->stack_owners_hi||
    (start<r->stack_owners_lo&&size<=r->stack_owners_lo-start))return 0;
 for(n=0;n<r->task_count;n++){
  const Task *t=task_at(r,n);int owned;
  if(!t)continue;
  owned=placed_owned_depth(t);if(owned<0||owned>MAX_FRAMES)return 1;
  if(t->stack&&(Cod1ModelStringOverlap(p,size,t->stack,sizeof(*t->stack))||
      Cod1ModelStringOverlap(p,size,t->stack->values,(size_t)t->stack->capacity*sizeof(*t->stack->values))))return 1;
  for(f=0;f<owned;f++){
   const Frame *frame=t->frames+f;
   if(frame->compact&&Cod1ModelStringOverlap(p,size,frame->compact,stack_local_frame_bytes(frame)))return 1;
   if(frame->classic&&Cod1ModelStringOverlap(p,size,frame->classic,sizeof(*frame->classic)))return 1;
  }
 }
 return 0;
}

static void span_matrix(const void **p,int count) {
    const size_t n=sizeof(source);
    int i,j;
    for(i=0;i<count;++i){
        assert(original_stack_private(vm,p[i],n)==stack_frame_owners_private(vm,p[i],n));
        for(j=0;j<count;++j){
            int valid=gsc_runtime_storage_separate(vm,p[i],n)&&gsc_runtime_storage_separate(vm,p[j],n);
            walks=queries=0;
            assert(valid==spawn_owner_storage_separate(vm,p[i],p[j]));
            assert(walks<=1&&queries<=2&&!vm->error[0]);++pairs;
        }
    }
}

static void boundary_cases(void) {
    const void *p[128];
    int count=0,i;
    uintptr_t lo=(uintptr_t)&source,hi=lo+sizeof(source)-1;
    const size_t n=sizeof(source);
    const int limits[][2]={{0,0},{MAX_FRAMES,0},{0,MAX_FRAMES},{MAX_FRAMES+1,0},
                            {0,MAX_FRAMES+1},{-1,-1},{1,0},{0,1}};
    uintptr_t before=vm->stack_owners_lo,after=vm->stack_owners_hi;
    /* Only the storage gate sees these numeric addresses, never a dereference. */
    p[count++]=NULL;p[count++]=(const void*)1;
    p[count++]=(const void*)(UINTPTR_MAX-n);p[count++]=(const void*)(UINTPTR_MAX-n+1);
    p[count++]=(const void*)UINTPTR_MAX;p[count++]=&source;p[count++]=&owner;
    p[count++]=(const void*)(lo-n);p[count++]=(const void*)(lo-n+1);
    p[count++]=(const void*)hi;p[count++]=(const void*)(hi+1);
    p[count++]=vm;p[count++]=task;p[count++]=last;
    vm->stack_owners_lo=lo;vm->stack_owners_hi=hi;
    for(i=0;i<(int)(sizeof(limits)/sizeof(limits[0]));++i){
        last->depth=limits[i][0];last->retired_depth=limits[i][1];
        span_matrix(p,count);
    }
    last->depth=MAX_FRAMES+1;last->retired_depth=0;
    assert(spawn_owner_storage_separate(vm,p[7],p[10]));
    assert(!spawn_owner_storage_separate(vm,p[7],p[8]));
    assert(!spawn_owner_storage_separate(vm,p[9],p[10]));
    last->depth=0;
    assert(spawn_owner_storage_separate(vm,p[8],p[9]));
    vm->stack_owners_lo=before;vm->stack_owners_hi=after;
}

static void private_cases(void) {
    const void *p[96];
    int count=0;
    StackLocalLayout layout={0};
    Frame *ff=&last->frames[0],*cf=&last->frames[1];
    size_t locals=stack_local_storage_bytes(&layout);
    StackWaitArchive *ar=calloc(1,sizeof(*ar));
    unsigned char *scratch=calloc(1,199);
    ClassicFrameStorage *classic;
    assert(ar&&scratch&&locals);
    ar->bytes=sizeof(*ar);vm->stack_wait_archives=ar;
    vm->r243_controller_capture=(void*)scratch;
    vm->r243_controller_capture_bytes=199;
    last->stack=calloc(1,sizeof(*last->stack));assert(last->stack);
    last->stack->capacity=11;
    last->stack->values=calloc(11,sizeof(*last->stack->values));assert(last->stack->values);
    ff->classic=classic=calloc(1,sizeof(*classic));
    cf->compact=calloc(1,locals);assert(cf->compact&&classic);
    stack_local_init_storage(cf->compact,&layout,&vm->stack_strings);
    vm->classic_spare=calloc(1,sizeof(*classic));assert(vm->classic_spare);
    assert(stack_strings_grow(&vm->stack_strings));
    last->depth=2;
    p[count++]=&source;p[count++]=&owner;
    p[count++]=&vm->actor_spawn_issued.owner;
#define SEAL(base,bytes) do{ \
        uintptr_t address=(uintptr_t)(base),end=address+(bytes)-1; \
        p[count++]=(const void*)address; p[count++]=(const void*)end; \
        p[count++]=(const void*)(address-sizeof(source)+1); \
        assert(!gsc_runtime_storage_separate(vm,(const void*)end,sizeof(source))); \
        assert(!spawn_owner_storage_separate(vm,&source,(const void*)end)); \
        assert(!spawn_owner_storage_separate(vm,(const void*)address,&owner)); \
    }while(0)
    SEAL(ar,ar->bytes);SEAL(scratch,199);SEAL(last->stack,sizeof(*last->stack));
    SEAL(last->stack->values,11*sizeof(*last->stack->values));
    SEAL(ff->classic,sizeof(*classic));SEAL(cf->compact,locals);
    SEAL(vm->classic_spare,sizeof(*classic));
    SEAL(vm->stack_strings.atoms,vm->stack_strings.capacity*sizeof(*vm->stack_strings.atoms));
    SEAL(vm->stack_strings.buckets,vm->stack_strings.capacity*sizeof(*vm->stack_strings.buckets));
#undef SEAL
    span_matrix(p,count);
    task_retire_frames(last);assert(!last->depth&&last->retired_depth==2);
    span_matrix(p,count);
    assert(!spawn_owner_storage_separate(vm,&source,(void*)classic));
    ff->classic=NULL;
    assert(spawn_owner_storage_separate(vm,&source,(void*)classic));
    ff->classic=classic;
    assert(!spawn_owner_storage_separate(vm,&source,(void*)classic));
    last->retired_depth=0;
    free(classic);ff->classic=NULL;
    free(cf->compact);cf->compact=NULL;
    free(last->stack->values);free(last->stack);last->stack=NULL;
    vm->r243_controller_capture=NULL;vm->r243_controller_capture_bytes=0;free(scratch);
    vm->stack_wait_archives=NULL;free(ar);
}

static void session_matrix(void) {
    unsigned busy,issued;
    int mode;
    uint64_t expected,got;
    uint64_t token=gsc_runtime_program_identity(vm);
    char reason[sizeof(vm->error)];
    assert(token);
    for(busy=0;busy<2;++busy)for(issued=0;issued<2;++issued)for(mode=0;mode<=20;++mode){
        unsigned n;
        vm->actor_spawn_preparing_used=issued;
        vm->state_arena_busy=busy;
        vm->error[0]=0;
        walks=queries=refusals=0;
        expected=run_session_case(vm,&source,&owner,issued,mode,1);
        n=refusals;
        strcpy(reason,vm->error);
        if(!mode&&!busy)assert(expected==token&&walks==(issued?3:2)&&queries==(issued?4:2));
        if(busy)assert(!expected);
        vm->error[0]=0;
        walks=queries=refusals=0;
        got=run_session_case(vm,&source,&owner,issued,mode,0);
        assert(expected==got&&n==refusals&&!strcmp(reason,vm->error));
        if(!mode&&!busy)assert(got==token&&walks==1&&queries==(issued?2:1));
        if(!mode&&busy)assert(n==1&&reason[0]);
        ++session_cases;
    }
    vm->error[0]=0;vm->state_arena_busy=0;
    vm->actor_spawn_preparing_used=1;
    ++vm->actor_spawn_issued.owner.generation;
    assert(!run_session_case(vm,&source,&owner,1,0,0));
    --vm->actor_spawn_issued.owner.generation;
    assert(token==run_session_case(vm,&source,&owner,1,0,0));
    ++vm->actor_spawn_preparing_serial;
    assert(!run_session_case(vm,&source,&owner,1,0,0));
    --vm->actor_spawn_preparing_serial;
    run_session_case(NULL,NULL,NULL,0,-1,0);
}

/* Add an empty interval containing every real allocation in this process.
 * No object is dereferenced at either synthetic end. The storage checker
 * only compares these addresses. New publications must narrow it before
 * the following query, even for an already active Task and serial. */
static void gap_start(void) {
    vm->stack_owners_lo=vm->stack_owners_hi=0;
    vm->stack_gap_left=vm->stack_gap_right=0;
    stack_owners_track(vm,(const void*)(uintptr_t)1,1);
    stack_owners_track(vm,(const void*)(UINTPTR_MAX-1),1);
    assert(vm->stack_gap_left==1&&vm->stack_gap_right==UINTPTR_MAX-1);
}
static void gap_cases(void) {
    const size_t n=sizeof(source);
    const uintptr_t split=(uintptr_t)&r243_time_root_registry;
    uintptr_t low=vm->stack_owners_lo,high=vm->stack_owners_hi;
    uintptr_t left=vm->stack_gap_left,right=vm->stack_gap_right;
    StackLocalLayout layout={0};
    size_t bytes=stack_local_storage_bytes(&layout);
    StackLocalFrame *compact=calloc(1,bytes);
    ClassicFrameStorage *classic=calloc(1,sizeof(*classic));
    StackTask *operands=calloc(1,sizeof(*operands));
    StackWaitArchive *ar=calloc(1,sizeof(*ar));
    const void *p[32];
    int count=0;
    assert(ar&&compact&&classic&&operands);
    operands->capacity=11;
    operands->values=calloc(11,sizeof(*operands->values));assert(operands->values);
    stack_local_init_storage(compact,&layout,&vm->stack_strings);
    assert(!last->depth&&!last->retired_depth&&!last->stack&&!vm->stack_wait_archives);
    assert(!vm->stack_gap_right); /* Manually supplied outer envelope. */
    gap_start();
    assert(stack_owner_gap_contains(vm,&source,n)&&stack_owner_gap_contains(vm,&owner,n));
    assert(!stack_owner_gap_contains(vm,(const void*)(uintptr_t)1,n));
    assert(stack_owner_gap_contains(vm,(const void*)(uintptr_t)2,n));
    assert(stack_owner_gap_contains(vm,(const void*)(UINTPTR_MAX-1-n),n));
    assert(!stack_owner_gap_contains(vm,(const void*)(UINTPTR_MAX-n),n));
    /* The prefix, wait archive and arena gates still precede the interval. */
    ar->bytes=sizeof(*ar);vm->stack_wait_archives=ar;
    shallow=0;
    assert(!gsc_runtime_storage_separate(vm,ar,n));
    assert(!spawn_owner_storage_separate(vm,&source,(const GscEntityRef*)ar));
    assert(!gsc_runtime_storage_separate(vm,&r243_time_root_registry,sizeof(void*)));
    assert(!gsc_runtime_storage_separate(vm,&vm->stack_gap_left,1));
    assert(!shallow);vm->stack_wait_archives=NULL;
    assert(gsc_runtime_storage_separate(vm,&source,n)&&shallow==1);
    assert(spawn_owner_storage_separate(vm,&source,&owner)&&shallow==2);
    /* Keep every invalid-depth refusal in the historical envelope. */
    last->depth=MAX_FRAMES+1;
    assert(!gsc_runtime_storage_separate(vm,&source,n));
    last->depth=0;last->retired_depth=MAX_FRAMES+1;
    assert(!spawn_owner_storage_separate(vm,&source,&owner));
    last->depth=last->retired_depth=-1;
    assert(!gsc_runtime_storage_separate(vm,&owner,n));
    last->depth=0;last->retired_depth=-1;
    assert(gsc_runtime_storage_separate(vm,&owner,n));
    last->retired_depth=0;
    {
        int count_before=vm->task_count;
        Task *extra[1]={last};
        assert(!vm->extra_capacity&&!vm->extra_tasks&&vm->lifetime_enabled);
        vm->lifetime_tasks[1]=NULL;
        vm->extra_tasks=extra;vm->task_count=GSC_LIFETIME_TASK_CAPACITY+1;
        last->retired_depth=MAX_FRAMES+1;
        assert(stack_frame_owners_private(vm,&owner,n));
        last->retired_depth=0;
        assert(!stack_frame_owners_private(vm,&owner,n));
        vm->lifetime_tasks[1]=last;vm->extra_tasks=NULL;vm->task_count=count_before;
    }
    shallow=0;session_matrix();assert(shallow>0);
    /* Empty under one query, live on the very next query. */
    assert(gsc_runtime_storage_separate(vm,classic,sizeof(*classic)));
    stack_owners_track(vm,classic,sizeof(*classic));
    last->frames[0].classic=classic;last->depth=1;
    assert(!stack_owner_gap_contains(vm,classic,sizeof(*classic)));
    shallow=frame_hits=0;
    assert(!gsc_runtime_storage_separate(vm,classic,1)&&!shallow&&frame_hits);
    assert(!spawn_owner_storage_separate(vm,&source,(const GscEntityRef*)classic));
    assert(!spawn_owner_storage_separate(vm,(const GscEntityRef*)classic,&owner));
    /* The split itself always stays in the open interval until covered. */
    assert(stack_owner_gap_contains(vm,(const void*)split,1));
    shallow=frame_hits=0;
    assert(!stack_frame_owners_private(vm,(const void*)split,1)&&shallow==1&&!frame_hits);
    stack_owners_track(vm,compact,bytes);
    last->frames[1].compact=compact;last->depth=2;
    stack_owners_track(vm,operands,sizeof(*operands));
    stack_owners_track(vm,operands->values,(size_t)operands->capacity*sizeof(*operands->values));
    last->stack=operands;
#define EDGES(base,size) do{ \
        uintptr_t first=(uintptr_t)(base),end=first+(size); \
        p[count++]=(const void*)(first-n);p[count++]=(const void*)(first-n+1); \
        p[count++]=(base);p[count++]=(const void*)(end-1);p[count++]=(const void*)end; \
        assert(!stack_owner_gap_contains(vm,(base),1)); \
        assert(!stack_owner_gap_contains(vm,(const void*)(end-1),1)); \
        assert(!gsc_runtime_storage_separate(vm,(const void*)(end-1),1)); \
    }while(0)
    EDGES(classic,sizeof(*classic));
    EDGES(compact,bytes);
    EDGES(operands,sizeof(*operands));
    EDGES(operands->values,(size_t)operands->capacity*sizeof(*operands->values));
#undef EDGES
    p[count++]=&source;p[count++]=&owner;
    p[count++]=(const void*)split;p[count++]=NULL;
    p[count++]=(const void*)(UINTPTR_MAX-n+1);
    span_matrix(p,count);
    task_retire_frames(last);assert(last->retired_depth==2);
    span_matrix(p,count);
    last->frames[0].classic=NULL;
    assert(gsc_runtime_storage_separate(vm,classic,1));
    last->frames[0].classic=classic;
    assert(!gsc_runtime_storage_separate(vm,classic,1));
    last->frames[0].classic=NULL;last->frames[1].compact=NULL;
    last->retired_depth=0;last->stack=NULL;
    assert(gsc_runtime_storage_separate(vm,classic,1));
    /* A real range crossing the split or overflowing saturates to fallback. */
    stack_owners_track(vm,(const void*)(split-1),3);
    assert(!vm->stack_gap_right);
    stack_owners_track(vm,classic,sizeof(*classic));assert(!vm->stack_gap_right);
    shallow=0;
    assert(spawn_owner_storage_separate(vm,&source,&owner)&&!shallow);
    gap_start();
    stack_owners_track(vm,(const void*)(UINTPTR_MAX-3),8);
    assert(!vm->stack_gap_right);
    vm->stack_owners_lo=low;vm->stack_owners_hi=high;
    vm->stack_gap_left=left;vm->stack_gap_right=right;
    free(ar);free(compact);free(classic);free(operands->values);free(operands);
    puts("PASS stack owner gap, paired and single checks, publication, retirement, invalid depths and reentry");
}

int main(void) {
    vm=calloc(1,sizeof(*vm));assert(vm);
    program.funcs=&fn;program.func_count=program.func_capacity=program.linked=1;
    program.function_program_token=199;
    vm->program=&program;
    vm->lifetime_enabled=vm->expand_map_tasks=vm->results_enabled=1;
    vm->r237_frame_buckets_enabled=vm->r243_thread_start_enabled=vm->r238_array_value_cow_enabled=1;
    vm->native_readonly_scan=vm->map_actor_animations_enabled=1;
    vm->next_serial=1;
    task=task_acquire(vm,0);assert(task);task->serial=vm->next_serial++;
    task->status=TASK_READY;
    last=task_acquire(vm,0);assert(last&&last!=task);last->serial=vm->next_serial++;
    last->status=TASK_READY;
    vm->started=vm->advancing=1;vm->execution_budget=&budget;
    vm->executing_task=vm->actor_spawn_preparing=task;
    vm->actor_spawn_preparing_serial=task->serial;
    vm->actor_spawn_preparing_source=source;
    vm->actor_spawn_issued.owner=owner;vm->actor_spawn_issued.current=owner_current;vm->actor_spawn_issued.serial=47;
    vm->stack_owners_lo=1;vm->stack_owners_hi=UINTPTR_MAX;
    boundary_cases();private_cases();session_matrix();gap_cases();
    assert(!owner_calls);
    vm->actor_spawn_preparing=vm->executing_task=NULL;
    vm->execution_budget=NULL;vm->advancing=0;
    gsc_runtime_free(vm);
    printf("PASS %u storage pairs, %u Session queries, live, retired, spare, archive, reentry\n",pairs,session_cases);
    return 0;
}
"""


def count_entry(folder, filename, signature, counter):
    unit = folder / "src/game/cod1_gsc" / filename
    data = unit.read_text(encoding="utf-8")
    assert data.count(signature) == 1
    offset = data.index("{", data.index(signature)) + 1
    unit.write_text(data[:offset] + " ++" + counter + ";" + data[offset:], encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        # Instrument the staged translation unit only. Release builds have no counters.
        for symbol, count in (("stack_owner_query", "queries"), ("stack_owner_walk", "walks"),
                              ("stack_owner_depth_invalid", "shallow"), ("stack_owner_hits", "frame_hits")):
            count_entry(path, "gsc_vm_placed_cohort.inc", "int " + symbol + "(", count)
        count_entry(path, "gsc_fixture.c", "static int rfail(GscRuntime *r,", "refusals")
        (path / "session_case.c").write_text(SESSION, encoding="utf-8")
        (path / "spawn_pair.c").write_text(TEST, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "spawn_pair.c", "session_case.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "spawn_pair.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
