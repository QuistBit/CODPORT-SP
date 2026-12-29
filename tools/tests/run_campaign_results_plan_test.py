"""Differential checks for linked Results plans against the default Results VM.

The temporary translation unit contains the only runtime switch. The stock
linear option stays disabled in both runs. Reuse its adversarial Session,
owner, callback, suspension, budget, COW and snapshot scenarios.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_results_linear_test as linear
from run_campaign_results_linear_test import one
from run_campaign_vehicle_event_test import ROOT, stage


EXTRA = r"""
/* The public parser and strict linker, independent of the hand-built IR. */
static void check_link(void){
    char error[512]={0};
    GscProgram *g=gsc_program_create();
    int pair=0,vector=0,short_circuit=0;
    assert(g);
    if(!gsc_module_compile(g,"fixture","main(){a=2;b=a+1;c=(a,b,1);if(a&&b){a=b;}}",error,sizeof(error))||
       !gsc_program_link_with_results(g,"fixture",error,sizeof(error))){
        fprintf(stderr,"plan linker: %s\n",error);
        assert(0);
    }
    for(int i=0;i<g->expr_count;i++){
        const Expr *e=g->expr+i;
        if(e->kind==E_BINARY&&e->op=='+'){
            assert(e->results_plan==RP_PAIR&&e->results_loads==2);++pair;
        }
        if(e->kind==E_BINARY&&e->op==T_AND){
            assert(e->results_plan==RP_NONE&&!e->results_loads);++short_circuit;
        }
        if(e->kind==E_VECTOR){
            assert(e->results_plan==RP_ARGUMENTS&&e->results_loads==3);++vector;
        }
    }
    assert(pair==1&&vector==1&&short_circuit==1);
    gsc_program_free(g);
}
enum {
    PLAN_DEFAULT, PLAN_PLUS, PLAN_WRAP, PLAN_DIVZERO, PLAN_UNDEFINED,
    PLAN_NEG, PLAN_NOT, PLAN_FLOAT, PLAN_CAST, PLAN_COMPARE, PLAN_INDEX,
    PLAN_BAD_INDEX, PLAN_SIZE, PLAN_METHOD, PLAN_BARRIER, PLAN_NESTED,
    PLAN_ALIAS, PLAN_STR_PLUS, PLAN_UNDEF_EQ, PLAN_UNDEF_NE, PLAN_LAST
};
static int probe;
/* Rightmost x is observed before the callback. Leftmost x must be read
 * again from its current binding after the callback returns. */
