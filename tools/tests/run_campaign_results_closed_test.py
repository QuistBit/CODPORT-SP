"""Compare linked VM operand runs with the original dispatcher at every tested budget."""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_results_plan_test as plan
from run_campaign_results_linear_test import one
from run_campaign_vehicle_event_test import ROOT, stage


def body(game):
    source = plan.body(game)
    # A callback in the middle must see the rightmost argument already
    # published. It mutates x before the leftmost argument reads x again.
    source = one(source, "if(probe==PLAN_BARRIER)assert(expressions[23].results_plan==RP_NONE);",
                 "if(probe==PLAN_BARRIER)assert(expressions[23].results_plan==RP_ARGUMENTS"
                 "&&expressions[23].results_loads==1);")
    # Stronger than PLAN: no difference even in inactive reusable slots.
    assert source.count("snapshot_after_reuse(t->results)") == 2
    source = source.replace("snapshot_after_reuse(t->results)", "t->results")
    start = source.index("/* Only a popped slot can have different stale bytes.")
    end = source.index("static ResultsTask saved;", start)
    source = source[:start] + source[end:]
    source = one(source, "Plan compound=%d staged=%d calls=%d errors=%d",
                 "Closed single=%d pair=%d calls=%d undefined_left=%d")
    source = one(source, "Plan pairs=%d roots=%d operands=%d",
                 "Closed pairs=%d roots=%d groups=%d")
    # Preserve the snapshot of PC and local values too, even on budget
    # refusal before a pending expression can publish its final value.
    source = one(source, "static ResultsTask saved;",
                 "static ResultsTask saved;\nstatic int pcs[MAX_FRAMES],local_sizes[MAX_FRAMES];\n"
                 "static Local locals_before[MAX_FRAMES][MAX_LOCALS];")
    mark = "    int counts[]={setting_reads,actor_reads,allocation_reads,attempts,issued,anim_reads};"
    source = one(source, mark, mark + r"""
    for(int k=0;k<t->depth;k++){
        Frame *f=&t->frames[k];
        assert(f->local_count>=0&&f->local_count<=MAX_LOCALS);
        if(!linear_enabled){
            pcs[k]=f->pc;
            local_sizes[k]=f->local_count;
            if(f->classic&&f->local_count)
                memcpy(locals_before[k],f->classic->locals,f->local_count*sizeof(Local));
        }else{
            assert(pcs[k]==f->pc&&local_sizes[k]==f->local_count);
            if(f->classic&&f->local_count)
                assert(!memcmp(locals_before[k],f->classic->locals,f->local_count*sizeof(Local)));
        }
    }""")
    return source


def instrument(text):
    text = one(text, "#define RESULTS_CLOSED 1", "#define RESULTS_CLOSED linear_enabled")
    text = one(text, "            --*budget;\n            return RESULTS_ATOM_READY;",
               "            ++direct_roots;--*budget;\n            return RESULTS_ATOM_READY;")
    text = one(text, "    switch(e->results_plan){\n    case RP_SINGLE:",
               "    ++direct_operands;\n    switch(e->results_plan){\n    case RP_SINGLE:++folds;")
    text = one(text, "    case RP_PAIR:{\n        int reverse=",
               "    case RP_PAIR:{\n        ++materialized;int reverse=")
    text = one(text, "        for(k=argc-1;k>=0&&node->argument<loads;--k){",
               "        ++prepared;\n        for(k=argc-1;k>=0&&node->argument<loads;--k){")
    return one(text, "if(e->kind==E_BINARY&&node->a.kind==V_UNDEFINED&&e->op!=T_EQ&&e->op!=T_NE)return;",
               "if(e->kind==E_BINARY&&node->a.kind==V_UNDEFINED&&e->op!=T_EQ&&e->op!=T_NE){++refused;return;}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        vm = path / "src/game/cod1_gsc/gsc_vm_results.inc"
        vm.write_text(instrument(vm.read_text(encoding="utf-8")), encoding="utf-8")
        (path / "closed.c").write_text(body(path / "src/game"), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/Ob2", "/GL"]
        for verify in (0, 1):
            exe = f"closed_{verify}.exe"
            subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", "/Oy-", *flags,
                            "/D_CRT_SECURE_NO_WARNINGS", "/DCOD1_GSC_EVAL_SCOPE=1",
                            "/DCOD1_GSC_RESULTS_PLAN=0", "/DCOD1_GSC_RESULTS_LINEAR=0",
                            "/DCOD1_GSC_RESULTS_CLOSED=1", "/DCOD1_VERIFY_RESULTS_RESET=1",
                            "/DCOD1_GSC_EXEC_VALUES=1", "/DCOD1_GSC_EXEC_ARRAYS=1",
                            f"/DCOD1_VERIFY_EVAL_SCOPE={verify}", "/Isrc/game", "/Isrc/game/cod1_gsc",
                            "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon", "/arch:SSE2",
                            "/Fe:" + exe, "closed.c", "src/game/cod1_gsc/gsc_native_imports.c",
                            "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no", "/stack:8388608"],
                           cwd=path, check=True)
            subprocess.run([path / exe], cwd=path, check=True)


if __name__ == "__main__":
    main()
