"""Cross-build checks for ownership of a suspended Results call and the actual R237 wake."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, stage
from run_campaign_vm_local_read_test import CHECK as FIXTURE

# Share the native reader fixture and synthetic IR assembler. Use a separate
# entry point and real scheduler, VM event, frame, GC and slot-reuse code.
CHECK = FIXTURE.replace("int main(void){", "static int local_read_main(void){", 1) + r"""

enum { CC_WAKE, CC_NEW, CC_CANCEL, CC_CANCEL_QUEUED, CC_ARRAY_INPUT,
       CC_ARRAY_PAYLOAD, CC_RETIRED, CC_REWAIT, CC_CHECK, CC_FORMAL, CC_REBIND, CC_FULL,
       CC_BEFORE, CC_FRAME_ARRAY, CC_ARRAY_ONLY, CC_BORROW_CANCEL };
static const ResultsTask clean_space;
static ResultsTask saved_space;

static Task *cc_start(int argc,int method,int action,int *budget){
    static char modules[1][MAX_MODULE_PATH]={"fixture"};
    static char names[MAX_PARAMS][64];
    GscRuntime *r=&runtime;
    Task *t,*source;
    int i;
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
    t->serial=r->next_serial++;t->status=TASK_READY;
    t->initial_self=source->initial_self;t->certificate=source->certificate;
    t->map_certificate=source->map_certificate;r->executing_task=t;
    prepare_recycled(0,MAX_PARAMS);
    r->events_enabled=r->event_payloads_enabled=1;r->next_blast_wait_serial=1;
    program.expr[2]=(Expr){.kind=E_STRING};strcpy(program.expr[2].name,"resume");
    program.expr[3]=(Expr){.kind=method?E_NATIVE_CALL:E_SCOPED_CALL,.target=2,
                            .call_binding=GSC_EXPR_TARGET_LOCAL_SCRIPT,.argc=argc};
    for(i=0;i<argc;i++){
        snprintf(names[i],sizeof(names[i]),"p%d",i);
        program.expr[3].args[i]=i%2?2:0;
    }
    if(action==CC_ARRAY_INPUT||action==CC_ARRAY_ONLY)program.expr[3].args[argc-1]=7;
    instructions[1]=(Instr){.kind=I_SET,.expr=3};strcpy(instructions[1].name,"x");
    instructions[2]=(Instr){.kind=I_RETURN,.expr=1};
    instructions[7]=(Instr){.kind=I_WAITER,.argc=2,.args={2,1}};
    if(method){
        instructions[7].kind=I_METHOD;instructions[7].receiver=4;
        instructions[7].receiver_binding_kind=GSC_RECEIVER_TARGET_ENTITY_EVENT;
        instructions[7].receiver_event_target=ENTITY_EVENT_WAITTILL;
    }
    instructions[6]=instructions[7];instructions[8]=(Instr){.kind=I_RETURN,.expr=1};
    if(action==CC_FORMAL||action==CC_REBIND||action==CC_BEFORE||action==CC_FRAME_ARRAY){
        /* Read a parameter after the EVENT, then make the payload itself
         * overwrite that parameter. Both outcomes come from the callee. */
        assert(argc>1);
        program.expr[5]=(Expr){.kind=E_VAR};strcpy(program.expr[5].name,"p1");
        instructions[8].expr=5;
        if(action==CC_REBIND)instructions[7].args[1]=5;
    }
    functions[0].end=3;functions[1].end=functions[1].start;
    functions[2].start=action==CC_REWAIT?6:7;
    if(action==CC_BEFORE||action==CC_FRAME_ARRAY||action==CC_ARRAY_ONLY){
        /* Replace a formal before the EVENT. The original p1 is a string.
         * For p2 the only surviving array is the old caller operand. */
        assert(argc==3);
        instructions[6]=(Instr){.kind=I_SET,.expr=action==CC_FRAME_ARRAY?7:0};
        strcpy(instructions[6].name,action==CC_ARRAY_ONLY?"p2":"p1");
        functions[2].start=6;
    }
    functions[2].params=names;functions[2].argc=argc;
    assert(push_frame(r,t,0,NULL,0,&t->initial_self,0));
    assert(endon_register(r,t,NULL,"drop",0,0));
    assert(run_task_results(r,t,budget)&&t->status==TASK_EVENT&&t->depth==2);
    assert(t->results&&t->results->node_count==1&&t->results->active[0]);
    assert(t->results->nodes[0].phase==RESULTS_CALL_WAIT&&t->results->nodes[0].argument==argc);
    assert(t->results->pending[0].instruction==1&&t->results->pending[0].expression_active);
    assert(!t->results->completed_wait&&!t->r237_enqueued&&t->event_frame==1);
    r->advancing=0;r->executing_task=NULL;
    return t;
}

