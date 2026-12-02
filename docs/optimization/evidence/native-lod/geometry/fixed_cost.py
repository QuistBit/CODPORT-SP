"""Disjoint numeric / publication scopes over fully contained fixed-view samples."""
import argparse
import csv
import gzip
from hashlib import sha256
import json
from pathlib import Path
from statistics import median

def analyse(src):
    def contents(name):
        path=src/name
        if path.is_file():
            return path.read_bytes()
        return gzip.decompress((src/(name+".gz")).read_bytes())
    clocks=contents("world.csv")
    marks=contents("world-markers.jsonl")
    groups={}
    events=[json.loads(line) for line in marks.decode().splitlines()]
    assert len(events)%2==0
    rows=[{k:int(v) for k,v in row.items()} for row in csv.DictReader(clocks.decode().splitlines())]
    for (begin,start),(end,stop) in zip(events[0::2],events[1::2]):
        name=start.removeprefix("start ")
        assert stop=="end "+name and begin<end
        cap,number,lod=name.split("/")
        group=[r for r in rows if r["begin"]*10**9>=begin*r["frequency"] and
               r["end"]*10**9<=end*r["frequency"]]
        assert group and all(r["count"]==r["admitted"]==r["submitted"]==int(number) for r in group)
        assert all(0<=r["skin"] and 0<=r["copy"] and r["skin"]+r["copy"]<=r["front"]<=r["end"]-r["begin"] for r in group)
        workkeys="surfaces vertices indexes influences lod0 lod1 lod2 lod3".split()
        unique={tuple(r[k] for k in workkeys) for r in group}
        assert len(unique)==1, name
        s,v,i,w,l0,l1,l2,l3=unique.pop()
        def metrics(k):
            a=sorted(r[k]*1e6/r["frequency"] for r in group)
            return dict(median=median(a),p95=a[int(.95*(len(a)-1)+.5)])
        groups[name]=dict(samples=len(group),requested=int(number),admitted=int(number),submitted=int(number),
                          surfaces=s,vertices=v,indexes=i,influences=w,parts=[l0,l1,l2,l3],
                          expanded_bytes=44*v+4*i,compact_bytes=32*v+2*i,
                          skin_us=metrics("skin"),handoff_us=metrics("copy"))
    return dict(world_sha256=sha256(clocks).hexdigest(),markers_sha256=sha256(marks).hexdigest(),
                inputs=len(rows),accepted=sum(x["samples"] for x in groups.values()),groups=groups)

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("src",type=Path)
    ap.add_argument("out",type=Path)
    args=ap.parse_args()
    args.out.write_text(json.dumps(analyse(args.src),indent=2)+"\n")
