"""Pair archived render calls and quantify the observed player/camera motion."""
import argparse
import bisect
import csv
import gzip
import hashlib
import io
import json
import math
from pathlib import Path


def need(ok, label):
    if not ok:
        raise ValueError(str(label))


def rnd(v):
    return round(v, 5)


def metrics(values):
    if not values:
        return None
    a = sorted(values)
    def percentile(p):
        return rnd(a[max(0, math.ceil(p*len(a))-1)])
    return dict(n=len(a), mean=rnd(sum(a)/len(a)), p50=percentile(.5),
                p95=percentile(.95), p99=percentile(.99), max=rnd(a[-1]))


def angles(a, b):
    return (b-a+180) % 360-180


def vector(row, prefix):
    return [float(row[prefix+k]) for k in "xyz"]


def trace(path, expected_sha):
    data = gzip.decompress(path.read_bytes())
    need(hashlib.sha256(data).hexdigest() == expected_sha, path.name)
    h = io.StringIO(data.decode("utf-8-sig"))
    meta = dict(p.split("=",1) for p in h.readline().strip().lstrip("#").split(","))
    rows = list(csv.DictReader(h))
    footer = rows.pop()
    need(next(iter(footer.values())) == "#END" and len(rows) == int(meta["count"]), path)
    need(meta["invalid"] == meta["overflow"] == "0", path)
    return meta, rows


def make_port(directory, expected_sessions=(2,4)):
    receipt=json.loads((directory/"receipt.json").read_text())
    allswaps=directory/"all-swap-returns.csv.gz"
    swaps=None
    if allswaps.is_file():
        with gzip.open(allswaps,"rt") as h:
            swaps=[int(r["qpc"]) for r in csv.DictReader(h)]
        need(all(b>a for a,b in zip(swaps,swaps[1:])), allswaps)
    sessions=[]
    windows={}
    for cp in sorted(directory.glob("trace-*-cgame.csv.gz")):
        ep=cp.with_name(cp.name.replace("-cgame.","-engine."))
        cm, cg=trace(cp,receipt["files"][cp.name[:-3]])
        em, en=trace(ep,receipt["files"][ep.name[:-3]])
        keys=("id","map","pid","frequency","start","deadline")
        need(all(cm[k]==em[k] for k in keys), (cp,ep))
        hz=int(em["frequency"])
        start=int(em["start"])
        candidates=[(int(e["cg0_begin"]),int(e["cg0_end"]),e) for e in en if int(e["cg_count"])]
        begins=[a for a,b,e in candidates]
        need(all(a<=b and int(e["cg_count"])==1 for a,b,e in candidates),ep)
        need(all(b<=c for (_,b,_),(c,_,_) in zip(candidates,candidates[1:])),ep)
        rows=[]
        used=set()
        for g in cg:
            j=bisect.bisect_right(begins,int(g["begin"]))-1
            need(j>=0 and j not in used,cp.name)
            lo,hi,e=candidates[j]
            need(lo<=int(g["begin"])<=int(g["view"])<=int(g["world"])<=int(g["end"])<=hi,(cp.name,g["ordinal"]))
            need(e["cg0_time"]==g["input_time"]==g["cg_time"] and e["cg0_stereo"]==g["stereo"],cp.name)
            need(int(e["swaps"])==1 and int(e["swap_enter"])>=hi,ep.name)
            q=start+int(e["swap_exit"])
            if swaps is not None:
                i=bisect.bisect_left(swaps,start+int(e["swap_enter"]))
                need(i<len(swaps) and swaps[i]<=q and (i+1==len(swaps) or swaps[i+1]>q),ep.name)
                q=swaps[i]
            used.add(j)
            rows.append(dict(ns=q*10**9//hz, frame=int(e["frame"]),cg=int(g["cg_time"]),
                cmd=int(e["cmd_time"]), cmdnum=int(e["cmd_number"]), cmdyaw=int(e["cmd_yaw"])*360/65536,
                ps_t=int(g["command_time"]), ps=vector(g,"origin_"), psyaw=float(g["angle_y"]),
                eye=vector(g,"view_"), yaw=math.degrees(math.atan2(float(g["axis01"]),float(g["axis00"]))),
                a=int(g["snap_time"]),b=int(g["next_time"]),fov=float(g["fov_x"])))
        need(len(used)==len(candidates),cp.name)
        sessions.append(rows)
        windows[int(cm["id"])]=dict(engine_frames=len(en),cg_fields=len(cg),paired=len(used),
            first_row=sample(rows[0]),last_row=sample(rows[-1]))
    need(sorted(windows)==list(range(1,len(sessions)+1)) and len(sessions) in expected_sessions,directory)
    return sessions,windows,("all-return QPC inside R241 swap" if swaps is not None else "R241 swap_exit QPC")