static void program_ex(Task *t){
    static char params[3][64]={"first","middle","last"};
    original_program(t);
    mutate_x=probe==PLAN_BARRIER;
    if(probe){
        Expr *e=expressions+23;
        p.expr_count=24;instructions[4].expr=23;
        expressions[17].kind=E_NUMBER;expressions[17].integer=1;
        expressions[17].integer_value=probe==PLAN_WRAP?INT32_MAX:4;
        expressions[18].kind=E_NUMBER;expressions[18].integer=1;expressions[18].integer_value=1;
        expressions[19].kind=E_STRING;strcpy(expressions[19].name,"hi");
        expressions[20]=expressions[19];
        var(21,"missing");
        switch(probe){
        case PLAN_PLUS:case PLAN_WRAP:source(23,E_BINARY,'+',17,18);break;
        case PLAN_DIVZERO:source(23,E_BINARY,'/',17,9);break;
        case PLAN_UNDEFINED:source(23,E_BINARY,'+',21,18);break;
        case PLAN_UNDEF_EQ:case PLAN_UNDEF_NE:
            var(21,"undefined");var(22,"undefined");
            source(23,E_BINARY,probe==PLAN_UNDEF_EQ?T_EQ:T_NE,21,22);break;
        case PLAN_NEG:source(23,E_UNARY,'-',0,0);break;
        case PLAN_NOT:var(22,"false");source(23,E_UNARY,'!',22,0);break;
        case PLAN_FLOAT:source(23,E_BINARY,'+',0,17);break;
        case PLAN_CAST:source(23,E_CAST,GSC_CAST_INT,0,0);break;
        case PLAN_COMPARE:source(23,E_BINARY,T_EQ,19,20);break;
        case PLAN_STR_PLUS:source(23,E_BINARY,'+',19,20);break;
        case PLAN_INDEX:case PLAN_BAD_INDEX:
            e->kind=E_INDEX;e->a=19;e->b=probe==PLAN_INDEX?9:17;break;
        case PLAN_SIZE:e->kind=E_FIELD;e->a=19;strcpy(e->name,"size");break;
        case PLAN_METHOD:
            /* A local method with three plain arguments. A real callee
             * and receiver must remain visible during dispatch. */
            instructions[1].kind=I_EMPTY;*e=expressions[15];
            e->argc=functions[1].argc=functions[1].params_capacity=3;
            functions[1].params=params;
            e->args[0]=17;e->args[1]=0;e->args[2]=9;
            var(13,"middle");instructions[5].expr=13;
            break;
        case PLAN_BARRIER:
            e->kind=E_VECTOR;e->argc=3;
            e->args[0]=0;e->args[1]=5;e->args[2]=0;
            break;
        case PLAN_NESTED:
            source(22,E_BINARY,'+',17,18);
            source(23,E_BINARY,'*',22,17);break;
        case PLAN_ALIAS:
            /* The destination reuses the operand's local. */
            source(23,E_BINARY,'+',0,17);set(2,"x",23);instructions[4].expr=0;
            break;
        default:assert(0);
        }
    }
    results_link_plan(&p,0,p.expr_count);
    if(probe==PLAN_METHOD)assert(expressions[23].results_plan==RP_METHOD);
    if(probe==PLAN_BARRIER)assert(expressions[23].results_plan==RP_NONE);
    if(custom==LIN_SHORT||custom==LIN_BADLEFT)assert(expressions[16].results_plan==RP_NONE);
}
/* Only a popped slot can have different stale bytes. Exercise the real
 * reuse path on a copy. Every reopened slot must become fully zero.
 * Compare the header, live nodes, all pending statements, high-water marks
 * and the unused suffix without masking any part of their byte image. */
static ResultsTask canonical;
static const ResultsTask *snapshot_after_reuse(const ResultsTask *s){
    static Task shadow;
    static const ResultsNode empty={0};
    int live=s->node_count;
    assert(live>=0&&live<=s->written_nodes&&s->written_nodes<=RESULTS_EXPR_CAPACITY);
    memcpy(&canonical,s,sizeof(canonical));
    shadow.results=&canonical;
    for(int k=live;k<s->written_nodes;k++){
        assert(results_node_push(&v,&shadow,0,0,0,0));
        assert(!memcmp(&canonical.nodes[k],&empty,sizeof(empty)));
    }
    canonical.node_count=live;
    return &canonical;
}
"""

CHECKS = r"""
/* Crossing the real call boundary at every arity. Compare partial captures,
 * the frame that owns them and the exact opening budget on both sides.
 * A fresh dispatcher must finish the call without rebuilding its operands. */
