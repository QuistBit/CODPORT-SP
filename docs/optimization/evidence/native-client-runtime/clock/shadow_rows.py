"""Reconstruct the normal 20 Hz local client clock from archived V3 and R241 rows."""
import argparse
from bisect import bisect_left
from collections import Counter
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parents[1]
AUDIT = EVIDENCE/"client-audit"
sys.path.insert(0,str(EVIDENCE.parents[2]/"tools/tests/actor_owner_observer"))
from client_frame_trace import join, read_capture
from slice_intervals import parse


def need(ok, detail):
    if not ok:
        raise ValueError(str(detail))


def infer(frames):
    # unknown is the residual just BEFORE the first included ordinary SV call.
    candidates = [(r,r) for r in range(50)]
    unique_at = None
    for frame,old,new,elapsed in frames:
        need(new>=old and (new-old)%50==0 and elapsed>0, frame)
        candidates=[(initial,r+elapsed-(new-old)) for initial,r in candidates
                    if 0<=r+elapsed-(new-old)<50]
        need(candidates, f"no normal 20Hz clock explains frame {frame}")
        if len(candidates)==1 and unique_at is None:
            unique_at=frame
    need(len(candidates)==1,"ambiguous residual for this capture")
    return candidates[0][0],unique_at


def summary(values):
    s=sorted(values)
    return {"min":s[0],"median":s[math.ceil(len(s)*.5)-1],"p95":s[math.ceil(len(s)*.95)-1],"max":s[-1]}


def observe():
    packed=(AUDIT/"phases/b01-v3-qpc.bin.gz").read_bytes()
    need(hashlib.sha256(packed).hexdigest()=="45f48a69d4bfb2e814b3ed7ac2379c8ef96d0672592a05466c7b26b77c46d680","B01 V3")
    _,hz,_,scopes,*_=parse(gzip.decompress(packed))
    server=scopes["frame"]; begins=[row[0] for row in server]
    folder=AUDIT/"routes/b01-60"
    receipt=json.loads((folder/"receipt.json").read_bytes())
    result={}
    for engine in sorted(folder.glob("*-engine.csv.gz")):
        cgame=engine.with_name(engine.name.replace("-engine.","-cgame."))
        for f in (engine,cgame):
            need(hashlib.sha256(gzip.decompress(f.read_bytes())).hexdigest()==receipt["files"][f.stem],f)
        info,rows=read_capture(engine)
        _,paired=join(engine,cgame)
        draws={int(frame["frame"]):cg for frame,cg in paired}
        need(info["frequency"]==hz, engine)
        chain=[]; engine_by_frame={}
        for e in rows:
            if int(e["partial"]) or not int(e["cg_count"]):
                continue
            f=int(e["frame"]); old_new_start=info["start"]+int(e["sv_enter"])
            stop=info["start"]+int(e["sv_exit"])
            i=bisect_left(begins,old_new_start)
            need(i<len(server) and server[i][1]<=stop and (i+1==len(server) or begins[i+1]>stop),f)
            old,new=server[i][2:4]
            need(not chain or (chain[-1][0]+1==f and chain[-1][2]==old),f)
            chain.append((f,old,new,int(e["frame_msec"])))
            engine_by_frame[f]=e
        residual,unique=infer(chain)
        initial=residual
        current_diff=[]; cmd_diff=[]; classes=Counter(); previous_shadow=None
        observed=[]
        for f,old,new,d in chain:
            residual+=d-(new-old)
            shadow=new+residual-50
            cg=draws.get(f)
            if cg is not None:
                frame=engine_by_frame[f]
                actual=int(frame["cg0_time"])
                a,b=int(cg["snap_time"]),int(cg["next_time"])
                if b<=a:
                    k="no_forward_B"
                else:
                    if shadow<a:
                        k="before_retained_A"
                    elif shadow<b:
                        k="inside_retained_AB"
                    elif shadow==b:
                        k="equal_retained_B"
                    else:
                        k="past_retained_B"
                classes[k]+=1
                current_diff.append(actual-shadow)
                if previous_shadow is not None:
                    cmd_diff.append(int(frame["cmd_time"])-previous_shadow)
                if not observed:
                    observed.append(dict(frame=f,published_ms=new,residual_ms=residual,shadow_ms=shadow,
                                         cg_input_ms=actual,cg_after_snapshots_ms=int(cg["cg_time"]),
                                         retained_AB_ms=[a,b]))
            previous_shadow=shadow
        need(len(current_diff)==len(paired),engine)
        result[str(info["id"])]=dict(usable_server_rows=len(chain),matched_camera_rows=len(paired),
                    frame_range=[chain[0][0],chain[-1][0]],initial_residual_ms=initial,
                    last_residual_ms=residual,uniquely_determined_by_frame=unique,
                    cg_input_minus_shadow_ms=summary(current_diff),
                    cmd_minus_previous_shadow_ms=summary(cmd_diff),shadow_relative_to_observed_snapshots=dict(classes),
                    first_pair=observed[0])
    need(len(result)==4,"B01 capture count")
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",action="store_true")
    args=parser.parse_args()
    actual=observe()
    out=HERE/"shadow-rows.json"
    if args.record:
        out.write_text(json.dumps(actual,indent=2)+"\n",encoding="utf8",newline="\n")
    else:
        need(actual==json.loads(out.read_bytes()),"B01 shadow clock replay differs")
    for key,value in actual.items():
        print(key,value["initial_residual_ms"],value["matched_camera_rows"],value["cg_input_minus_shadow_ms"])
