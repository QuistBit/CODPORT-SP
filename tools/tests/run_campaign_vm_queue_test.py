"""Compare the R237 campaign queue with the independent R53 full-directory path."""
import argparse
from pathlib import Path
import subprocess
import tempfile
from run_campaign_vehicle_event_test import stage

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "gsc_fixture.c"

void __cdecl G_Printf(const char*fmt,...){(void)fmt;}

enum { STOP, TIMER, EVENT, SIGNAL, CHILD, SAME, FUNCTIONS };
static GscProgram program;
static Expr expr[3];
static Instr code[12];
static Func funcs[FUNCTIONS];
static char modules[1][MAX_MODULE_PATH]={"queue_test"};
static GscRuntime *vm[2];
static GscR237Profile53 profile;
static uint64_t ticks,requests[2][4096],denied;
static int calls[2],side,pauses,inject,checks,ready,expired_calls;
static uint64_t clock_read(void){return ++ticks;}
static int map_current(uint64_t n){
    assert(n&&calls[side]<(int)(sizeof(requests[side])/sizeof(uint64_t)));
    requests[side][calls[side]++]=n;
    return n!=denied;
}
static int expire(void){
    if(inject){
        assert(notify_internal(vm[side],"drop"));
    }
    ++expired_calls;
    return pauses;
}
static void setup(void){
    int i;
    program.linked=program.r237_frame_buckets_selected=1;
    program.modules=modules;program.module_count=1;
    program.funcs=funcs;program.func_count=FUNCTIONS;
    program.expr=expr;program.expr_count=3;
    program.code=code;program.code_count=12;
    expr[0]=(Expr){.kind=E_NUMBER,.integer=1,.number=1,.integer_value=1};
    expr[1].kind=E_STRING;strcpy(expr[1].name,"resume");
    expr[2]=(Expr){.kind=E_NUMBER,.integer=1};
    for(i=0;i<FUNCTIONS;i++){
        funcs[i].start=i*2;funcs[i].end=i*2+2;
        code[i*2+1]=(Instr){.kind=I_RETURN,.expr=0};
    }
    code[2*STOP]=(Instr){.kind=I_RETURN,.expr=0};
    code[2*TIMER]=(Instr){.kind=I_WAIT,.expr=0};
    code[2*EVENT]=(Instr){.kind=I_WAITER,.argc=1,.args={1},.expr=1};
    code[2*SIGNAL]=(Instr){.kind=I_NOTIFY,.argc=1,.args={1},.expr=1};
    code[2*CHILD]=(Instr){.kind=I_THREAD,.target=TIMER};
    code[2*SAME]=(Instr){.kind=I_WAIT,.expr=2};
    profile.clock=clock_read;profile.hz=1000000;
}
static GscRuntime *make(int payloads){
    GscRuntime *r=calloc(1,sizeof(*r));assert(r);
    r->program=&program;
    r->lifetime_enabled=r->expand_map_tasks=r->r237_frame_buckets_enabled=1;
    r->r243_controller_enabled=r->r243_thread_start_enabled=r->r243_same_bucket_wait_enabled=1;
    r->events_enabled=r->endon_enabled=r->results_enabled=r->flow_enabled=r->state_enabled=1;
    r->event_payloads_enabled=payloads;
    r->next_serial=1;r->entity_sequence_busy=r->advancing=1;
    assert(r243_time_root_construct(r)&&r237_owner_stamp(r));
    r->entity_sequence_busy=r->advancing=0;r->started=1;r->next_blast_wait_serial=1;
    return r;
}
static void pair(int payloads){
    vm[0]=make(payloads);vm[1]=make(payloads);
    assert(r237_owner_stamp(vm[0])!=r237_owner_stamp(vm[1]));
    denied=0;inject=0;pauses=1;
}
static void done(void){
    for(side=0;side<2;side++)gsc_runtime_free(vm[side]);
    assert(!r243_time_root_registry);
}
static Task *create(GscRuntime *r,int fn,int cancel){
    int i;Task *t=NULL;Value self={0};uint64_t id=r->next_serial;
    self.kind=V_LEVEL;
    assert(spawn(r,fn,NULL,0,&self,0));
    for(i=0;i<r->task_count;i++)if(task_at(r,i)->serial==id)t=task_at(r,i);
    assert(t&&t->r237_enqueued&&t->status==TASK_READY);
    t->map_certificate.current=map_current;t->map_certificate.receipt=id;
    if(cancel){
        r->executing_task=t;
        assert(endon_register(r,t,NULL,"drop",0,0));
        r->executing_task=NULL;
    }
    return t;
}
static void match(void){
    int i,j;GscRuntime *a=vm[0],*b=vm[1];
    assert(!strcmp(a->error,b->error)&&a->task_count==b->task_count&&a->next_serial==b->next_serial);
    assert(a->r237_frame_open==b->r237_frame_open&&a->r237_frame_generation==b->r237_frame_generation);
    assert(a->r237_frame_budget==b->r237_frame_budget&&a->now_ms==b->now_ms);
    assert(r237_bucket(a)==r237_bucket(b)&&r237_insertion_next(a)==r237_insertion_next(b));
    assert(calls[0]==calls[1]&&!memcmp(requests[0],requests[1],calls[0]*sizeof(uint64_t)));
    calls[0]=calls[1]=0;
    for(i=0;i<a->task_count;i++){
        Task *x=task_at(a,i),*y=task_at(b,i);
        assert(x->status==y->status&&x->depth==y->depth&&x->retired_depth==y->retired_depth&&x->serial==y->serial);
        assert(x->context_retired==y->context_retired&&x->wake_ms==y->wake_ms&&x->r237_enqueued==y->r237_enqueued);
        assert(x->r237_insertion==y->r237_insertion&&x->event_count==y->event_count&&!strcmp(x->event,y->event));
        assert(x->endon_count==y->endon_count&&x->map_certificate.receipt==y->map_certificate.receipt);
        assert((x->r243_time_root_incarnation==r237_owner_stamp(a))==
               (y->r243_time_root_incarnation==r237_owner_stamp(b)));
        for(j=0;j<x->depth;j++)assert(x->frames[j].pc==y->frames[j].pc&&x->frames[j].fn==y->frames[j].fn);
    }
    ++checks;
}
static void add(int fn,int cancel){
    for(side=0;side<2;side++)create(vm[side],fn,cancel);
    match();
}
static void notify(const char *event){
    for(side=0;side<2;side++)assert(notify_internal(vm[side],event));
    match();
}
static void begin(int target){
    for(side=0;side<2;side++){
        uint64_t gen;
        assert(gsc_r237_frame_begin(vm[side],target,&gen));
    }
    match();
}
static int step(int exclusive){
    int ok[2],count[2];uint64_t before=profile.dispatches;
    for(side=0;side<2;side++){
        GscRuntime *r=vm[side];
        expired_calls=0;
        ok[side]=r237_frame_phase_slice53(r,r->r237_frame_generation,exclusive,expire,side?NULL:&profile);
        count[side]=expired_calls;
        if(!ok[side])fprintf(stderr,"side=%d now=%d cursor=%d %s\n",side,r->now_ms,r237_bucket(r),r->error);
    }
    match();
    assert(ok[0]&&ok[0]==ok[1]&&count[0]==count[1]&&profile.dispatches-before==(uint64_t)count[0]);
    assert(vm[0]->live_queue.changes.state==R54D_INVALID);
    assert(vm[1]->live_queue.changes.state==R54D_READY);
    if(ok[1]==1){
        R54Dirty *d=&vm[1]->live_queue.changes;
        size_t slot;
        assert(!d->count);
        for(slot=0;slot<d->slots;slot++){
            const Task *t=task_at(vm[1],(int)slot);
            assert(R54D_VerifyRow(d,slot,t->status==TASK_READY||t->status==TASK_SLEEP,
                t->r237_enqueued,t->r243_time_root_incarnation,t->serial,t->r237_insertion,t->wake_ms));
        }
        ++ready;
    }
    return ok[1];
}
static void drain(int exclusive){while(step(exclusive)==2){}}
static void exercise(int payloads){
    int i;
    pair(payloads);
    /* Bootstrap tasks predate expand_map_tasks and have no notify slot. */
    vm[0]->expand_map_tasks=vm[1]->expand_map_tasks=0;
    add(TIMER,0);
    assert(task_at(vm[1],0)->directory_slot==1&&!task_at(vm[1],0)->notify_slot);
    vm[0]->expand_map_tasks=vm[1]->expand_map_tasks=1;
    add(EVENT,1);add(EVENT,0);add(STOP,0);
    begin(1000);
    assert(step(0)==2&&task_at(vm[1],3)->status==TASK_DEAD);
    assert(step(0)==2&&task_at(vm[1],2)->status==TASK_EVENT);
    drain(0);
    assert(task_at(vm[1],1)->status==TASK_EVENT&&task_at(vm[1],0)->wake_ms==1000);
    notify("resume");notify("drop");
    assert(task_at(vm[1],1)->status==TASK_DEAD&&task_at(vm[1],1)->r237_enqueued);
    add(SAME,0);assert(task_at(vm[1],1)->serial==5);
    add(CHILD,0);drain(0);
    assert(vm[1]->next_serial==8);
    drain(1);
    assert(r237_bucket(vm[1])==1000&&task_at(vm[1],0)->status==TASK_SLEEP);
    add(STOP,1);add(STOP,0);inject=1;begin(1001);
    assert(step(0)==2);inject=0;
    drain(0);drain(1);
    for(i=0;i<24;i++){
        int j;
        add(TIMER,1);add(EVENT,i%3==0);add(SAME,0);
        if(i%2)add(CHILD,0);
        if(i%3==0)add(SIGNAL,0);
        if(i%4==0){denied=vm[0]->next_serial;add(STOP,0);}
        for(side=0;side<2;side++){
            GscRuntime *r=vm[side];
            for(j=r->task_count-1;j>=0;j--){
                Task *t=task_at(r,j);
                if(t->status==TASK_READY&&t->r237_enqueued){
                    uint64_t issued=r237_insertion_next(r);
                    assert(r237_queue_offer(r,t,t->wake_ms,0)&&r237_insertion_next(r)==issued);
                    break;
                }
            }
        }
        match();pauses=i%3!=0;
        begin(vm[1]->now_ms+180+(i%3)*70);drain(0);
        if(i%3!=1)notify("resume");
        if(i%2==0)notify("drop");
        drain(0);drain(1);denied=0;
    }
    notify("resume");begin(vm[1]->now_ms+2000);drain(0);drain(1);done();
}