#if RESULTS_WAIT_CALL
static void cc_negatives(Task *t){
    static Task saved;
    GscRuntime *r=&runtime;
    ResultsTask *s=t->results;
    ResultsNode *n=s->nodes;
    ResultsPending *p=s->pending;
    const uint64_t serial=t->serial;
    const int kind=n->args[0].kind;
    assert(n->argument==3);
#define CC_KEEP(bad,undo) do {bad; \
    memcpy(&saved,t,sizeof(saved));memcpy(&saved_space,s,sizeof(*s)); \
    task_results_suspend(r,t,serial); \
    assert(!single_empty(r)&&!memcmp(t,&saved,sizeof(saved))&&!memcmp(s,&saved_space,sizeof(*s))); \
    undo;}while(0)
    CC_KEEP(t->serial++,t->serial--);
    CC_KEEP(t->host_entry_pins++,t->host_entry_pins--);
    CC_KEEP(t->retained_owner_refs++,t->retained_owner_refs--);
    CC_KEEP(t->retained_archive_refs++,t->retained_archive_refs--);
    CC_KEEP(t->delivery_next=t,t->delivery_next=NULL);
    CC_KEEP(r->array_dispatch_root=t,r->array_dispatch_root=NULL);
    CC_KEEP(r->map_model_start_root=t,r->map_model_start_root=NULL);
    CC_KEEP(r->executing_task=t,r->executing_task=NULL);
    CC_KEEP(r->native_readonly_scan=0,r->native_readonly_scan=1);
    CC_KEEP(r->r55_breakdown_scope=(void*)t,r->r55_breakdown_scope=NULL);
    CC_KEEP(r->placed_cohort=(void*)t,r->placed_cohort=NULL);
    CC_KEEP(t->event_frame--,t->event_frame++);
    CC_KEEP(t->r237_enqueued=1,t->r237_enqueued=0);
    CC_KEEP(t->frames[0].pc++,t->frames[0].pc--);
    CC_KEEP(t->frames[1].allocation++,t->frames[1].allocation--);
    CC_KEEP(n->args[0].kind=V_ARRAY,n->args[0].kind=kind);
    CC_KEEP(n->args[MAX_PARAMS-1].kind=V_ARRAY,n->args[MAX_PARAMS-1].kind=V_UNDEFINED);
    CC_KEEP(n->receiver.kind=V_ENTITY,n->receiver.kind=V_UNDEFINED);
    CC_KEEP(n->phase=RESULTS_CALL_READY,n->phase=RESULTS_CALL_WAIT);
    CC_KEEP(n->frame++,n->frame--);
    CC_KEEP(n->receiver_guard=1,n->receiver_guard=0);
    CC_KEEP(n->function_guard=1,n->function_guard=0);
    CC_KEEP(n->destination=-1,n->destination=0);
    CC_KEEP(n->argument=MAX_PARAMS+1,n->argument=3);
    CC_KEEP(n->expression=-1,n->expression=3);
    CC_KEEP(p->owner_guard=1,p->owner_guard=0);
    CC_KEEP(p->expression_active=0,p->expression_active=1);
    CC_KEEP(p->path.base.kind=V_ARRAY,p->path.base.kind=V_UNDEFINED);
    CC_KEEP(p->ancestors[47].kind=V_ARRAY,p->ancestors[47].kind=V_UNDEFINED);
    CC_KEEP(p->args[MAX_PARAMS-1].kind=V_ARRAY,p->args[MAX_PARAMS-1].kind=V_UNDEFINED);
    CC_KEEP(s->active[MAX_FRAMES-1]=1,s->active[MAX_FRAMES-1]=0);
    CC_KEEP(s->node_count=2,s->node_count=1);
    CC_KEEP(s->written_frames=1,s->written_frames=2);
    CC_KEEP(s->completed_wait=2,s->completed_wait=0);
    CC_KEEP(instructions[1].kind=I_MUTATE,instructions[1].kind=I_SET);
    CC_KEEP(program.expr[3].kind=E_DYNAMIC_CALL,program.expr[3].kind=E_NATIVE_CALL);
