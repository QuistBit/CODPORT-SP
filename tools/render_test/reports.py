"""Aggregate immutable shot evidence and separate, explicit visual reviews."""
from collections import Counter, defaultdict
import argparse
import gzip
import json
from pathlib import Path
import re
import sys

from catalog import CATALOG, STATES, lines, read_catalog
from evidence import digest, measure
import static_pages
import bsp_pages


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def within(root, key):
    f = (root/key).resolve()
    if not f.is_relative_to(root.resolve()):
        raise ValueError(f"path outside run folder {key}")
    return f


def observations(root):
    """Only use indexed attempts. Never borrow labels or entity IDs from another run."""
    root = Path(root)
    spec = load(root/"run.json")
    if spec["schema"] != "render_test_run_v1":
        raise ValueError("unrecognized run")
    for item in CATALOG:
        if digest((root/"catalog"/item).read_bytes()) != spec["port"]["files"]["main/"+item]:
            raise ValueError(f"catalog changed at {item}")
    used = set()
    for key, directory in load(root/"index.json").items():
        folder = within(root, directory)
        meta = load(folder/"evidence.json")
        if (meta["key"] != key or meta["schema"] != "render_test_evidence_v1" or
                not re.fullmatch(r"[0-9]+x[0-9]+/[0-9]+", key)):
            raise ValueError(f"unmatched run {key}")
        size, chunk = key.split("/")
        plan = (folder/"main/render_test.plan").read_bytes()
        if (spec["chunks"][int(chunk)] != digest(plan) or
                spec["resolutions"].count(list(map(int, size.split("x")))) != 1):
            raise ValueError(f"capture plan or display mode changed at {key}")
        sources = spec.get("settings", {}).get("bsp_maps")
        source = sources[int(chunk)] if sources is not None else None
        if not bsp_pages.current(folder/"main", source, meta):
            raise ValueError(f"installed map binding changed at {key}")
        maps = spec.get("settings", {}).get("static_maps")
        expected = maps[int(chunk)] if maps is not None else None
        if (meta.get("static_map") != expected or
                not static_pages.current(folder/"main", expected, meta.get("static_archive"))):
            raise ValueError(f"private range map changed at {key}")
        if meta.get("console_sha256") and (digest((folder/"main/console.log").read_bytes())
                                            != meta["console_sha256"]):
            raise ValueError(f"log changed at {key}")
        for sample in meta["shots"]:
            path = within(folder/"main", sample["path"])
            if digest(path.read_bytes()) != sample["image"]["sha256"]:
                raise ValueError(f"capture changed at {path}")
            for case in sample["cases"]:
                label = sample["shot"]["label"]
                code = f"{size}/{label}/{case['case']}"
                if code in used:
                    raise ValueError(f"duplicate observation {code}")
                used.add(code)
                observation = dict(code=code, run=key, file=path.relative_to(root.resolve()).as_posix(),
                                   sha256=sample["image"]["sha256"], camera=sample["camera"],
                                   parameters=sample["shot"], batch_complete=meta["complete"], **case)
                if "comparison" in sample:
                    observation["comparison"] = sample["comparison"]
                yield observation


def write_report(path, data):
    tmp = path.with_suffix(path.suffix+".new")
    tmp.write_bytes(data)
    tmp.replace(path)