def make_retail(directory):
    cp=directory/"camera.csv.gz"
    receipt=json.loads((directory/"receipt.json").read_text())
    need(hashlib.sha256(cp.read_bytes()).hexdigest()==receipt["files"]["camera_compressed"],cp)
    rows=[]
    duplicates=0
    with gzip.open(cp,"rt") as h:
        for g in csv.DictReader(h):
            t=int(g["cg_ms"])
            need(t==int(g["refdef_ms"]),cp)
            if rows and t==rows[-1]["cg"]:
                duplicates+=1
                continue   # More than one observer key can sample the same published refdef.
            eye=[float(g[c]) for c in "xyz"]
            rows.append(dict(ns=(int(g["qpc_in_ns"])+int(g["qpc_out_ns"]))//2,cg=t,cmd=None,
                ps_t=int(g["command_ms"]), ps=vector(g,"ps_"),psyaw=float(g["ps_yaw"]),eye=eye,
                yaw=math.degrees(math.atan2(float(g["forward_y"]),float(g["forward_x"]))),
                a=int(g["snap0"]),b=int(g["snap1"]),fov=float(g["fov_x"])))
    return rows,duplicates


def sample(r):
    return dict(qpc_ns=r["ns"],cg_ms=r["cg"],snapshot_ms=[r["a"],r["b"]],ps_ms=r["ps_t"],
                latest_cmd_ms=r["cmd"],body=[rnd(v) for v in r["ps"]],eye=[rnd(v) for v in r["eye"]],
                view_yaw=rnd(r["yaw"]),body_yaw=rnd(r["psyaw"]),fov_x=rnd(r["fov"]))


def summary(rows):
    if len(rows)<2:
        return dict(samples=len(rows))
    motion=travel=signed_yaw=yaw_abs=0
    still=cmd_changed_still=same_cg=same_ps=same_cmd=0
    streak=max_streak=0
    timed=[]; rated=[]; angular=[]; sim=[]
    for a,b in zip(rows,rows[1:]):
        dt=(b["ns"]-a["ns"])/1e6
        need(dt>0, "clock order")
        timed.append(dt)
        dy=angles(a["yaw"],b["yaw"])
        angular.append(abs(dy))
        rated.append(abs(dy)*1000/dt)
        motion+=math.dist(a["eye"][:2],b["eye"][:2])
        travel+=math.dist(a["ps"][:2],b["ps"][:2])
        signed_yaw+=dy; yaw_abs+=abs(dy)
        same_cg+=a["cg"]==b["cg"]
        same_ps+=a["ps_t"]==b["ps_t"]
        same_cmd+=a["cmd"] is not None and a["cmd"]==b["cmd"]
        sim.append(b["cg"]-a["cg"])
        if abs(dy)<=.01:
            still+=1
            streak+=dt
            max_streak=max(streak,max_streak)
            if a["cmd"] is not None and abs(angles(a["cmdyaw"],b["cmdyaw"]))>.01:
                cmd_changed_still+=1
        else:
            streak=0
    first,last=rows[0],rows[-1]
    return dict(samples=len(rows), first=sample(first),last=sample(last),
        interval_ms=metrics(timed),observations_per_s=rnd(1000*len(timed)/sum(timed)),
        above_1000_over_30_ms=sum(v>1000/30 for v in timed),cg_delta_ms=metrics(sim),
        view_yaw_path_deg=rnd(yaw_abs),view_yaw_net_deg=rnd(signed_yaw),
        yaw_step_deg=metrics(angular),yaw_rate_abs_deg_s=metrics(rated),view_yaw_still=still,
        max_consecutive_yaw_still_ms=rnd(max_streak),
        cmd_yaw_changed_but_eye_still=cmd_changed_still if first["cmd"] is not None else None,
        eye_xy_path=rnd(motion),body_xy_path=rnd(travel),eye_xy_displacement=rnd(math.dist(first["eye"][:2],last["eye"][:2])),
        body_xy_displacement=rnd(math.dist(first["ps"][:2],last["ps"][:2])),
        same_cg_stamp=same_cg,same_ps_stamp=same_ps,same_latest_cmd_stamp=same_cmd if first["cmd"] is not None else None,
        cg_minus_ps_ms=metrics([r["cg"]-r["ps_t"] for r in rows]),
        cg_minus_latest_cmd_ms=metrics([r["cg"]-r["cmd"] for r in rows]) if first["cmd"] is not None else None)


