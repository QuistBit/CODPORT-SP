"""Replay server and packet peaks in the accepted Training QPC captures."""
import argparse
from bisect import bisect_left, bisect_right
import gzip
import hashlib
import json
from pathlib import Path
import statistics
import sys

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parents[1]
sys.path.insert(0, str(EVIDENCE.parents[2]/"tools/tests/actor_owner_observer"))
from slice_intervals import HEADER, RECORD, integrated_time, outside, parse, union
from silent_frames import decode

GAME = ("game_open", "game_partial", "game_finish")
OUTER = ("frame", "client_slice", "barrier", "incoming_packet")


def need(cond, msg):
    if not cond:
        raise ValueError(str(msg))


def archive(name):
    if name == "b01":
        source = EVIDENCE/"client-audit/phases/b01-v3-qpc.bin.gz"
        stages = json.loads((EVIDENCE/"client-audit/routes/b01-60/markers.json").read_bytes())
        need(hashlib.sha256(source.read_bytes()).hexdigest() ==
             "45f48a69d4bfb2e814b3ed7ac2379c8ef96d0672592a05466c7b26b77c46d680", source)
        return gzip.decompress(source.read_bytes()), stages, [], None
    directory = HERE.parent/"training/quiet"/name
    receipt = json.loads((directory/"receipt.json").read_bytes())
    def data(file):
        buf = (directory/file).read_bytes()
        need(hashlib.sha256(buf).hexdigest() == receipt["archive_sha256"][file], file)
        return gzip.decompress(buf)
    def rows(file):
        return [json.loads(line) for line in data(file).splitlines()]
    return (data("timestamps.bin.gz"), rows("runtime-markers.jsonl.gz"), rows("thread-times.jsonl.gz"),
            json.loads(data("gpu.json.gz"))["tid"])