def summarize(root):
    root = Path(root)
    cases = read_catalog(root/"catalog")
    reviews = {}
    if (root/"reviews.jsonl").exists():
        for raw in (root/"reviews.jsonl").read_text(encoding="utf-8").splitlines():
            row = json.loads(raw)
            reviews[row["code"], row["sha256"]] = row
    entries = defaultdict(list)
    flags, totals, routes, changes = Counter(), Counter(), Counter(), Counter()
    seen = 0
    results = []
    for row in observations(root):
        seen += 1
        review = reviews.get((row["code"], row["sha256"]))
        if review and review["status"] in STATES:
            validate_review(root, row, review)
            row.update(status=review["status"], review=review)
        flags.update(row["flags"])
        totals[row["outcome"]] += 1
        route = row.get("client") or {}
        routes[route.get("route", row.get("route", "unobserved"))] += 1
        if row.get("comparison"):
            changes[row["comparison"]["difference"]] += 1
        entries[row["case"]].append((row["code"], row["status"]))
        results.append(row)
    write_report(root/"observations.jsonl.gz", gzip.compress(b"".join(lines(results)), mtime=0))
    zones, classes = {}, {}
    def registry():
        for case in cases.values():
            rec = case.initial()
            trials = entries.get(case.key, [])
            if trials:
                rec["observations"] = [t[0] for t in trials]
                labels = {t[1] for t in trials}
                # A strong positive requires every recorded view to be reviewed.
                if labels == {"VERIFIED"}:
                    rec["status"] = "VERIFIED"
                elif labels <= {"VERIFIED", "PASS"}:
                    rec["status"] = "PASS"
                elif "BROKEN" in labels:
                    rec["status"] = "BROKEN"
                elif labels == {"MISSING"}:
                    rec["status"] = "MISSING"
                elif labels != {"NOT_TESTED"}:
                    rec["status"] = "PARTIAL"
            for table, category in ((zones, case.zone), (classes, case.kind)):
                counts = table.setdefault(category, Counter())
                counts[rec["status"]] += 1
                if trials:
                    counts["observed"] += 1
            yield rec
    archive = gzip.compress(b"".join(lines(registry())), mtime=0)
    write_report(root/"results.jsonl.gz", archive)
    batches = {}
    for key, name in load(root/"index.json").items():
        evt = load(within(root, name)/"evidence.json")
        batches[key] = dict(complete=evt["complete"], shots=len(evt["shots"]),
                            errors=evt["errors"], warnings=evt.get("warnings", []))
    spec = load(root/"run.json")
    planned = len(spec["chunks"]) * len(spec["resolutions"])
    summary = dict(schema="render_test_summary_v1", cases=len(cases), observed=seen,
                   batches=batches, planned_batches=planned, flags=flags, outcomes=totals,
                   routes=routes, zones=zones, kinds=classes, comparisons=changes)
    write_report(root/"summary.json", (json.dumps(summary, sort_keys=True, indent=2)+"\n").encode())
    print(seen, "observations,", sum(v["complete"] for v in batches.values()), "of",
          planned, "batches captured.", dict(flags.most_common(10)))
    return summary


def validate_review(root, row, review):
    status = review["status"]
    if status not in STATES or not review.get("reason", "").strip() or not review.get("by", "").strip():
        raise ValueError("state a reviewer and the visual evidence or defect")
    if row["sha256"] != review["sha256"] or row["code"] != review["code"]:
        raise ValueError("review was recorded for a different frame")
    if status in ("PASS", "VERIFIED"):
        if row.get("route") == "misc_model":
            raise ValueError("the world path records LOD0 only, keep this case partial")
        if (row["outcome"] == "unavailable" or not row["batch_complete"]
                or "unobserved" in row["flags"]):
            raise ValueError("an absent subject or incomplete batch cannot pass")
        frame = measure(within(root, row["file"]))
        if frame.get("flat"):
            raise ValueError("uniform frame cannot pass")
    if status == "VERIFIED":
        ref = review.get("original", {})
        fp = Path(ref.get("path", ".")).resolve()
        if not ref.get("conditions", "").strip() or not fp.is_file() or fp.is_relative_to(root.resolve()):
            raise ValueError("provide a separate original frame and describe comparable conditions")
        if fp.samefile(within(root, row["file"])):
            raise ValueError("the port capture cannot be its own reference")
        original = measure(fp)
        if (original["sha256"] != ref.get("sha256") or original.get("flat") or
                (original["width"], original["height"]) != (frame["width"], frame["height"])):
            raise ValueError("original missing, changed, uniform or at a different resolution")


def record_review(root, code, status, reason, reviewer, original=None, conditions=None):
    rows = (x for x in observations(root) if x["code"] == code)
    row = next(rows, None)
    if row is None:
        raise ValueError("unknown observation code")
    review = dict(code=code, status=status, sha256=row["sha256"], reason=reason, by=reviewer)
    if original:
        ref = Path(original).resolve()
        review["original"] = dict(path=str(ref), conditions=conditions or "", **measure(ref))
    validate_review(root, row, review)
    with (root/"reviews.jsonl").open("ab") as out:
        out.writelines(lines([review]))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--review", help="observation code from observations.jsonl.gz")
    p.add_argument("--status", choices=STATES)
    p.add_argument("--reason")
    p.add_argument("--by")
    p.add_argument("--original", type=Path)
    p.add_argument("--conditions")
    p.add_argument("--list", action="store_true", help="print observations and relative screenshot paths")
    args = p.parse_args()
    try:
        if args.review:
            if not (args.status and args.reason and args.by):
                p.error("--review requires --status, --reason and --by")
            record_review(args.out, args.review, args.status, args.reason, args.by,
                          args.original, args.conditions)
        if args.list:
            for obs in observations(args.out):
                print(obs["code"], obs.get("name", "-"), obs["file"], *obs["flags"])
        summarize(args.out)
    except (OSError, ValueError, KeyError) as error:
        sys.exit(str(error))
