"""Compare retained production group-provider replays in alternating A/B pairs.

Build the same fixture in control/candidate MSVC x86 --timing configurations.
Measurements cover each whole process over synthetic decoded resources.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import sys

from benchmark_actor_eye_query import METRICS, positive_integer, summarize
from run_native_game_runtime import (ROOT, git_bytes, git_output, measure,
                                     require_x86, sha256, windows_api)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--control", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--warm-iterations", type=positive_integer, default=1000000)
    parser.add_argument("--cold-iterations", type=positive_integer, default=8000)
    parser.add_argument("--rounds", type=positive_integer, default=8)
    options = parser.parse_args()
    if os.name != "nt":
        parser.error("Windows process accounting is required")
    binaries = {name: getattr(options, name).resolve(strict=True) for name in ("control", "candidate")}
    for binary in binaries.values():
        require_x86(binary)
    destination = options.output_dir.resolve()
    if destination == ROOT or destination in ROOT.parents or destination.is_relative_to(ROOT / "src") or destination.is_relative_to(ROOT / ".git"):
        parser.error("choose an output directory outside production sources and Git metadata")
    if destination.exists() and (not destination.is_dir() or any(destination.iterdir())):
        parser.error("--output-dir must be new or empty; existing files are kept")
    counts = {mode: getattr(options, mode + "_iterations") for mode in ("warm", "cold")}
    routes = [f"{provider}/{mode}" for provider in ("unmounted", "dismount", "mounted") for mode in counts]
    report = {"status": "running", "mode": "paired",
              "started_utc": datetime.now(timezone.utc).isoformat(),
              "source_parent": git_output("rev-parse", "HEAD"),
              "source_status": git_output("status", "--porcelain"),
              "tracked_source_diff_sha256": hashlib.sha256(git_bytes("diff", "--binary", "HEAD", "--", "src", "tools/tests")).hexdigest(),
              "binaries": {name: {"path": str(path), "sha256": sha256(path)} for name, path in binaries.items()},
              "drivers": [{"path": str(path.relative_to(ROOT)), "sha256": sha256(path)} for path in
                          (Path(__file__), ROOT / "tools/tests/benchmark_actor_eye_query.py",
                           ROOT / "tools/tests/run_native_game_runtime.py")],
              "environment": {"os": platform.platform(), "cpu": platform.processor(),
                              "logical_cpu_count": os.cpu_count(), "python": sys.version},
              "rounds": options.rounds, "iterations": counts, "routes": routes,
              "runs": [], "pairs": [],
              "limitations": ["Synthetic decoded resources, no original PK3 or outer provider ownership chain.",
                              "Direct-process CPU/wall include fixture initialization and validation.",
                              "CPU counters have finite resolution; VPS scheduling affects wall time.",
                              "Cold MG input phase invalidates cache even where its synthetic clip is static.",
                              "This component comparison does not measure a complete GAME tick."]}
    destination.mkdir(parents=True, exist_ok=True)
    try:
        api = windows_api()
        for route in routes:
            provider, mode = route.split("/")
            for index in range(1, options.rounds + 1):
                order = ["control", "candidate"] if index % 2 else ["candidate", "control"]
                samples = {}
                for variant in order:
                    label = f"{provider}-{mode}-{index:02d}-{variant}"
                    command = [str(binaries[variant]), "benchmark", str(counts[mode]), provider, mode]
                    run = measure(command, destination, label, api)
                    run.update(route=route, provider=provider, workload=mode, round=index,
                               variant=variant, order=order, queries=counts[mode])
                    report["runs"].append(run)
                    samples[variant] = run
                    if run["exit_code"]:
                        raise RuntimeError(f"{label} failed; see {run['stderr']}")
                    lines = Path(run["stdout"]).read_text(encoding="utf-8").splitlines()
                    receipts = [json.loads(line.removeprefix("BONE_BENCHMARK ")) for line in lines
                                if line.startswith("BONE_BENCHMARK ")]
                    if len(receipts) != 1:
                        raise RuntimeError(f"Missing or ambiguous benchmark receipt: {label}")
                    receipt = receipts[0]
                    if (receipt.get("iterations") != counts[mode] or
                            receipt.get("provider") != {"unmounted": 3, "dismount": 4, "mounted": 5}[provider] or
                            receipt.get("mode") != {"warm": 0, "cold": 1}[mode] or
                            not isinstance(receipt.get("checksum"), int)):
                        raise RuntimeError(f"Unexpected benchmark workload: {label}")
                    run["receipt"] = receipt
                control, candidate = samples["control"], samples["candidate"]
                if control["receipt"]["checksum"] != candidate["receipt"]["checksum"]:
                    raise RuntimeError(f"Translation checksum differs: {route} round {index}")
                delta = {key: candidate[key] - control[key] for key in METRICS}
                percent = 100 * delta["cpu_seconds"] / control["cpu_seconds"] if control["cpu_seconds"] else None
                report["pairs"].append({"route": route, "round": index, "order": order,
                                        "candidate_minus_control": delta, "cpu_percent_change": percent})
        report["status"] = "passed"
    except (Exception, KeyboardInterrupt) as error:
        report["status"] = "failed"
        report["error"] = f"{type(error).__name__}: {error}"
        print(report["error"], file=sys.stderr)
    finally:
        report["finished_utc"] = datetime.now(timezone.utc).isoformat()
        report["summary"] = summarize(report)
        with (destination / "report.json").open("x", encoding="utf-8") as output:
            json.dump(report, output, indent=2)
            output.write("\n")
        print(report["status"].upper(), destination / "report.json", flush=True)
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
