"""Verify retained original-resource build dependencies before publication.

A central passed report alone does not establish retained compiler provenance.
This read-only check links each resource EXE to its emitted sourceDependencies
JSON and hashes every compiler input. It never reads commercial resource bytes.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from native_game_resource_suites import RESOURCE_SUITES, ROOT


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify(report_path):
    report = json.loads(report_path.read_text(encoding="utf-8-sig"))
    records = []
    for binary in report["binaries"]:
        if binary["suite"] not in RESOURCE_SUITES:
            continue
        executable = Path(binary["path"])
        if sha(executable) != binary["sha256"]:
            raise ValueError(f"Retained binary hash mismatch: {executable}")
        compiles = [step for step in report["steps"]
                    if step["suite"] == binary["suite"] and step["phase"] == "compile"]
        if len(compiles) != 1 or compiles[0]["exit_code"]:
            raise ValueError("Exactly one successful resource compile receipt is required")
        command = compiles[0]["command"]
        if command.count("/sourceDependencies") != 1:
            raise ValueError("Resource compile must emit sourceDependencies")
        manifest = Path(command[command.index("/sourceDependencies") + 1])
        data = json.loads(manifest.read_text(encoding="utf-8-sig"))["Data"]
        expected_source = ROOT / binary["sources"][0]["path"]
        if Path(data["Source"]).resolve() != expected_source.resolve():
            raise ValueError("Dependency source does not match the binary C source")
        if sha(expected_source) != binary["sources"][0]["sha256"]:
            raise ValueError("Retained C source hash mismatch")
        includes = data["Includes"]
        if not isinstance(includes, list) or not includes or not all(isinstance(p, str) for p in includes):
            raise ValueError("Missing or malformed compiler include list")
        inputs = [{"path": name, "sha256": sha(Path(name))} for name in (data["Source"], *includes)]
        records.append({"suite": binary["suite"], "binary_sha256": binary["sha256"],
                        "dependency_manifest": str(manifest), "dependency_manifest_sha256": sha(manifest),
                        "compiler_inputs": inputs})
    if not records:
        raise ValueError("Report contains no compiled original-resource suites")
    return {"status": "passed", "scope": "compiler provenance only; functional acceptance is separate",
            "source_report_status": report["status"],
            "report": str(report_path), "report_sha256": sha(report_path),
            "verifier_sha256": sha(Path(__file__)), "resource_builds": records}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    options = parser.parse_args()
    try:
        result = verify(options.report.resolve())
    except Exception as error:
        print(f"FAILED {type(error).__name__}: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
