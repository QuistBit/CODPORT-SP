"""A45. Apply only to the pinned header. Optional E0658 accepted A38basis report."""
from pathlib import Path
import hashlib
import json
import sys

INPUT = "094a2435a5a533f3489d769303173e0108b613cca2063d18329ce628e057b900"
INTERVAL = "ec034e1a61122e9484d5705d50a433be30b97460e34bc9fdfa1e2d4404b6974b"


def patch(data):
    if hashlib.sha256(data).hexdigest() != INPUT:
        raise ValueError("unapproved SetWeight source")
    for old, new in [
        ("c1atl14Node_t*stage;", "c1atl14Node_t*scratch,*stage=n;"),
        ("stage=(c1atl14Node_t*)malloc(count*sizeof(*stage));if(!stage)return 0;memcpy(stage,n,count*sizeof(*stage));",
         "scratch=(c1atl14Node_t*)malloc(count*sizeof(*scratch));if(!scratch)return 0;memcpy(scratch,n+target,sizeof(*scratch));"),
        ("C1ATL14_SetGoal(&stage[target]", "C1ATL14_SetGoal(scratch"),
        ("sync=target;targetParent=d[target].parent;",
         "/* No fallible calls or callbacks below. Keep the original allocation and admission. */\r\n"
         " memcpy(n+target,scratch,sizeof(*scratch));\r\n sync=target;targetParent=d[target].parent;"),
        ("memcpy(n,stage,count*sizeof(*n));ok=1;", "ok=1;"),
        ("done:free(stage);return ok;", "done:free(scratch);return ok;"),
    ]:
        if data.count(old.encode()) != 1:
            raise ValueError(old)
        data = data.replace(old.encode(), new.encode())
    return data


def volume(report):
    game = report["measurements"]["game"]
    keys = {"141", "220", "221", "222", "223", "224", "225"}
    if (report["interval_sha256"] != INTERVAL or not report["accepted"]
            or not report["A32_accepted"] or game["outside"] or set(game["owners"]) != keys):
        raise ValueError("expected complete E0658 A38 analysis")
    rows = []
    for window in game["windows"]:
        if set(window["owners"]) != keys:
            raise ValueError("owner coverage")
        rows.extend(window["owners"].values())
    if any(len(r) != 32 or not all(type(v) is int and v >= 0 for v in r) for r in rows):
        raise ValueError("owner counters")
    update, weight, done, logical, requested = (sum(r[i] for r in rows) for i in (15, 16, 20, 23, 29))
    if (update, weight, done, logical, requested) != (28, 1339, 9924, 1239316556, 9924):
        raise ValueError("unexpected totals")
    lo = sum(max(0, r[16]-r[15]) for r in rows)
    # MapInitialProne success requires update and weightsChanged in the same row.
    return dict(outer_requests=requested, outer_done=done, outer_bytes_unchanged=logical,
                update=update, weight=weight, prone_weight_batches=[lo, weight],
                inner_bytes_avoided=[v*3*2*(2078-1)*32 for v in (lo, weight)])


if __name__ == "__main__":
    src, dst, *args = map(Path, sys.argv[1:])
    b = patch(src.read_bytes())
    if args:
        (report,) = args
        print(json.dumps(volume(json.loads(report.read_bytes()))))
    with dst.open("xb") as f:
        f.write(b)
    print(hashlib.sha256(b).hexdigest())
