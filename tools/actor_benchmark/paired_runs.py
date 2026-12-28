#!/usr/bin/env python3
"""Measure two Actor builds in a fixed order, or validate an existing series."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys

import bench
from compare import compare
from report import require


# Each letter represents one complete matrix. The second half reverses
# the first half's assignment of builds to positions in the sequence.
DEFAULT = "ABBAABBABAABBAAB"
COMMON = ("platform", "cpu", "schema", "archives", "settings", "source", "files")


def validate_order(order):
    require(order and set(order) == {"A", "B"} and order.count("A") == order.count("B"),
            "use equal nonzero numbers of A and B matrices")


def merge(group):
    result = copy.deepcopy(group[0])
    result["trials"] = {}
    labels = set(group[0]["trials"])
    for index, matrix in enumerate(group):
        require(not matrix.get("retry") and matrix["unchanged"] is True, "retry or changed matrix")
        require(matrix["files"] and all(matrix[k] == result[k] for k in COMMON),
                f"build or environment changed in repeat {index}")
        require(set(matrix["trials"]) == labels, f"case set changed in repeat {index}")
        for key, trial in matrix["trials"].items():
            require(trial["status"] == "MEASURED" and trial["repeat"] == 0 and
                    key == f"{trial['case']}-{trial['count']:02d}-00",
                    f"{key} must have one measured observation per matrix")
            merged = dict(trial, repeat=index)
            result["trials"][f"{key[:-2]}{index:02d}"] = merged
    return result


def summarize(order, paths, *, executors=False):
    validate_order(order)
    require(len(order) == len(paths), "one input per letter required")
    groups = {"A": [], "B": []}
    history = []
    identities = set()
    for side, path in zip(order, paths):
        # Reject the same file presented twice via a second name or hard link.
        stat = path.stat()
        identity = (stat.st_dev, stat.st_ino) if stat.st_ino else path.resolve()
        require(identity not in identities, "repeated input file")
        identities.add(identity)
        data = path.read_bytes()
        groups[side].append(json.loads(data))
        history.append(dict(side=side, sha256=hashlib.sha256(data).hexdigest(),
                            repeat=len(groups[side])-1))
    a, b = merge(groups["A"]), merge(groups["B"])
    result = compare(a, b, compare_vm=executors)
    return dict(schema="actor-paired-runs-v1", order=order, matrices=history,
                builds={k: dict(source=v["source"], files=v["files"], settings=v["settings"])
                        for k, v in (("A", a), ("B", b))},
                cpu=a["cpu"], platform=a["platform"], comparison=result)


def plan(args, common):
    validate_order(args.order)
    root = args.out.resolve()
    game = args.game.resolve()
    require(not root.exists(), "choose a fresh series directory")
    variants = {"A": args.a, "B": args.b}
    prepared = []
    for i, letter in enumerate(args.order):
        folder = root / f"{i:02d}-{letter}"
        binary, source = variants[letter]
        port = Path(binary).resolve()
        require(not root.is_relative_to(port) and not root.is_relative_to(game), "use a separate output")
        opts = bench.options(["--port", str(port), "--game", str(game), "--source", source,
                              "--out", str(folder), "--fail-fast", *common])
        require((opts.port, opts.source, opts.game, opts.out) == (port, source, game, folder) and
                opts.repeat == 1 and not opts.retry, "a matrix must use the assigned build and fresh output")
        prepared.append(opts)
    return prepared


def run(args, common):
    prepared = plan(args, common)
    args.out.mkdir(parents=True)
    with (args.out / "order.json").open("x", encoding="utf-8") as file:
        json.dump({"order": args.order, "sources": [args.a[1], args.b[1]]}, file)
        file.write("\n")
    for item in prepared:
        print(item.out.name, item.source, flush=True)
        require(bench.run(item) == 0, f"stopped at {item.out.name}")
    return summarize(args.order, [item.out / "matrix.json" for item in prepared])


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    actions = parser.add_subparsers(dest="action", required=True)
    measure = actions.add_parser("measure", help="pass shared bench.py options after --")
    measure.add_argument("--a", nargs=2, metavar=("BIN", "SOURCE"), required=True)
    measure.add_argument("--b", nargs=2, metavar=("BIN", "SOURCE"), required=True)
    measure.add_argument("--game", type=Path, required=True)
    read = actions.add_parser("read", help="matrix.json files in actual launch order")
    read.add_argument("matrices", nargs="+", type=Path)
    read.add_argument("--compare-vm", action="store_true")
    for sub in (measure, read):
        sub.add_argument("--order", default=DEFAULT)
        sub.add_argument("--out", type=Path, required=True)
    options = sys.argv[1:]
    common = []
    if "--" in options:
        pos = options.index("--")
        options, common = options[:pos], options[pos+1:]
    args = parser.parse_args(options)
    try:
        if args.action == "measure":
            data = run(args, common)
            output = args.out / "series.json"
        else:
            require(not common, "no bench.py options when reading a series")
            data = summarize(args.order, args.matrices, executors=args.compare_vm)
            output = args.out
        body = json.dumps(data, indent=2, allow_nan=False)
        with output.open("x", encoding="utf-8") as file:
            file.write(body + "\n")
        result = data["comparison"]
        print(result["verdict"], result["regressions"], result["warnings"])
        return int(result["verdict"] != "WITHIN_GATE")
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    sys.exit(main())