#undef CC_KEEP
}
static void cc_restore(Task *t){
    GscRuntime *r=&runtime;
    ResultsTask *s;
    ResultsWaitingCall *w=&t->waiting_call;
    r->executing_task=t;r->advancing=1;
    results_take_spare(r,t);s=t->results;
    assert(s&&!single_empty(r));
#define CC_BAD(bad,undo) do {bad; \
    assert(!results_resume_event_call(r,t,s)&&r->error[0]&&w->serial); \
    assert(!memcmp(s,&clean_space,sizeof(*s))); \
    undo;r->error[0]=0;}while(0)
    CC_BAD(w->serial++,w->serial--);
    CC_BAD(w->sequence++,w->sequence--);
    CC_BAD(w->caller++,w->caller--);
    CC_BAD(w->callee++,w->callee--);
    CC_BAD(w->frame=MAX_FRAMES,w->frame=0);
    CC_BAD(w->count=-1,w->count=3);
    CC_BAD(w->instruction=-1,w->instruction=1);
    CC_BAD(w->expression=-1,w->expression=3);
    CC_BAD(w->pc++,w->pc--);
    CC_BAD(w->target++,w->target--);
    CC_BAD(w->written_frames=1,w->written_frames=saved_space.written_frames);
    CC_BAD(w->written_nodes=0,w->written_nodes=saved_space.written_nodes);
#undef CC_BAD
    assert(results_resume_event_call(r,t,s));
    assert(!memcmp(s->nodes,saved_space.nodes,offsetof(ResultsNode,args)));
    expect_zero(s->nodes[0].args,sizeof(s->nodes[0].args));
    assert(!memcmp(s->pending,saved_space.pending,sizeof(*s->pending)));
    assert(!memcmp(s,&saved_space,offsetof(ResultsTask,nodes)));
    expect_zero(w,sizeof(*w));
    r->executing_task=NULL;r->advancing=0;
}
#endif