static void transfer_pair(int argc,int method,int initial){
    static char params[MAX_PARAMS][64];
    int expected=1+2*(argc+method);
    static int reference[7];
    static char error[512];
    for(linear_enabled=0;linear_enabled<2;linear_enabled++){
        Value result={0};
        int budget=initial,entry=0;
        action=SAME;mode=1;scenario=EX_METHOD;shape=ARITHMETIC;
        custom=disabled=cold=with_provider=probe=0;reserve_spare=1;
        Task *t=setup(&result);program_ex(t);
        Frame *f=&t->frames[0];
        ResultsTask *state=t->results;
        ResultsPending *pending=&state->pending[0];
        Expr *e=&expressions[23];
        int before=prepared;
        assert(MAX_PARAMS<=16);
        p.expr_count=24;
        if(method)*e=expressions[15];
        else {e->kind=E_SCOPED_CALL;e->target=1;}
        e->argc=functions[1].argc=functions[1].params_capacity=argc;
        functions[1].params=params;
        var(5,"param0");
        for(int k=0;k<argc;k++){
            Expr *arg=&expressions[7+k];
            memset(arg,0,sizeof(*arg));arg->kind=E_NUMBER;arg->number=(float)(100+k);
            e->args[k]=7+k;
            snprintf(params[k],sizeof(params[k]),"param%d",k);
        }
        instructions[5].expr=argc?5:6;
        instructions[4].expr=23;pending->instruction=4;f->pc=5;
        state->active[0]=state->written_frames=1;
        results_link_plan(&p,0,p.expr_count);
        assert(e->results_loads==argc+method);
        assert(results_guard_read(&v,t,17,&entry)&&entry);
        int status=results_eval_data(&v,t,f,23,&pending->value,17,&budget,&entry);
        assert(!entry);
        if(initial<expected){
            assert(!status&&v.error[0]&&budget==-1&&t->depth==1);
        }else{
            assert((status==2||status==RESULTS_CALL_TRANSFER)&&!v.error[0]);
            assert(t->depth==2&&budget==initial-expected&&state->node_count==1);
            ResultsNode *node=&state->nodes[0];
            assert(node->phase==RESULTS_CALL_WAIT&&node->argument==argc);
            for(int k=0;k<argc;k++){
                assert(node->args[k].kind==V_NUMBER&&node->args[k].number==100+k);
            }
            if(method)assert(node->receiver_guard&&node->receiver.kind==V_ENTITY);
        }
        assert(prepared-before==(linear_enabled&&initial>=expected&&(argc||method)));
        int now[]={status,t->depth,budget,actor_reads,setting_reads,allocation_reads,attempts};
        if(!linear_enabled){
            memcpy(reference,now,sizeof(now));
            snprintf(error,sizeof(error),"%s",v.error);
        }else{
            assert(!memcmp(reference,now,sizeof(now))&&!strcmp(error,v.error));
        }
        snapshot(t,&result);
        if(initial==1000){
            assert(run_task_results(&v,t,&budget));
            assert(!t->depth&&t->status==TASK_DEAD&&!v.error[0]&&!reads&&!writes);
            assert(result.kind==V_NUMBER&&result.number==(argc?100.0f:31.5f));
        }
        finish(t);
    }
}
static void check_transfers(void){
    for(int method=0;method<2;method++){
        for(int n=0;n<=MAX_PARAMS;n++){
            for(int steps=0;steps<=1+2*(n+method);steps++)transfer_pair(n,method,steps);
            transfer_pair(n,method,1000);
        }
    }
}
static void check_probe(const Observation *o){
    const Value *a=&saved_result;
    if(probe==PLAN_DIVZERO||probe==PLAN_BAD_INDEX||probe==PLAN_UNDEFINED){
        assert(!o->out.ok&&o->out.error[0]);
        return;
    }
    assert(o->out.ok&&!o->out.error[0]&&!o->out.retired);
    switch(probe){
    case PLAN_PLUS:assert(a->kind==V_NUMBER&&a->integer_exact&&a->integer_value==5);break;
    case PLAN_WRAP:assert(a->kind==V_NUMBER&&a->integer_exact&&a->integer_value==INT32_MIN);break;
    case PLAN_NEG:assert(a->kind==V_NUMBER&&a->number==-6.5f);break;
    case PLAN_COMPARE:case PLAN_NOT:assert(a->kind==V_NUMBER&&a->number==1);break;
    case PLAN_UNDEF_EQ:case PLAN_UNDEF_NE:
        assert(a->kind==V_NUMBER&&a->integer_exact&&a->integer_value==(probe==PLAN_UNDEF_EQ));break;
    case PLAN_FLOAT:case PLAN_ALIAS:assert(a->kind==V_NUMBER&&a->number==10.5f);break;
    case PLAN_CAST:assert(a->kind==V_NUMBER&&a->integer_exact&&a->integer_value==6);break;
    case PLAN_INDEX:assert(a->kind==V_STRING&&!strcmp(a->str,"h"));break;
    case PLAN_STR_PLUS:assert(a->kind==V_STRING&&!strcmp(a->str,"hihi"));break;
    case PLAN_SIZE:assert(a->kind==V_NUMBER&&a->number==2);break;
    case PLAN_METHOD:assert(a->kind==V_NUMBER&&a->number==6.5f&&o->frame_sequence==2);break;
    case PLAN_BARRIER:
        assert(a->kind==V_VECTOR&&a->vector[0]==9.5f&&a->vector[1]==2.75f&&
               a->vector[2]==6.5f&&reads==1);break;
    case PLAN_NESTED:assert(a->kind==V_NUMBER&&a->number==20);break;
    default:assert(0);
    }
}
"""

LOOP = r"""
    check_transfers();
    for(reserve_spare=0;reserve_spare<2;reserve_spare++){
        for(cold=0;cold<2;cold++){
            custom=LIN_ORIG;action=SAME;with_provider=disabled=0;
            for(probe=1;probe<PLAN_LAST;probe++){
                scenario=probe==PLAN_METHOD?EX_METHOD:EX_ATOM;
                for(int steps=0;steps<=48;steps++)pair_linear(steps);
                pair_linear(1000);
            }
            probe=0;
        }
    }
    assert(folds&&materialized&&prepared&&refused);
    printf("Plan compound=%d staged=%d calls=%d errors=%d\n",folds,materialized,prepared,refused);
