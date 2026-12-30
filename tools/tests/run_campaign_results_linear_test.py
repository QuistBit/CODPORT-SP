"""Differential test for synchronous reduction and the suspended Results machine.

Only the generated test copy has a switch, to compare exact images inside
one process. Normal GAME builds select the implementation at compile time.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_results_internal_test as internal
from run_campaign_vehicle_event_test import ROOT, stage


EXTRA = r"""
enum { LIN_ORIG, LIN_VEC, LIN_MIXED, LIN_SHORT, LIN_BADLEFT, LIN_METHOD, LIN_INDEX, LIN_LAST };
static int custom,cold,disabled;
static void program_ex(Task *t){
    static char params[3][64]={"left","middle","right"};
    program_for(t);
    if(!cold)t->results->written_nodes=5;
    if(disabled)v.native_readonly_scan=0;
    if(custom==LIN_ORIG)return;
    p.expr_count=21;
    instructions[4].expr=16;
    Expr *e=expressions+16;
    if(custom==LIN_INDEX){
        /* The existing EX_COW program writes table[0] before this read. */
        e->kind=E_INDEX;e->a=10;e->b=9;
        return;
    }
    if(custom==LIN_METHOD){
        instructions[1].kind=I_EMPTY;
        *e=expressions[15];
        var(13,"middle");instructions[5].expr=13;
        e->argc=functions[1].argc=functions[1].params_capacity=3;
        functions[1].params=params;
        e->args[0]=0;e->args[1]=5;e->args[2]=9;
        return;
    }
    if(custom==LIN_SHORT||custom==LIN_BADLEFT){
        var(13,"missing");
        e->kind=E_BINARY;e->op=T_AND;e->a=custom==LIN_SHORT?9:13;e->b=5;
        return;
    }
    e->kind=E_VECTOR;e->argc=3;
    e->args[0]=0;e->args[1]=custom==LIN_VEC?0:5;e->args[2]=9;
}
static ResultsTask saved;
static int saved_counts[6],pairs,have;
static Value saved_result;
static void snapshot(Task*t,const Value*result){
    int counts[]={setting_reads,actor_reads,allocation_reads,attempts,issued,anim_reads};
    if(!linear_enabled){
        have=t->results!=NULL;
        if(have)memcpy(&saved,t->results,sizeof(saved));
        memcpy(saved_counts,counts,sizeof(saved_counts));saved_result=*result;
    }else{
        assert(have==(t->results!=NULL));
        if(have)assert(!memcmp(&saved,t->results,sizeof(saved)));
        assert(!memcmp(saved_counts,counts,sizeof(saved_counts)));
        assert(!memcmp(&saved_result,result,sizeof(saved_result)));
    }
}
"""
DRIVER = r"""
static void pair_linear(int steps){
    int a=direct_roots,b=direct_operands;
    linear_enabled=0;
    Observation base=inspect(1,steps);
    assert(direct_roots==a&&direct_operands==b);
    linear_enabled=1;
    Observation now=inspect(1,steps);
    if(memcmp(&base,&now,sizeof(now))){
        fprintf(stderr,"mismatch scenario=%d custom=%d action=%d spare=%d provider=%d budget=%d\n",
                scenario,custom,action,reserve_spare,with_provider,steps);
        assert(0);
    }
    if(disabled)assert(direct_roots==a&&direct_operands==b);
    ++pairs;
    if(steps!=1000)return;
    if(custom==LIN_ORIG)return;
    if(action==SAME){
        if(custom==LIN_BADLEFT){assert(!now.out.ok&&now.out.error[0]&&!reads);return;}
        assert(now.out.ok&&!now.out.error[0]&&!now.out.retired);
        if(custom==LIN_SHORT)assert(saved_result.kind==V_NUMBER&&!saved_result.number&&!reads);
        if(custom==LIN_METHOD)assert(saved_result.kind==V_NUMBER&&saved_result.number==2.75f&&reads==1);
        if(custom==LIN_INDEX)assert(saved_result.kind==V_NUMBER&&saved_result.number==31.5f);
        if(custom==LIN_VEC||custom==LIN_MIXED){
            assert(saved_result.kind==V_VECTOR&&saved_result.vector[0]==6.5f&&saved_result.vector[2]==0);
            assert(saved_result.vector[1]==(custom==LIN_VEC?6.5f:2.75f)&&reads==(custom==LIN_MIXED));
        }
    }
    if((custom==LIN_METHOD||custom==LIN_MIXED)&&(action==REUSE_SLOT||action==RETIRE_ACTOR||
       action==CHANGE_CONTROL||action==READ_REFUSED||action==STOP_CLOCK||action==BAD_FIELD))
        assert(!now.out.ok||now.out.retired||now.out.error[0]);
}
/* Give back control to the caller with a genuinely pending script call.
 * The next dispatcher invocation starts at its original owner guard. */
