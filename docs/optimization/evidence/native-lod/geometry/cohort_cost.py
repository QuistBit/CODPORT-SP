"""Independent analysis of previously written fixed-view observer CSVs."""
import argparse
import csv
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from statistics import median


def pct(values,f):
    a=sorted(values)
    return a[min(len(a)-1,int((len(a)-1)*f+.5))]


def analyse(files):
    groups=defaultdict(list)
    inputs={}
    for file in files:
        inputs[str(file)] = sha256(file.read_bytes()).hexdigest()
        with file.open(encoding="utf-8-sig",newline="") as stream:
            for row in csv.DictReader(stream):
                # Each scene starts with reuse of the same immutable refdef+poses.
                # Keep missing/dropped actor submissions visible as separate strata.
                r={k:int(v) for k,v in row.items()}
                assert r["frequency"]>0 and r["end"]>=r["begin"] and r["skin"]>=0 and r["copy"]>=0
                assert r["skin"]+r["copy"]<=r["end"]-r["begin"]
                group=(r["count"],r["admitted"],r["submitted"],r["surfaces"],r["vertices"],r["indexes"],r["influences"])
                groups[group].append(tuple(r[k]/r["frequency"]*1e6 for k in ("skin","copy")))
    res=[]
    for group,vals in sorted(groups.items()):
        n,accepted,submitted,surfaces,v,i,w=group
        skin=[a for a,b in vals];handoff=[b for a,b in vals]
        res.append(dict(requested=n,admitted=accepted,submitted=submitted,surfaces=surfaces,vertices=v,indexes=i,
            influences=w,samples=len(vals),submitted_compact_payload_bytes=32*v+2*i,submitted_expanded_payload_bytes=44*v+4*i,
            numerical_capture_us_median=median(skin),numerical_capture_us_p95=pct(skin,.95),
            expanded_handoff_us_median=median(handoff),expanded_handoff_us_p95=pct(handoff,.95),
            both_us_median=median(a+b for a,b in vals)))
    return dict(csv_sha256=inputs,groups=res)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv",nargs="+",type=Path)
    args=ap.parse_args()
    print(json.dumps(analyse(args.csv),indent=2))