"""


def body(game):
    source = linear.body(game)
    source = one(source, "static void program_ex(Task *t){", "static void original_program(Task *t){")
    source = one(source, "static ResultsTask saved;", EXTRA + "static ResultsTask saved;")
    source = one(source, "static void pair_linear(int steps){", CHECKS + "static void pair_linear(int steps){")
    source = one(source, "    if(custom==LIN_ORIG)return;\n    if(action==SAME){",
                 "    if(probe){check_probe(&now);return;}\n    if(custom==LIN_ORIG)return;\n    if(action==SAME){")
    source = one(source, "    ++reads;external_step(2);", """    ++reads;external_step(2);
    if(mutate_x){
        Frame *f=&v.executing_task->frames[0];
        int k=frame_local_find55(f,"x",1);
        assert(k>=0&&f->classic&&f->classic->locals[k].value.number==6.5f);
        f->classic->locals[k].value.number=9.5f;
    }""")
    source = one(source, "memcpy(&saved,t->results,sizeof(saved))",
                 "memcpy(&saved,snapshot_after_reuse(t->results),sizeof(saved))")
    source = one(source, "memcmp(&saved,t->results,sizeof(saved))",
                 "memcmp(&saved,snapshot_after_reuse(t->results),sizeof(saved))")
    source = one(source, "int main(void){", "int main(void){\n    check_link();")
    source = one(source, "    assert(direct_roots&&direct_operands);",
                 LOOP + "    assert(direct_roots&&direct_operands);")
    source = one(source, "Linear pairs=", "Plan pairs=")
    return "static int mutate_x,folds,materialized,prepared,refused;\n" + source


def instrument(text):
    mark = "    if(!e->results_plan||e->results_plan>RP_METHOD||"
    text = one(text, mark, "    if(!linear_enabled)return RP_MISS;\n" + mark)
    mark = "    if(out){\n        if(s->pending[frame].expression_active||"
    text = one(text, mark, "    if(out)++direct_roots;else ++direct_operands;\n" + mark)
    mark = "        *budget-=pair?5:3;"
    text = one(text, mark, "        ++folds;\n" + mark)
    mark = "    *budget-=2*node->phase+(status==0);"
    text = one(text, mark, "    if(status==0)++refused;else ++materialized;\n" + mark)
    mark = "    *budget-=2*(node->argument+node->phase);"
    return one(text, mark, "    ++prepared;\n" + mark)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        vm = path / "src/game/cod1_gsc/gsc_vm_results.inc"
        vm.write_text(instrument(vm.read_text(encoding="utf-8")), encoding="utf-8")
        (path / "plan.c").write_text(body(path / "src/game"), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/Ob2", "/GL"]
        for verify in (0, 1):
            exe = f"plan_{verify}.exe"
            subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", "/Oy-", *flags,
                            "/D_CRT_SECURE_NO_WARNINGS", "/DCOD1_GSC_EVAL_SCOPE=1",
                            "/DCOD1_GSC_RESULTS_PLAN=1", "/DCOD1_GSC_EXEC_VALUES=1", "/DCOD1_GSC_EXEC_ARRAYS=1",
                            f"/DCOD1_VERIFY_EVAL_SCOPE={verify}", "/Isrc/game", "/Isrc/game/cod1_gsc",
                            "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon", "/arch:SSE2",
                            "/Fe:" + exe, "plan.c", "src/game/cod1_gsc/gsc_native_imports.c",
                            "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no", "/stack:8388608"],
                           cwd=path, check=True)
            subprocess.run([path / exe], cwd=path, check=True)


if __name__ == "__main__":
    main()