static void suspended_call(int what){
    int budget=1000,entry=0;
    Value result={0};
    action=SAME;mode=1;shape=ARITHMETIC;scenario=EX_METHOD;
    with_provider=custom=disabled=cold=0;
    Task*t=setup(&result);program_ex(t);
    ResultsTask *state=t->results;
    Frame *f=&t->frames[0];
    ResultsPending *pending=state->pending;
    state->active[0]=state->written_frames=1;
    instructions[4].expr=15;pending->instruction=4;f->pc=5;
    assert(results_guard_read(&v,t,17,&entry));
    int status=results_eval_data(&v,t,f,15,&pending->value,17,&budget,&entry);
    assert((status==2||status==RESULTS_CALL_TRANSFER)&&!entry&&t->depth==2);
    assert(state->node_count==1&&state->nodes[0].phase==RESULTS_CALL_WAIT);
    if(what==0)++generation;
    if(what==1)++serial;
    if(what==2)enabled=0;
    assert(!run_task_results(&v,t,&budget));
    assert(t->context_retired||v.error[0]);
    assert(!reads&&!writes&&result.kind==V_UNDEFINED);
    finish(t);
}
int main(void){
    v.program=&p;p.linked=1;
    v.r243_controller_enabled=v.r237_frame_buckets_enabled=v.advancing=v.entity_sequence_busy=1;
    assert(r243_time_root_construct(&v)&&v.r243_time_root);v.entity_sequence_busy=0;
    for(reserve_spare=0;reserve_spare<2;reserve_spare++){
        for(cold=0;cold<2;cold++){
            custom=LIN_ORIG;
            for(scenario=0;scenario<EX_LAST;scenario++){
                with_provider=0;action=SAME;
                for(int n=0;n<=40;n++)pair_linear(n);
                for(action=SAME;action<=DISABLED;action++)pair_linear(1000);
                with_provider=1;
                for(action=CHANGE_CONTROL;action<END_CASES;action++)pair_linear(1000);
            }
            with_provider=0;
            for(custom=LIN_VEC;custom<LIN_LAST;custom++){
                scenario=custom==LIN_METHOD?EX_METHOD:custom==LIN_INDEX?EX_COW:EX_ATOM;
                action=SAME;
                for(int n=0;n<=40;n++)pair_linear(n);
                pair_linear(1000);
                if(custom==LIN_METHOD||custom==LIN_MIXED)
                    for(action=CHANGE_CONTROL;action<END_CASES;action++)pair_linear(1000);
            }
        }
        custom=LIN_VEC;scenario=EX_ATOM;action=SAME;disabled=1;pair_linear(1000);
        for(linear_enabled=0;linear_enabled<2;linear_enabled++)
            for(int i=0;i<3;i++)suspended_call(i);
    }
    assert(direct_roots&&direct_operands);
    v.r243_time_root->closing=0;v.error[0]=0;
    v.executing_task=NULL;v.task_count=0;v.advancing=0;
    assert(r243_time_root_free_begin(&v));r243_time_root_release_mains(&v);
    r243_time_root_free_end(&v);assert(!v.r243_time_root&&!r243_time_root_find(&v));
    printf("Linear pairs=%d roots=%d operands=%d checked=%d\n",pairs,direct_roots,direct_operands,GSC_EVAL_VERIFY);
    return 0;
}
"""


def one(source, before, after):
    if source.count(before) != 1:
        raise ValueError(f"lost unique VM anchor {before}")
    return source.replace(before, after)


def body(game):
    fixture = internal.body(game).split("static int compared,savings;", 1)[0]
    fixture = one(fixture, "static Observation inspect(", EXTRA + "static Observation inspect(")
    fixture = one(fixture, "t=setup(&result);program_for(t);", "t=setup(&result);program_ex(t);")
    fixture = one(fixture, "    finish(t);\n    return o;", "    snapshot(t,&result);\n    finish(t);\n    return o;")
    return "static int linear_enabled,direct_roots,direct_operands;\n" + fixture + DRIVER


def instrument(text):
    text = one(text, "#define RESULTS_LINEAR 1", "#define RESULTS_LINEAR linear_enabled")
    mark = "                *entryRead=results_local_read(r,checked);"
    text = one(text, mark, "                ++direct_roots;\n" + mark)
    mark = "    if(RESULTS_LINEAR&&step==RESULTS_ATOM_READY&&!flow_budget(r,budget,line))return 0;"
    return one(text, mark, mark + "\n    if(RESULTS_LINEAR&&step==RESULTS_ATOM_READY)++direct_operands;")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        vm = path / "src/game/cod1_gsc/gsc_vm_results.inc"
        vm.write_text(instrument(vm.read_text(encoding="utf-8")), encoding="utf-8")
        (path / "linear.c").write_text(body(path / "src/game"), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/Ob2", "/GL"]
        for verify in (0, 1):
            exe = f"linear_{verify}.exe"
            subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", "/Oy-", *flags,
                            "/D_CRT_SECURE_NO_WARNINGS", "/DCOD1_GSC_EVAL_SCOPE=1",
                            "/DCOD1_GSC_RESULTS_LINEAR=1", "/DCOD1_GSC_EXEC_VALUES=1", "/DCOD1_GSC_EXEC_ARRAYS=1",
                            f"/DCOD1_VERIFY_EVAL_SCOPE={verify}", "/Isrc/game", "/Isrc/game/cod1_gsc",
                            "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon", "/arch:SSE2",
                            "/Fe:" + exe, "linear.c", "src/game/cod1_gsc/gsc_native_imports.c",
                            "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no", "/stack:8388608"],
                           cwd=path, check=True)
            subprocess.run([path / exe], cwd=path, check=True)


if __name__ == "__main__":
    main()
