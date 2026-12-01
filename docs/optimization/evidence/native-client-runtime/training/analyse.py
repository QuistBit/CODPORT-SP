"""Replay continuous WGL, tick and Windows CPU/GPU telemetry from one isolated Training run."""
import argparse
from bisect import bisect_left, bisect_right
import gzip
import hashlib
import json
import math
from pathlib import Path
import statistics
import struct
import sys

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "tools/tests/actor_owner_observer"))
from silent_frames import decode, sampled
from slice_intervals import HEADER, RECORD


def load(path):
    return json.loads(path.read_bytes())


def gzjson(folder, name):
    return json.loads(gzip.decompress((folder/(name+".json.gz")).read_bytes()))


def gzrows(folder, name):
    with gzip.open(folder/(name+".jsonl.gz"), "rt") as f:
        return [json.loads(line) for line in f]


def distribution(values):
    a=sorted(values)
    if not a:
        return {"n":0}
    def p(v):
        return round(a[math.ceil(len(a)*v)-1], 5)
    return {"n":len(a),"mean":round(statistics.fmean(a),5),"p50":p(.5),"p95":p(.95),
            "p99":p(.99),"max":round(a[-1],5),"gt25":sum(v>25 for v in a),"gt50":sum(v>50 for v in a)}


def telemetry(a,b,main,gpu,memory,cpu):
    rows=[r for r in main if a<=r[0]<=b]
    result={}
    if len(rows)>1:
        z=rows[-1];y=rows[0];dk,du=z[1]-y[1],z[2]-y[2]
        assert dk>=0 and du>=0 and z[3]>=y[3]
        result.update(thread_samples=len(rows),main_thread_cpu_percent_one_core=round((dk+du)*10000/(z[0]-y[0]),3),
            main_thread_kernel_ms=dk/10000,main_thread_user_ms=du/10000,
            main_thread_cycles=z[3]-y[3],thread_first_last_ns=[y[0],z[0]])
    # A sampled engine is one Windows scheduler engine, percentages of different
    # engines need not sum to 100. Emit each independently; no inferred GPU time.
    chosen=[v for t,v,t1 in gpu["samples"] if v and a<=t and t1<=b]
    engines={}
    for i,name in enumerate(gpu["paths"]):
        data=[r[i] for r in chosen if r[i] is not None]
        if data and max(data)>0:
            # The parentheses distinguish same-name units on different adapters.
            short=name.split("GPU Engine(",1)[-1].rsplit(")",1)[0]
            engines[short]={"n":len(data),"mean_percent":round(statistics.mean(data),3),"max_percent":max(data)}
    result["gpu_poll_samples"]=len(chosen)
    result["active_gpu_engines"]=engines
    minireceipt={"qpc":[a,b],"qpc_hz":1e9}
    result["process"]=sampled(minireceipt, memory, cpu)
    return result


def frame_stats(swaps,a,b,tick_hz):
    times=[t for t in swaps if a<=t<=b]
    d=[(r-l)*1000/tick_hz for l,r in zip(times,times[1:])]
    s=distribution(d)
    if d:
        s["returns_per_s"]=round(1000/statistics.fmean(d),4)
        s["gt2_panel_periods"]=sum(x>100/3 for x in d)
        i=d.index(max(d));s["longest_qpc"]=[times[i],times[i+1]]
    return s


def slow_thread_intervals(swaps, a, b, hz, main, limit=5):
    events = swaps[bisect_left(swaps,a):bisect_right(swaps,b)]
    largest = sorted(zip(events,events[1:]),key=lambda edge:edge[1]-edge[0],reverse=True)[:limit]
    stamps = [r[0] for r in main]
    result = []
    for start, end in largest:
        lo = start * 1_000_000_000 // hz
        hi = end * 1_000_000_000 // hz
        left = bisect_left(stamps,lo)
        right = bisect_right(stamps,hi)
        if not left or right >= len(stamps):
            continue
        def difference(u,v):
            return {"sample_qpc_ns":[u[0],v[0]],
                    "thread_cpu_ms":(v[1]-u[1]+v[2]-u[2])/10000, "thread_cycles":v[3]-u[3]}
        # A counter difference strictly inside the gap can establish a lower
        # bound on the observed increments. The surrounding pair gives an upper bound.
        result.append({"swap_qpc":[start,end],"wall_ms":round((end-start)*1000/hz,5),
             "enclosing_samples":difference(main[left-1],main[right]),
             "inside_samples":difference(main[left],main[right-1]) if right-left>=2 else None})
    return result


