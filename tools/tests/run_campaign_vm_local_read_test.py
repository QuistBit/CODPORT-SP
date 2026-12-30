"""Exercise adjacent VM operand reads with and without native ownership."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, stage

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "gsc_fixture.c"
/* These fixtures do not enter nested R243 dispatch. Retain the exact
 * single-block checks including a null slot after a transfer. */
static ResultsTask *single_empty(const GscRuntime *r){
    const ResultsPool *pool=&r->results_pool;
    assert(pool->count<=1 && (pool->empty[0]!=NULL)==(pool->count!=0));
    return pool->empty[0];
}

void __cdecl G_Printf(const char*fmt,...){(void)fmt;}

static GscRuntime runtime;
static GscProgram program;
static ResultsTask continuation;
static Instr instructions[10];
static Expr expressions[8];
static StateField fields[4];
static Func functions[3];
static char formals[4][64]={"a","b","c","d"};
static int owners,actors,allocations,live,host_reads,fail_read,stale_peer,retire_guard;
static int classify(void*user,const GscEntityRef*ref,const char*name,char*error,size_t size){
    assert(!user&&ref->slot==5&&ref->generation==1&&!strcmp(name,"mark"));
    ++host_reads;
    if(fail_read)live=0;
    if(retire_guard)stale_peer=1;
    return GSC_ENTITY_FIELD_DYNAMIC;
}
static uint64_t ticks;
static uint64_t clock_read(void){return ++ticks;}
static int active(void){return 1;}
static int developer(uint64_t receipt){return receipt==7;}
static int animation(uint64_t receipt){return receipt==51;}
static int number_effect;
static int owner(uint64_t receipt){
    int effect=number_effect;
    ++owners;number_effect=0;
    if(effect==1)live=0;
    if(effect==2||effect==3||effect==4)stale_peer=1;
    if(effect==5){
        Value v={0};scalar_integer(&v,17);
        assert(assignment(&runtime,runtime.executing_task->frames,"x",v,0));
    }
    if(effect==6)runtime.native_readonly_scan=0;
    if(effect==7)return 0;
    return receipt==51;
}
static int actor(const GscEntityRef*ref,uint64_t serial){
    ++actors;
    return live&&ref->generation==1&&serial==13;
}
static int validate(void*arg,const GscEntityRef*ref){
    ++allocations;
    return !arg&&ref->generation==1&&!(stale_peer&&ref->slot==6);
}
static Task* bind_task(int native){
    GscRuntime *r=&runtime;
    GscProgram *g=&program;
    Task*t=r->tasks;
    memset(t,0,sizeof(*t));memset(&continuation,0,sizeof(continuation));
    live=1;owners=actors=allocations=host_reads=fail_read=0;ticks=0;
    memset(fields,0,sizeof(fields));
    r->state_fields=fields;r->state_field_capacity=4;r->state_field_scan_end_plus1=0;
    r->entity_fields_enabled=1;r->entity_fields.classify=classify;
    r->program=g;r->state_enabled=r->flow_enabled=r->results_enabled=1;
    r->started=r->advancing=1;r->executing_task=t;r->task_count=1;
    t->serial=1;t->status=TASK_READY;t->results=&continuation;
    g->developer_selected=g->map_developer_selected=1;
    g->developer.certificate.current=developer;g->developer.certificate.receipt=7;
    g->animation_namespace_selected=r->animation_namespace_enabled=r->anim_data_enabled=1;
    r->anim_data.receipt=51;r->anim_data.current=animation;
    r->animation_namespace.map_certificate=r->anim_data;
    r->animation_namespace.program=g;r->animation_namespace.identity=31;
    r->animation_namespace.runtime_identity=r->array_token=17;
    r->readonly_context.frame_active=active;r->readonly_context.actor_current=actor;
    r->readonly_context.map.receipt=51;r->readonly_context.map.current=owner;
    r->readonly_context.animation=r->anim_data;
    r->readonly_context.developer=g->developer.certificate;
    r->map_actor_animations_enabled=r->entities_enabled=1;r->native_readonly_scan=native;
    r->entities.validate=r->readonly_entity_validate=validate;
    t->map_certificate=r->readonly_context.map;t->certificate.serial=13;
    t->certificate.current=actor;
    t->certificate.owner.slot=5;t->certificate.owner.generation=1;t->certificate.owner.epoch=51;
    t->initial_self.kind=V_ENTITY;t->initial_self.entity=t->certificate.owner;
    return t;
}
enum { EMPTY_RETURN, FOUR_ARGUMENTS, ADD_ASSIGN, WAIT_ARGUMENT, FIELD_ARGUMENT, FIELD_STORE, METHOD_ONE, METHOD_FOUR, VECTOR,
       NUMBER_ZERO, NUMBER_ONE, NUMBER_FOUR, NUMBER_WAIT, NUMBER_FIELD };
static void assemble(int mode){
    int i,argc=mode==EMPTY_RETURN?0:4;
    Instr *code=instructions;
    Expr *e=expressions;
    Func *fn=functions;
    memset(code,0,sizeof(instructions));memset(e,0,sizeof(expressions));memset(fn,0,sizeof(functions));
    program.expr=e;program.expr_count=8;program.code=code;program.code_count=9;
    program.funcs=fn;program.func_count=3;
    e[0].kind=E_NUMBER;e[0].integer=1;e[0].number=1;e[0].integer_value=1;
    e[1].kind=E_VAR;strcpy(e[1].name,"x");
    e[2].kind=E_VAR;strcpy(e[2].name,"a");
    e[3].kind=E_SCOPED_CALL;e[3].target=2;
    e[4].kind=E_VAR;strcpy(e[4].name,"self");
    e[5].kind=E_FIELD;e[5].a=4;strcpy(e[5].name,"mark");
    e[6].kind=E_METHOD_CALL;e[6].a=4;e[6].argc=mode==METHOD_ONE?1:4;
    e[6].receiver_binding_kind=GSC_RECEIVER_TARGET_LOCAL_SCRIPT;e[6].receiver_script_target=1;
    e[7].kind=E_VECTOR;e[7].argc=3;
    runtime.native_queries_enabled=mode>=NUMBER_ZERO;
    if(mode>=NUMBER_ZERO){
        e[6].argc=mode==NUMBER_ZERO?0:mode==NUMBER_ONE?1:4;
        e[6].receiver_binding_kind=GSC_RECEIVER_TARGET_ENTITY_NATIVE;
        e[6].receiver_native_target=ENTITY_METHOD_GETNUMBER;
        e[6].receiver_script_target=e[6].receiver_event_target=-1;
        strcpy(e[6].name,"getentitynumber");
        if(mode==NUMBER_WAIT)e[6].args[2]=3;
        if(mode==NUMBER_FIELD)e[6].args[2]=5;
    }
    code[0].kind=I_SET;strcpy(code[0].name,"x");code[0].expr=0;
    for(i=1;i<=4;i++){
        if(mode>=NUMBER_WAIT&&i>1){code[i].kind=I_EMPTY;continue;}
        if(mode==METHOD_ONE||mode==METHOD_FOUR||mode==VECTOR||mode>=NUMBER_ZERO){
            code[i].kind=I_SET;strcpy(code[i].name,"x");code[i].expr=mode==VECTOR?7:6;
        }else if(mode==FIELD_STORE){
            code[i].kind=I_GAME_SET;code[i].dest=5;code[i].expr=0;
        }else if(mode==ADD_ASSIGN){
            code[i].kind=I_MUTATE;code[i].op=GSC_MUT_ADD;code[i].dest=1;code[i].expr=0;
        }else{
            code[i].kind=I_CALL;code[i].target=1;code[i].argc=argc;
        }
    }
    if(mode==WAIT_ARGUMENT)code[1].args[2]=3;
    if(mode==FIELD_ARGUMENT)code[1].args[2]=5;
    code[5].kind=I_RETURN;code[5].expr=mode==FIELD_STORE?5:1;
    code[6].kind=I_RETURN;code[6].expr=2;
    code[7].kind=I_WAIT;code[7].expr=0;
    code[8].kind=I_RETURN;code[8].expr=0;
    fn[0].end=6;fn[1].start=6;fn[1].end=6+(argc!=0);
    fn[1].argc=argc;fn[1].params=formals;
    fn[2].start=7;fn[2].end=9;
}
typedef struct {int maps,certs,reads,steps;} Counts;
/* A four-argument native call is sleeping inside source argument 2.
 * Slot 3 is complete, slot 2 is reserved and the receiver is unread. */
static void expect_pending_number(const ResultsNode *call){
    assert(!call->phase&&!call->receiver_guard&&call->receiver.kind==V_UNDEFINED);
    assert(call->argument==2&&call->args[3].kind==V_NUMBER&&call->args[3].number==1);
    for(int k=0;k<3;k++)assert(call->args[k].kind==V_UNDEFINED);
}
static Counts check(int mode,int native,int observe,int retire){
    Task*t=bind_task(native);
    GscBreakdown55 scope={0};
    int budget=8000;
    Value result={0};
    assemble(mode);
    scope.clock=clock_read;
    runtime.r55_breakdown_scope=observe?&scope:NULL;
    t->initial_thread_result=&result;
    assert(push_frame(&runtime,t,0,NULL,0,&t->initial_self,0));
    fail_read=retire&&(mode==FIELD_ARGUMENT||mode==NUMBER_FIELD);
    assert(run_task_results(&runtime,t,&budget)==!fail_read);
    if(mode==FIELD_ARGUMENT||mode==NUMBER_FIELD)assert(host_reads==1);
    if(mode==FIELD_STORE)assert(host_reads==5&&fields[0].used&&fields[0].value.number==1);
    if(mode==WAIT_ARGUMENT||mode==NUMBER_WAIT){
        int before=actors;
        assert(t->depth==2&&t->status==TASK_SLEEP&&t->wake_ms==1000);
        assert(!continuation.completed_wait);
        if(map_continuation_storage(&runtime))assert(t->wait_without_arrays==((native&&!observe)?TASK_SLEEP:0));
        if(mode==NUMBER_WAIT){
            const ResultsNode *call=continuation.nodes;
            expect_pending_number(call);
        }else{
            assert(continuation.pending[0].argument==1);
            assert(continuation.pending[0].args[3].number==1);
        }
        live=!retire;t->status=TASK_READY;
        assert(run_task_results(&runtime,t,&budget)==!retire);
        assert(!t->wait_without_arrays);
        assert(actors>before);
    }
    assert(!t->depth&&t->status==TASK_DEAD&&!runtime.error[0]);
    if(retire)assert(t->context_retired&&result.kind==V_UNDEFINED);
    else if(mode>=NUMBER_ZERO)assert(result.kind==V_NUMBER&&result.number==5);
    else if(mode==VECTOR)assert(result.kind==V_VECTOR&&result.vector[0]==1&&
                                result.vector[1]==1&&result.vector[2]==1);
    else assert(result.kind==V_NUMBER&&result.number==(mode==ADD_ASSIGN?5:1));
    assert(observe?(ticks>0&&!scope.failures):!ticks);
    t->initial_thread_result=NULL;
    runtime.r55_breakdown_scope=NULL;
    return (Counts){owners,actors,allocations,8000-budget};
}

static int reader_case;
static int borrowed_actor_read(void *arg,const GscEntityRef *ref){
    int ok=validate(arg,ref);
    if(reader_case==5)((GscEntityRef*)ref)->slot++;
    if(reader_case==6)runtime.now_ms++;
    if(reader_case==9)live=0;
    return ok;
}
static void actor_bound_case(int look,int mode){
    GscBreakdown55 scope={0};
    R232ActorAnimationLease a={0};
    R232ActorLookLease l={0};
    Task*t=bind_task(mode!=1&&mode!=9);
    GscRuntime*r=&runtime;
    int ok;
    r->entity_method_busy=1;
    r->actor_animations_enabled=r->actor_look_enabled=r->map_actor_look_enabled=1;
    a.runtime=l.runtime=r;
    a.task=l.task=t;
    a.serial=l.serial=t->serial;
    a.instance=l.instance=r->array_token;
    a.catalog=l.catalog=r->animation_namespace.identity;
    a.now=l.now=r->now_ms;
    a.host=r->actor_animations;l.host=r->actor_look;
    a.entity=l.entity=t->initial_self.entity;
    l.has_argument=1;l.argument=l.entity;l.argument.slot=6;
    if(mode==2){scope.clock=clock_read;r->r55_breakdown_scope=&scope;}
    if(mode==3)a.entity.slot=l.entity.slot=6;
    if(mode==4){stale_peer=1;if(!look)a.entity.slot=t->certificate.owner.slot=6;}
    if(mode==7)live=0;
    if(mode==8)r->readonly_context.actor_current=NULL;
    if(mode==10)r->map_actor_look_enabled=r->map_actor_animations_enabled=0;
    reader_case=mode;
    if(mode==5||mode==6||mode==9)r->entities.validate=r->readonly_entity_validate=borrowed_actor_read;
    ok=look?actor_look_current(&l):actor_animation_current(&a);
    assert(!a.checking&&!l.checking);
    if(mode==4||mode==5||mode==6||mode==7||mode==9){
        assert(!ok);
        if(mode==4)assert(actors>=2&&allocations==(look?2:1));
        if(mode==5)assert(strstr(r->error,"mutated its borrowed identity"));
        if(mode==7)assert(!allocations&&t->context_retired);
        if(mode==9)assert(t->context_retired);
    }else{
        assert(ok&&!r->error[0]&&allocations==(look?2:1));
        if(!mode){
            assert(actors==1&&owners==1);
            /* The successful read must not survive the callback return. */
            live=0;
            assert(!(look?actor_look_current(&l):actor_animation_current(&a)));
            assert(t->context_retired&&actors==2);
        }else assert(actors>=2);
    }
    r->now_ms=0;r->entity_method_busy=0;r->r55_breakdown_scope=NULL;
    r->error[0]=0;r->actor_animations_enabled=r->actor_look_enabled=r->map_actor_look_enabled=0;
    stale_peer=reader_case=0;
}
static void actor_bound_cases(void){
    for(int look=0;look<=1;look++)for(int mode=0;mode<=10;mode++)actor_bound_case(look,mode);
    puts("PASS actor/read ownership, look target, post-call loss, fallback, stale and mutated leases");
}
static void expect_zero(const void *p,size_t size){
    static const unsigned char zero[sizeof(ResultsPending)];
    assert(size<=sizeof(zero)&&!memcmp(p,zero,size));
}
/* Reverse evaluation fills the last argument first. Suspend on the next
 * one, relocate that live array and resume before checking slot reuse.
 * Also cover a yielding assignment through a full-length array path. */
static void prepare_recycled(int method,int count){
    static Expr expr[8+RESULTS_EXPR_CAPACITY];
    assemble(method?METHOD_FOUR:FOUR_ARGUMENTS);
    memcpy(expr,expressions,sizeof(expressions));
    program.expr=expr;
    runtime.arrays_enabled=program.arrays_mode=runtime.game_array_enabled=1;
    runtime.r238_array_value_cow_enabled=program.r238_array_value_cow_selected=1;
    runtime.owned_numeric_delete_enabled=program.owned_numeric_delete_selected=1;
    runtime.sparse_numeric_arrays_enabled=1;
    memset(runtime.arrays,0,sizeof(runtime.arrays));
    memset(runtime.array_entries,0,sizeof(runtime.array_entries));
    runtime.array_entry_count=0;
    runtime.array_count=count?GSC_ARRAY_CONTAINER_CAPACITY/2-1:0;
    array_index_rebuild55(&runtime);
    expr[7]=(Expr){0};expr[7].kind=E_EMPTY_ARRAY;
    for(int i=2;i<=4;i++){
        instructions[i].kind=I_SET;instructions[i].expr=0;
        strcpy(instructions[i].name,"x");
    }
    if(count){
        static char names[MAX_PARAMS][64];
        int *args=method?expr[6].args:instructions[1].args;
        for(int i=0;i<count;i++)snprintf(names[i],sizeof(names[i]),"arg%d",i);
        functions[1].params=names;functions[1].argc=count;instructions[6].expr=0;
        if(method)expr[6].argc=count;
        else instructions[1].argc=count;
        args[count-1]=7;args[count-2]=3;
    }else{
        program.expr_count=8+RESULTS_EXPR_CAPACITY;
        instructions[0].expr=7;
        for(int i=0;i<RESULTS_EXPR_CAPACITY;i++){
            Expr *e=expr+8+i;
            e->kind=E_INDEX;e->a=i?7+i:1;e->b=i==1?3:0;
        }
        instructions[1].kind=I_GAME_SET;
        instructions[1].dest=program.expr_count-1;instructions[1].expr=0;
    }
}
static void recycled_slots(int method,int count){
    Task*t=bind_task(1);
    Value result={0};
    int budget=8000;
    prepare_recycled(method,count);
    t->initial_thread_result=&result;
    assert(push_frame(&runtime,t,0,NULL,0,&t->initial_self,0));
    assert(run_task_results(&runtime,t,&budget)&&t->status==TASK_SLEEP&&t->depth==2);
    ResultsPending*p=continuation.pending;
    assert(continuation.active[0]&&p->expression_active);
    if(count){
        Value*root=(method?continuation.nodes[0].args:p->args)+count-1;
        assert(method?continuation.nodes[0].argument==2:p->argument==1);
        assert(root->kind==V_ARRAY&&root->array==GSC_ARRAY_CONTAINER_CAPACITY/2);
        assert(root->object_token==runtime.array_token&&array_sparse_unshared(&runtime,root->array,NULL));
        runtime.advancing=0;runtime.executing_task=NULL;
        assert(array_collect_safe_point(&runtime)&&runtime.array_count==1);
        assert(root->kind==V_ARRAY&&root->array==1&&array_sparse_unshared(&runtime,1,NULL));
        runtime.advancing=1;runtime.executing_task=t;
    }else assert(p->assignment_active&&p->path.count==RESULTS_EXPR_CAPACITY&&p->key_index==RESULTS_EXPR_CAPACITY-2);
    t->status=TASK_READY;
    assert(run_task_results(&runtime,t,&budget)&&t->status==TASK_DEAD&&!t->depth);
    assert(result.kind==V_NUMBER&&result.number==1&&!continuation.node_count);
    t->initial_thread_result=NULL;
    expect_zero(continuation.active,sizeof(continuation.active));
    expect_zero(p,sizeof(*p));expect_zero(p+1,sizeof(*p));
    /* Header values are deliberately zero so this compares every byte. */
    for(int i=0;i<RESULTS_EXPR_CAPACITY;i++){
        assert(results_node_push(&runtime,t,0,0,0,0));
        expect_zero(continuation.nodes+i,sizeof(ResultsNode));
    }
}


/* The first wait interrupts a reverse argument list or indexed store.
 * A second, clean wait is eligible only after the nested frame returns.
 * Keep the method one level below the root so its popped argument array
 * is still physically present when the second wait reuses node zero. */
enum { CANCEL_PARTIAL, CANCEL_TIMER, CANCEL_EVENT, CANCEL_DELIVERED };
enum { KEEP_WORKSPACE, CANCEL_DETACHED, WAKE_SPARE, WAKE_FRESH };
static void cancel_recycled(int method,int count,int phase,int transfer) {
    static ResultsTask occupied;
    static Task other;
    const int resume=phase!=CANCEL_PARTIAL;
    assert(!transfer||resume);
    static char modules[1][MAX_MODULE_PATH]={"fixture"};
    static const ResultsTask clean;
    GscRuntime *r=&runtime;
    Task *t,*source;
    ResultsTask *s;
    Value *last=NULL;
    int budget=8000;
    uint64_t frame,serial,issued;
    size_t head,tail;
    memset(r,0,sizeof(*r));memset(&program,0,sizeof(program));
    r->program=&program;program.linked=program.r237_frame_buckets_selected=1;
    program.modules=modules;program.module_count=1;
    r->lifetime_enabled=r->expand_map_tasks=r->r237_frame_buckets_enabled=1;
    r->r243_controller_enabled=r->r243_thread_start_enabled=r->endon_enabled=1;
    r->next_serial=1;r->entity_sequence_busy=r->advancing=1;
    assert(r243_time_root_construct(r)&&r237_owner_stamp(r));
    r->entity_sequence_busy=r->advancing=0;
    t=task_acquire(r,0);assert(t&&t==task_at(r,0));
    source=bind_task(1);
    /* Use the same certificate fixture with a real, reclaimable allocation. */
    t->serial=serial=r->next_serial++;t->status=TASK_READY;
    t->initial_self=source->initial_self;t->certificate=source->certificate;
    t->map_certificate=source->map_certificate;r->executing_task=t;
    prepare_recycled(method,count);
    if(method){
        program.expr[5]=(Expr){.kind=E_UNARY,.op='!',.a=6};
        instructions[1].expr=5;
    }
    if(phase>=CANCEL_EVENT){
        r->events_enabled=r->event_payloads_enabled=1;r->next_blast_wait_serial=1;
        program.expr[2]=(Expr){.kind=E_STRING};strcpy(program.expr[2].name,"resume");
        instructions[5]=(Instr){.kind=I_WAITER,.argc=2,.args={2,1}};
    }else instructions[5]=(Instr){.kind=I_WAIT,.expr=0};
    r->array_count=GSC_ARRAY_CONTAINER_CAPACITY/2-1;
    array_index_rebuild55(r);
    assert(push_frame(r,t,0,NULL,0,&t->initial_self,0));
    assert(endon_register(r,t,NULL,"drop",0,0));
    assert(run_task_results(r,t,&budget)&&t->status==TASK_SLEEP&&t->depth==2);
    s=t->results;
    assert(s&&s->active[0]&&s->pending[0].expression_active&&s->node_count);
    assert(!s->completed_wait&&!s->suspended_frames&&t->r237_enqueued&&t->wake_ms==1000);
    if(count){
        last=(method?s->nodes[1].args:s->pending[0].args)+count-1;
        assert(method?s->nodes[1].argument==2:s->pending[0].argument==1);
        assert(last->kind==V_ARRAY&&last->array==GSC_ARRAY_CONTAINER_CAPACITY/2);
    }else{
        assert(s->pending[0].path.count==RESULTS_EXPR_CAPACITY);
        assert(s->pending[0].key_index==RESULTS_EXPR_CAPACITY-2);
    }
    r->advancing=0;r->executing_task=NULL;
    assert(array_collect_safe_point(r)&&r->array_count==1);
    if(last)assert(last->array==1&&last->object_token==r->array_token);
    issued=t->r237_insertion;
    if(resume){
        Value garbage;
        assert(gsc_r237_frame_begin(r,1001,&frame));
        /* Keep the original retained cancellation and prefix-reset cases:
         * the VM cannot accept a second spare. Also exercise the actual
         * dispatch with a free slot, including both ways of waking. */
        assert(!single_empty(r));
        if(!transfer)results_push_empty(r,&occupied);
        assert(gsc_r237_run_current_bucket(r,frame)&&gsc_r237_advance_exclusive(r,frame));
        assert(t->depth==1&&t->serial==serial);
        if(transfer)assert(!t->results&&single_empty(r)==s&&!memcmp(s,&clean,sizeof(*s)));
        else{
            assert(t->results==s&&single_empty(r)==&occupied&&!memcmp(&occupied,&clean,sizeof(occupied)));
            assert(results_pop_empty(r)==&occupied);
        }
        if(phase==CANCEL_TIMER){
            assert(t->status==TASK_SLEEP&&t->wake_ms==2000);
            assert(t->r237_enqueued&&t->r237_insertion>issued);
        }else assert(t->status==TASK_EVENT&&!t->r237_enqueued&&t->event_count==1);
        if(!transfer){
            assert(s->completed_wait==1&&s->suspended_frames==2&&!s->node_count);
            assert(!memcmp(s->pending,clean.pending,sizeof(s->pending)));
            if(method)assert(s->nodes[1].argument==count&&last->kind==V_ARRAY&&last->array==1);
        }
        /* Dead physical operands must not retain an array on the next sweep. */
        while(r->array_count<GSC_ARRAY_CONTAINER_CAPACITY/2)assert(array_new(r,0,&garbage));
        assert(array_collect_safe_point(r)&&!r->array_count&&!r->array_entry_count);
        if(method&&!transfer)assert(last->kind==V_ARRAY&&last->array==1);
        if(transfer)assert(!t->results&&single_empty(r)==s&&!memcmp(s,&clean,sizeof(*s)));
    }
    if(phase==CANCEL_DELIVERED){
        /* An event writes the reserved frame local, never the cleared args. */
        Value sent={0},received;
        int local=t->event_slots[0];
        scalar_integer(&sent,37);
        assert(payload_deliver(r,NULL,"resume",&sent,1,0)==1);
        assert(t->status==TASK_READY&&t->r237_enqueued&&t->r237_insertion>issued);
        assert(frame_local_read(r,t->frames,local,&received));
        assert(received.kind==V_NUMBER&&received.number==37);
        if(transfer)assert(!t->results&&single_empty(r)==s&&!memcmp(s,&clean,sizeof(*s)));
        else assert(s->completed_wait==1&&!memcmp(s->pending,clean.pending,sizeof(s->pending)));
    }
    if(transfer>=WAKE_SPARE){
        assert(phase==CANCEL_TIMER||phase==CANCEL_DELIVERED);
        if(transfer==WAKE_FRESH){
            memset(&other,0,sizeof(other));other.serial=r->next_serial++;other.status=TASK_READY;
            results_take_spare(r,&other);assert(other.results==s&&!single_empty(r));
            other.results->nodes[0].expression=123;
        }
        assert(gsc_r237_frame_begin(r,phase==CANCEL_TIMER?2001:1002,&frame));
        assert(gsc_r237_run_current_bucket(r,frame)&&gsc_r237_advance_exclusive(r,frame));
        assert(!r->error[0]&&t->serial==serial&&t->status==TASK_DEAD&&!t->depth&&!t->results);
        assert(!t->r237_enqueued&&single_empty(r)&&!memcmp(single_empty(r),&clean,sizeof(clean)));
        if(transfer==WAKE_FRESH){
            assert(single_empty(r)!=s&&other.results==s&&s->nodes[0].expression==123);
            task_results_clear(&other);
        }else assert(single_empty(r)==s);
        GSC_RUNTIME_FREE(results_pop_empty(r));
        goto teardown;
    }
    assert(notify_internal(r,"drop"));
    assert(t->status==TASK_DEAD&&t->context_retired&&t->retired_depth==(resume?1:2));
    assert(t->results==(transfer?NULL:s)&&(phase==CANCEL_EVENT?!t->r237_enqueued:task_cancelled_queue_key(r,t)));
    assert((results_reclaim_prefix(r,t,&head,&tail)!=NULL)==(resume&&!transfer));
    assert(task_acquire(r,0)==t&&!t->serial&&!t->results&&!t->r237_enqueued);
    if(resume){
        assert(single_empty(r)==s&&!memcmp(s,&clean,sizeof(*s)));
        t->serial=r->next_serial++;assert(t->serial!=serial);
        results_take_spare(r,t);
        assert(t->results==s&&!single_empty(r)&&!memcmp(t->results,&clean,sizeof(*s)));
    }else assert(!single_empty(r));
teardown:
    assert(!r->error[0]&&r243_time_root_free_begin(r));
    r243_time_root_release_mains(r);
    task_results_clear(t);GSC_RUNTIME_FREE(t);
    r->lifetime_tasks[0]=NULL;r->task_count=0;
    r243_time_root_free_end(r);
    assert(!r->error[0]&&!r243_time_root_find(r));
}
static void cancelled_recycled_cases(void){
    for(int resume=CANCEL_PARTIAL;resume<=CANCEL_TIMER;resume++){
        cancel_recycled(0,0,resume,KEEP_WORKSPACE);
        for(int method=0;method<=1;method++){
            cancel_recycled(method,3,resume,KEEP_WORKSPACE);
            cancel_recycled(method,MAX_PARAMS,resume,KEEP_WORKSPACE);
        }
    }
    cancel_recycled(1,MAX_PARAMS,CANCEL_EVENT,KEEP_WORKSPACE);
    cancel_recycled(1,MAX_PARAMS,CANCEL_DELIVERED,KEEP_WORKSPACE);
    for(int phase=CANCEL_TIMER;phase<=CANCEL_DELIVERED;phase++){
        cancel_recycled(1,MAX_PARAMS,phase,CANCEL_DETACHED);
        if(phase==CANCEL_EVENT)continue;
        for(int transfer=WAKE_SPARE;transfer<=WAKE_FRESH;transfer++)
            cancel_recycled(1,MAX_PARAMS,phase,transfer);
    }
    puts("PASS 3 detached cancellations and 4 timer/payload wakes with spare or fresh allocation");
    puts("PASS endon during partial call or store, GC, timer, waittill, delivered payload and slot transfer");
}

/* The child, not the caller, owns the event binding. Leave an array in
 * the last pending argument across collection, then cancel, deliver or
 * resume. The method variant adds an ancestor node and stays ineligible. */
enum { NESTED_DIRECT,NESTED_RECEIVER,NESTED_SPARSE,NESTED_DEEP,NESTED_DELIVER,
       NESTED_RESUME,NESTED_OTHER_RETIRE,NESTED_CHANGED_WAIT,NESTED_CHANGED_ENDON,
       NESTED_EXTRA_ACTIVE,NESTED_CHANGED_MODE,NESTED_BAD_KEY,NESTED_BAD_TAG,
       NESTED_BAD_OWNER,NESTED_REENTRY,NESTED_PIN,NESTED_COUNT };
static void nested_event_case(int which){
    static char modules[1][MAX_MODULE_PATH]={"fixture"};
    static const ResultsTask clean;
    GscRuntime *r=&runtime;
    Task *t,*source;
    ResultsTask *s;
    int budget=8000,deep=which==NESTED_DEEP;
    size_t head=0,tail=0;
    uint64_t frame,serial;
    Value *last=NULL;
    memset(r,0,sizeof(*r));memset(&program,0,sizeof(program));
    r->program=&program;program.linked=program.r237_frame_buckets_selected=1;
    program.modules=modules;program.module_count=1;
    r->lifetime_enabled=r->expand_map_tasks=r->r237_frame_buckets_enabled=1;
    r->r243_controller_enabled=r->r243_thread_start_enabled=r->endon_enabled=1;
    r->next_serial=1;r->entity_sequence_busy=r->advancing=1;
    assert(r243_time_root_construct(r)&&r237_owner_stamp(r));
    r->entity_sequence_busy=r->advancing=0;
    t=task_acquire(r,0);assert(t&&t==task_at(r,0));
    source=bind_task(1);
    t->serial=serial=r->next_serial++;t->status=TASK_READY;
    t->initial_self=source->initial_self;t->certificate=source->certificate;
    t->map_certificate=source->map_certificate;r->executing_task=t;
    prepare_recycled(deep,MAX_PARAMS);
    r->events_enabled=r->event_payloads_enabled=1;r->next_blast_wait_serial=1;
    program.expr[2]=(Expr){.kind=E_STRING};strcpy(program.expr[2].name,"resume");
    instructions[7]=(Instr){.kind=I_WAITER,.argc=2,.args={2,1}};
    if(which==NESTED_RECEIVER){
        instructions[7].kind=I_METHOD;instructions[7].receiver=4;
        instructions[7].receiver_binding_kind=GSC_RECEIVER_TARGET_ENTITY_EVENT;
        instructions[7].receiver_event_target=ENTITY_EVENT_WAITTILL;
    }
    if(which==NESTED_DIRECT||which==NESTED_RECEIVER){
        instructions[1]=(Instr){.kind=I_SET,.expr=3};strcpy(instructions[1].name,"x");
    }
    assert(push_frame(r,t,0,NULL,0,&t->initial_self,0));
    assert(endon_register(r,t,NULL,"drop",0,0));
    assert(run_task_results(r,t,&budget)&&t->status==TASK_EVENT&&t->depth==2);
    s=t->results;
    assert(s&&s->active[0]&&s->pending[0].expression_active&&!s->active[1]);
    assert(!s->suspended_frames&&!s->suspended_nodes&&!t->r237_enqueued&&t->event_frame==1);
    assert(!s->completed_wait);
    assert(!results_reclaim_prefix(r,t,&head,&tail));
    if(which!=NESTED_DIRECT&&which!=NESTED_RECEIVER){
        last=(deep?s->nodes[0].args:s->pending[0].args)+MAX_PARAMS-1;
        assert(last->kind==V_ARRAY&&last->array==GSC_ARRAY_CONTAINER_CAPACITY/2);
    }
    r->advancing=0;r->executing_task=NULL;
    assert(array_collect_safe_point(r));
    if(last)assert(last->array==1&&last->object_token==r->array_token);
    if(which==NESTED_RESUME||which==NESTED_DELIVER){
        Value v={0},read;
        int local=t->event_slots[0];
        scalar_integer(&v,39);
        assert(payload_deliver(r,NULL,"resume",&v,1,0)==1);
        assert(t->status==TASK_READY&&t->r237_enqueued);
        assert(frame_local_read(r,t->frames+1,local,&read)&&read.number==39);
        if(which==NESTED_RESUME){
            assert(gsc_r237_frame_begin(r,1,&frame));
            assert(gsc_r237_run_current_bucket(r,frame)&&gsc_r237_advance_exclusive(r,frame));
            assert(t->status==TASK_DEAD&&!t->results&&single_empty(r)==s);
            assert(!memcmp(s,&clean,sizeof(*s)));
            goto done;
        }
    }
    if(which==NESTED_CHANGED_WAIT)s->written_frames++;
    if(which==NESTED_REENTRY){
        /* A return before the next instruction must not attest to a clean wait. */
        r->executing_task=t;
        assert(run_task_results(r,t,&budget)&&!s->completed_wait);
        r->executing_task=NULL;
    }
    if(which==NESTED_OTHER_RETIRE)entity_task_retire(&runtime,t);
    else assert(notify_internal(r,"drop"));
    assert(t->status==TASK_DEAD&&t->context_retired&&t->retired_depth==2&&t->results==s);
    if(which==NESTED_CHANGED_ENDON)s->written_nodes++;
    if(which==NESTED_EXTRA_ACTIVE)s->active[MAX_FRAMES-1]=1;
    if(which==NESTED_CHANGED_MODE)r->native_readonly_scan=0;
    if(which==NESTED_BAD_KEY)t->r237_insertion=3;
    if(which==NESTED_BAD_TAG)s->completed_wait=2;
    if(which==NESTED_BAD_OWNER)t->serial=0;
    if(which==NESTED_PIN){
        Task *other;
        t->host_entry_pins++;
        other=task_acquire(r,0);assert(other&&other!=t&&t->results==s&&!single_empty(r));
        t->host_entry_pins--;
        assert(r->task_count==2&&r->lifetime_tasks[1]==other);
        GSC_RUNTIME_FREE(other);r->lifetime_tasks[1]=NULL;r->task_count=1;
    }
    /* The parent still has a live pending expression. Physical reuse
     * must clear the full block, including the final inactive slot. */
    assert(!results_reclaim_prefix(r,t,&head,&tail));
    if(which!=NESTED_DELIVER)((unsigned char *)s)[sizeof(*s)-1]=0x4d;
    assert(task_acquire(r,0)==t&&!t->results&&!t->serial);
    if(which==NESTED_DELIVER)assert(!single_empty(r));
    else{
        assert(single_empty(r)==s&&!memcmp(s,&clean,sizeof(*s)));
        t->serial=r->next_serial++;assert(t->serial!=serial);
        results_take_spare(r,t);assert(t->results==s&&!single_empty(r));
    }
done:
    assert(!r->error[0]&&r243_time_root_free_begin(r));
    r243_time_root_release_mains(r);
    task_results_clear(t);GSC_RUNTIME_FREE(t);
    if(single_empty(r)){GSC_RUNTIME_FREE(results_pop_empty(r));}
    r->lifetime_tasks[0]=NULL;r->task_count=0;
    r243_time_root_free_end(r);
    assert(!r->error[0]&&!r243_time_root_find(r));
}
static void nested_event_cases(void){
    for(int i=0;i<NESTED_COUNT;i++)nested_event_case(i);
    puts("PASS nested waittill endon, live GC roots, payload, resume and rejected reuse");
}

/* Let an actual interpreter finish both call directions before it waits.
 * Compare the physically reclaimed image including padding, dead slots,
 * the largest argument cursor and the tail of every popped node. */
static void reset_after_wait(int mode,int argc,int resume) {
    static ResultsTask zero,copy;
    static char names[MAX_PARAMS][64];
    Task*t=bind_task(1);
    int budget=8000;
    size_t head,tail;
    assemble(mode);
    if(mode==METHOD_FOUR||mode==FOUR_ARGUMENTS) {
        for(int i=0;i<argc;i++)snprintf(names[i],sizeof(names[i]),"arg%d",i);
        functions[1].params=names;functions[1].argc=argc;instructions[6].expr=0;
        if(mode==METHOD_FOUR)expressions[6].argc=argc;
        else for(int j=1;j<=4;j++)instructions[j].argc=argc;
    }
    instructions[5].kind=I_WAIT;instructions[5].expr=0;
    assert(push_frame(&runtime,t,0,NULL,0,&t->initial_self,0));
    assert(run_task_results(&runtime,t,&budget)&&t->status==TASK_SLEEP&&t->depth==1);
    assert(t->results==&continuation&&continuation.completed_wait==1);
    assert(continuation.suspended_frames>0&&continuation.suspended_nodes>0);
    if(resume){
        t->status=TASK_READY;
        assert(run_task_results(&runtime,t,&budget)&&t->status==TASK_DEAD);
        assert(!continuation.completed_wait&&!continuation.suspended_frames);
        return;
    }
    entity_task_retire(&runtime,t);
    assert(results_reclaim_prefix(&runtime,t,&head,&tail)==continuation.pending);
    memcpy(&copy,&continuation,sizeof(copy));
    results_reset_suspension(&copy,head,tail);
    assert(!memcmp(&copy,&zero,sizeof(zero)));
    /* Poison a cursor or the receipt. Each failure must take the
     * contiguous reset even when a pending slot is already inactive. */
    for(int k=0;k<4;k++){
        memcpy(&copy,&continuation,sizeof(copy));
        if(k<2)copy.nodes[0].argument=k?MAX_PARAMS+1:-1;
        else copy.completed_wait=k-2?2:0;
        memset(copy.pending,0xba,tail);
        results_reset_suspension(&copy,head,tail);
        assert(!memcmp(&copy,&zero,sizeof(zero)));
    }
}
static void reset_cases(void) {
    for(int resume=0;resume<=1;resume++){
        for(int n=1;n<=MAX_PARAMS;n++){
            reset_after_wait(FOUR_ARGUMENTS,n,resume);
            reset_after_wait(METHOD_FOUR,n,resume);
        }
        reset_after_wait(VECTOR,0,resume);
        reset_after_wait(ADD_ASSIGN,0,resume);
        reset_after_wait(FIELD_STORE,0,resume);
    }
    puts("PASS cleared statement and popped operand storage across wait, cancellation and resumption");
}
/* Only the ordered path is eligible for an entry read while recording
 * keys. Every assignment must validate its newly captured path. */
static void ordered_store(int native,int observer,int n,int fromField,int lose){
    Task*t=bind_task(native);
    GscBreakdown55 scope={0};
    int before,entry=0,budget=8000,ok,nextRead=0;
    Value result={0};
    assemble(EMPTY_RETURN);
    scope.clock=clock_read;runtime.r55_breakdown_scope=observer?&scope:NULL;
    runtime.arrays_enabled=program.arrays_mode=runtime.game_array_enabled=1;
    runtime.r238_array_value_cow_enabled=program.r238_array_value_cow_selected=1;
    runtime.owned_numeric_delete_enabled=program.owned_numeric_delete_selected=1;
    runtime.sparse_numeric_arrays_enabled=1;
    memset(runtime.arrays,0,sizeof(runtime.arrays));memset(runtime.array_entries,0,sizeof(runtime.array_entries));
    runtime.array_entry_count=runtime.array_count=0;array_index_rebuild55(&runtime);
    fields[0].used=1;fields[0].owner_kind=V_ENTITY;fields[0].owner=t->initial_self.entity;
    strcpy(fields[0].name,"mark");scalar_integer(&fields[0].value,3);
    expressions[6]=(Expr){0};expressions[6].kind=E_INDEX;expressions[6].a=1;
    expressions[6].b=fromField==1?5:0;
    expressions[7]=(Expr){0};expressions[7].kind=E_INDEX;expressions[7].a=6;
    assert(push_frame(&runtime,t,0,NULL,0,&t->initial_self,0));
    assert(results_guard_read(&runtime,t,0,&entry));
    continuation.active[0]=1;
    before=owners;fail_read=lose;
    ok=results_assign(&runtime,t,t->frames,5+n,fromField==2?5:0,0,0,&budget,entry,&nextRead);
    assert(!nextRead); /* Array commits never lend their prior expression proof. */
    assert(!runtime.error[0]&&ok==!lose&&host_reads==(fromField!=0));
    if(lose)assert(t->context_retired&&!runtime.array_entry_count);
    else{
        if(native&&!observer&&!fromField)assert(owners-before==3);
        assert(!continuation.pending[0].path.count&&!continuation.pending[0].path_ready);
        assert(results_eval(&runtime,t,t->frames,5+n,&result,0,&budget)==1);
        assert(result.kind==V_NUMBER&&result.number==(fromField==2?3:1));
    }
    if(t->depth)frame_release(t->frames);
    t->depth=0;runtime.r55_breakdown_scope=NULL;
    runtime.arrays_enabled=program.arrays_mode=runtime.game_array_enabled=0;
    runtime.r238_array_value_cow_enabled=program.r238_array_value_cow_selected=0;
    runtime.owned_numeric_delete_enabled=program.owned_numeric_delete_selected=0;
    runtime.sparse_numeric_arrays_enabled=0;
}
static void ordered_stores(void){
    for(int k=0;k<4;k++)for(int n=1;n<=2;n++)for(int f=0;f<=2;f++)
        for(int lose=0;lose<=(f!=0);lose++)ordered_store(k&1,k>>1,n,f,lose);
    puts("PASS ordered keys, values, callbacks and cancellation");
}
static void retire_receiver(int native,int observe){
    Task*t=bind_task(native);
    GscBreakdown55 scope={0};
    int budget=8000;
    Value peer=t->initial_self;
    peer.entity.slot=6;
    assemble(NUMBER_WAIT);
    strcpy(expressions[2].name,"peer");expressions[6].a=2;
    scope.clock=clock_read;runtime.r55_breakdown_scope=observe?&scope:NULL;
    assert(push_frame(&runtime,t,0,NULL,0,&t->initial_self,0));
    assert(assignment(&runtime,t->frames,"peer",peer,0));
    assert(run_task_results(&runtime,t,&budget)&&t->status==TASK_SLEEP);
    expect_pending_number(continuation.nodes);
    stale_peer=1;t->status=TASK_READY;
    assert(!run_task_results(&runtime,t,&budget)&&live);
    assert(strstr(runtime.error,"state receiver is stale or missing"));
    stale_peer=0;runtime.error[0]=0;runtime.r55_breakdown_scope=NULL;
}
static void numeric_pair(int native,int observe,int profile,int op,int ai,int bi){
    GscBreakdown55 scope={0};
    Task*t=bind_task(native);
    int before,entry=0,exitRead=0,budget=8000;
    float a=ai?2.0f:1.5f,b=bi?1.0f:0.5f;
    Value result={0};
    assemble(EMPTY_RETURN);
    memset(expressions,0,sizeof(expressions));
    expressions[0].kind=E_NUMBER;expressions[0].number=a;
    expressions[0].integer=ai;expressions[0].integer_value=(int)a;
    expressions[1].kind=E_NUMBER;expressions[1].number=b;
    expressions[1].integer=bi;expressions[1].integer_value=(int)b;
    expressions[2].kind=E_BINARY;expressions[2].a=0;expressions[2].b=1;
    expressions[2].op=op;expressions[2].float_arithmetic=profile;
    runtime.scalar_switch_enabled=runtime.float_arithmetic_enabled=runtime.timed_arithmetic_enabled=1;
    program.float_arithmetic_selected=1;
    runtime.map_source_float_enabled=program.map_source_float_selected=program.r232_source_float_selected=profile==2;
    program.float_arithmetic_profile.precision_bits=53;
    program.float_arithmetic_profile.rounding=GSC_FLOAT_ROUND_NEAREST;
    scope.clock=clock_read;runtime.r55_breakdown_scope=observe?&scope:NULL;
    assert(push_frame(&runtime,t,0,NULL,0,&t->initial_self,0));
    assert(results_guard_read(&runtime,t,0,&entry));
    before=owners;
    assert(results_eval_continuation(&runtime,t,t->frames,2,&result,0,&budget,entry,&exitRead)==1);
    int after=owners;
    float want=op=='+'?a+b:op=='-'?a-b:op=='*'?a*b:op=='/'?a/b:
        (op==T_NE||op=='>'||op==T_GE)?1.0f:0.0f;
    assert(result.kind==V_NUMBER&&result.number==want&&!runtime.error[0]);
    if(native&&!observe){
        const int checked=profile&&(!ai||!bi)&&(op=='+'||op=='-'||op=='*'||op=='/');
        assert(exitRead);
        if(checked&&profile==2)assert(after==before+1);
        else if(checked)assert(after>=before+2);
        else assert(after==before);
    }else if(!ai||!bi)assert(after>before);
    runtime.scalar_switch_enabled=runtime.float_arithmetic_enabled=runtime.timed_arithmetic_enabled=0;
    runtime.map_source_float_enabled=program.map_source_float_selected=program.r232_source_float_selected=0;
    program.float_arithmetic_selected=0;runtime.r55_breakdown_scope=NULL;
}

/* Exercise the refresh inside R232 arithmetic itself, after the
 * expression has received its first, valid task certificate. */
static void numeric_refresh(int op,int effect){
    static const int ops[]={'+','-','*','/',GSC_CAST_FLOAT,GSC_CAST_INT};
    static const float expected[]={2,1,.75f,3,1.5f,1};
    Task*t=bind_task(1);
    Value peer=t->initial_self,result={0};
    int before,entry=0,exitRead=0,budget=8000,ok;
    peer.entity.slot=6;
    assemble(EMPTY_RETURN);
    memset(expressions,0,sizeof(expressions));
    expressions[0].kind=E_NUMBER;expressions[0].number=1.5f;
    expressions[1].kind=E_NUMBER;expressions[1].number=.5f;
    expressions[2].kind=op<4?E_BINARY:E_CAST;
    expressions[2].a=0;expressions[2].b=1;
    expressions[2].op=ops[op];expressions[2].float_arithmetic=2;
    expressions[3].kind=E_VAR;strcpy(expressions[3].name,"x");
    runtime.scalar_switch_enabled=runtime.float_arithmetic_enabled=program.float_arithmetic_selected=1;
    runtime.map_source_float_enabled=program.map_source_float_selected=program.r232_source_float_selected=1;
    program.module_count=1;
    program.float_arithmetic_profile.precision_bits=effect==8?24:53;
    program.float_arithmetic_profile.rounding=GSC_FLOAT_ROUND_NEAREST;
    assert(push_frame(&runtime,t,0,NULL,0,&t->initial_self,0));
    ResultsPending*p=&continuation.pending[0];
    if(effect==2)t->frames[0].self=peer;
    if(effect==3){p->owner=peer;p->owner_guard=1;}
    if(effect==4){p->receiver=peer;p->receiver_guard=1;}
    if(effect==5){p->path_ready=1;p->path.root=3;}
    assert(results_guard_read(&runtime,t,0,&entry)&&entry);
    before=owners;
    number_effect=effect;
    ok=results_eval_continuation(&runtime,t,t->frames,2,&result,0,&budget,entry,&exitRead);
    if(effect==8){
        assert(!ok&&number_effect==8&&owners==before&&strstr(runtime.error,"PC53/nearest"));
    }else{
        assert(owners>before&&!number_effect);
        if(!effect||effect==6){
            assert(ok==1&&result.kind==V_NUMBER&&result.number==expected[op]&&!runtime.error[0]);
            if(!effect)assert(exitRead&&owners-before==1);
            else assert(!exitRead&&owners-before>1);
        }else if(effect==1||effect==2||effect==7){
            assert(!ok&&!runtime.error[0]&&t->context_retired);
        }else{
            assert(!ok&&live);
            assert(strstr(runtime.error,effect==5?"captured array root changed":"state receiver is stale or missing"));
        }
    }
    if(t->depth)frame_release(t->frames);
    t->depth=0;runtime.error[0]=0;stale_peer=number_effect=0;
    program.module_count=0;program.float_arithmetic_profile.precision_bits=53;
}
static void numeric_refreshes(void){
    for(int op=0;op<6;op++)for(int e=0;e<=8;e++)numeric_refresh(op,e);
    puts("PASS 54 numeric refresh, cancellation, capture loss and profile refusal cases");
}
static void numeric_cases(void){
    static const int ops[]={'+','-','*','/',T_EQ,T_NE,'<','>',T_LE,T_GE};
    int count=0;
    for(int profile=0;profile<3;profile++)for(unsigned i=0;i<sizeof(ops)/sizeof(ops[0]);i++){
        if(profile==1&&i>=4)continue;
        for(int mask=0;mask<16;mask++){
            numeric_pair(mask&1,(mask>>1)&1,profile,ops[i],(mask>>2)&1,(mask>>3)&1);
            ++count;
        }
    }
    printf("PASS %d integer, float, mixed comparisons and provider-backed arithmetic cases\n",count);
}

/* The first read covers the task, not the expression receiver. A field
 * classification may retire either that task or a different guard. */
static void receiver_edge(int native,int observe,int which){
    Task*t=bind_task(native);
    GscBreakdown55 scope={0};
    int before,entry=0,exitRead=0,budget=8000,ok;
    Value result={0},peer=t->initial_self;
    peer.entity.slot=6;
    assemble(EMPTY_RETURN);
    scope.clock=clock_read;runtime.r55_breakdown_scope=observe?&scope:NULL;
    assert(push_frame(&runtime,t,0,NULL,0,&t->initial_self,0));
    if(which==1)strcpy(expressions[4].name,"level");
    if(which==2){
        assert(assignment(&runtime,t->frames,"peer",peer,0));
        strcpy(expressions[4].name,"peer");
        stale_peer=1;
    }
    if(which==3)fail_read=1;
    if(which==4){
        continuation.pending[0].owner=peer;
        continuation.pending[0].owner_guard=1;
        retire_guard=1;
    }
    fields[0].used=1;fields[0].owner_kind=which==1?V_LEVEL:V_ENTITY;
    fields[0].owner=t->initial_self.entity;strcpy(fields[0].name,"mark");
    fields[0].value.kind=V_NUMBER;fields[0].value.number=19;
    assert(results_guard_read(&runtime,t,0,&entry));
    before=owners;
    ok=results_eval_continuation(&runtime,t,t->frames,5,&result,0,&budget,entry,&exitRead);
    if(which<2){
        assert(ok==1&&result.kind==V_NUMBER&&result.number==19&&!runtime.error[0]);
        assert(host_reads==(which==0));
        if(native&&!observe){
            assert(exitRead&&owners-before==(which==1?0:1));
        }else assert(owners>before);
    }else if(which==3){
        assert(!ok&&host_reads==1&&!runtime.error[0]&&t->context_retired);
    }else{
        assert(!ok&&host_reads==(which==4)&&live);
        assert(strstr(runtime.error,"state receiver is stale or missing"));
    }
    if(t->depth)frame_release(t->frames);
    t->depth=0;runtime.error[0]=0;runtime.r55_breakdown_scope=NULL;
    stale_peer=retire_guard=0;
}

/* A field can retire the task, retire a captured peer, mutate a
 * captured array root, fail outright, or invalidate the native binding. */
static int field_mode,field_action,field_visits;
static void field_effect(void){
    Value v={0};++field_visits;
    if(field_action==1)live=0;
    if(field_action==2)stale_peer=1;
    if(field_action==3){
        scalar_integer(&v,17);
        assert(assignment(&runtime,runtime.executing_task->frames,"x",v,0));
    }
    if(field_action==5)runtime.native_readonly_scan=0;
}
static int field_probe(void*u,const GscEntityRef*e,const char*n,char*error,size_t size){
    assert(classify(u,e,n,error,size)==GSC_ENTITY_FIELD_DYNAMIC);
    if(!field_mode)field_effect();
    return field_mode;
}
static int value_probe(void*u,const GscEntityRef*e,const char*n,GscStringCastValue*v,char*error,size_t size){
    assert(!u&&e->slot==5&&!strcmp(n,"mark"));
    field_effect();v->type=5;v->integer=19;return field_action!=4;
}
static int ref_probe(void*u,const GscEntityRef*e,const char*n,GscEntityRef*v,char*error,size_t size){
    assert(!u&&e->slot==5&&!strcmp(n,"mark"));
    field_effect();*v=*e;v->slot=7;return field_action!=4;
}
static void checked_field(int native,int observer,int type,int effect){
    Task*t=bind_task(native);
    GscBreakdown55 scope={0};
    int before,entry=0,exitRead=0,budget=8000,ok;
    Value result={0},peer=t->initial_self;
    peer.entity.slot=6;
    assemble(EMPTY_RETURN);
    scope.clock=clock_read;runtime.r55_breakdown_scope=observer?&scope:NULL;
    assert(push_frame(&runtime,t,0,NULL,0,&t->initial_self,0));
    runtime.entity_fields.classify=field_probe;
    runtime.entity_fields.read=value_probe;
    runtime.entity_fields.read_reference=ref_probe;
    field_mode=type;field_action=effect;field_visits=0;
    if(effect==2){continuation.pending[0].owner=peer;continuation.pending[0].owner_guard=1;}
    if(effect==3){continuation.pending[0].path_ready=1;continuation.pending[0].path.root=1;}
    assert(results_guard_read(&runtime,t,0,&entry));
    before=owners;
    ok=results_eval_continuation(&runtime,t,t->frames,5,&result,0,&budget,entry,&exitRead);
    assert(host_reads==1&&field_visits==1);
    if(!effect||effect==5){
        assert(ok==1&&!runtime.error[0]);
        if(type==GSC_ENTITY_FIELD_VALUE)assert(result.kind==V_NUMBER&&result.number==19);
        else if(type==GSC_ENTITY_FIELD_REFERENCE)assert(result.kind==V_ENTITY&&result.entity.slot==7);
        else assert(result.kind==V_UNDEFINED);
        if(native&&!observer&&!effect)assert(exitRead&&owners-before==(type==0?1:type==1?2:4));
        if(effect==5)assert(!exitRead);
    }else if(effect==1)assert(!ok&&!runtime.error[0]&&t->context_retired);
    else{
        assert(!ok&&live);
        assert(strstr(runtime.error,effect==2?"state receiver is stale or missing":
            effect==3?"captured array root changed":"refused"));
    }
    if(t->depth)frame_release(t->frames);
    t->depth=0;runtime.error[0]=0;runtime.r55_breakdown_scope=NULL;
    runtime.entity_fields.read=NULL;runtime.entity_fields.read_reference=NULL;stale_peer=0;
}
static void checked_fields(void){
    for(int k=0;k<4;k++)for(int type=0;type<=2;type++)for(int effect=0;effect<=5;effect++)
        if(type||effect!=4)checked_field(k&1,k>>1,type,effect);
    puts("PASS dynamic, scalar and reference fields after callback, capture loss and binding change");
}
static void method_statement(int native,int observe,int stale){
    Task*t=bind_task(native);
    GscBreakdown55 scope={0};
    int budget=8000;
    Value result={0},peer=t->initial_self;
    peer.entity.slot=6;
    assemble(FOUR_ARGUMENTS);
    scope.clock=clock_read;runtime.r55_breakdown_scope=observe?&scope:NULL;
    t->initial_thread_result=&result;
    assert(push_frame(&runtime,t,0,NULL,0,&t->initial_self,0));
    assert(assignment(&runtime,t->frames,"peer",peer,0));
    strcpy(expressions[4].name,"peer");
    instructions[1].kind=I_METHOD;instructions[1].receiver=4;
    instructions[1].receiver_binding_kind=GSC_RECEIVER_TARGET_LOCAL_SCRIPT;
    instructions[1].receiver_script_target=1;
    stale_peer=stale;
    assert(run_task_results(&runtime,t,&budget)==!stale);
    if(stale){
        assert(strstr(runtime.error,"state receiver is stale or missing")&&live&&t->depth==1);
        frame_release(t->frames);t->depth=0;
    }else assert(!t->depth&&result.kind==V_NUMBER&&result.number==1);
    t->initial_thread_result=NULL;runtime.error[0]=0;
    stale_peer=0;runtime.r55_breakdown_scope=NULL;
}
static void receiver_cases(void){
    for(int mask=0;mask<4;mask++){
        for(int i=0;i<5;i++)receiver_edge(mask&1,mask>>1,i);
        for(int i=0;i<2;i++)method_statement(mask&1,mask>>1,i);
    }
    puts("PASS receiver task reads, fresh method targets, stale peer and classifier retirement");
}
static int compositeReads,developerReads,programLive;
static int paired_animation(uint64_t receipt){
    ++compositeReads;
    return receipt==51&&programLive;
}
static int paired_developer(uint64_t receipt){
    ++developerReads;
    return receipt==7&&paired_animation(51);
}
static int inactive(void){return 0;}
static Task *setup_pair(void){
    Task *t;
    memset(&runtime,0,sizeof(runtime));
    memset(&program,0,sizeof(program));
    t=bind_task(1);
    runtime.anim_data.current=paired_animation;
    runtime.animation_namespace.map_certificate=runtime.anim_data;
    runtime.readonly_context.animation=runtime.anim_data;
    runtime.readonly_context.developer_program=runtime.anim_data;
    program.developer.certificate.current=paired_developer;
    runtime.readonly_context.developer=program.developer.certificate;
    developerReads=compositeReads=number_effect=0;
    programLive=1;
    return t;
}
static int query_case,query_count,query_validations;
static GscBreakdown55 query_observer;
static Task *query_directory[NOTIFY_SLOTS],*query_replaced[NOTIFY_SLOTS];
static int query_pair(uint64_t a,uint64_t b,uint64_t c){
    (void)a;(void)b;(void)c;assert(!"no Session shortcut in a VM read");return 0;
}
static int query_validate(void *arg,const GscEntityRef *ref){
    ++query_validations;
    assert(!arg&&ref&&ref->generation==1);
    if(query_case==14)runtime.now_ms++;
    return query_case!=15;
}
static int query_pulse(int (*current)(void*),void *context,int steps){
    ++query_count;
    if(query_case==9)live=0;
    if(query_case==10)programLive=0;
    if(query_case==11)runtime.executing_task->frames[0].pc++;
    if(query_case==12)runtime.executing_task->serial++;
    if(query_case==13)runtime.lifetime_tasks[0]=NULL;
    if(query_case==16)runtime.extra_tasks=query_replaced;
    if(query_case==17){runtime.extra_tasks=query_replaced;query_replaced[2]=runtime.executing_task;}
    if(query_case==18)runtime.task_count=1;
    if(query_case==19)runtime.readonly_context.developer_after_program=NULL;
    if(query_case==20)runtime.readonly_context.actor_current=NULL;
    if(query_case==21)runtime.readonly_context.frame_active=inactive;
    while(steps--)if(!current(context))return 0;
    return 1;
}
static int query_float(void *arg,const R243ActorFloatRequest *q,R243ActorFloatReply *reply,
                       char *error,size_t cap,int (*current)(void*),void *context){
    (void)arg;(void)error;(void)cap;assert(q->method==R243_ACTOR_FLOAT_PATH||
        q->method==R243_ACTOR_FLOAT_ENEMY||q->method==COD1_ACTOR_MOTION_ANGLE);
    if(!query_pulse(current,context,3))return 0;
    reply->bits=0x40a00000;reply->kind=COD1_FLOAT_VALUE;
    return 1;
}
static int query_stance(void *arg,const R243StanceRequest *q,R243StanceReply *reply,
                        char *error,size_t cap,int (*current)(void*),void *context){
    (void)arg;(void)error;(void)cap;
    assert(q->bit==2&&q->writeCount<=1);
    if(!query_pulse(current,context,4))return 0;
    reply->allowed=1;
    return 1;
}
static Task *query_prepare(int action,int slot){
    Task *t=setup_pair();
    GscRuntime *r=&runtime;
    query_case=action;query_count=query_validations=stale_peer=reader_case=0;
    r->readonly_context.developer_after_program=query_pair;
    t->depth=1;t->frames[0].self=t->initial_self;
    if(slot>0){
        memset(query_directory,0,sizeof(query_directory));
        memset(query_replaced,0,sizeof(query_replaced));
        r->lifetime_enabled=r->expand_map_tasks=1;r->task_count=slot;
        r->extra_capacity=NOTIFY_SLOTS;r->extra_tasks=query_directory;
        if(slot<=GSC_LIFETIME_TASK_CAPACITY)r->lifetime_tasks[slot-1]=t;
        else query_directory[slot-1-GSC_LIFETIME_TASK_CAPACITY]=t;
        if(slot<=NOTIFY_SLOTS)t->notify_slot=(uint16_t)slot;
    }
    r->actor_float_enabled=1;r->actor_float_mask=program.actor_float_selected=7;
    r->actor_float_host.validate=query_validate;r->actor_float_host.query=query_float;
    r->stance_enabled=1;program.stance_selected=2;
    r->stance_host.allowWrite=1;r->stance_host.validate=query_validate;r->stance_host.query=query_stance;
    switch(action){
    case 1:r->native_readonly_scan=0;break;
    case 2:query_observer.clock=clock_read;r->r55_breakdown_scope=&query_observer;break;
    case 3:t->initial_self.entity.slot=6;break;
    case 4:r->readonly_context.developer_after_program=NULL;break;
    case 5:r->readonly_context.developer_program.receipt++;break;
    case 6:t->notify_slot=5;break;
    case 7:stale_peer=1;t->initial_self.entity.slot=t->certificate.owner.slot=6;break;
    case 8:reader_case=5;r->entities.validate=r->readonly_entity_validate=borrowed_actor_read;break;
    case 22:t->notify_slot=0;break;
    case 23:t->notify_slot=UINT16_MAX;break;
    }
    return t;
}
static void query_cases(void){
    Value out,arg={0};
    static const int methods[]={R243_ACTOR_FLOAT_PATH,R243_ACTOR_FLOAT_ENEMY,COD1_ACTOR_MOTION_ANGLE};
    static const int slots[]={0,1,128,129,700,1024,1025};
    arg.kind=V_STRING;strcpy(arg.str,"crouch");
    for(int k=0;k<5;k++)for(int x=0;x<24;x++)for(int j=0;j<7;j++){
        int slot=slots[j];
        if((x==13&&slot!=1)||((x>=16&&x<=18)&&slot<=GSC_LIFETIME_TASK_CAPACITY+3))continue;
        Task *t=query_prepare(x,slot);
        int checks=k<3?5:6;
        int ok,optimized=k!=4&&(x==0||x==6||x==17||x>=22);
        memset(&out,0x71,sizeof(out));
        ok=k<3?r243_actor_float_call(&runtime,&t->initial_self,methods[k],0,81,&out):
            cod1_stance_invoke(&runtime,&t->initial_self,&arg,1,81,&out,k==4);
        assert(!runtime.entity_method_busy&&!runtime.actor_float_busy&&!runtime.stance_busy);
        assert(!r243ActorFloatActive&&!r243StanceActive);
        if((x>=7&&x<=16)||x==18){
            assert(!ok&&(runtime.error[0]||t->context_retired));
            for(unsigned i=0;i<sizeof(out);i++)assert(((unsigned char*)&out)[i]==0x71);
            if(x==7)assert(allocations==1&&actors>=3&&!query_count);
            if(x==8)assert(strstr(runtime.error,"mutated its borrowed identity"));
            if(x==9)assert(t->context_retired&&query_count==1&&query_validations==1);
            if(x==10)assert(strstr(runtime.error,"developer_script")&&query_validations==1);
            if(x>=11&&x<=13)assert(query_count==1&&query_validations==1);
            if(x==14||x==15)assert(!query_count&&query_validations==1);
        }else{
            int expected=optimized?checks:checks*2;
            if(k!=4&&(x==19||x==20||x==21))expected--;
            /* Losing a frame or Actor reader restores the post-read fences. */
            if(x==20||x==21)expected+=2*(checks-1);
            if(x==1)expected+=2*checks;
            assert(ok&&!runtime.error[0]&&query_count==1&&query_validations==checks);
            assert(allocations==checks&&owners==expected&&actors==expected);
            assert(out.kind==V_NUMBER&&out.number==(k<3?5.0f:1.0f));
            if(optimized)assert(compositeReads==checks&&developerReads==checks);
        }
    }
    stale_peer=reader_case=0;
    memset(&runtime,0,sizeof(runtime));memset(&program,0,sizeof(program));
    puts("PASS native Actor query reads, slot hints, directory relocation, call exits and stale owners");
}

static void composite_program_cases(void){
    query_cases();
    Task *t;
    GscRuntime *r=&runtime;
    GscReadOnlyContext *scan=&r->readonly_context;
    int i;
    for(i=0;i<4;i++){
        int n;
        t=setup_pair();
        if(i==1)t->map_certificate=runtime.anim_data;
        if(i==2)t->map_certificate.receipt=0;
        if(i==3)t->certificate.serial=0;
        for(n=1;n<=12;n++){
            assert(entity_certificate_current(r,t));
            assert(developerReads==n&&compositeReads==n);
            assert(owners==((i==1||i==2)?0:n));
            assert(actors==(i==3?0:n));
        }
        /* The next certificate must observe an immediate live change.
         * A direct animation read is never covered by the developer. */
        assert(anim_data_current(r,t)&&compositeReads==13);
        programLive=0;
        assert(!entity_certificate_current(r,t)&&compositeReads==14);
        assert(developerReads==13&&r->error[0]);
    }
    for(i=1;i<=13;i++){
        t=setup_pair();
        switch(i){
        case 1:r->native_readonly_scan=0;break;
        case 2:r->map_actor_animations_enabled=0;break;
        case 3:scan->developer_program.receipt++;break;
        case 4:scan->developer_program.current=animation;break;
        case 5:program.map_developer_selected=0;break;
        case 6:scan->developer.current=developer;break;
        case 7:scan->developer.receipt++;break;
        case 8:scan->animation.receipt++;break;
        case 9:scan->animation.current=animation;break;
        case 10:scan->frame_active=NULL;break;
        case 11:scan->frame_active=inactive;break;
        case 12:r->readonly_entity_user=r;break;
        case 13:r->readonly_entity_validate=NULL;break;
        }
        assert(entity_certificate_current(r,t));
        assert(developerReads==1&&compositeReads==2&&owners==1&&actors==1);
    }
    t=setup_pair();program.developer_selected=0;
    assert(entity_certificate_current(r,t)&&!developerReads&&compositeReads==1);
    t=setup_pair();r->animation_namespace.identity=0;
    assert(!entity_certificate_current(r,t)&&r->error[0]&&compositeReads==1&&!owners);
    t=setup_pair();r->animation_namespace.map_certificate.receipt=52;
    assert(!entity_certificate_current(r,t)&&r->error[0]&&compositeReads==1&&!owners);
    t=setup_pair();live=0;
    assert(!entity_certificate_current(r,t)&&t->status==TASK_DEAD&&actors==1);
    t=setup_pair();number_effect=7;
    assert(!entity_certificate_current(r,t)&&t->status==TASK_DEAD&&owners==1&&!actors);
    memset(&runtime,0,sizeof(runtime));
    memset(&program,0,sizeof(program));
    puts("PASS paired developer program, 13 independent fallback cases and immediate owner retirement");
}
static int program_pair(uint64_t token,uint64_t epoch,uint64_t id){
    assert(!"a statement read cannot call the Session shortcut");
    return 0;
}
static int foreign_map(uint64_t receipt){
    assert(receipt==51);return owner(receipt);
}
static int foreign_actor(const GscEntityRef*ref,uint64_t serial){
    assert(ref->slot==5);return actor(ref,serial);
}
/* Change only the captured actor, preserving the initial self, expressions
 * and dispatch order. A non-owner is still a valid script receiver and must
 * repeat the ordered guard. Each transfer has a real, independent cost. */
static Counts capture_sequence(int mode,int own,int lane,int retire){
    Task *t=setup_pair();
    Value result={0};
    GscBreakdown55 scope={0};
    int budget=8000;
    assemble(mode);
    if(!own)t->certificate.owner.slot=7;
    runtime.readonly_context.developer_after_program=program_pair;
    if(lane==1){scope.clock=clock_read;runtime.r55_breakdown_scope=&scope;}
    if(lane==2)runtime.native_readonly_scan=0;
    if(lane==3)runtime.readonly_context.developer_after_program=NULL;
    if(lane==4)t->map_certificate.current=foreign_map;
    if(lane==5)runtime.readonly_context.developer_program.receipt++;
    if(mode==EMPTY_RETURN)for(int n=1;n<5;n++){
        instructions[n].kind=I_METHOD;
        instructions[n].receiver=4;
        instructions[n].receiver_binding_kind=GSC_RECEIVER_TARGET_LOCAL_SCRIPT;
        instructions[n].receiver_script_target=1;
    }
    t->initial_thread_result=&result;
    assert(push_frame(&runtime,t,0,NULL,0,&t->initial_self,0));
    fail_read=retire&&mode==NUMBER_FIELD;
    assert(run_task_results(&runtime,t,&budget)==!fail_read);
    if(mode==NUMBER_WAIT){
        const ResultsNode *call=continuation.nodes;
        int previous=actors;
        assert(t->depth==2&&t->status==TASK_SLEEP&&t->wake_ms==1000);
        expect_pending_number(call);
        live=!retire;t->status=TASK_READY;
        assert(run_task_results(&runtime,t,&budget)==!retire&&actors>previous);
    }
    if(mode==NUMBER_FIELD)assert(host_reads==1);
    if(mode==FIELD_STORE)assert(host_reads==5&&fields[0].used&&fields[0].value.number==1);
    assert(!t->depth&&t->status==TASK_DEAD&&!runtime.error[0]);
    if(retire)assert(t->context_retired&&result.kind==V_UNDEFINED);
    else assert(!t->context_retired&&result.kind==V_NUMBER&&result.number==(mode>=NUMBER_ZERO?5:1));
    assert(lane==1?(ticks>0&&!scope.failures):!ticks);
    runtime.r55_breakdown_scope=NULL;t->initial_thread_result=NULL;
    return (Counts){owners,actors,allocations,8000-budget};
}
static void capture_cases(void){
    static const int modes[]={EMPTY_RETURN,FIELD_STORE,NUMBER_ZERO,NUMBER_ONE,NUMBER_FOUR,
                              NUMBER_WAIT,NUMBER_FIELD,FOUR_ARGUMENTS};
    int pairs=0;
    for(int lane=0;lane<6;lane++)for(int k=0;k<8;k++){
        int mode=modes[k];
        for(int retire=0;retire<=(mode==NUMBER_WAIT||mode==NUMBER_FIELD);retire++){
            Counts a=capture_sequence(mode,0,lane,retire),b=capture_sequence(mode,1,lane,retire);
            /* A native method captures its receiver after the operands.
             * No earlier argument can reuse an actor capture. Script methods
             * and field stores still reuse their own dispatch guard. */
            int saved=!lane&&(mode==EMPTY_RETURN||mode==FIELD_STORE)?4:0;
            assert(a.steps==b.steps&&a.maps-b.maps==saved&&a.certs-b.certs==saved);
            assert(saved?a.reads>b.reads:a.reads==b.reads);
            ++pairs;
        }
    }
    for(int k=0;k<10;k++){
        Task *t=setup_pair();
        Value target=t->initial_self;
        int checked=k!=1;
        runtime.readonly_context.developer_after_program=program_pair;
        t->depth=1;t->frames[0].self=target;
        if(k==2)target.kind=V_LEVEL;
        if(k==3)target.entity.slot=6;
        if(k==4)target.entity.generation++;
        if(k==5)runtime.readonly_context.frame_active=inactive;
        if(k==6)runtime.readonly_context.actor_current=NULL;
        if(k==7)runtime.readonly_entity_validate=NULL;
        if(k==8||k==9){
            runtime.entities.validate=runtime.readonly_entity_validate=borrowed_actor_read;
            reader_case=k==8?5:6;
        }
        int ok=results_actor_capture(&runtime,t,&target,17,&checked);
        assert(ok==(k!=4&&k!=8)&&checked==(k==0));
        if(!k)assert(allocations>=2);
        if(k==4)assert(strstr(runtime.error,"state receiver is stale or missing"));
        if(k==8)assert(strstr(runtime.error,"mutated its borrowed identity"));
        if(k==9)assert(runtime.now_ms);
        reader_case=0;
    }
    memset(&runtime,0,sizeof(runtime));
    memset(&program,0,sizeof(program));
    printf("PASS %d pairs of captured receiver arguments, assignments, dispatch, waits and 10 guard boundaries\n",pairs);
}
static Counts statement_trial(int effect,int link,int watch,int amount){
    Task*t=setup_pair();
    GscBreakdown55 scope={0};
    int budget=amount;
    DevBlock skip={0};Value result={0};
    assemble(EMPTY_RETURN);
    if(link)runtime.readonly_context.developer_after_program=program_pair;
    scope.clock=clock_read;runtime.r55_breakdown_scope=watch?&scope:NULL;
    t->initial_thread_result=&result;
    /* Exercise a sequence with identical work on both sides. */
    instructions[1].kind=I_JZ;instructions[1].expr=1;instructions[1].dest=4;
    instructions[2].kind=I_JUMP;instructions[2].dest=3;
    instructions[3].kind=I_EMPTY;instructions[4].kind=I_SET;
    instructions[4].expr=1;strcpy(instructions[4].name,"x");
    if(effect==1){
        skip.code_start=2;skip.code_end=4;program.dev_blocks=&skip;program.dev_count=1;
    }
    if(effect==2||effect==3){
        instructions[4].expr=5;
        instructions[5].expr=0;
        fail_read=effect==3;
    }
    if(effect==4){instructions[3].kind=I_WAIT;instructions[3].expr=0;}
    if(effect==5){runtime.readonly_context.developer_program.receipt=13;}
    if(effect==6){t->certificate.serial=0;}
    if(effect==7){runtime.native_readonly_scan=0;}
    if(effect==8){t->map_certificate=runtime.anim_data;}
    if(effect==9){t->map_certificate.receipt=0;}
    if(effect==10){instructions[2].kind=I_JZ;instructions[2].expr=0;instructions[2].dest=4;}
    if(effect==11){expressions[0].number=0;expressions[0].integer_value=0;}
    if(effect==12){instructions[1].kind=I_CALL;instructions[1].target=1;instructions[1].argc=0;}
    /* Same receipt, different provider. A non-actor scan may still be
     * valid on its own but cannot cover the following statement. */
    if(effect==13)t->map_certificate.current=foreign_map;
    if(effect==14)t->certificate.current=runtime.readonly_context.vehicle_current=foreign_actor;
    if(effect==15){
        /* The caller retains the computed function while the callee
         * executes its local statements. Its guard forbids carry. */
        program.function_ref_mode=runtime.function_refs_enabled=1;
        program.module_count=1;program.function_program_token=43;
        expressions[2].kind=E_FUNC_REF;expressions[2].target=2;
        strcpy(expressions[2].name,"child");strcpy(functions[2].name,"child");
        expressions[3].kind=E_DYNAMIC_CALL;expressions[3].a=2;expressions[3].b=-1;
        functions[0].end=1;functions[2].start=1;functions[2].end=6;
        instructions[1]=instructions[0];instructions[0].kind=I_RETURN;instructions[0].expr=3;
    }
    assert(push_frame(&runtime,t,0,NULL,0,&t->initial_self,0));
    if(amount==2){
        assert(!run_task_results(&runtime,t,&budget)&&runtime.error[0]&&budget==-1);
    }else{
        assert(run_task_results(&runtime,t,&budget)==(effect!=3));
        if(effect==4){
            int before=actors;
            assert(t->status==TASK_SLEEP);live=0;t->status=TASK_READY;
            assert(!run_task_results(&runtime,t,&budget)&&actors>before);
        }
        assert(!t->depth&&t->status==TASK_DEAD&&!runtime.error[0]);
        if(effect==3||effect==4)assert(t->context_retired&&result.kind==V_UNDEFINED);
        else assert(result.kind==V_NUMBER&&result.number==(effect==11?0:1));
        assert(host_reads==((effect==2||effect==3)?1:0));
        assert(watch?(ticks>0&&!scope.failures):!ticks);
    }
    t->initial_thread_result=NULL;
    runtime.r55_breakdown_scope=NULL;
    program.dev_blocks=NULL;program.dev_count=0;
    return (Counts){owners,actors,allocations,amount-budget};
}
/* The inner switch exits either to the next outer statement or directly
 * to a recheck of the outer condition. Neither transfer runs a callback. */
static Counts transfer_trial(int link,int action,int limit){
    Task*t=setup_pair();
    Value result={0};
    WhileNode loop={.cond_expr=1,.body_start=2,.body_end=7};
    SwitchNode sw={.instruction=2,.selector_expr=1,.body_start=3,.body_end=5,.default_case=-1,.case_count=1};
    CaseNode label={.kind=GSC_CASE_INTEGER,.integer=1,.body_start=3,.body_end=5,.next_case=-1};
    int budget=limit;
    assemble(EMPTY_RETURN);
    if(link)runtime.readonly_context.developer_after_program=program_pair;
    runtime.scalar_switch_enabled=program.scalar_switch_mode=1;
    program.whiles=&loop;program.switches=&sw;program.cases=&label;
    program.while_count=program.switch_count=program.case_count=1;
    functions[0].end=8;program.code_count=8;
    expressions[2]=(Expr){.kind=E_NUMBER,.integer=1};
    instructions[1]=(Instr){.kind=I_WHILE,.expr=1};
    instructions[2]=(Instr){.kind=I_SWITCH,.expr=1};
    instructions[3]=instructions[0];instructions[3].expr=2;
    instructions[4]=(Instr){.kind=(action&1)?I_BREAK:I_CONTINUE,
                            .target=action==0?1:action==3?3:2};
    instructions[5]=instructions[0];
    instructions[6]=(Instr){.kind=I_BREAK,.target=1};
    instructions[7]=(Instr){.kind=I_RETURN,.expr=1};
    t->initial_thread_result=&result;
    assert(push_frame(&runtime,t,0,NULL,0,&t->initial_self,0));
    int ok=run_task_results(&runtime,t,&budget);
    if(action>=2||limit<13+action){
        const char*why=action==2?"continue cannot target a switch":
            action==3?"break/continue target is not an active loop":"instruction budget exceeded";
        assert(!ok&&strstr(runtime.error,why)&&result.kind==V_UNDEFINED);
        if(action<2)assert(budget==-1);
    }else{
        assert(ok&&!runtime.error[0]&&t->status==TASK_DEAD);
        assert(result.kind==V_NUMBER&&result.number==action&&limit-budget==13+action);
    }
    t->initial_thread_result=NULL;task_frames_clear(t);
    program.whiles=NULL;program.switches=NULL;program.cases=NULL;
    return (Counts){owners,actors,allocations,limit-budget};
}
/* x[1][1] += child() keeps the parent root and first array entry live.
 * Local x in child() must not replace either. Inject a real replacement
 * during the first field read and make the next read observable. */
static int replace_path;
static int path_classify(void *u,const GscEntityRef*ref,const char*name,char*error,size_t size){
    Task*t=runtime.executing_task;
    ResultsPending*p=t->results->pending;
    Frame*f=t->frames;
    int answer=classify(u,ref,name,error,size);
    assert(t->depth==2&&f[0].classic!=f[1].classic);
    assert(p->path_ready&&p->expression_active&&p->path.count==2&&p->key_index==2);
    assert(p->path.base.kind==V_ARRAY&&f[0].classic->locals[0].value.array==p->path.base.array);
    assert(f[1].classic->locals[0].value.kind==(host_reads==1?V_NUMBER:V_UNDEFINED));
    if(replace_path){
        Value fresh={0};
        assert(host_reads==1&&array_new(&runtime,0,&fresh));
        if(replace_path==1)assert(assignment(&runtime,f,"x",fresh,0));
        else{
            int i=array_entry_find(&runtime,p->path.base.array,p->path.keys);
            assert(i>=0&&runtime.array_entries[i].value.kind==V_ARRAY);
            runtime.array_entries[i].value=fresh;
        }
    }
    return answer;
}
static Counts path_trial(int link,int change){
    Task*t=setup_pair();
    Value result={0};
    int budget=8000;
    assemble(EMPTY_RETURN);
    if(link)runtime.readonly_context.developer_after_program=program_pair;
    runtime.arrays_enabled=program.arrays_mode=runtime.game_array_enabled=1;
    runtime.r238_array_value_cow_enabled=program.r238_array_value_cow_selected=1;
    runtime.owned_numeric_delete_enabled=program.owned_numeric_delete_selected=1;
    runtime.sparse_numeric_arrays_enabled=1;array_index_rebuild55(&runtime);
    replace_path=change;runtime.entity_fields.classify=path_classify;
    expressions[2]=(Expr){.kind=E_EMPTY_ARRAY};
    expressions[6]=(Expr){.kind=E_INDEX,.a=1,.b=0};
    expressions[7]=(Expr){.kind=E_INDEX,.a=6,.b=0};
    instructions[0].expr=2;
    instructions[1]=(Instr){.kind=I_GAME_SET,.dest=7,.expr=0};
    instructions[2]=(Instr){.kind=I_MUTATE,.dest=7,.expr=3,.op=GSC_MUT_ADD};
    instructions[3]=(Instr){.kind=I_RETURN,.expr=7};
    instructions[4]=instructions[5]=instructions[6]=instructions[7]=instructions[0];
    instructions[5].expr=0;instructions[6].expr=instructions[7].expr=5;
    functions[0].end=4;functions[2].start=4;
    t->initial_thread_result=&result;
    assert(push_frame(&runtime,t,0,NULL,0,&t->initial_self,0));
    int ok=run_task_results(&runtime,t,&budget);
    if(change){
        const char*why=change==1?"captured array root changed":"captured array ancestor changed";
        assert(!ok&&strstr(runtime.error,why)&&host_reads==1&&result.kind==V_UNDEFINED);
    }else{
        assert(ok&&!runtime.error[0]&&t->status==TASK_DEAD&&host_reads==2);
        assert(result.kind==V_NUMBER&&result.number==2);
    }
    task_frames_clear(t);t->initial_thread_result=NULL;
    return (Counts){owners,actors,allocations,8000-budget};
}
/* A sender waits one second, then wakes the listener in its own bucket.
 * Observe dispatch order at the first field read in each continuation. */
static int event_order;
static int event_classify(void*u,const GscEntityRef*ref,const char*name,char*error,size_t size){
    assert(runtime.now_ms==1001&&r237_bucket(&runtime)==1000);
    event_order=event_order*10+(int)runtime.executing_task->serial;
    return classify(u,ref,name,error,size);
}
static Counts queue_trial(int link,int stale){
    Task*listener=setup_pair(),*sender;
    GscRuntime*r=&runtime;
    uint64_t generation;
    Value result={0};
    int steps;
    assemble(EMPTY_RETURN);
    if(link)r->readonly_context.developer_after_program=program_pair;
    event_order=0;r->entity_fields.classify=event_classify;
    r->r237_frame_buckets_enabled=program.r237_frame_buckets_selected=1;
    r->r237_next_insertion=1;r->next_serial=2;
    expressions[2].kind=E_STRING;strcpy(expressions[2].name,"resume");
    instructions[1]=(Instr){.kind=I_WAITER,.expr=2};
    instructions[2]=instructions[3]=instructions[0];instructions[2].expr=5;
    instructions[4]=(Instr){.kind=I_RETURN,.expr=1};
    instructions[5]=(Instr){.kind=I_WAIT,.expr=0};
    instructions[6]=instructions[0];
    instructions[7]=(Instr){.kind=I_NOTIFY,.expr=2};
    instructions[8]=instructions[2];
    instructions[9]=(Instr){.kind=I_RETURN,.expr=0};
    functions[0].end=5;functions[1].start=5;functions[1].end=program.code_count=10;
    /* Use the scheduler's normal allocation and retirement of ResultsTask. */
    listener->results=NULL;listener->initial_thread_result=&result;
    assert(push_frame(r,listener,0,NULL,0,&listener->initial_self,0));
    assert(spawn(r,1,NULL,0,&listener->initial_self,0));
    sender=task_at(r,1);
    assert(r237_queue_offer(r,listener,0,0)&&listener->r237_insertion==2&&sender->r237_insertion==1);
    r->executing_task=NULL;r->advancing=0;
    assert(gsc_r237_frame_begin(r,1000,&generation)&&gsc_r237_run_current_bucket(r,generation));
    assert(gsc_r237_advance_exclusive(r,generation)&&r237_bucket(r)==1000);
    assert(listener->status==TASK_EVENT&&!strcmp(listener->event,"resume")&&!listener->r237_enqueued);
    assert(sender->status==TASK_SLEEP&&sender->wake_ms==1000&&sender->r237_insertion==3);
    assert(r->r237_next_insertion==4&&!host_reads);
    steps=MAX_STEPS-r->r237_frame_budget;
    if(stale)listener->certificate.owner.generation++;
    assert(gsc_r237_frame_begin(r,1001,&generation)&&gsc_r237_run_current_bucket(r,generation));
    assert(gsc_r237_advance_exclusive(r,generation)&&r237_bucket(r)==1001);
    assert(!r->error[0]&&listener->status==TASK_DEAD&&sender->status==TASK_DEAD);
    assert(!listener->r237_enqueued&&!sender->r237_enqueued&&!sender->context_retired);
    assert(listener->context_retired==stale&&r->r237_next_insertion==(stale?4:5));
    assert(event_order==(stale?2:21)&&host_reads==(stale?1:2));
    assert(stale?result.kind==V_UNDEFINED:result.kind==V_NUMBER&&result.number==1);
    listener->initial_thread_result=NULL;task_results_clear(listener);task_results_clear(sender);
    return (Counts){owners,actors,allocations,steps+MAX_STEPS-r->r237_frame_budget};
}
static int payload_test_mode,held_reads;
static int held_event_body(const GscEntityRef *q,uint64_t serial){
    ++held_reads;
    return serial==29&&q->slot==5&&payload_test_mode!=10;
}
static void event_owner_cases(void){
    static const char *names[]={"death","damage","change"};
    static const int methods[]={ENTITY_EVENT_NOTIFY,ENTITY_EVENT_WAITTILL,ENTITY_EVENT_ENDON};
    for(int name=0;name<3;name++)for(int k=0;k<3;k++)for(int mode=0;mode<15;mode++){
        Task *t=setup_pair();
        GscRuntime *r=&runtime;
        GscBreakdown55 scope={0};
        Value event={0},self=t->initial_self;
        int args[]={0},ok;
        event.kind=V_STRING;strcpy(event.str,names[name]);
        payload_test_mode=mode;held_reads=reader_case=stale_peer=0;
        r->events_enabled=r->event_payloads_enabled=r->endon_enabled=1;
        r->readonly_context.developer_after_program=program_pair;
        t->depth=1;t->frames[0].self=self;
        if(mode==1)r->native_readonly_scan=0;
        if(mode==2){scope.clock=clock_read;r->r55_breakdown_scope=&scope;}
        if(mode==3)self.entity.slot=6;
        if(mode==4)live=0;
        if(mode==5){stale_peer=1;self.entity.slot=t->certificate.owner.slot=6;}
        if(mode==6||mode==7){
            reader_case=mode==6?5:9;
            if(mode==7)r->native_readonly_scan=0;
            r->entities.validate=r->readonly_entity_validate=borrowed_actor_read;
        }
        if(mode==8||mode==9||mode==10){
            t->returned_body=t->certificate;t->returned_body.serial=29;
            t->returned_body.current=held_event_body;t->returned_serial=t->serial;
            live=0;
            if(mode==9)self.entity.generation=2;
        }
        if(mode==11)r->readonly_context.developer_after_program=NULL;
        if(mode==12)r->readonly_context.frame_active=inactive;
        if(mode==13||mode==14){t->retained_owner_refs=1;if(mode==14)live=0;}
        ok=run_payload_event(r,t,t->frames,methods[k],&self,&event,args,1,77);
        if(mode==4||mode==5||mode==6||mode==7||mode==9||mode==10||mode==14){
            assert(!ok&&(r->error[0]||t->context_retired)&&!t->endon_count&&t->status!=TASK_EVENT);
            if(mode==4||mode==14)assert(!allocations&&t->context_retired);
            if(mode==5)assert(allocations==1&&actors==3&&strstr(r->error,"stale"));
            if(mode==6)assert(strstr(r->error,"mutated its borrowed identity"));
            if(mode==7)assert(allocations==1&&t->context_retired);
            if(mode==9)assert(held_reads==3&&!actors&&allocations==1&&strstr(r->error,"stale"));
            if(mode==10)assert(t->context_retired&&held_reads==1&&!allocations);
        }else{
            int checks=mode==0||mode==13?1:3;
            assert(ok&&!r->error[0]&&!t->context_retired&&allocations==1&&owners==checks);
            if(mode==8)assert(!actors&&held_reads==3);
            else assert(actors==checks&&!held_reads);
            if(k==0)assert(t->status==TASK_READY&&!t->endon_count);
            if(k==1)assert(t->status==TASK_EVENT&&!strcmp(t->event,event.str));
            if(k==2)assert(t->status==TASK_READY&&t->endon_count==1);
        }
        if(mode==13||mode==14)assert(t->retained_owner_refs==1);
    }
    /* The event source is live. A separate death waiter must still
     * lose its own context if its old allocation has been replaced. */
    for(int stale=0;stale<2;stale++){
        Task *sender=setup_pair(),*waiter=runtime.tasks+1;
        Value event={0};
        int args[]={0};
        runtime.readonly_context.developer_after_program=program_pair;
        runtime.events_enabled=runtime.event_payloads_enabled=runtime.endon_enabled=1;
        runtime.owned_wait_delivery_enabled=1;
        runtime.task_count=2;sender->depth=waiter->depth=1;
        waiter->serial=2;waiter->status=TASK_EVENT;
        waiter->map_certificate=sender->map_certificate;
        waiter->certificate=sender->certificate;
        if(stale)waiter->certificate.owner.generation++;
        event.kind=V_STRING;strcpy(event.str,"death");
        waiter->event_scope=EVENT_ENTITY;waiter->event_owner=sender->initial_self.entity;
        strcpy(waiter->event,event.str);
        assert(run_payload_event(&runtime,sender,sender->frames,ENTITY_EVENT_NOTIFY,
                                 &sender->initial_self,&event,args,1,77));
        assert(!runtime.error[0]&&sender->status==TASK_READY&&!sender->context_retired);
        assert(waiter->status==(stale?TASK_DEAD:TASK_READY)&&waiter->context_retired==stale);
        assert(owners==2&&actors==2&&allocations==1);
    }
    reader_case=stale_peer=0;
    memset(&runtime,0,sizeof(runtime));memset(&program,0,sizeof(program));
    puts("PASS 135 actor event source checks, 2 waiter checks, death, retained and returned body, refusal and observer");
}

static void boundary_cases(void){
    event_owner_cases();
    for(int k=0;k<4;k++){
        Counts a=transfer_trial(0,k,8000),b=transfer_trial(1,k,8000);
        assert(a.steps==b.steps&&a.certs>b.certs);
        if(k<2){
            for(int link=0;link<2;link++){
                transfer_trial(link,k,a.steps);
                transfer_trial(link,k,a.steps-1);
            }
            a=queue_trial(0,k);b=queue_trial(1,k);
            assert(a.steps==b.steps&&a.certs>b.certs&&a.reads>b.reads);
        }
        if(k<3){
            a=path_trial(0,k);b=path_trial(1,k);
            assert(a.steps==b.steps&&a.certs>b.certs&&a.reads>b.reads);
        }
    }
    puts("PASS nested transfers, budget, parent array captures and R237 sleep/notify order");
}
/* Compare the same nested calls with and without map storage. Only
 * ordinary classic scalar returns can share the caller's final check.
 * Advance both programs through the actual evaluator and task epilogue. */
static Counts pop_trial(int storage,int path,int mode){
    Task*t=setup_pair();
    Value result={0};
    GscBreakdown55 scope={0};
    int budget=8000;
    assemble(mode);
    runtime.readonly_context.developer_after_program=program_pair;
    runtime.lifetime_enabled=runtime.r243_thread_start_enabled=1;
    runtime.r237_frame_buckets_enabled=runtime.r238_array_value_cow_enabled=1;
    runtime.expand_map_tasks=storage;
    runtime.lifetime_tasks[0]=t;runtime.r237_next_insertion=1;
    if(path==1)runtime.native_readonly_scan=0;
    if(path==2){scope.clock=clock_read;runtime.r55_breakdown_scope=&scope;}
    if(path==3)runtime.readonly_context.developer_after_program=NULL;
    if(path==4)t->map_certificate.current=foreign_map;
    if(path==5)t->certificate.current=runtime.readonly_context.vehicle_current=foreign_actor;
    if(path==6)t->certificate.serial=0;
    if(path==7)instructions[6].expr=4; /* self requires the full return fences */
    if(path==8)instructions[6].expr=5; /* host read, followed by a fresh validation */
    assert(push_frame(&runtime,t,0,NULL,0,&t->initial_self,0));
    t->initial_thread_result=&result;
    assert(run_task_results(&runtime,t,&budget));
    if(mode==WAIT_ARGUMENT){
        int before=actors;
        assert(t->depth==2&&t->status==TASK_SLEEP);
        live=0;t->status=TASK_READY;
        assert(!run_task_results(&runtime,t,&budget)&&t->context_retired&&actors>before);
        assert(result.kind==V_UNDEFINED);
    }else{
        assert(result.kind==V_NUMBER&&result.number==1);
        assert(!t->context_retired);
        if(path==8)assert(host_reads==4);
    }
    assert(!t->depth&&t->status==TASK_DEAD&&!runtime.error[0]);
    assert(path==2?(ticks>0&&!scope.failures):!ticks);
    if(runtime.classic_spare){
        assert(storage&&path!=1&&path!=2);
        GSC_RUNTIME_FREE(runtime.classic_spare);
        runtime.classic_spare=NULL;
    }
    runtime.r55_breakdown_scope=NULL;t->initial_thread_result=NULL;
    return (Counts){owners,actors,allocations,8000-budget};
}
static void pop_cases(void){
    static const int modes[]={EMPTY_RETURN,FOUR_ARGUMENTS,METHOD_ONE,METHOD_FOUR,WAIT_ARGUMENT};
    int pairs=0;
    for(int k=0;k<5;k++)for(int path=0;path<=8;path++){
        if((path==7||path==8)&&modes[k]!=FOUR_ARGUMENTS)continue;
        if(modes[k]==WAIT_ARGUMENT&&path)continue;
        Counts a=pop_trial(0,path,modes[k]),b=pop_trial(1,path,modes[k]);
        int shared=(!path||path==8)&&modes[k]!=WAIT_ARGUMENT?4:0;
        assert(a.steps==b.steps&&a.maps-b.maps==shared&&a.certs-b.certs==shared);
        assert(shared?a.reads>b.reads:a.reads==b.reads);
        ++pairs;
    }
    memset(&runtime,0,sizeof(runtime));
    memset(&program,0,sizeof(program));
    printf("PASS %d caller checks across ordinary returns, methods, host reads, observer and waits\n",pairs);
}
static void statement_cases(void){
    for(int k=0;k<=15;k++) {
        Counts a=statement_trial(k,0,0,8000),b=statement_trial(k,1,0,8000);
        Counts c=statement_trial(k,0,1,8000),d=statement_trial(k,1,1,8000);
        assert(a.steps==b.steps&&a.steps==c.steps&&c.steps==d.steps);
        assert(!memcmp(&c,&d,sizeof(c)));
        if(k==5||k==6||k==7||k>=13)assert(!memcmp(&a,&b,sizeof(a)));
        else assert(a.certs>b.certs&&a.reads>b.reads);
        printf("edge=%d steps=%d certificates=%d/%d reads=%d/%d\n",k,a.steps,a.certs,b.certs,a.reads,b.reads);
    }
    statement_trial(0,0,0,2);statement_trial(0,1,0,2);
    puts("PASS actor statements, branch, skip, call, wait, owner loss, callbacks, budget and fallback");
}
/* A pure two-string comparison may carry the entry read, even when
 * the numeric selector is set. Verify exact Values against the original
 * copying evaluator, plus guard counts in a full expression return. */
static void string_comparison_cases(void) {
    for(int lane=0;lane<3;lane++)for(int s=0;s<2;s++)
    for(int ar=0;ar<3;ar++)for(int neg=0;neg<2;neg++)for(int pair=0;pair<4;pair++){
        Task *t=setup_pair();
        GscRuntime *r=&runtime;
        GscBreakdown55 scope={0};
        int budget=8000,op=neg?T_NE:T_EQ,checks;
        Value a={0},b={0},expected,actual,ret={0};
        Expr *e=&expressions[2];
        assemble(EMPTY_RETURN);
        r->scalar_switch_enabled=s;
        r->native_readonly_scan=lane!=1;
        r->readonly_context.developer_after_program=program_pair;
        scope.clock=clock_read;r->r55_breakdown_scope=lane==2?&scope:NULL;
        a.kind=b.kind=V_STRING;
        if(pair){
            strcpy(a.str,"Actor");strcpy(b.str,pair==1?"Actor":pair==2?"actor":"Actors");
        }
        expressions[0].kind=E_VAR;strcpy(expressions[0].name,"y");
        e->kind=E_BINARY;e->a=1;e->b=0;e->op=op;e->float_arithmetic=ar;
        assert(results_binary_data(r,e,&a,&b,1)==(lane==0));
        assert(!results_binary_data(r,e,&a,&b,0));
        assert(results_operator(r,e,a,b,19,&expected));
        memset(&actual,0xa5,sizeof(actual));
        assert(results_binary56(r,e,&a,&b,19,&actual)&&!memcmp(&expected,&actual,sizeof(actual)));
        assert(actual.kind==V_NUMBER&&actual.integer&&actual.number==(neg^(pair<2)));
        functions[0].end=1;instructions[0].kind=I_RETURN;instructions[0].expr=2;
        t->initial_thread_result=&ret;
        assert(push_frame(r,t,0,NULL,0,&t->initial_self,0));
        assert(assignment(r,t->frames,"x",a,0)&&assignment(r,t->frames,"y",b,0));
        checks=actors;
        assert(run_task_results(r,t,&budget)&&!r->error[0]&&t->status==TASK_DEAD);
        assert(!memcmp(&expected,&ret,sizeof(ret)));
        assert(lane?actors>checks+1:actors==checks+1);
        assert(lane==2?(ticks>0&&!scope.failures):!ticks);
        t->initial_thread_result=NULL;r->r55_breakdown_scope=NULL;
        a.kind=V_UNDEFINED;assert(!results_binary_data(r,e,&a,&b,1));
        a.kind=V_ENTITY;assert(!results_binary_data(r,e,&a,&b,1));
        a.kind=V_NUMBER;assert(!results_binary_data(r,e,&a,&b,1));
        a.kind=V_LOCALIZED_STRING;assert(!results_binary_data(r,e,&a,&b,1));
        a.kind=V_STRING;e->op='+';assert(!results_binary_data(r,e,&a,&b,1));
    }
    puts("PASS 144 exact string comparisons with both scalar modes and ordered observers");
}
/* Issuing a certificate and checking the new stamp used to make two
 * independent lookups before any callback. Compare all admitted modes
 * and invalid bindings, with a second unrelated entry in front. */
static void root_issue_cases(void){
    GscRuntime *r=&runtime;
    R243TimeRoot prefix={0},current={0},other={0};
    uint64_t stamp;
    int count=0,ok;
    assert(!r243_time_root_registry);
    memset(r,0,sizeof(*r));r->program=&program;
    assert(!r237_owner_enter(NULL,&stamp));
    for(unsigned mask=0;mask<1024;mask++){
        prefix.registry_next=(mask&1)?&current:NULL;
        r243_time_root_registry=(mask&2)?&prefix:prefix.registry_next;
        r->r243_controller_enabled=!!(mask&4);
        r->r243s_profile.enabled=!!(mask&8);
        r->r243_time_root_teardown=!!(mask&16);
        current.runtime=r;
        current.program=(mask&32)?&program:NULL;
        current.closing=!!(mask&64);
        current.incarnation=(mask&128)?39:(mask&256)?UINT64_MAX:0;
        for(int p=0;p<3;p++){
            r->r243_time_root=p==0?NULL:p==1?&current:&other;
            if(mask&512)r->program=NULL;else r->program=&program;
            uint64_t old=r237_owner_stamp(r);
            ok=r237_owner_current(r,old);
            stamp=UINT64_MAX;
            assert(r237_owner_enter(r,&stamp)==ok);
            if(ok)assert(stamp==old);
            count++;
        }
    }
    r243_time_root_registry=&current;
    memset(r,0,sizeof(*r));r->program=&program;
    r->r243_time_root=&current;r->r243_controller_enabled=1;
    current.program=&program;current.closing=0;current.incarnation=42;
    assert(r237_owner_enter(r,&stamp)&&stamp==42);
    current.incarnation++;
    assert(!r237_owner_current(r,stamp));
    r243_time_root_registry=NULL;memset(r,0,sizeof(*r));
    assert(count==3072);
    puts("PASS 3072 registration, legacy, binding and teardown combinations, and seal replacement");
}
static GscNativeRegistry *original_registry;
static int definition_calls,retire_definition;
static int alternate_definition(void *user,const GscNativeValue *args,int argc,
                                GscNativeValue *result,char *error,size_t size){
    GscRuntime *r=user;
    assert(r==&runtime);
    ++definition_calls;
    assert(!gsc_native_registry_matches_global(r->native_registry,r->native_isdefined_import,
                                                alternate_definition,r));
    if(!bridge_isdefined_callback(user,args,argc,result,error,size))return 0;
    /* Even a callback that leaves the known binding in place must be
     * observed through the ordinary exit guard. */
    r->native_registry=original_registry;
    if(retire_definition)live=0;
    return 1;
}
static void definition_cases(void){
    static const int kinds[]={V_UNDEFINED,V_NUMBER,V_STRING,V_VECTOR,V_ENTITY};
    for(int form=0;form<2;form++)for(int k=0;k<5;k++)for(int mode=0;mode<5;mode++){
        Task *t=setup_pair();
        GscRuntime *r=&runtime;
        GscBreakdown55 scope={0};
        int budget=8000,checks,slot;
        Value a={0},ret={0};
        char error[128];
        GscNativeEntryInfo entry;
        GscNativeRegistry *alternate=NULL;
        Expr *e=&expressions[2];
        assemble(EMPTY_RETURN);
        r->native_readonly_scan=mode!=1;
        r->readonly_context.developer_after_program=program_pair;
        scope.clock=clock_read;r->r55_breakdown_scope=mode==2?&scope:NULL;
        assert(bridge_init(r,error,sizeof(error)));
        original_registry=r->native_registry;slot=r->native_isdefined_import;
        assert(gsc_native_registry_matches_global(original_registry,slot,bridge_isdefined_callback,r));
        assert(!gsc_native_registry_matches_global(NULL,slot,bridge_isdefined_callback,r));
        assert(!gsc_native_registry_matches_global(original_registry,-1,bridge_isdefined_callback,r));
        assert(!gsc_native_registry_matches_global(original_registry,gsc_native_registry_count(original_registry),bridge_isdefined_callback,r));
        assert(!gsc_native_registry_matches_global(original_registry,slot,bridge_isdefined_callback,t));
        assert(!gsc_native_registry_matches_global(original_registry,slot,NULL,r));
        assert(!gsc_native_registry_matches_global(original_registry,slot,alternate_definition,r));
        definition_calls=0;retire_definition=mode==4;
        if(mode>=3){
            assert(gsc_native_registry_get(original_registry,slot,&entry));
            alternate=gsc_native_registry_new();assert(alternate);
            assert(gsc_native_registry_add(alternate,&entry.contract,&slot,error,sizeof(error)));
            assert(slot==r->native_isdefined_import);
            assert(gsc_native_registry_bind_global(alternate,slot,alternate_definition,r,error,sizeof(error)));
            assert(!gsc_native_registry_matches_global(alternate,slot,alternate_definition,r));
            assert(gsc_native_registry_seal(alternate,error,sizeof(error)));
            r->native_registry=alternate;
        }
        a.kind=kinds[k];a.entity=t->certificate.owner;
        if(a.kind==V_STRING)strcpy(a.str,"value");
        if(a.kind==V_NUMBER)scalar_integer(&a,8);
        e->kind=form?E_NATIVE_CALL:E_ISDEFINED;
        e->call_binding=GSC_EXPR_TARGET_BUILTIN;e->target=find_builtin("isdefined");
        e->argc=1;e->args[0]=e->a=1;strcpy(e->name,"isdefined");
        assert(results_plain_definition(r,e->target,&a,1,1)==(mode==0&&k<4));
        assert(!results_plain_definition(r,e->target,&a,1,0));
        assert(!results_plain_definition(r,e->target,&a,0,1));
        assert(!results_plain_definition(r,-1,&a,1,1));
        assert(!results_plain_definition(r,BUILTIN_COUNT,&a,1,1));
        functions[0].end=1;instructions[0].kind=I_RETURN;instructions[0].expr=2;
        t->initial_thread_result=&ret;
        assert(push_frame(r,t,0,NULL,0,&t->initial_self,0));
        assert(assignment(r,t->frames,"x",a,0));
        checks=actors;
        assert(run_task_results(r,t,&budget)==!retire_definition);
        assert(t->status==TASK_DEAD&&!r->error[0]);
        if(retire_definition)assert(t->context_retired&&ret.kind==V_UNDEFINED);
        else assert(ret.kind==V_NUMBER&&ret.integer&&ret.number==(a.kind!=V_UNDEFINED));
        assert(mode||k==4?actors>checks+1:actors==checks+1);
        assert(mode==2?(ticks>0&&!scope.failures):!ticks);
        assert(definition_calls==(mode>=3));
        assert(r->native_registry==original_registry);
        assert(r->native_stats.isdefined_dispatches==1&&r->native_stats.isdefined_callbacks==1&&
               r->native_stats.isdefined_completed==1);
        t->initial_thread_result=NULL;r->r55_breakdown_scope=NULL;
        r->native_registry=NULL;
        if(alternate)gsc_native_registry_free(alternate);
        gsc_native_registry_free(original_registry);
        original_registry=NULL;
    }
    puts("PASS 50 genuine definition dispatches, registry replacement, receiver loss and observers");
}
/* A lexical result belongs to this evaluation only. Direct delivery
 * copies every byte before any further callback or statement can run. */
static void lexical_reads(void){
    ClassicFrameStorage *storage;
    const char *names[]={"self","level","true","false","undefined","missing","x","long_name"};
    for(int mode=0;mode<3;mode++)for(int data=0;data<4;data++)for(int n=0;n<8;n++){
        Task *t=bind_task(mode!=1);
        GscRuntime *r=&runtime;
        GscBreakdown55 scope={0};
        Frame *f=&t->frames[0];
        Value old,scratch,result;
        const Value *src=&scratch;
        int local=0,read=0,budget=63;
        assemble(EMPTY_RETURN);
        assert(push_frame(r,t,0,NULL,0,&t->initial_self,0));
        storage=f->classic;assert(storage&&!f->compact);f->local_count=3;
        for(int k=0;k<3;k++){
            Local *slot=storage->locals+k;
            strcpy(slot->name,k==1?"long_name":"x");
            memset(&slot->value,0x33+k,sizeof(slot->value));
            slot->value.kind=data==0?V_NUMBER:data==1?V_STRING:data==2?V_ARRAY:V_ENTITY;
            slot->value.number=(float)(k+1);
            slot->value.array=(unsigned)(k+1);
            slot->value.entity=t->initial_self.entity;
            strcpy(slot->value.str,k==2?"last":"other");
        }
        continuation.active[0]=1;continuation.written_frames=1;
        expressions[1].kind=E_VAR;strcpy(expressions[1].name,names[n]);
        memset(&old,0x01,sizeof(old));memset(&scratch,0xa7,sizeof(scratch));
        assert(eval_inner(r,f,1,0,&old,9,&local,NULL)&&local);
        assert(eval_inner(r,f,1,0,&scratch,9,&local,&src)&&local);
        assert(!memcmp(&old,src,sizeof(old)));
        assert(src!=&scratch);
        if(n==0)assert(src==&f->self);
        if(n==6)assert(src==&storage->locals[2].value);
        if(n==7)assert(src==&storage->locals[1].value);
        if(n==2||n==3)assert(src->kind==V_NUMBER&&src->integer==1&&
            !src->integer_exact&&src->number==(n==2?1.f:0.f));
        if(n==1)assert(src->kind==V_LEVEL);
        if(n==4||n==5)expect_zero(src,sizeof(*src));
        scope.clock=clock_read;r->r55_breakdown_scope=mode==2?&scope:NULL;
        assert(results_guard_read(r,t,9,&read));
        assert(results_eval_continuation(r,t,f,1,&result,9,&budget,read,&read)==1);
        assert(budget==62&&!continuation.node_count&&!continuation.pending[0].expression_active);
        frame_release(f);
        assert(!memcmp(&old,&result,sizeof(old)));
        t->depth=0;r->r55_breakdown_scope=NULL;
    }
    puts("PASS 96 lexical results, exact payload, latest local, detached output and observer");
}

/* Stop on the next budget debit, before any subsequent statement can
 * clear a stale byte. The full pending image must already be empty. */
static void fresh_checks(void){
    static const int kind[]={I_SET,I_JZ,I_EMPTY,I_JUMP,I_CONTINUE,I_BREAK};
    int frame,n,mode;
    for(frame=0;frame<MAX_FRAMES;frame++)for(n=0;n<7;n++){
        ResultsPending *p=&continuation.pending[frame];
        memset(p,0,sizeof(*p));continuation.active[frame]=1;
        p->instruction=123;
        if(n<2)memset(&p->value,0xa7,sizeof(p->value));
        if(n==6){
            memset(p,0x5c,offsetof(ResultsPending,args)+4*sizeof(Value));
            memset(&p->loop,0x73,sizeof(p->loop));
            memset(p->ancestors,0x94,3*sizeof(*p->ancestors));
            p->argument=4;p->key_index=3;
        }
        results_clear_statement(&continuation,frame,n==6?-1:kind[n]);
        assert(!continuation.active[frame]);expect_zero(p,sizeof(*p));
    }
    for(mode=0;mode<5;mode++)for(n=0;n<6;n++){
        Task *t=setup_pair();
        GscRuntime *r=&runtime;
        GscBreakdown55 scope={0};
        Frame *f=&t->frames[0];
        ResultsPending *p=&continuation.pending[0];
        Instr *op=instructions+1;
        int budget=n<2?2:1;
        assemble(EMPTY_RETURN);
        op->kind=kind[n];op->dest=4;op->target=0;op->expr=0;
        strcpy(op->name,"x");
        if(mode!=4)r->readonly_context.developer_after_program=program_pair;
        if(mode==1)r->native_readonly_scan=0;
        if(mode==2){scope.clock=clock_read;r->r55_breakdown_scope=&scope;}
        assert(push_frame(r,t,0,NULL,0,&t->initial_self,0));
        f->pc=1;
        if(n>=4){
            f->loop_count=1;
            f->classic->loops[0]=(FlowLoop){0,I_WHILE,0,1,4,0};
        }
        if(mode==3){
            /* A resumed statement can hold state beyond its final value.
             * The new dispatch must not infer freshness from the opcode. */
            f->pc=2;continuation.active[0]=1;p->instruction=1;
            p->current.kind=V_NUMBER;p->current.number=13.f;
            p->owner=t->initial_self;
        }
        assert(!run_task_results(r,t,&budget)&&strstr(r->error,"instruction budget exceeded"));
        assert(budget==-1&&t->depth==1&&!continuation.active[0]&&!continuation.node_count);
        assert(f->pc==(n<3?2:4));
        if(n>=4)assert(f->loop_count==(n==4));
        expect_zero(p,sizeof(*p));
        frame_release(f);t->depth=0;r->r55_breakdown_scope=NULL;
    }
    memset(&runtime,0,sizeof(runtime));memset(&program,0,sizeof(program));
    puts("PASS 112 exact statement images and 30 budget stops including restored and observed frames");
}

/* An older suspended call may own active operands below the current
 * expression root. An inactive slot may still hold every previous argument.
 * Only the former is a root and neither may become the new result. */
static Task *atom_task(int nested,int prior){
    Task *t=setup_pair();
    ResultsTask *s=t->results;
    assemble(EMPTY_RETURN);
    runtime.scalar_switch_enabled=runtime.objectives_enabled=1;
    assert(push_frame(&runtime,t,0,NULL,0,&t->initial_self,0));
    s->active[0]=1;
    if(nested){
        s->node_count=1;s->pending[0].expression_active=1;
        s->nodes[0].expression=3;s->nodes[0].phase=RESULTS_CALL_WAIT;
        s->nodes[0].receiver_guard=1;s->nodes[0].receiver=t->initial_self;
        assert(push_frame(&runtime,t,2,NULL,0,&t->initial_self,0));
        s->active[1]=1;
    }
    s->written_frames=(unsigned char)t->depth;
    s->written_nodes=(unsigned char)(nested+prior);
    if(prior){
        ResultsNode *slot=s->nodes+nested;
        slot->phase=RESULTS_CALL_READY;slot->argument=MAX_PARAMS;slot->expression=7;
        slot->function_guard=1;slot->b.kind=V_FUNCTION;
        slot->receiver_guard=1;slot->receiver.kind=V_ENTITY;
        for(int k=0;k<MAX_PARAMS;k++){
            slot->args[k].kind=V_ARRAY;
            slot->args[k].array=(unsigned)(k+1);
        }
    }
    return t;
}
static void direct_root_cases(void){
    static const char *names[]={"self","level","true","false","undefined","absent","x","x","x","x"};
    static const int kinds[]={V_NUMBER,V_STRING,V_ENTITY,V_ARRAY};
    enum {DIRECT,GENERIC,OBSERVED,UNCHECKED,COHORT,FIRST};
    for(int mode=DIRECT;mode<=FIRST;mode++)for(int nested=0;nested<2;nested++)for(int i=0;i<14;i++){
        Task *t=atom_task(nested,mode!=FIRST);
        GscRuntime *r=&runtime;
        ResultsTask *s=t->results;
        Frame *f=&t->frames[nested];
        Expr *e=expressions+1;
        GscBreakdown55 scope={0};
        PlacedCohortWitness witness={0};
        ResultsNode prior=s->nodes[nested],parent=s->nodes[0];
        Value expected,out;
        int local=0,entry=0,exit=-1,budget=1;
        if(mode==GENERIC)r->native_readonly_scan=0;
        if(mode==COHORT)r->placed_cohort=&witness;
        if(mode==OBSERVED){scope.clock=clock_read;r->r55_breakdown_scope=&scope;}
        if(i<10){
            strcpy(e->name,names[i]);
            if(i>=6){
                f->local_count=2;
                for(int k=0;k<2;k++){
                    Local *v=f->classic->locals+k;
                    strcpy(v->name,"x");memset(&v->value,0x33+k,sizeof(v->value));
                    v->value.kind=k?kinds[i-6]:V_UNDEFINED;
                    v->value.number=5.0f;strcpy(v->value.str,"local");
                    v->value.entity=t->initial_self.entity;v->value.array=3;
                }
            }
        }else if(i<12){
            e->kind=E_NUMBER;e->number=-0.0f;e->integer=i==11;e->integer_value=INT32_MAX-2;
        }else{
            e->kind=i==12?E_STRING:E_LOCALIZED_STRING;strcpy(e->name,"test_literal");
        }
        memset(&expected,0xc3,sizeof(expected));memset(&out,0x45,sizeof(out));
        assert(eval_inner(r,f,1,0,&expected,17,&local,NULL)&&local);
        assert(results_guard_read(r,t,17,&entry));
        if(mode==UNCHECKED)entry=0;
        int reads=owners,certs=actors;
        assert(results_eval_continuation(r,t,f,1,&out,17,&budget,entry,&exit)==1);
        assert(!memcmp(&expected,&out,sizeof(out)));
        assert(budget==0&&s->node_count==nested&&!s->pending[nested].expression_active);
        assert(s->written_nodes==nested+1&&!r->error[0]&&t->status==TASK_READY);
        if(nested)assert(!memcmp(s->nodes,&parent,sizeof(parent))&&s->pending[0].expression_active);
        if(mode==DIRECT){
            assert(entry&&exit==1&&reads==owners&&certs==actors);
            assert(!memcmp(s->nodes+nested,&prior,sizeof(prior)));
        }else{
            assert(s->nodes[nested].expression==1);
            if(mode==UNCHECKED)assert(owners>reads&&actors>certs);
            if(mode==GENERIC||mode==OBSERVED)assert(!exit);
        }
        /* The next ordinary push must still erase the dormant prefix. */
        assert(results_node_push(r,t,nested,2,-1,17));
        ResultsNode *slot=s->nodes+nested;
        assert(!slot->phase&&!slot->argument&&!slot->receiver_guard&&!slot->function_guard);
        expect_zero(&slot->a,sizeof(slot->a));expect_zero(&slot->b,sizeof(slot->b));
        expect_zero(&slot->receiver,sizeof(slot->receiver));
        for(int k=0;k<MAX_PARAMS;k++)expect_zero(slot->args+k,sizeof(slot->args[k]));
        r->placed_cohort=NULL;r->r55_breakdown_scope=NULL;task_frames_clear(t);
    }
    enum {NO_BUDGET,FULL_STACK,BAD_INDEX,LOCALIZED_OFF,INVALID_GAME,ANIM,RESUMED};
    for(int mode=NO_BUDGET;mode<=RESUMED;mode++){
        Task *t=atom_task(0,1);
        GscRuntime *r=&runtime;
        ResultsTask *s=t->results;
        Frame *f=t->frames;
        Expr *e=expressions+1;
        int entry=0,exit=-1,budget=mode==NO_BUDGET?0:1,index=mode==BAD_INDEX?8:1;
        Value out,before;
        memset(&out,0x45,sizeof(out));before=out;
        if(mode==LOCALIZED_OFF){e->kind=E_LOCALIZED_STRING;r->objectives_enabled=0;}
        if(mode==INVALID_GAME){strcpy(e->name,"game");r->game_array_enabled=1;}
        if(mode==ANIM)strcpy(e->name,"anim");
        assert(results_guard_read(r,t,17,&entry)&&entry);
        if(mode==FULL_STACK)s->node_count=s->written_nodes=RESULTS_EXPR_CAPACITY;
        if(mode==RESUMED){
            memset(s->nodes,0,sizeof(s->nodes[0]));s->nodes[0].expression=0;
            s->node_count=1;s->written_nodes=2;s->pending[0].expression_active=1;
        }
        int reads=owners,ok=results_eval_continuation(r,t,f,index,&out,17,&budget,entry,&exit);
        if(mode==ANIM||mode==RESUMED){
            assert(ok==1&&!s->node_count&&!s->pending[0].expression_active&&budget==0);
            if(mode==ANIM)assert(owners>reads&&out.kind==V_ANIM&&s->nodes[0].expression==1);
            else assert(out.kind==V_NUMBER&&out.integer_exact&&out.integer_value==1);
        }else{
            assert(!ok&&!memcmp(&out,&before,sizeof(out))&&exit==-1);
            if(mode==BAD_INDEX||mode==FULL_STACK){
                assert(!s->pending[0].expression_active&&budget==1);
                assert(strstr(r->error,"resumable expression nesting limit"));
            }else{
                assert(s->node_count==1&&s->pending[0].expression_active&&s->nodes[0].expression==1);
                assert(budget==(mode==NO_BUDGET?-1:0));
                assert(strstr(r->error,mode==NO_BUDGET?"instruction budget exceeded":
                    mode==LOCALIZED_OFF?"unsupported localized string":"selected game root is unavailable"));
            }
        }
        task_frames_clear(t);
    }
    /* Invalid dormant array IDs must never enter either COW walk or
     * collection. On a real wait, preserve the high-water claim and
     * erase even those dormant operands before transferring the block. */
    {
        Task *t=atom_task(0,1);
        GscRuntime *r=&runtime;
        ResultsTask *s=t->results;
        int budget=3,a[GSC_ARRAY_CONTAINER_STORAGE]={0},b[GSC_ARRAY_CONTAINER_STORAGE]={0};
        size_t head=0,tail=0;
        ArrayCollection walk={0};
        r->lifetime_enabled=r->expand_map_tasks=r->r243_thread_start_enabled=1;
        r->r237_frame_buckets_enabled=r->r238_array_value_cow_enabled=1;
        r->lifetime_tasks[0]=t;r->r237_next_insertion=1;t->notify_slot=1;
        s->active[0]=0;
        instructions[0].kind=I_WAIT;instructions[0].expr=0;
        assert(run_task_results(r,t,&budget)&&t->status==TASK_SLEEP&&budget==1);
        assert(s->completed_wait&&s->suspended_nodes==1&&!s->node_count);
        assert(!s->active[0]&&s->nodes[0].argument==MAX_PARAMS);
        assert(t->wait_without_arrays==TASK_SLEEP&&array_task_next(r,0)==1);
        array_task_dirty(r,t);
        assert(!t->wait_without_arrays&&array_task_next(r,0)==0);
        array_collect_roots(r,&walk);
        assert(!walk.failed&&!walk.count);
        assert(r238_cow_references(r,NULL,a,17)&&r238_cow_references_reference(r,NULL,b,17));
        assert(!memcmp(a,b,sizeof(a)));
        entity_task_retire(&runtime,t);
        assert(results_reclaim_prefix(r,t,&head,&tail)==s->pending);
        static const ResultsTask empty={0};
        results_reset_suspension(s,head,tail);assert(!memcmp(s,&empty,sizeof(*s)));
        task_frames_clear(t);
    }
    memset(&runtime,0,sizeof(runtime));memset(&program,0,sizeof(program));
    puts("PASS 168 direct root comparisons, 7 boundaries and dormant GC, COW and cancellation");
}

/* Compare directly delivered children to a forced full push. A placed
 * witness disallows all direct operands. Use only a local expression so
 * both executions can carry the same entry guard throughout. */
static void operand_cases(void){
    enum {ADD,NEGATE,DISJUNCT,UNDEF,TRIPLE};
    for(int kind=ADD;kind<=TRIPLE;kind++)for(int nested=0;nested<2;nested++)for(int quota=0;quota<=8;quota++){
        ResultsNode expected[4];
        int count=0,steps=0,ok=0,exit=0,read=0,cert=0;
        Value answer={0};
        char error[sizeof(runtime.error)]={0};
        for(int fast=0;fast<=1;fast++){
            Task *t=atom_task(nested,1);
            ResultsTask *s=t->results;
            GscRuntime *r=&runtime;
            PlacedCohortWitness witness={0};
            Expr *e=expressions+7;
            int entry=0,leave=-1,budget=quota;
            Value out;
            ResultsNode *child=s->nodes+nested+1;
            *child=s->nodes[nested];child->expression=5;
            s->written_nodes++;
            ResultsNode prior=*child;
            if(kind!=TRIPLE){
                e->kind=kind==NEGATE?E_UNARY:E_BINARY;
                e->op=kind==NEGATE?'-':kind==DISJUNCT?T_OR:'+';
                e->a=kind==UNDEF?1:0;e->b=kind==DISJUNCT?8:0;
            }
            memset(&out,0x33,sizeof(out));
            assert(results_guard_read(r,t,17,&entry)&&entry);
            if(!fast)r->placed_cohort=&witness;
            int success=results_eval_continuation(r,t,t->frames+nested,7,&out,17,&budget,entry,&leave);
            if(!fast){
                count=s->node_count;steps=budget;ok=success;exit=leave;read=owners;cert=actors;
                memcpy(expected,s->nodes,sizeof(expected));answer=out;strcpy(error,r->error);
            }else{
                assert(success==ok&&leave==exit&&steps==budget&&read==owners&&cert==actors);
                assert(!memcmp(&answer,&out,sizeof(out))&&!strcmp(error,r->error));
                assert(count==s->node_count&&count<=4&&!memcmp(expected,s->nodes,count*sizeof(*expected)));
                if(quota!=1&&!(kind==TRIPLE&&quota==5)&&!((kind==ADD||kind==TRIPLE)&&quota==3))
                    assert(!memcmp(child,&prior,sizeof(prior)));
                if(success){
                    assert(count==nested&&!s->pending[nested].expression_active&&leave);
                    assert(quota-budget==(kind==ADD?5:kind==TRIPLE?7:3));
                    if(kind==TRIPLE)assert(out.kind==V_VECTOR&&out.vector[0]==1&&out.vector[1]==1&&out.vector[2]==1);
                    else assert(out.kind==V_NUMBER&&out.number==(kind==NEGATE?-1:kind==ADD?2:1));
                }else assert(s->pending[nested].expression_active&&error[0]);
            }
            r->placed_cohort=NULL;task_frames_clear(t);
        }
    }
    enum {DIRECT,GENERIC,OBSERVED,UNCHECKED,COHORT,FIRST,BAD_FRAME,INACTIVE,NO_BUDGET,
          GUARDED,LOCALIZED_OFF,ANIM,GAME,HEAP,BAD_INDEX,FULL};
    for(int mode=DIRECT;mode<=FULL;mode++)for(int dest=-3;dest<MAX_PARAMS;dest++){
        Task *t=atom_task(0,1);
        ResultsTask *s=t->results;
        ResultsNode *p=s->nodes,*child=p+1;
        GscRuntime *r=&runtime;
        Frame *f=t->frames;
        GscBreakdown55 scope={0};
        PlacedCohortWitness witness={0};
        Expr *e=expressions+1;
        int budget=mode==NO_BUDGET?0:1,index=mode==BAD_INDEX?8:1;
        *child=*p;memset(p,0,sizeof(*p));
        s->node_count=1;s->pending[0].expression_active=1;
        s->written_nodes=mode==FIRST?1:2;
        if(mode==FIRST)memset(child,0,sizeof(*child));
        if(dest>=0)p->argument=dest+1;else p->phase=1;
        if(mode==INACTIVE)s->active[0]=0;
        if(mode==GENERIC)r->native_readonly_scan=0;
        if(mode==COHORT)r->placed_cohort=&witness;
        if(mode==OBSERVED){scope.clock=clock_read;r->r55_breakdown_scope=&scope;}
        if(mode==BAD_FRAME)p->frame=1;
        if(mode==GUARDED){p->receiver_guard=1;p->receiver=t->initial_self;}
        if(mode==LOCALIZED_OFF){e->kind=E_LOCALIZED_STRING;r->objectives_enabled=0;}
        if(mode==ANIM)strcpy(e->name,"anim");
        if(mode==GAME){strcpy(e->name,"game");r->game_array_enabled=1;}
        if(mode==HEAP)e->kind=E_EMPTY_ARRAY;
        if(mode==FULL)s->node_count=s->written_nodes=RESULTS_EXPR_CAPACITY;
        f->local_count=1;
        Local *v=f->classic->locals;strcpy(v->name,"x");v->value.kind=V_ARRAY;v->value.array=2;
        ResultsNode expected=*p,prior=*child;
        int reads=owners,certs=actors;
        int result=results_operand(r,t,f,0,index,dest,17,&budget,mode!=UNCHECKED);
        assert(reads==owners&&certs==actors);
        if(mode==DIRECT||(mode==GUARDED&&dest!=-3)){
            Value *slot=dest==-1?&expected.a:dest==-2?&expected.b:dest==-3?&expected.receiver:expected.args+dest;
            *slot=v->value;
            assert(result&&s->node_count==1&&!budget&&!memcmp(child,&prior,sizeof(prior)));
            assert(results_node_push(r,t,0,1,dest,17));
            expect_zero(&child->a,sizeof(child->a));expect_zero(&child->b,sizeof(child->b));
            expect_zero(&child->receiver,sizeof(child->receiver));expect_zero(child->args,sizeof(child->args));
        }else if(mode==FULL||mode==BAD_INDEX){
            assert(!result&&budget==1&&strstr(r->error,"resumable expression nesting limit"));
        }else{
            assert(result&&s->node_count==2&&budget==(mode==NO_BUDGET?0:1));
            assert(child->expression==index&&child->destination==dest);
        }
        assert(!memcmp(p,&expected,sizeof(expected)));
        r->r55_breakdown_scope=NULL;r->placed_cohort=NULL;task_frames_clear(t);
    }
    memset(&runtime,0,sizeof(runtime));memset(&program,0,sizeof(program));
    puts("PASS nested operands, full push equivalence, short circuit, quotas, receivers and first-use guards");
}

/* A native child with N arguments leaves N dormant values when the
 * next simple unary operand is delivered directly. Cancelling its wait
 * must clear the full block, including every argument of the older call. */
static void operand_cancellation_cases(void){
    static const ResultsTask clean={0};
    for(int refs=0;refs<2;refs++)for(int n=0;n<=MAX_PARAMS;n++){
        Task *t=setup_pair();
        ResultsTask *s=t->results;
        GscRuntime *r=&runtime;
        int budget=8000;
        size_t head=0,tail=0;
        assemble(NUMBER_FOUR);
        expressions[6].argc=n;
        for(int k=0;k<n;k++)expressions[6].args[k]=refs?4:0;
        expressions[7]=(Expr){.kind=E_UNARY,.op='-',.a=6};
        expressions[2]=(Expr){.kind=E_UNARY,.op='-',.a=0};
        instructions[0].expr=7;
        instructions[1].expr=2;
        instructions[2]=(Instr){.kind=I_WAIT,.expr=0};
        assert(push_frame(r,t,0,NULL,0,&t->initial_self,0));
        r->lifetime_enabled=r->expand_map_tasks=r->r243_thread_start_enabled=1;
        r->r237_frame_buckets_enabled=r->r238_array_value_cow_enabled=1;
        r->lifetime_tasks[0]=t;r->r237_next_insertion=1;t->notify_slot=1;
        assert(run_task_results(r,t,&budget)&&t->status==TASK_SLEEP&&t->wake_ms==1000);
        assert(!r->error[0]&&s->completed_wait&&s->suspended_nodes==3&&!s->node_count);
        assert(s->suspended_frames==1&&!s->active[0]&&s->nodes[1].argument==n);
        for(int k=0;k<n;k++)assert(s->nodes[1].args[k].kind==(refs?V_ENTITY:V_NUMBER));
        assert(t->depth==1&&t->frames->local_count==1&&t->frames->classic);
        assert(t->frames->classic->locals[0].value.kind==V_NUMBER&&
               t->frames->classic->locals[0].value.number==-1);
        entity_task_retire(&runtime,t);
        assert(results_reclaim_prefix(r,t,&head,&tail)==s->pending);
        results_reset_suspension(s,head,tail);assert(!memcmp(s,&clean,sizeof(*s)));
        task_frames_clear(t);
    }
    memset(&runtime,0,sizeof(runtime));memset(&program,0,sizeof(program));
    puts("PASS nested numeric and receiver arguments through wait cancellation and full block reset");
}

/* Run the actual guard and refresh path over both an ordinary frame and
 * the synchronous child of a still-pinned map entry. No actor execution
 * permit is implied by a BSP entity read. */
static int bsp_reads[3],bsp_live;
static int bsp_test_read(const GscEntityRef*e,uint64_t serial,int kind){
    ++bsp_reads[kind];
    return bsp_live&&e->epoch==51&&e->slot==5&&serial==e->generation&&serial==1;
}
static int bsp_turret(const GscEntityRef*e,uint64_t serial){return bsp_test_read(e,serial,0);}
static int bsp_trigger(const GscEntityRef*e,uint64_t serial){return bsp_test_read(e,serial,1);}
static int bsp_model(const GscEntityRef*e,uint64_t serial){return bsp_test_read(e,serial,2);}
static int bsp_inactive(void){return 0;}
static void bsp_receiver_reads(void){
    GscRuntime *r=&runtime;
    GscReadOnlyContext *c=&r->readonly_context;
    GscBreakdown55 scope={0};
    int i,start,budget=40,checks=0;
    for(start=0;start<2;start++)for(i=0;i<3;i++){
        Task *t,*root;
        int read=0;
        memset(r,0,sizeof(*r));memset(&program,0,sizeof(program));
        memset(bsp_reads,0,sizeof(bsp_reads));bsp_live=1;
        stale_peer=number_effect=0;
        t=bind_task(1);root=r->tasks+1;
        t->certificate.serial=1;
        c->turret_current=bsp_turret;c->touch_current=bsp_trigger;c->placed_model_current=bsp_model;
        t->certificate.current=i==0?bsp_turret:i==1?bsp_trigger:bsp_model;
        r->execution_budget=&budget;r->r237_frame_buckets_enabled=r->r243_thread_start_enabled=1;
        t->depth=2;t->frames[0].self=t->frames[1].self=t->initial_self;
        t->host_entry_pins=1;r->r237_frame_open=!start;
        if(start){
            r->map_model_start_root=root;r->r243_thread_start_depth=1;
            root->host_entry_pins=1;root->serial=r->resources_entry_serial=8;
            root->map_certificate=t->map_certificate;r->r237_start_draining=1;
            assert(gsc_runtime_model_starting(r));
        }
#define BSP_NO(v,bad) do {unsigned char before[sizeof(v)];memcpy(before,&(v),sizeof(v)); \
    (v)=(bad);assert(!readonly_context_selected(r,t));memcpy(&(v),before,sizeof(v));checks++; \
    assert(readonly_context_selected(r,t));}while(0)
        BSP_NO(c->frame_active,bsp_inactive);BSP_NO(c->actor_current,NULL);
        BSP_NO(t->status,TASK_SLEEP);BSP_NO(t->serial,0);BSP_NO(t->context_retired,1);
        BSP_NO(t->initial_self.kind,V_LEVEL);BSP_NO(t->initial_self.entity.slot,6);
        BSP_NO(t->initial_self.entity.generation,2);BSP_NO(t->initial_self.entity.epoch,9);
        BSP_NO(t->certificate.current,foreign_actor);BSP_NO(t->certificate.serial,2);
        BSP_NO(t->certificate.owner.slot,7);BSP_NO(t->map_certificate.current,foreign_map);
        BSP_NO(t->map_certificate.receipt,19);BSP_NO(t->returned_body.serial,1);
        BSP_NO(r->native_readonly_scan,0);BSP_NO(r->executing_task,root);
        BSP_NO(r->advancing,0);BSP_NO(r->execution_budget,NULL);
        BSP_NO(r->r55_breakdown_scope,&scope);BSP_NO(r->r243_thread_start_enabled,0);
        BSP_NO(r->r237_frame_buckets_enabled,0);BSP_NO(r->entities.validate,NULL);
        BSP_NO(r->map_actor_animations_enabled,0);BSP_NO(r->animation_refs_enabled,1);
        if(start){
            BSP_NO(t->host_entry_pins,0);BSP_NO(root->serial,42);
            BSP_NO(root->host_entry_pins,0);BSP_NO(r->r243_thread_start_depth,0);
            BSP_NO(r->r237_frame_open,1);BSP_NO(r->map_model_start_stamp,2);
            BSP_NO(r->now_ms,1);BSP_NO(r->map_model_start_root,NULL);
        }else BSP_NO(r->r237_frame_open,0);
#undef BSP_NO
        assert(!bsp_reads[0]&&!bsp_reads[1]&&!bsp_reads[2]&&!owners&&!allocations);
        assert(results_guard_read(r,t,17,&read)&&read==1);
        assert(bsp_reads[i]==1&&owners==1&&allocations==1);
        assert(refresh_state_context(r,t)&&bsp_reads[i]==2&&owners==2&&allocations==2);
        /* Lose the receiver between otherwise identical reads. The
         * certificate has to be called before any new allocation query. */
        bsp_live=0;read=0;
        assert(!results_guard_read(r,t,17,&read)&&!read&&!r->error[0]);
        assert(t->status==TASK_DEAD&&t->context_retired&&bsp_reads[i]==3&&allocations==2);
    }
    memset(r,0,sizeof(*r));memset(&program,0,sizeof(program));
    printf("PASS published turret, trigger and model reads, %d unrelated and stale cases\n",checks);
}
int main(void){
    bsp_receiver_reads();
    operand_cancellation_cases();
    direct_root_cases();
    operand_cases();
    fresh_checks();
    lexical_reads();
    int m,one=0;
    definition_cases();
    root_issue_cases();
    string_comparison_cases();
    boundary_cases();
    statement_cases();
    pop_cases();
    capture_cases();
    composite_program_cases();
    actor_bound_cases();
    numeric_cases();
    numeric_refreshes();
    receiver_cases();
    ordered_stores();
    checked_fields();
    for(m=0;m<=NUMBER_FIELD;m++){
        Counts a=check(m,1,0,0),b=check(m,1,1,0),c=check(m,0,0,0),d=check(m,0,1,0);
        printf("case %d steps %d native %d observer %d generic %d\n",m,a.steps,a.maps,b.maps,c.maps);
        if(m==METHOD_ONE)one=a.maps;
        if(m==METHOD_FOUR)assert(one==a.maps);
        if(m==VECTOR)assert(a.maps==6);
        if(m==NUMBER_ONE)one=a.maps;
        if(m==NUMBER_FOUR)assert(one==a.maps);
        if(m==FOUR_ARGUMENTS)assert(a.maps==10);
        assert(a.steps==b.steps&&a.steps==c.steps&&a.steps==d.steps);
        assert(c.maps==d.maps&&c.certs==d.certs&&c.reads==d.reads);
        assert(a.maps>0&&a.maps<b.maps&&a.certs==a.maps&&a.reads>0);
    }
    for(m=NUMBER_WAIT;m<=NUMBER_FIELD;m++){
        check(m,1,0,1);check(m,1,1,1);
        check(m,0,0,1);check(m,0,1,1);
    }
    puts("PASS native method receiver, captured arguments, suspension and owner loss");
    check(WAIT_ARGUMENT,1,0,1);
    check(WAIT_ARGUMENT,1,1,1);
    check(WAIT_ARGUMENT,0,0,1);
    check(FIELD_ARGUMENT,1,0,1);
    check(FIELD_ARGUMENT,1,1,1);
    check(FIELD_ARGUMENT,0,0,1);
    /* The same suspend/resume path with native map storage selected. */
    runtime.lifetime_enabled=runtime.expand_map_tasks=runtime.r243_thread_start_enabled=1;
    runtime.r237_frame_buckets_enabled=runtime.r238_array_value_cow_enabled=1;
    runtime.lifetime_tasks[0]=runtime.tasks;runtime.r237_next_insertion=1;
    reset_cases();
    for(int k=0;k<8;k++){
        check(WAIT_ARGUMENT,k&1,(k>>1)&1,(k>>2)&1);
        check(NUMBER_WAIT,k&1,(k>>1)&1,(k>>2)&1);
    }
    runtime.lifetime_enabled=runtime.expand_map_tasks=runtime.r243_thread_start_enabled=0;
    runtime.r237_frame_buckets_enabled=runtime.r238_array_value_cow_enabled=0;
    runtime.lifetime_tasks[0]=NULL;runtime.r237_next_insertion=0;
    for(int n=2;n<=MAX_PARAMS;n++){
        recycled_slots(0,n);recycled_slots(1,n);
    }
    recycled_slots(0,0);
    for(int i=0;i<4;i++)retire_receiver(i&1,i>>1);
    cancelled_recycled_cases();
    nested_event_cases();
    puts("PASS suspended argument roots, indexed assignment and fully reset continuation slots");
    puts("PASS native VM operand reads, observer, generic, wait, field store and owner loss");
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
        (path / "operands.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "operands.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no",
                        "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "operands.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
