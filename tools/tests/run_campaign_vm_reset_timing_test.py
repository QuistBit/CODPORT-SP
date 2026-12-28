"""Time the reset of physically reclaimed GSC continuations on Windows x86.

Replay six inactive waits and three endon cancellations on both arms. The
benchmark excludes fixture preparation, image restoration and verification.
It measures a local reset only. Do not extrapolate it to a whole game tick.
"""
import argparse
import hashlib
import json
from pathlib import Path
from statistics import median
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, stage
from run_campaign_vm_local_read_test import CHECK


def replace(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"unable to locate unique fixture boundary {old[:48]}")
    return text.replace(old, new)


MEASURE = r"""
/* Use identical captured bytes, lengths, order and target addresses for
 * both implementations. The former reset accepted both inactive prefixes. */
typedef void (*Reset)(ResultsTask *,size_t,size_t);
static __declspec(noinline) void prior_reset(ResultsTask *state,size_t head,size_t tail){
    memset(state,0,head);
    memset(state->pending,0,tail);
}
static __declspec(noinline) void prior_cancelled(ResultsTask *state,size_t head,size_t tail){
    (void)head;(void)tail;
    memset(state,0,results_task_bytes());
}
static __declspec(noinline) void current_reset(ResultsTask *state,size_t head,size_t tail){
    results_reset_suspension(state,head,tail);
}

#define BATCH 32
#define PAIRS 48
static ResultsTask images[BATCH],empty_image;
static void capture_pair(int mode,int argc,const ResultsTask *source,size_t head,size_t tail){
    static Reset volatile resetters[3]={prior_reset,current_reset,prior_cancelled};
    LARGE_INTEGER hz,begin,end;
    ULONG64 startCycles,endCycles;
    HANDLE thread=GetCurrentThread();
    size_t before=head+tail,after=offsetof(ResultsTask,nodes);
    assert(sizeof(void*)==4);
    assert(QueryPerformanceFrequency(&hz)&&hz.QuadPart>0);
    if(mode>=10){
        assert(source->completed_wait==results_event_stamp(source,RESULTS_EVENT_ENDON));
        assert(source->active[0]&&source->node_count==1&&!source->suspended_frames);
        after=before;
        before=results_task_bytes();
    }else{
        assert(source->completed_wait==1 && source->suspended_frames);
        for(int i=0;i<source->written_nodes;i++){
            assert((unsigned)source->nodes[i].argument<=MAX_PARAMS);
            after+=offsetof(ResultsNode,args)+results_argument_bytes(source->nodes[i].argument);
        }
    }
    assert(after<before);
    for(int pair=-2;pair<PAIRS;pair++){
        for(int arm=0;arm<2;arm++){
            int candidate=arm^((pair+2)%2);
            Reset reset=resetters[!candidate&&mode>=10?2:candidate];
            for(int i=0;i<BATCH;i++)memcpy(&images[i],source,sizeof(*source));
            assert(QueryThreadCycleTime(thread,&startCycles));
            assert(QueryPerformanceCounter(&begin));
            for(int i=0;i<BATCH;i++)reset(images+i,head,tail);
            assert(QueryPerformanceCounter(&end));
            assert(QueryThreadCycleTime(thread,&endCycles));
            assert(endCycles>startCycles&&end.QuadPart>begin.QuadPart);
            for(int i=0;i<BATCH;i++)assert(!memcmp(images+i,&empty_image,sizeof(*source)));
            if(pair>=0)
                printf("RESET %d %d %d %d %d %u %u %lld %lld %llu\n",mode,argc,pair,candidate,BATCH,
                       (unsigned)before,(unsigned)after,hz.QuadPart,
                       end.QuadPart-begin.QuadPart,(unsigned long long)(endCycles-startCycles));
        }
    }
}
"""