def run(folder):
    inputs=load(folder/"receipt.json")
    for name,sha in inputs["archive_sha256"].items():
        assert hashlib.sha256((folder/name).read_bytes()).hexdigest()==sha,name
    raw=gzip.decompress((folder/"timestamps.bin.gz").read_bytes())
    version,n,cap,stride,hz=HEADER.unpack_from(raw)
    assert version==3 and n<cap and len(raw)==HEADER.size+n*stride
    records=list(RECORD.iter_unpack(raw[HEADER.size:]))
    swaps=sorted(t for t,tid,tag,v in records if tag==1)
    wgl=[(t,v) for t,tid,tag,v in records if tag==30]
    stamps={msg:t for t,msg in gzrows(folder,"runtime-markers")}
    main=gzrows(folder,"thread-times");gpu=gzjson(folder,"gpu")
    cmem,cpu=(gzjson(folder,name) for name in ("memory","cpu"))
    cfg=inputs["settings"]
    required={"com_maxfps":cfg["cap"],"r_smp":cfg["smp"],"r_swapInterval":cfg["swap"],
              "sv_framerate_smoothing":cfg["smoothing"],"g_cod1FrameProfile":0,"sv_gscTickProfile":0,"g_cod1GscStackVm":1}
    for name,value in required.items():
        evidence=inputs["readback"][name]
        assert evidence and f'"{name}" is:"{value}^7"' in evidence[0][1],(name,value,evidence[:1])
    isolation=gzjson(folder,"pid-observer")
    assert isolation and {pid for _,active in isolation for pid in active}=={gpu["pid"]}
    assert {tid for _,tid,tag,_ in records if tag==7}=={gpu["tid"]}
    result={"events":n,"qpc_hz":hz,"thread_samples":len(main),"mode":cfg,"pid_samples":len(isolation)}
    assert all(u[0]<v[0] and u[1]<=v[1] and u[2]<=v[2] and u[3]<=v[3] for u,v in zip(main,main[1:]))
    if inputs["settings"]["mode"]=="full":
        early=decode(raw,include_cadence=True)
        result["to_M1"]=early
        ns=[round(v*1e9/hz) for v in early["qpc"]]
        result["to_M1"]["windows"]=telemetry(*ns,main,gpu,cmem,cpu)
        result["to_M1"]["slow_swaps_main_thread_samples"]=slow_thread_intervals(swaps,*early["qpc"],hz,main)
        a=early["qpc"][0];b=stamps["normal Training victory UI"]*hz/1e9
        result["to_victory_ui"]={"bounds_qpc":[int(a),round(b)],"wgl_return_interval_ms":frame_stats(swaps,a,b,hz),
             "windows":telemetry(ns[0],stamps["normal Training victory UI"],main,gpu,cmem,cpu),
             "slow_swaps_main_thread_samples":slow_thread_intervals(swaps,a,b,hz,main)}
        result["lifecycle"]=inputs["lifecycle"]
        assert len(result["lifecycle"]["ordered"])>=8 and "us_intro client produced a frame" in stamps
    else:
        cases={}
        observations={(r["cap"],r["swap"]):r for r in gzrows(folder,"matrix-poses")}
        assert len(observations)==8
        for cap in (60,90,120,0):
            for swap in (0,1):
                key=f"{cap} {swap}"
                start=stamps["set "+key]
                hold=stamps["hold "+key]
                ack=[v for t,v in wgl if start<=t*1e9/hz<hold]
                assert ack,("No actual GL SET",key)
                last=ack[-1]
                assert (last & 15)==swap,(key,last)
                c={"driver":{"requested":last&15,"set_return":bool(last&16),
                      "render_smp":bool(last&32),"driver_interval":((last>>8)&15)-1},"phases":{}}
                pose=observations[(cap,swap)]
                assert pose["initial_viewpos"][:3]==pose["final_viewpos"][:3]
                assert abs(pose["initial_viewpos"][3])<=4
                c["viewpos"]=[pose["initial_viewpos"],pose["final_viewpos"]]
                for phase in ("hold","turn"):
                    a,b=[stamps[p+" "+key] for p in (phase,phase+"_end")]
                    c["phases"][phase]={"wgl_return_interval_ms":frame_stats(swaps,a*hz/1e9,b*hz/1e9,hz),
                                    "windows":telemetry(a,b,main,gpu,cmem,cpu)}
                cases[key]=c
        result["conditions"]=cases
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path);parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    data=run(args.folder);out=args.folder/"result.json"
    if args.write:
        out.write_text(json.dumps(data,indent=2)+"\n",encoding="utf8")
    else:
        assert json.loads(json.dumps(data))==load(out),out
    print(args.folder.name,data["events"],data["thread_samples"])