def phase_rows(rows, markers, name, end):
    if name not in markers or (end and end not in markers):
        return []
    lo=markers[name]; hi=markers[end] if end else rows[-1]["ns"]+1
    return [r for r in rows if lo<=r["ns"]<hi]


def sections(rows,marks,names):
    result={}
    for name,end in names:
        records=phase_rows(rows,marks,name,end)
        if not records:
            continue
        phase=summary(records)
        if name in ("turn","walk_turn") and end in marks:
            # Markers delimit the driving routine; three unchanged final poses
            # can follow button release before its next setup call has returned.
            core=[r for r in records if marks[name]+100_000_000<=r["ns"]<marks[end]-100_000_000]
            stable=summary(core)
            phase["core_after_trimming_100ms_each_end"]={k:stable[k] for k in
                ("samples","view_yaw_still","cmd_yaw_changed_but_eye_still","max_consecutive_yaw_still_ms",
                 "yaw_rate_abs_deg_s","interval_ms")}
            phase["unchanged_yaw_interval_end_ms_before_next_marker"]=[
                rnd((marks[end]-b["ns"])/1e6) for a,b in zip(records,records[1:])
                if abs(angles(a["yaw"],b["yaw"]))<=.01]
        result[name]=phase
    return result


STEPS=(("still","turn"),("turn","walk"),("walk","walk_turn"),("walk_turn","ordinary_route"))
ACTORS=(("actors_view","actors_away"),("actors_away","course_resumed"))


def analyse(base):
    base=Path(base)
    result={}
    for dirname in ("retail-input","retail-course","b01-60","phase-60","prediction-60"):
        path=base/dirname
        if not (path/"receipt.json").is_file():
            continue
        marks={v[-1]:int(v[0]) for v in json.loads((path/"markers.json").read_text())}
        if dirname.startswith("retail"):
            rs,duplicates=make_retail(path)
            item=dict(wall_observable="midpoint of bracketed reads of changed refdef clock",
                repeated_consecutive_refdef_stamp_discarded=duplicates,
                first_valid=sample(rs[0]),first_one_second=summary([r for r in rs if r["ns"]<rs[0]["ns"]+10**9]),
                phases=sections(rs,marks,STEPS+ACTORS))
            if dirname=="retail-course" and "ladder_watch" in marks:
                item["phases"]["ladder_watch"]=summary([r for r in rs if marks["ladder_watch"]<=r["ns"]<marks["ladder_watch"]+10**10])
        else:
            groups,windows,kind=make_port(path)
            item=dict(wall_observable=kind,windows=windows,first_valid=sample(groups[0][0]),
                first_one_second=summary([r for r in groups[0] if r["ns"]<groups[0][0]["ns"]+10**9]),
                phases=sections(groups[1],marks,STEPS))
            if len(groups)>2:
                item["phases"].update(sections(groups[2],marks,ACTORS))
            if len(groups)>3 and "ladder_watch" in marks:
                t=marks["ladder_watch"]
                item["phases"]["ladder_watch"]=summary([r for r in groups[3] if t<=r["ns"]<t+10**10])
        result[dirname]=item
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base",type=Path,default=Path(__file__).resolve().parent)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    result=analyse(args.base)
    if args.output:
        args.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    else:
        ref=json.loads((args.base/"motion.json").read_text(encoding="utf-8"))
        need(json.dumps(result,sort_keys=True)==json.dumps(ref,sort_keys=True),"motion archive differs")
        print("Verified motion data for "+", ".join(result))