static void cc_case(int argc,int method,int action){
    static Task other;
    GscRuntime *r=&runtime;
    int budget=8000,passes=action==CC_REWAIT?2:1,spent=0;
    Task *t=cc_start(argc,method,action,&budget);
    ResultsTask *s=t->results;
    uint64_t gen,serial=t->serial;
    Value result={0};
    memset(&other,0,sizeof(other));
#if RESULTS_WAIT_CALL
    if(action==CC_CHECK)cc_negatives(t);
#endif
    if(action==CC_FULL){
        ResultsTask *occupied=GSC_RUNTIME_CALLOC(1,sizeof(*s));
        assert(occupied);results_push_empty(r,occupied);
    }
    memcpy(&saved_space,s,sizeof(*s));
    task_results_suspend(r,t,serial);
    if(RESULTS_WAIT_CALL&&action!=CC_ARRAY_INPUT&&action!=CC_ARRAY_ONLY&&action!=CC_FULL){
        assert(!t->results&&single_empty(r)==s&&!memcmp(s,&clean_space,sizeof(*s)));
#if RESULTS_WAIT_CALL
        assert(t->waiting_call.serial==serial&&t->waiting_call.count==argc);
        assert(sizeof(t->waiting_call)<=64);
        for(int i=0;i<argc;i++){
            Value parameter={0};
            assert(frame_local_read(r,t->frames+1,i,&parameter));
            if(i==1&&(action==CC_BEFORE||action==CC_FRAME_ARRAY)){
                assert(saved_space.nodes[0].args[i].kind==V_STRING);
                if(action==CC_FRAME_ARRAY){
                    assert(parameter.kind==V_ARRAY&&parameter.array==GSC_ARRAY_CONTAINER_CAPACITY/2);
                    assert(t->wait_result_arrays==TASK_EVENT&&!t->wait_without_arrays);
                }else assert(parameter.kind==V_NUMBER&&parameter.number==1);
                continue;
            }
            assert(parameter.kind==saved_space.nodes[0].args[i].kind);
            if(i%2)assert(parameter.kind==V_STRING&&!strcmp(parameter.str,"resume"));
            else assert(parameter.kind==V_NUMBER&&parameter.number==saved_space.nodes[0].args[i].number);
        }
        if(action==CC_NEW||action==CC_BORROW_CANCEL){
            results_take_spare(r,&other);assert(other.results==s&&!single_empty(r));
            other.results->nodes[0].expression=123;
        }
#endif
    }else{
        assert(t->results==s&&!memcmp(s,&saved_space,sizeof(*s)));
        if(action==CC_FULL)GSC_RUNTIME_FREE(results_pop_empty(r));
    }
    if(action==CC_ARRAY_ONLY){
        Value v;
        assert(array_task_handles(r,t,array_task_reject_handle,NULL));
        assert(frame_local_read(r,t->frames+1,2,&v)&&v.kind==V_NUMBER&&v.number==1);
        assert(t->wait_result_arrays==(TASK_EVENT|WAIT_NODE_ARGS));
        assert(s->nodes[0].args[2].array==GSC_ARRAY_CONTAINER_CAPACITY/2);
    }
    assert(array_collect_safe_point(r));
    if(action==CC_FRAME_ARRAY){
        Value v;
        assert(r->array_count==1&&frame_local_read(r,t->frames+1,1,&v));
        assert(v.kind==V_ARRAY&&v.array==1&&v.object_token==r->array_token);
    }
    if(action==CC_ARRAY_INPUT||action==CC_ARRAY_ONLY){
        assert(r->array_count==1&&s->nodes[0].args[argc-1].kind==V_ARRAY);
        assert(s->nodes[0].args[argc-1].array==1);
    }
    for(int pass=0;pass<passes;pass++){
        if(action!=CC_CANCEL){
            int slot=t->event_slots[0];
            Value sent={0},read;
            if(action==CC_ARRAY_PAYLOAD){
                Value unused;
                assert(array_new(r,0,&unused)&&array_new(r,0,&sent));
                assert(sent.kind==V_ARRAY&&sent.array>1);
            }else scalar_integer(&sent,37+pass);
            assert(payload_deliver(r,method?&t->initial_self.entity:NULL,"resume",&sent,1,0)==1);
            assert(t->status==TASK_READY&&t->r237_enqueued&&t->serial==serial);
            assert(array_collect_safe_point(r)&&frame_local_read(r,t->frames+1,slot,&read));
            if(action==CC_ARRAY_PAYLOAD)assert(read.kind==V_ARRAY&&read.array==1);
            else assert(read.kind==V_NUMBER&&read.number==37+pass);
        }
        if(action==CC_CANCEL||action==CC_CANCEL_QUEUED||action==CC_BORROW_CANCEL){
            assert(notify_internal(r,"drop"));
            assert(t->status==TASK_DEAD&&t->context_retired&&t->retired_depth==2);
            assert(task_acquire(r,0)==t&&!t->serial&&!t->results&&!t->r237_enqueued);
            t->serial=r->next_serial++;assert(t->serial!=serial);
            break;
        }
#if RESULTS_WAIT_CALL
        if(action==CC_CHECK)cc_restore(t);
#endif
        if(action==CC_RETIRED)live=0;
        if(pass+1==passes)t->initial_thread_result=&result;
        assert(gsc_r237_frame_begin(r,pass+1,&gen));
        assert(gsc_r237_run_current_bucket(r,gen)&&gsc_r237_advance_exclusive(r,gen));
        spent+=MAX_STEPS-r->r237_frame_budget;
        assert(!r->error[0]&&t->serial==serial&&!t->r237_enqueued);
        if(pass+1<passes){
            assert(t->status==TASK_EVENT&&t->depth==2);
#if RESULTS_WAIT_CALL
            assert(!t->results&&t->waiting_call.serial==serial);
#endif
        }else{
            t->initial_thread_result=NULL;
            assert(t->status==TASK_DEAD&&!t->depth&&!t->results);
            if(action==CC_RETIRED)assert(t->context_retired&&result.kind==V_UNDEFINED);
            else if(action==CC_ARRAY_PAYLOAD||action==CC_FRAME_ARRAY)assert(result.kind==V_ARRAY&&result.array==1);
            else if(action==CC_BEFORE)assert(result.kind==V_NUMBER&&result.number==1);
            else if(action==CC_FORMAL)assert(result.kind==V_STRING&&!strcmp(result.str,"resume"));
            else assert(result.kind==V_NUMBER&&result.number==37+pass);
        }
    }
#if RESULTS_WAIT_CALL
    expect_zero(&t->waiting_call,sizeof(t->waiting_call));
    if(action==CC_NEW||action==CC_BORROW_CANCEL){
        assert(other.results==s&&s->nodes[0].expression==123);
        if(action==CC_NEW)assert(single_empty(r)&&single_empty(r)!=s);
        else assert(!single_empty(r));
        task_results_clear(&other);
    }
#endif
    printf("%d %d %d %d %d %d %d %d %d %d\n",argc,method,action,budget,spent,
           owners,actors,allocations,t->status,result.kind);
    assert(!r->error[0]&&r243_time_root_free_begin(r));
    r243_time_root_release_mains(r);
    task_results_clear(t);GSC_RUNTIME_FREE(t);
    if(single_empty(r)){
        assert(!memcmp(single_empty(r),&clean_space,sizeof(clean_space)));
        GSC_RUNTIME_FREE(results_pop_empty(r));
    }
    if(r->classic_spare){GSC_RUNTIME_FREE(r->classic_spare);r->classic_spare=NULL;}
    r->lifetime_tasks[0]=NULL;r->task_count=0;
    r243_time_root_free_end(r);
    assert(!r->error[0]&&!r243_time_root_find(r));
}
int main(void){
    for(int method=0;method<=1;method++){
        cc_case(0,method,CC_WAKE);
        cc_case(MAX_PARAMS,method,CC_WAKE);
        for(int action=CC_WAKE;action<=CC_BORROW_CANCEL;action++)
            if(action!=CC_CHECK||method)cc_case(3,method,action);
    }
    return 0;
}
"""


def run(enabled, asan):
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        stage(path)
        (path / "wait_call.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", f"/DCOD1_GSC_RESULTS_WAIT_CALL={enabled}",
                        "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "wait_call.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no",
                        "/stack:8388608"], cwd=path, check=True)
        return subprocess.check_output([path / "wait_call.exe"], cwd=path, text=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    control = run(0, args.asan)
    candidate = run(1, args.asan)
    if control != candidate or len(control.splitlines()) != 35:
        raise AssertionError((control, candidate))
    print("PASS 35 Results event cases with identical work budgets, owners and outcomes")


if __name__ == "__main__":
    main()
