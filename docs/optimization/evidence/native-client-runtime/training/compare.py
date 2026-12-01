"""Verify the complete factorial and compute paired (same settings) Windows presentation-boundary metrics."""
import argparse
import json
from pathlib import Path
from analyse import run, load


def analyse(base):
    quiet = {}
    for name in ("base-off", "base-on", "legacy", "single"):
        folder=base/"quiet"/name
        q=run(folder)
        assert q==load(folder/"result.json"),folder
        r=q["to_M1"];v=q["to_victory_ui"]
        quiet[name]={"wolf":q["mode"]["modules"]["WolfSP.exe"],"smoothing":q["mode"]["smoothing"],
            "to_M1":{"swaps_per_s":r["renderer_fps"],"interval_ms":r["renderer_frame_ms"],"server_tick_ms":r["tick_service_ms"],
                     "cpu_main_percent_one_core":r["windows"]["main_thread_cpu_percent_one_core"],"process":r["windows"]["process"]},
            "through_victory":{"swaps":v["wgl_return_interval_ms"],"cpu_main_percent_one_core":v["windows"]["main_thread_cpu_percent_one_core"]},
            "logical_ms":r["logical_ms"],"load_spawn_ms":r["spawn_ms"]}
    matrix={}
    for smoothing in (0,1):
        for smp in (0,1):
            cases={}
            for kind in ("legacy","single"):
                folder=base/"matrix"/f"{kind}-s{smoothing}-r{smp}"
                q=run(folder)
                assert q==load(folder/"result.json"),folder
                assert q["mode"]["smp"]==smp and q["mode"]["smoothing"]==smoothing
                cases[kind]=q["conditions"]
            for cap in (60,90,120,0):
                for swap in (0,1):
                    setting=f"{cap} {swap}"
                    key=f"smoothing={smoothing},smp={smp},cap={cap},swap={swap}"
                    row=matrix[key]={}
                    for kind in ("legacy","single"):
                        c=cases[kind][setting]
                        assert c["driver"]["render_smp"]==bool(smp)
                        row[kind]={"gl":c["driver"],"viewpos":c["viewpos"]}
                        for phase in ("hold","turn"):
                            f=c["phases"][phase]["wgl_return_interval_ms"]
                            row[kind][phase]={k:f[k] for k in ("n","mean","p95","p99","max","returns_per_s","gt2_panel_periods")}
                    row["delta_single_minus_legacy_turn_p99_ms"]=round(row["single"]["turn"]["p99"]-row["legacy"]["turn"]["p99"],5)
    return {"quiet":quiet,"matrix":matrix}


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write",action="store_true")
    args=ap.parse_args()
    base=Path(__file__).resolve().parent
    data=analyse(base)
    destination=base/"comparison.json"
    if args.write:destination.write_text(json.dumps(data,indent=2)+"\n",encoding="utf8")
    else:assert data==load(destination),destination
    print(f'{len(data["quiet"])} full routes and {len(data["matrix"])} paired operating modes verified')
