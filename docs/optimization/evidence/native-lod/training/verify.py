"""Recompute fixed-camera geometry and complete Training distributions using only the archived observations."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import statistics
import struct
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "native-client-runtime/training"))
from analyse import HEADER, RECORD, gzjson, gzrows, run as full_receipt, telemetry
from silent_frames import decode

def json_file(path):
    return json.loads(path.read_bytes())

def stats(values):
    values = sorted(values)
    n = len(values)
    if not n:
        return {"n": 0}
    def quantile(q):
        return round(values[math.ceil(q*n)-1], 5)
    return {"n": n, "mean": round(statistics.fmean(values), 5),
            "p50": quantile(.5), "p95": quantile(.95), "p99": quantile(.99),
            "p999": quantile(.999), "max": round(values[-1], 5)}

def frame_stats(swaps, lo, hi, hz):
    times = [v for v in swaps if lo <= v <= hi]
    intervals = sorted((y-x)*1000/hz for x,y in zip(times, times[1:]))
    out = stats(intervals)
    for tag, fraction in (("low_1pct_fps", .01), ("low_01pct_fps", .001)):
        if intervals:
            out[tag] = round(1000/statistics.fmean(intervals[-math.ceil(fraction*len(intervals)):]), 4)
    if intervals:
        out["fps"] = round(1000/statistics.fmean(intervals), 4)
        out["gt25_33_50_100_ms"] = [sum(v>x for v in intervals) for x in (25,100/3,50,100)]
    return out

def sources(folder):
    manifest=json_file(folder/"receipt.json")
    for name,expected in manifest["archive_sha256"].items():
        assert hashlib.sha256((folder/name).read_bytes()).hexdigest()==expected, name
    raw=gzip.decompress((folder/"timestamps.bin.gz").read_bytes())
    version,n,capacity,stride,hz=HEADER.unpack_from(raw)
    assert version==3 and n<capacity and stride==RECORD.size and len(raw)==HEADER.size+n*stride
    swaps=sorted(t for t,_,tag,_ in RECORD.iter_unpack(raw[HEADER.size:]) if tag==1)
    return manifest,hz,swaps

def trace_rows(folder,hz):
    scopes={"engine": [], "cgame": []}
    for path in sorted(folder.glob("trace-*.csv.gz")):
        with gzip.open(path,"rt") as f:
            metadata=dict(field.split("=",1) for field in next(f).strip().lstrip("#").split(",") if "=" in field)
            assert int(metadata["frequency"])==hz and metadata["overflow"]=="0" and metadata["invalid"]=="0"
            name=path.name.split("-")[-1].split(".")[0]
            for row in csv.DictReader(line for line in f if not line.startswith("#")):
                if name=="engine" and int(row["partial"]): continue
                scopes[name].append((int(metadata["start"])+int(row["begin"]),{
                    k:int(v)*1000/hz for k,v in row.items() if k.endswith("_self")
                }))
    return scopes

def fixed(folder):
    inputs,hz,swaps=sources(folder)
    scopes=trace_rows(folder,hz)
    with gzip.open(folder/"world.csv.gz","rt") as f:
        rows=[{k:int(v) for k,v in row.items()} for row in csv.DictReader(f)]
    assert rows and all(r["frequency"]==hz for r in rows)
    with gzip.open(folder/"world-markers.jsonl.gz","rt") as f:
        windows={name:round(ns*hz/1e9) for ns,name in map(json.loads,f)}
    results={}
    names={"front":"actor_front_inclusive","submit":"pose_submit_inclusive",
           "skin":"C1AA14_capture_inclusive","copy":"post_capture_arena_copy","lighting":"setup_lighting"}
    for marker,a in windows.items():
        if not marker.startswith("start "): continue
        tag=marker[6:]; b=windows["end "+tag]; expected=int(tag.split("/")[1])
        group=[r for r in rows if a<=r["begin"] and r["end"]<=b]
        assert group and all(r["count"]==r["admitted"]==r["submitted"]==expected for r in group),(tag,len(group), {(r["count"],r["admitted"],r["submitted"]) for r in group})
        counts=["surfaces","vertices","indexes","influences","lod0","lod1","lod2","lod3"]
        geometry={k:group[0][k] for k in counts}
        assert all(all(r[k]==geometry[k] for k in counts) for r in group),tag
        d={"qpc":[a,b],"geometry":geometry,"WGL":frame_stats(swaps,a,b,hz),
           "world_front_ms":stats([(r["end"]-r["begin"])*1000/hz for r in group])}
        d["actor_ms"]={j:stats([r[k]*1000/hz for r in group]) for k,j in names.items()}
        for kind,series in scopes.items():
            entries=[r for t,r in series if a<=t<=b]
            if entries:
                d[kind+"_self_ms"]={k:stats([r[k] for r in entries]) for k in entries[0]}
        results[tag]=d
    required={f"{c}/{n}/{lod}" for c in (60,90,120,0) for n in (0,1,2,4,7) for lod in (0,1)}
    assert required <= results.keys()
    return results

def full(folder):
    inputs,hz,swaps=sources(folder)
    mode=int(folder.name=="full-on")
    read=inputs["readback"]["r_cod1ActorLod"]
    assert read and all(f'"r_cod1ActorLod" is:"{mode}^7"' in t for _,t in read)
    data=full_receipt(folder)
    return {"M1":frame_stats(swaps,*data["to_M1"]["qpc"],hz),
            "victory":frame_stats(swaps,*data["to_victory_ui"]["bounds_qpc"],hz),
            "full_route":data}

def reverse(folder):
    inputs,hz,swaps=sources(folder)
    mode=int(folder.name=="reverse-on")
    read=inputs["readback"]["r_cod1ActorLod"]
    assert read and all(f'"r_cod1ActorLod" is:"{mode}^7"' in t for _,t in read)
    raw=gzip.decompress((folder/"timestamps.bin.gz").read_bytes())
    data=decode(raw,include_cadence=True)
    a,b=data["qpc"]
    windows=telemetry(round(a*1e9/hz),round(b*1e9/hz),gzrows(folder,"thread-times"),
                      gzjson(folder,"gpu"),gzjson(folder,"memory"),gzjson(folder,"cpu"))
    assert set(pid for _,active in gzjson(folder,"pid-observer") for pid in active)=={gzjson(folder,"gpu")["pid"]}
    return {"M1":frame_stats(swaps,a,b,hz),"active_server":data,"windows":windows}

def single_actor(folder):
    receipt=json_file(folder/"receipt.json")
    assert hashlib.sha256((folder/"rows.csv.gz").read_bytes()).hexdigest()==receipt["selected_archive_sha256"]
    with gzip.open(folder/"rows.csv.gz","rt") as f:
        rows=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)]
    result={}
    for dist in (0,400,900,1300):
        selected=[r for r in rows if r["distance"]==dist]
        assert selected and all(r["admitted"]==r["submitted"]==r["count"]==1 and not r["compactActors"] for r in selected)
        fields=("surfaces","vertices","influences","indexes","lod0","lod1","lod2")
        geo={k:selected[0][k] for k in fields}
        assert all(all(r[k]==geo[k] for k in geo) for r in selected)
        result[str(dist)]={"geometry":geo,"actor_ms":{k:stats([r[k]*1000/r["frequency"] for r in selected]) for k in ("submit","front","skin","copy","lighting")}}
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["fixed","full-on","full-off","reverse-on","reverse-off","single-actor"])
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args(); folder=HERE/args.case
    if args.case=="fixed": result=fixed(folder)
    elif args.case=="single-actor": result=single_actor(folder)
    elif args.case.startswith("reverse-"): result=reverse(folder)
    else: result=full(folder)
    dest=folder/"result.json"
    if args.write: dest.write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    else: assert json_file(dest)==result
    print(args.case,"verified")

if __name__=="__main__":main()
