"""Check compact/expanded fixed-view inputs and recompute the paired distributions."""
import argparse
import csv
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"training"))
from verify import HEADER, RECORD, frame_stats, stats

def content(folder,name):
    path=folder/name
    return path.read_bytes() if path.is_file() else gzip.decompress((folder/(name+".gz")).read_bytes())

def analyse(folder):
    raw={name:content(folder,name) for name in ("world.csv","world-markers.jsonl","timestamps.bin")}
    qpc=raw["timestamps.bin"];version,n,capacity,stride,hz=HEADER.unpack_from(qpc)
    used=HEADER.size+n*stride
    assert version==3 and 0<n<capacity and stride==RECORD.size
    assert len(qpc) in (used,HEADER.size+capacity*stride) and not any(qpc[used:])
    swaps=sorted(t for t,_,tag,_ in RECORD.iter_unpack(qpc[HEADER.size:used]) if tag==1)
    assert all(a<b for a,b in zip(swaps,swaps[1:]))
    rows=[{k:int(v) for k,v in row.items()} for row in csv.DictReader(raw["world.csv"].decode().splitlines())]
    markers=[json.loads(line) for line in raw["world-markers.jsonl"].splitlines()]
    assert len(markers)%2==0 and all(r["frequency"]==hz for r in rows)
    cells={}
    for (a,start),(b,finish) in zip(markers[::2],markers[1::2]):
        assert start.startswith("start ") and finish=="end "+start[6:] and a<b
        key=start[6:]
        cap,actors,compact,order=map(int,key.split("/"))
        assert cap in (0,60) and actors in (0,7) and compact in (0,1) and order in (0,1) and key not in cells
        lo=(a*hz+10**9-1)//10**9;hi=(b*hz)//10**9
        sub=[r for r in rows if r["begin"]>=lo and r["end"]<=hi]
        assert sub and all(r["submitted"]==r["admitted"]==r["count"]==actors and
                           r["compactActors"]==actors*compact for r in sub),key
        assert all(0<=r["skin"] and 0<=r["copy"] and r["skin"]+r["copy"]<=r["front"]<=r["end"]-r["begin"] for r in sub)
        keys=["surfaces","vertices","indexes","influences","lod0","lod1","lod2","lod3"]
        geom={k:sub[0][k] for k in keys}
        assert all(all(r[k]==geom[k] for k in keys) for r in sub)
        wgl=frame_stats(swaps,lo,hi,hz)
        assert wgl["n"]>=10
        fields={k:stats([r[k]*1000/hz for r in sub]) for k in ("submit","front","skin","copy","lighting")}
        fields["world_front"]=stats([(r["end"]-r["begin"])*1000/hz for r in sub])
        cells[key]=dict(samples=len(sub),observed_compact_actors=actors*compact,
                        qpc=[lo,hi],geometry=geom,frontend_ms=fields,wgl=wgl)
    paired={}
    for k,old in cells.items():
        cap,actors,compact,order=map(int,k.split("/"))
        if compact:continue
        new=cells[f"{cap}/{actors}/1/{order}"]
        assert old["geometry"]==new["geometry"]
        paired[f"{cap}/{actors}/{order}"]={
            "geometry":old["geometry"],"median_delta_ms":{name:round(new["frontend_ms"][name]["p50"]-v["p50"],5) for name,v in old["frontend_ms"].items()},
            "wgl_delta_fps":round(new["wgl"]["fps"]-old["wgl"]["fps"],4),
            "wgl_delta_p95_ms":round(new["wgl"]["p95"]-old["wgl"]["p95"],5)}
    for cap in (0,60):
        for count in (0,7):
            assert f"{cap}/{count}/0" in paired
        assert f"{cap}/7/1" in paired
    return dict(sha256={k:sha256(v).hexdigest() for k,v in raw.items()},hz=hz,
                input_rows=len(rows),accepted_rows=sum(b["samples"] for b in cells.values()),cells=cells,paired=paired)

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input",type=Path)
    ap.add_argument("--write",type=Path)
    args=ap.parse_args()
    data=analyse(args.input)
    if args.write:args.write.write_text(json.dumps(data,indent=2)+"\n",encoding="utf8")
    else:
        receipt=json.loads((args.input/"receipt.json").read_bytes())
        canonical_patch=(HERE/"compact-render.patch").read_bytes().replace(b"\r\n",b"\n")
        assert receipt["patch_sha256"]==sha256(canonical_patch).hexdigest()
        for name,digest in receipt["archive_sha256"].items():
            assert digest==sha256((args.input/name).read_bytes()).hexdigest(),name
        assert json.loads((args.input/"result.json").read_bytes())==data
        print("fixed-view windows, submitted geometry and SwapBuffers distributions verified")
