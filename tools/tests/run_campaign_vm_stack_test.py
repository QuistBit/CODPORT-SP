"""Run campaign Results and bytecode through the same scheduler and checked operand sites."""
import argparse
from pathlib import Path
import subprocess
import tempfile
from run_campaign_vehicle_event_test import CAMPAIGN, ROOT, stage

CHECK = r"""
/* Reuse the original public parser, linker, scheduler and native host tests.
 * The upstream standalone main includes a timer. This suite is functional. */
#define main standalone_main
#include "gsc_stack_compare.c"
#undef main
#include "gsc_native_method_order.inc"
#include "gsc_native_operand_order.inc"
#include "gsc_special_operand_order.inc"

int queue_probe(GscRuntime *,int,int);
int containers(GscRuntime *);
void continuation_layout(void);

/* Check the low bits before the diagnostic sink's float conversion.
 * Values on both sides of the wait must survive the same frame boundary. */
static void decimal_literals(int stack){
    Trial t;
    static const int expected[]={5407,2192,-5407,-2192,-3648,-3648,3647,-1,0,1,10,9,13,14};
    prepare(&t,
        "main(){a=9999999999;b=100000000000;wait .001;"
        "report(a%10000);report(b%10000);report(-9999999999%10000);report(-100000000000%10000);"
        "report(2147483648%10000);report(-2147483648%10000);report(-2147483649%10000);"
        "report(4294967295);report(4294967296);report(4294967297);report(010);report(09);"
        "switch(1){case 4294967297:report(13);break;default:report(0);break;}"
        "switch(-1){case -4294967297:report(14);break;default:report(0);break;}}",stack);
    require(&t,gsc_start(t.vm)&&!t.count,"decimal operands suspended");
    frame(&t,2);
    require(&t,t.count==sizeof(expected)/sizeof(*expected),"decimal result count");
    for(int j=0;j<t.count;++j)expect(&t,j,expected[j]);
    finish(&t);
}

static void undefined_comparisons(int stack){
    Trial t;
    static const char *bad[]={
        "undefined==1","undefined!=0","1!=undefined","0==undefined",
        "undefined==\"x\"","\"x\"!=undefined","undefined+undefined",
        "undefined<undefined","!undefined","undefined&&1","undefined||1"
    };
    static const int expected[]={1,0,1,0,7,0,1,9};
    prepare(&t,
        "main(){level.count=0; a=undefined;"
        "report(undefined==undefined);report(a!=undefined);"
        "report(level.absent==level.other);report(level.absent!=a);"
        "report(a!=delayed());report(level.count);report(9);}"
        "delayed(){level.count++;report(7);wait .001;return undefined;}",stack);
    require(&t,gsc_start(t.vm)&&t.count==5&&gsc_active_threads(t.vm)==1,
            "undefined comparison suspended on the second operand");
    frame(&t,2);
    require(&t,t.count==sizeof(expected)/sizeof(*expected),"undefined comparison count");
    for(int i=0;i<t.count;++i)expect(&t,i,expected[i]);
    finish(&t);
    for(unsigned i=0;i<sizeof(bad)/sizeof(*bad);++i){
        char source[256];
        snprintf(source,sizeof(source),"main(){report(3);a=%s;report(4);}",bad[i]);
        prepare(&t,source,stack);
        require(&t,!gsc_start(t.vm)&&t.count==1&&strstr(gsc_runtime_error(t.vm),"undefined"),
                "undefined mixed tag or unsupported operator must stop execution");
        expect(&t,0,3);
        gsc_runtime_free(t.vm);
        gsc_program_free(t.program);
    }
}

static void suspended_order(int stack){
    Trial t;
    prepare(&t,
        "main(){level.order=0; report(relay(mark(1),mark(2)));report(level.order);}"
        "mark(n){level.order=level.order*10+n;wait .001;return n;}"
        "relay(a,b){level waittill(\"go\");return a*10+b;}",stack);
    require(&t,gsc_start(t.vm),"start D33 argument chain");
    frame(&t,2);frame(&t,3);
    require(&t,!t.count&&gsc_active_threads(t.vm)==1,"one suspended return path");
    require(&t,gsc_notify(t.vm,"go")&&!t.count,"wake preserves the return PC");
    frame(&t,4);
    expect(&t,0,12);expect(&t,1,21);
    require(&t,t.count==2,"return values and side effects once");
    finish(&t);
    /* 457447 emits arguments before the receiver (457453).
     * Both paths must preserve the order across a wait without replay. */
    prepare(&t,
        "main(){level.order=0;receiver() setorigin(argument());report(level.order);}"
        "receiver(){level.order=level.order*10+1;wait .001;return getent(\"probe\",\"targetname\");}"
        "argument(){level.order=level.order*10+2;wait .001;return (9,0,0);}",stack);
    require(&t,gsc_start(t.vm),"start method argument chain");
    frame(&t,2);require(&t,!t.count,"no early host command");frame(&t,3);
    expect(&t,0,9);expect(&t,1,21);
    require(&t,t.count==2,"one native invocation");
    finish(&t);
}

static void live_self(int stack){
    GscMapExecutionCertificate map={1,map_current};
    Trial t;
    /* Campaign gsc_vm_endon.inc keeps an executing self alive after
     * consuming the matching subscription. A suspended parent still dies. */
    prepare(&t,
        "main(){level thread outer();report(2);level thread another();report(4);}"
        "outer(){level endon(\"kill\");level thread killparent();report(99);}"
        "killparent(){level notify(\"kill\");report(1);}"
        "another(){level endon(\"itself\");level notify(\"itself\");report(98);}",stack);
    require(&t,gsc_start_with_map(t.vm,&map,trial_current,&t),"campaign endon");
    expect(&t,0,1);expect(&t,1,2);expect(&t,2,98);expect(&t,3,4);
    require(&t,t.count==4,"only a suspended parent is retired");
    finish(&t);
}

static void only_formal(int stack){
    Trial t;
    int before,after;
    prepare_profile(&t,
        "main(){level.a[0]=17;report(change(level.a));}"
        "change(a){level.a=0;wait .001;a[0]=42;wait .001;return a[0];}",stack,1);
    require(&t,gsc_start(t.vm),"suspend lone formal");
    require(&t,!t.count&&gsc_active_threads(t.vm)==1,"one resumed writer");
    before=containers(t.vm);
    frame(&t,2);
    after=containers(t.vm);
    printf("%s single argument containers before=%d after=%d\n",stack?"stack":"results",before,after);
    require(&t,before==1&&after>=1&&after<=(stack?1:2),"bytecode consumes the formal argument exactly once");
    frame(&t,3);
    expect(&t,0,42);
    require(&t,t.count==1,"one write after suspension");finish(&t);
}
static void roots(int stack,int cancel){
    Trial t;
    GscMapExecutionCertificate map={1,map_current};
    int before,after;
    char source[1100];
    int n=snprintf(source,sizeof(source),
        "main(){for(i=0;i<%d;i++){trash=[];}trash=0;level.a[0][0]=31;"
        "level endon(\"drop\");level thread churn();report(pair(change(level.a),level.a));}"
        "change(a){level.a=0;hold();a[0][0]=42;return a[0][0];}"
        "hold(){level waittill(\"resume\");}pair(changed,prior){return prior[0][0]*100+changed;}"
        "churn(){wait .001;for(i=0;i<%d;i++){trash=[];}trash=0;}",
        GSC_ARRAY_CONTAINER_CAPACITY/4,GSC_ARRAY_CONTAINER_CAPACITY+1);
    require(&t,n>0&&(size_t)n<sizeof(source),"root test fits");
    prepare_profile(&t,source,stack,1);
    require(&t,gsc_start_with_map(t.vm,&map,trial_current,&t),"suspend caller and value");
    before=queue_probe(t.vm,stack,0);
    require(&t,before>1&&gsc_active_threads(t.vm)==2,"two task roots before automatic collection");
    frame(&t,2);
    after=queue_probe(t.vm,stack,0);
    require(&t,after>0&&after<before&&gsc_active_threads(t.vm)==1,"both handles remapped");
    require(&t,gsc_notify(t.vm,"resume")&&!t.count,"queued delivery");
    require(&t,queue_probe(t.vm,stack,1)==after,"queued operands retain the same array");
    if(cancel)require(&t,gsc_notify(t.vm,"drop"),"cancel before dispatch");
    frame(&t,3);
    if(cancel)require(&t,!t.count,"a cancelled operand cannot be delivered");
    else{expect(&t,0,3142);require(&t,t.count==1,"COW keeps caller and callee separate");}
    finish(&t);
}
int main(void){
    int stack;
    continuation_layout();
    direct_order();
    direct_operands();
    for(stack=0;stack<=1;stack++){
        relay(stack,0);relay(stack,1);order_profile(stack,21);suspended_order(stack);
        order_case(stack);
        operands_order(stack);
        special_operands(stack);
        vector_order_profile(stack,321);index_order(stack);plain_store_order(stack);
        events(stack);trigger_activations(stack);animation_events(stack);
        repeated_payload_slots(stack);event_evaluation(stack);live_self(stack);
        stopped_error(stack);path_case(stack);steps(stack);stack_operand_roots(stack);
        roots(stack,0);roots(stack,1);only_formal(stack);decimal_literals(stack);undefined_comparisons(stack);
        printf("%s campaign argument, continuation, ownership and cancellation checks passed\n",
            stack?"stack":"results");
    }
    return 0;
}
"""