def fixture():
    c = replace(CHECK, '#include "gsc_fixture.c"',
                '#define WIN32_LEAN_AND_MEAN\n#include <windows.h>\n#include "gsc_fixture.c"')
    c = replace(c, "static void nested_event_case(", MEASURE + "\nstatic void nested_event_case(")
    trigger = "        assert(tail==s->written_frames*sizeof(*s->pending)&&head+tail<sizeof(*s));"
    c = replace(c, trigger, trigger + "\n"
                "        if(which<=NESTED_SPARSE)capture_pair(10+which,which==NESTED_SPARSE?MAX_PARAMS:0,s,head,tail);")
    c = replace(c, "    memcpy(&copy,&continuation,sizeof(copy));\n    results_reset_suspension",
                "    capture_pair(mode,argc,&continuation,head,tail);\n"
                "    memcpy(&copy,&continuation,sizeof(copy));\n    results_reset_suspension")
    c = replace(c, "int main(void){", "int regression_suite(void){")
    return c + r"""
int main(void){
    runtime.lifetime_enabled=runtime.expand_map_tasks=runtime.r243_thread_start_enabled=1;
    runtime.r237_frame_buckets_enabled=runtime.r238_array_value_cow_enabled=1;
    runtime.lifetime_tasks[0]=runtime.tasks;runtime.r237_next_insertion=1;
    for(int n=1;n<=MAX_PARAMS;n*=4){
        reset_after_wait(FOUR_ARGUMENTS,n,0);
        reset_after_wait(METHOD_FOUR,n,0);
    }
    nested_event_case(NESTED_DIRECT);
    nested_event_case(NESTED_RECEIVER);
    nested_event_case(NESTED_SPARSE);
    return 0;
}
"""


def summary(data):
    events = {(10, 0): "cancel-direct", (11, 0): "cancel-receiver", (12, 16): "cancel-sparse"}
    groups = {}
    for line in data.splitlines():
        if not line.startswith("RESET "):
            continue
        mode, argc, pair, side, count, before, after, hz, wall, cycles = map(int, line.split()[1:])
        name = events.get((mode, argc))
        if (name is None and (mode not in (1, 7) or argc not in (1, 4, 16))) or (side not in (0, 1)
                or count != 32 or min(hz, wall, cycles) <= 0 or not 0 < after < before):
            raise ValueError("invalid reset record")
        name = name or ("method" if mode == 7 else "statement") + str(argc)
        group = groups.setdefault(name, dict(cleared_bytes=[before, after], hz=hz, pairs=[]))
        if group["cleared_bytes"] != [before, after] or group["hz"] != hz:
            raise ValueError("inconsistent image or clock")
        if pair == len(group["pairs"]):
            group["pairs"].append([None, None])
        if (pair != len(group["pairs"])-1 or group["pairs"][-1][side] is not None
                or side != ((pair % 2) ^ int(any(group["pairs"][-1])))):
            raise ValueError("invalid pair order")
        group["pairs"][-1][side] = [cycles, wall]
    if len(groups) != 9:
        raise ValueError("missing fixture")
    for group in groups.values():
        pairs = group["pairs"]
        if len(pairs) != 48 or not all(a and b for a, b in pairs):
            raise ValueError("incomplete timing series")
        for index, key in enumerate(("cycles", "wall_ns")):
            scale = (1 if index == 0 else 1e9/group["hz"])/32
            a, b = [median(p[j][index] for p in pairs)*scale for j in (0, 1)]
            group[key] = dict(before=a, after=b, saved=a-b, reduction_pct=100*(a-b)/a)
    return dict(schema="actor-vm-reset-micro-v2", platform="msvc-win32-x86", batch=32, warmup_pairs=2,
                observation="reset cost only", order="AB BA alternating", units=["thread cycles", "QPC ticks"],
                layout="pairs[repetition][before=0,after=1][unit index], totals per batch",
                shapes=groups)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    opt = parser.parse_args()
    if opt.out.exists():
        parser.error("use a new result file")
    with tempfile.TemporaryDirectory() as work:
        d = Path(work)
        stage(d)
        code = fixture()
        (d/"reset.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/O2", "/MT", "/std:c11", "/Gy", "/Gw",
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", ROOT/"src/game", "/I", ROOT/"src/qcommon", "reset.c",
                        "src/game/cod1_gsc/gsc_native_imports.c", "src/game/cod1_gsc/gsc_session.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=d, check=True)
        data = subprocess.run([d/"reset.exe"], cwd=d, check=True, stdout=subprocess.PIPE)
        result = summary(data.stdout.decode("ascii"))
        result["fixture_sha256"] = hashlib.sha256(code.encode("utf-8")).hexdigest()
        result["results_inc_sha256"] = hashlib.sha256((d/"src/game/cod1_gsc/gsc_vm_results.inc").read_bytes()).hexdigest()
    with opt.out.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(result, out, indent=2, allow_nan=False)
        out.write("\n")
    for name, body in result["shapes"].items():
        print(name, "cycles", body["cycles"], "ns", body["wall_ns"])


if __name__ == "__main__":
    main()