static void malformed(int which){
    int ok[2],budget[2]={1000,1000},next[2]={-1,-1};
    pair(1);
    add(TIMER,0);add(TIMER,0);
    for(side=0;side<2;side++){
        GscRuntime *r=vm[side];
        Task *x=task_at(r,0),*y=task_at(r,1);
        switch(which){
            case 0:x->r237_insertion=y->r237_insertion;break;
            case 1:x->wake_ms=-1;break;
            case 2:x->r237_enqueued=0;break;
            case 3:x->r243_time_root_incarnation=0;break;
            case 4:x->wake_ms=0x1000000;break;
            case 5:x->r237_insertion=0;break;
        }
        ok[side]=r237_drain_bucket_core54(r,budget+side,NULL,next+side,side?NULL:&profile);
        assert(!ok[side]&&r->error[0]);
    }
    assert(budget[0]==budget[1]&&next[0]==next[1]);match();
    assert(strstr(vm[1]->error,which?"invalid queue ownership":"duplicate queue insertion identity"));
    done();
}
/* Corrupt live ownership only in this test. Rejection must come from the
 * same original full-directory check, including non-head dirty records. */
static void changed(int which){
    int ok[2],budget[2]={1000,1000},next[2]={-1,-1};
    pair(1);
    add(TIMER,0);add(TIMER,0);begin(1);drain(0);drain(1);
    for(side=0;side<2;side++){
        GscRuntime *r=vm[side];
        Task *x=task_at(r,0),*y=task_at(r,1);
        R243TimeRoot *root=r->r243_time_root;
        if(which<3)r54_dirty_mark_task(r,y);
        switch(which){
            case 0:y->r243_time_root_incarnation=0;break;
            case 1:y->r237_enqueued=0;break;
            case 2:
                y->r237_insertion=x->r237_insertion;
                assert(r237_bucket_set(r,1000,r237_owner_stamp(r)));
                break;
            case 3:x->wake_ms=-1;break; /* an unmarked stale head */
            case 4:r->r243_time_root=vm[!side]->r243_time_root;break;
        }
        ok[side]=r237_drain_bucket_core54(r,budget+side,NULL,next+side,side?NULL:&profile);
        r->r243_time_root=root;
        assert(!ok[side]&&r->error[0]);
    }
    assert(budget[0]==budget[1]&&next[0]==next[1]);match();
    assert(strstr(vm[1]->error,which==2?"duplicate queue insertion identity":
                  which==4?"drain time-root retired":"invalid queue ownership"));
    done();
}
static void large_directory(void){
    int i,budget=1000,next=-1;
    GscRuntime *r=make(1);
    Task *a=NULL,*b=NULL;
    for(i=0;i<NOTIFY_SLOTS+3;i++){
        Task *t=task_acquire(r,0);assert(t);
        t->serial=r->next_serial++;t->status=TASK_EVENT;
        if(!i){a=t;t->status=TASK_SLEEP;assert(r237_queue_offer(r,t,900,0));}
        if(i==NOTIFY_SLOTS-1){
            assert(r237_drain_bucket_core54(r,&budget,NULL,&next,NULL)&&next==900);
            assert(r->live_queue.changes.state==R54D_READY);
        }
        if(i==NOTIFY_SLOTS){b=t;t->status=TASK_SLEEP;assert(r237_queue_offer(r,t,800,0));}
    }
    assert(a&&b&&b->directory_slot==NOTIFY_SLOTS+1&&!b->notify_slot);
    assert(r237_drain_bucket_core54(r,&budget,NULL,&next,NULL)&&next==800);
    assert(r->live_queue.changes.state==R54D_READY&&r->live_queue.changes.slots==NOTIFY_SLOTS);
    entity_task_retire(r,b);
    assert(r237_drain_bucket_core54(r,&budget,NULL,&next,NULL)&&next==900);
    entity_task_retire(r,a);
    assert(r237_drain_bucket_core54(r,&budget,NULL,&next,NULL)&&next==INT32_MAX);
    gsc_runtime_free(r);
}
int main(void){
    int i;
    _set_abort_behavior(0,_WRITE_ABORT_MSG|_CALL_REPORTFAULT);_set_error_mode(_OUT_TO_STDERR);
    setup();
    exercise(0);exercise(1);
    for(i=0;i<6;i++)malformed(i);
    for(i=0;i<5;i++)changed(i);
    large_directory();
    assert(checks>100&&profile.dispatches>100&&ready>100);
    printf("R237 parity: %d boundaries, %llu reference dispatches, %d complete queue audits, %llu reference visits, %zu bytes per Runtime\n",
        checks,(unsigned long long)profile.dispatches,ready,(unsigned long long)profile.examined,sizeof(R237LiveQueue));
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
        (path / "queue.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "queue.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "queue.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