INSPECT = r"""
#include "gsc_fixture.c"
/* Observe two distinct live cells between scheduler invocations. They must
 * own the same array, in both the compact and the classic representations. */
int containers(GscRuntime *r){
    int i,k,j,refs=0;
    for(i=0;i<r->task_count;i++){
        Task *u=task_at(r,i);
        if(u->status!=TASK_SLEEP)continue;
        if(u->results){
            const ResultsTask *s=u->results;
            for(k=0;k<s->node_count;k++)if(s->nodes[k].phase==RESULTS_CALL_WAIT){
                for(j=0;j<MAX_PARAMS;j++)refs+=s->nodes[k].args[j].kind==V_ARRAY;
            }
        }
        if(u->stack){
            for(k=0;k<u->stack->count;k++)refs+=u->stack->values[k].kind==V_ARRAY;
        }
    }
    printf("additional call operands with array handles=%d\n",refs);
    return r->stack_program.words&&refs?-1:r->array_count;
}
int queue_probe(GscRuntime *r,int stack,int queued){
    int i,k,slot,aliases=0;
    Task *t=NULL;
    Value local;
    for(i=0;i<r->task_count;i++){
        Task *u=task_at(r,i);
        if(u->depth==3&&u->status==(queued?TASK_READY:TASK_EVENT)){
            if(t)return 0;
            t=u;
        }
    }
    if(!t||!!t->r237_enqueued!=queued)return 0;
    slot=frame_local_find55(&t->frames[1],"a",1);
    if(slot<0||!frame_local_read(r,&t->frames[1],slot,&local)||local.kind!=V_ARRAY||
       !r238_array_reference_valid(r,local.array,local.object_token))return 0;
    if(stack){
        if(!t->stack||t->results)return 0;
        for(k=0;k<t->stack->count;k++){
            const StackValue *v=t->stack->values+k;
            if(v->kind==V_ARRAY&&v->u.reference.id==local.array&&v->u.reference.token==local.object_token)++aliases;
        }
    }else{
        const ResultsTask *s=t->results;
        if(!s||t->stack)return 0;
        /* The caller owns pair's right argument. A callee may also
         * retain a consumed argument while its return is pending. */
        if(s->node_count>0){
            const Value *v=&s->nodes[0].args[1];
            if(v->kind==V_ARRAY&&v->array==local.array&&v->object_token==local.object_token)++aliases;
        }
    }
    return aliases==1?(int)local.array:0;
}
void continuation_layout(void){
    printf("Results=%zu nodes=%u*%zu pending=%u*%zu Stack=%zu cell=%zu classic=%zu local header=%zu\n",
        sizeof(ResultsTask),(unsigned)RESULTS_EXPR_CAPACITY,sizeof(ResultsNode),
        (unsigned)MAX_FRAMES,sizeof(ResultsPending),sizeof(StackTask),sizeof(StackValue),
        sizeof(ClassicFrameStorage),sizeof(StackLocalFrame));
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        stage(path)
        for name in ("tools/tests/gsc_stack_compare.c", "tools/tests/gsc_stack_roots.inc",
                     "tools/tests/gsc_native_method_order.inc",
                     "tools/tests/gsc_native_operand_order.inc",
                     "tools/tests/gsc_special_operand_order.inc",
                     "src/game/g_cod1_trigger_queue.h"):
            target = path / name
            target.parent.mkdir(parents=True, exist_ok=True)
            source = CAMPAIGN / name
            target.write_bytes((source if source.is_file() else ROOT / name).read_bytes())
        (path / "tools/tests/check.c").write_text(CHECK, encoding="utf-8")
        (path / "inspect.c").write_text(INSPECT, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "tools/tests/check.c", "inspect.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no"],
                       cwd=path, check=True)
        subprocess.run([path / "check.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
