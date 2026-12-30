"""Use the certified A46 reader on whole files. Never infer outcome from changed bytes alone."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile

ARCHIVE = "a4cefb995b44a785e8808632b042530643287335ac47aa84173b256a61a0b4bc"
if not __debug__:
    raise RuntimeError("assertions required")


def summarize(report):
    x = report["A46"]
    assert report["valid_input"] and report["A40"]["complete_emission"]
    assert x["epoch"] == report["epoch"] and x["interval"] == report["interval"]
    lanes = {}
    total = 0
    for name,row in x["groups"].items():
        lane, owner, verdict = name.split("/")
        key = lane+"/"+verdict
        r = lanes.setdefault(key, {})
        for k,v in row.items():
            r[k] = r.get(k, 0) + v
        total += row["input_bytes"]+row["output_bytes"]
    assert total == x["transferred"]
    for key,r in lanes.items():
        r["copied"] = r["input_bytes"]+r["output_bytes"]
        r["started_without_three_successes"] = r["transactions"]-r["no_calls"]-r["all_three"]
        r["outer_failed_after_three"] = r["all_three"] if key.endswith("/fail") else 0
        assert r["calls"]-r["inner_ok"] == r["invalid"]+r["allocation_failures"]+r["goal_failed"]
    return dict(interval=x["interval"], variant=x["variant"], bytes=total, lanes=lanes,
                aim_observed=any(k.startswith("aim/") and r["calls"] for k,r in lanes.items()),
                profile_request_span_match=report["A40"]["game_requests_and_span_match"])


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive",type=Path)
    parser.add_argument("destination",type=Path)
    parser.add_argument("logs",nargs="+",type=Path)
    args = parser.parse_args()
    assert len(args.logs) in (1,2) and digest(args.archive) == ARCHIVE
    folder = args.destination
    folder.mkdir(parents=True)
    records, summaries = [], []
    for i,p in enumerate(args.logs):
        h = digest(p)
        proc = subprocess.run([sys.executable,"-I","-B",str(args.archive),str(p)], capture_output=True)
        assert not proc.returncode and not proc.stderr and digest(p) == h
        d = json.loads(proc.stdout)
        z = summarize(d)
        assert z["interval"] == h
        if len(args.logs) == 2:
            assert z["variant"] == i
        (folder/("candidate.json" if z["variant"] else "baseline.json")).write_bytes(proc.stdout)
        summaries.append(z)
        records.append(d["A46"])
    output = dict(runs=summaries)
    if len(records) == 2:
        assert digest(args.archive) == ARCHIVE
        with zipfile.ZipFile(args.archive) as z:
            code = z.read("verify46.py")
        namespace = {"__name__":"verify46"}
        exec(compile(code, "verify46.py", "exec"), namespace)
        output["comparison"] = namespace["compare"](*records)
        a,b = summaries
        output["difference_by_lane"] = {k:v["copied"]-b["lanes"][k]["copied"] for k,v in a["lanes"].items()}
        assert sum(output["difference_by_lane"].values()) == output["comparison"]["logical_difference"]
    (folder/"summary.json").write_text(json.dumps(output,indent=2,sort_keys=True)+"\n",encoding="ascii")
    print(json.dumps(output,sort_keys=True))


if __name__ == "__main__":
    main()