def analyse(name):
    raw, stages, counter, tid = archive(name)
    marker = []
    version, hz, n, scopes, swaps, partial_returns, pending, _, ticks = parse(raw, marker)
    need(version == 3 and n < HEADER.unpack_from(raw)[2] and len(raw) == HEADER.size+n*RECORD.size, name)
    checked = decode(raw)
    cuts = [q for q,t in ticks]
    need(all(x<y for x,y in zip(cuts,cuts[1:])), "unordered completion marks")
    main_tids = {t for key in OUTER+GAME for *_,t in scopes[key]}
    need(len(main_tids)==1 and (tid is None or tid in main_tids), main_tids)
    stages = sorted([(ts*hz//10**9, label) for ts,label in stages] +
                    [(marker[0][0], "GSC here."), (marker[1][0], "GSC got2carbine")])
    stage_times = [t for t,s in stages]
    def where(q):
        i = bisect_right(stage_times,q)-1
        return {"after":stages[i][1],"ms_after":ms(q-stages[i][0]),
                "before":stages[i+1][1] if i+1<len(stages) else None}
    def ms(t):
        return round(t*1000/hz,4)
    def within(rows,l,r):
        return [e for e in rows if e[0]<r and e[1]>l]
    def elapsed(rows,l,r):
        return sum(min(r,b)-max(l,a) for a,b in rows if a<r and b>l)
    def clip(rows,l,r):
        return [(max(l,a),min(r,b)) for a,b,*_ in rows if a<r and b>l]

    stamp = [row[0] for row in counter]
    if counter:
        need(all(u[0]<v[0] and all(x<=y for x,y in zip(u[1:],v[1:]))
                 for u,v in zip(counter,counter[1:])), "nonmonotonic CPU counters")
    def cpu(l,r):
        if not counter:
            return None
        left, right = l*10**9//hz, (r*10**9+hz-1)//hz
        # A timestamp precedes both system queries. The NEXT poll timestamp
        # proves that the previous sample had actually finished.
        a,b = bisect_right(stamp,left)-2, bisect_left(stamp,right)
        i,j = bisect_left(stamp,left), bisect_right(stamp,right)-2
        need(a>=0 and b<len(stamp), "no enclosing primary-thread samples")
        def diff(u,v):
            x,y=counter[u],counter[v]
            return dict(poll_start_ns=[x[0],y[0]],user_ms=(y[2]-x[2])/10000,
                        kernel_ms=(y[1]-x[1])/10000,cycles=y[3]-x[3])
        return dict(enclosing=diff(a,b),interior=diff(i,j) if i<j else None)

    ends = [v[1] for v in scopes["game_finish"]]
    rises = [v[0] for v in scopes["frame"]]
    upper = []
    completions = {}
    for frame in scopes["frame"]:
        a,b,old,new,_ = frame
        completed = ticks[bisect_left(cuts,a):bisect_right(cuts,b)]
        if not completed:
            continue
        if old + 50 <= new:
            need([u for q,u in completed]==list(range(old+50,new+1,50)),(frame,completed))
        completions[(a,b)] = completed
        last,target=completed[-1]
        i=bisect_right(ends,last)-1
        if i>=0:
            g=scopes["game_finish"][i]
            if g[0]>=a and g[2]==target:
                # Final measured full return precedes SV_PublishFrame and tag 28.
                # Includes a few loop and timing instructions; no snapshot-only marker.
                upper.append((g[1],last,target))
    result_times = [t for t,_,v in partial_returns]

    def window(lo,hi):
        route = ticks[bisect_left(cuts,lo):bisect_right(cuts,hi)]
        need(route[0][0]==lo and route[-1][0]==hi and
             all(y[1]-x[1]==50 for x,y in zip(route,route[1:])), "bad tick window")
        need(not any(lo<=t<=hi for _,_,t in pending),"unfinished scope")
        times = [q for q,t in route]
        allsv = union([pair for k in OUTER for pair in clip(scopes[k],lo,hi)])
        parts = {k:union(clip(scopes[k],lo,hi)) for k in GAME}
        game = union([p for v in parts.values() for p in v])
        need(sum(b-a for a,b in game)==sum(b-a for v in parts.values() for a,b in v),
             "overlapping GAME scopes")
        parts["incoming_packet"] = outside(clip(scopes["incoming_packet"],lo,hi),game)
        accounted = game+parts["incoming_packet"]
        parts["post_full_to_final_mark"] = outside(clip(upper,lo,hi),accounted)
        parts["other_server"] = outside(allsv,accounted+parts["post_full_to_final_mark"])
        inc = {k:integrated_time(v,times) for k,v in {"total":allsv,**parts}.items()}
        for i in range(len(times)-1):
            need(inc["total"][i+1]-inc["total"][i] ==
                 sum(inc[k][i+1]-inc[k][i] for k in parts), "tick partition")

        def breakdown(l,r):
            return {key:ms(elapsed(rows,l,r)) for key,rows in parts.items()}
        def row(key,e):
            a,b,x,y,t = e
            info = dict(scope=key,qpc=[a,b],wall_ms=ms(b-a),script_location=where(a))
            if key in GAME:
                info["target_ms"]=x
                need(x==y,"GAME target changed")
                if key=="game_partial":
                    p=bisect_left(result_times,b)
                    t0,target,outcome=partial_returns[p]
                    need(target==x and t0>=b,("partial receipt",x,target))
                    info["partial_receipt"]=outcome
            elif key=="incoming_packet":
                info["com_frame_number"]=x
            elif key=="post_full_to_final_mark":
                info["target_ms"]=x
            else:
                info["published_entry_exit_ms"]=[x,y]
            f=bisect_right(rises,a)-1
            if f>=0:
                fr=scopes["frame"][f]
                if fr[0]<=a and b<=fr[1]:
                    completed=completions.get(fr[:2],[])
                    info["outer_frame_due_targets_ms"]=[v for _,v in completed]
            return info

        def ranked(group,key,limit):
            rows=[e for e in group if lo<=e[0]<e[1]<=hi]
            return [row(key,e) for e in sorted(rows,key=lambda e:e[0]-e[1])[:limit]]
        peaks = {}
        for k in GAME+("frame","incoming_packet","barrier"):
            peaks[k]=ranked(scopes[k],k,3)
        peaks["post_full_to_final_mark"]=ranked([(a,b,t,t,0) for a,b,t in upper],"post_full_to_final_mark",3)
        for key,entries in peaks.items():
            for ix,e in enumerate(entries):
                a,b=e["qpc"]
                if key=="frame":
                    e["parts_ms"]=breakdown(a,b)
                    e["enclosed_calls"]=[row(k,g) for k in GAME for g in within(scopes[k],a,b)]
                if ix==0:
                    e["thread_counters"]=cpu(a,b)

        targets=sorted(range(1,len(times)),key=lambda i:inc["total"][i-1]-inc["total"][i])[:5]
        logical=[]
        for i in targets:
            l,r=times[i-1:i+1]
            event=dict(target_ms=route[i][1],qpc=[l,r],active_ms=ms(inc["total"][i]-inc["total"][i-1]),
                       elapsed_ms=ms(r-l),parts_ms=breakdown(l,r),script_location=where(l))
            f=bisect_right(rises,r)-1
            frame=scopes["frame"][f]
            event["outer_frame_due_targets_ms"]=[u for q,u in completions[frame[:2]]]
            game_visits=[]
            for k in GAME:
                for visit in within(scopes[k],l,r):
                    v=row(k,visit)
                    game_visits.append(dict(scope=k,target_ms=v["target_ms"],qpc=v["qpc"],
                        overlap_ms=ms(min(r,visit[1])-max(l,visit[0])),
                        **({"partial_receipt":v["partial_receipt"]} if k=="game_partial" else {})))
            event["game_visits"]=sorted(game_visits,key=lambda v:v["qpc"])
            event["incoming_packet_calls"]=len(within(scopes["incoming_packet"],l,r))
            logical.append(event)

        presents=swaps[bisect_left(swaps,lo):bisect_right(swaps,hi)]
        slow=sorted(zip(presents,presents[1:]),key=lambda p:p[0]-p[1])[:3]
        due_frames=[group for group in completions.values() if lo<group[-1][0]<=hi]
        return dict(window_qpc=[lo,hi],completed=len(route)-1,
                    due_frame_count=len(due_frames),
                    identified_post_full_bounds=sum(lo<b<=hi for a,b,_ in upper),
                    server_peaks=peaks,top_tick_service=logical,
                    top_swap_intervals=[dict(qpc=[l,r],wall_ms=ms(r-l),parts_ms=breakdown(l,r),
                                             script_location=where(l),thread_counters=cpu(l,r))
                                        for l,r in slow])

    lo,hi=checked["qpc"]
    before_m1=window(lo,hi)
    need(abs(before_m1["top_tick_service"][0]["active_ms"]-checked["tick_service_ms"]["max"])<.00006,
         "independent tick maximum mismatch")
    result=dict(qpc_hz=hz,main_tid=next(iter(main_tids)),to_second_M1=before_m1)
    if counter:
        result["primary_thread_median_poll_ms"]=round(statistics.median(
            (b-a)/1e6 for a,b in zip(stamp,stamp[1:])),4)
        victory=next(t for t,s in stages if s=="normal Training victory UI")
        result["victory_ui_external_qpc"]=victory
        result["through_last_tick_before_victory_ui"]=window(lo,ticks[bisect_right(cuts,victory)-1][0])
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",action="store_true")
    args=parser.parse_args()
    data={name:analyse(name) for name in ("b01","base-off","base-on")}
    path=HERE/"observations.json"
    if args.record:
        path.write_text(json.dumps(data,indent=2,allow_nan=False)+"\n",encoding="utf8",newline="\n")
    else:
        need(data==json.loads(path.read_bytes()),"server peak replay differs")
    for name,item in data.items():
        s=item["to_second_M1"]; g=s["server_peaks"]["frame"][0]
        print(name,s["completed"],g["published_entry_exit_ms"],g["wall_ms"],g["parts_ms"])


if __name__=="__main__":
    main()
