"""Check exact slot reset against the original interpreter at every tested budget."""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_results_linear_test as linear
from run_campaign_results_linear_test import one
from run_campaign_vehicle_event_test import ROOT, stage


SHAPES = r"""
/* Use byte patterns rather than well-formed values. Reset must not
 * inspect a dead value, including any inactive union bytes. */
static void reset_cases(void){
    static ResultsNode z;
    static const int roles[]={E_UNARY,E_CAST,E_ISDEFINED,E_FIELD,E_BINARY,
                              E_BINARY,E_INDEX,E_VECTOR,E_NATIVE_CALL,E_METHOD_CALL,
                              E_DYNAMIC_CALL,E_SCOPED_CALL,E_FIELD,E_INDEX};
    p.expr=expressions;p.expr_count=1;
    for(int test=0;test<14;test++){
        ResultsNode b={0},a;
        int n=test==7?3:test==8?MAX_PARAMS:test==9?2:0;
        b.phase=test<5?1:test<7?2:test<9?0:test==9?1:test==10||test==11?RESULTS_CALL_READY:test==12?1:2;
        b.frame=3;b.argument=n;b.destination=-2;expressions[0].kind=roles[test];
        if(test<7)memset(&b.a,0x55,sizeof(b.a));
        if(test==5||test==6)memset(&b.b,0x77,sizeof(b.b));
        if(test>=9)memset(&b.a,0x88,offsetof(ResultsNode,args)-offsetof(ResultsNode,a));
        if(n)memset(b.args,0x99,(size_t)n*sizeof(Value));
        if(test==10||test==12)b.function_guard=1;
        if(test==13)b.receiver_guard=1;
        memcpy(&a,&b,sizeof(a));
        linear_enabled=0;results_reset_node(&v,&a);
        linear_enabled=1;results_reset_node(&v,&b);
        assert(!memcmp(&a,&z,sizeof(a))&&!memcmp(&a,&b,sizeof(a)));
    }
    /* Invalid prior ownership must select a full reset and never inspect
     * an unavailable expression. Use a dirty receiver to detect a short clear. */
    expressions[0].kind=E_UNARY;
    for(int test=0;test<5;test++){
        ResultsNode b={0};
        p.expr=test==0?NULL:expressions;p.expr_count=test==1?-1:1;
        p.linked=test!=2;
        b.phase=1;b.expression=test==3?-1:test==4?1:0;
        memset(&b.a,0x33,offsetof(ResultsNode,args)-offsetof(ResultsNode,a));
        results_reset_node(&v,&b);
        assert(!memcmp(&b,&z,sizeof(b)));
    }
    p.expr=expressions;p.expr_count=1;p.linked=1;
    assert(reset1==5&&reset2==2&&resetArgs==2);
    memset(&expressions[0],0,sizeof(expressions[0]));
}
"""


def body(game):
    # Reuse the comparison switch solely for reset. The reducer stays
    # disabled for both arms. The fixture compares the complete ResultsTask.
    base = linear.body(game)
    base = one(base, "int main(void){", SHAPES + "int main(void){")
    base = one(base, "    v.program=&p;p.linked=1;", "    v.program=&p;p.linked=1;reset_cases();")
    base = one(base, "assert(direct_roots&&direct_operands);", "assert(reset1>=5&&reset2>=2&&resetArgs>=2);")
    return "static unsigned reset1,reset2,resetArgs;\n"+base


def instrument(text):
    text=one(text,"#define COD1_GSC_RESULTS_RESET 1","#define COD1_GSC_RESULTS_RESET linear_enabled")
    for marker,name in (("memset(node,0,offsetof(ResultsNode,b));","reset1"),
                        ("memset(node,0,offsetof(ResultsNode,receiver));","reset2"),
                        ("memset(node->args,0,(size_t)argc*sizeof(Value));","resetArgs")):
        text=one(text,marker,"++"+name+";"+marker)
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        vm = path / "src/game/cod1_gsc/gsc_vm_results.inc"
        vm.write_text(instrument(vm.read_text(encoding="utf-8")), encoding="utf-8")
        (path / "reset.c").write_text(body(path / "src/game"), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/Ob2", "/GL"]
        for verify in (0, 1):
            exe = f"reset_{verify}.exe"
            subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", "/Oy-", *flags,
                            "/D_CRT_SECURE_NO_WARNINGS", "/DCOD1_GSC_EVAL_SCOPE=1",
                            "/DCOD1_GSC_RESULTS_LINEAR=0", "/DCOD1_VERIFY_RESULTS_RESET=1", "/DCOD1_GSC_EXEC_VALUES=1", "/DCOD1_GSC_EXEC_ARRAYS=1",
                            f"/DCOD1_VERIFY_EVAL_SCOPE={verify}", "/Isrc/game", "/Isrc/game/cod1_gsc",
                            "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon", "/arch:SSE2",
                            "/Fe:" + exe, "reset.c", "src/game/cod1_gsc/gsc_native_imports.c",
                            "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no", "/stack:8388608"],
                           cwd=path, check=True)
            subprocess.run([path / exe], cwd=path, check=True)


if __name__ == "__main__":
    main()
