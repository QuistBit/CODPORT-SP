"""Build and check the unmodified production exact-byte comparison header.

The generic functional child starts with cold dispatcher FP-state preservation before
any feature query, then tests the real dispatcher, direct SSE and available AVX2.
Use --ltcg for x86 whole-program optimization and isolated, fixed-size
receipt comparisons with and without frame-pointer omission.
No assets, GAME substitutes, feature-cache overrides or timing mode are used.
The non-vector compile fallback is outside this MSVC x86 SSE2 build. A direct
SSE kernel test on an AVX2 host does not claim non-AVX hardware dispatch.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile

from run_native_game_runtime import measure, windows_api, require_x86, git_output, git_bytes

ROOT = Path(__file__).resolve().parents[2]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_command(directory, asan=False, ltcg=False):
    directory = Path(directory).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    compiler = Path(shutil.which("cl") or "cl")
    command = [str(compiler), "/nologo", "/std:c11", "/O2", "/Ob2", "/Oy-", "/arch:SSE2", "/MT",
               "/fp:precise", "/D_CRT_SECURE_NO_WARNINGS", str(ROOT / "tools/tests/exact_bytes_test.c"),
               "/Fo:" + str(directory) + "\\", "/sourceDependencies", str(directory / "exact-bytes-includes.json"),
               "/Fe:" + str(directory / "exact-bytes.exe")]
    if ltcg:
        if asan:
            raise ValueError("ASan and LTCG are separate builds")
        command[1:1] = ["/GL", "/Gy"]
        command.extend(["/link", "/LTCG", "/incremental:no"])
    if asan:
        command = ["/Od" if flag == "/O2" else flag for flag in command]
        command[1:1] = ["/fsanitize=address", "/Zi"]
    sources = [ROOT / "src/qcommon/cod1_exact_bytes_r242.h", ROOT / "tools/tests/exact_bytes_test.c", Path(__file__)]
    manifest = {"schema": 1, "asan": bool(asan), "ltcg": bool(ltcg), "scope": __doc__, "command": command,
                "compiler": {"path": str(compiler), "sha256": sha256(compiler)},
                "source_head": git_output("rev-parse", "HEAD"), "source_tree": git_output("rev-parse", "HEAD:src"),
                "target_arch": os.environ.get("VSCMD_ARG_TGT_ARCH"),
                "tracked_diff_sha256": hashlib.sha256(git_bytes("diff", "--binary", "HEAD", "--", "src", "tools/tests")).hexdigest(),
                "sources": [{"path": str(path.relative_to(ROOT)), "sha256": sha256(path)} for path in sources]}
    with (directory / "exact-bytes-source-manifest.json").open("x", encoding="utf-8") as destination:
        json.dump(manifest, destination, indent=2)
    return command


def validate_output(text):
    lines = text.splitlines()
    receipts = [line.removeprefix("EXACT_BYTES_RESULT ") for line in lines if line.startswith("EXACT_BYTES_RESULT ")]
    if len(receipts) != 1 or lines.count("PASS exact bytes") != 1:
        raise ValueError("Missing or duplicate exact-byte result/PASS marker")
    result = json.loads(receipts[0])
    expected = {"schema", "passed", "comparisons", "dispatcher_calls", "sse_calls", "avx_calls", "feature_cases",
                "guard_cases", "fp_cases", "lengths_tested", "actual_lengths", "alignment_pairs", "vector_path",
                "has_avx2", "cold_dispatch_first", "guard_pages", "fp_preserved", "seed"}
    if not isinstance(result, dict) or set(result) != expected:
        raise ValueError("Unexpected exact-byte schema")
    for key in ("passed", "has_avx2", "cold_dispatch_first", "guard_pages", "fp_preserved"):
        if type(result[key]) is not bool:
            raise ValueError("Expected bool: " + key)
    for key in expected - {"passed", "has_avx2", "cold_dispatch_first", "guard_pages", "fp_preserved", "actual_lengths"}:
        if type(result[key]) is not int or result[key] < 0:
            raise ValueError("Expected nonnegative integer: " + key)
    if type(result["actual_lengths"]) is not list or any(type(n) is not int for n in result["actual_lengths"]):
        raise ValueError("Expected exact integer lengths")
    if not all(result[key] for key in ("passed", "cold_dispatch_first", "guard_pages", "fp_preserved")):
        raise ValueError("A required exact-byte check failed")
    if (result["schema"] != 1 or result["lengths_tested"] != 1026 or result["actual_lengths"] != [13376, 3128, 14536, 19300]
            or result["alignment_pairs"] != 1024 or result["vector_path"] != 1 or result["seed"] != 0x5e17c0d1):
        raise ValueError("Wrong exact-byte fixture identity")
    if result["feature_cases"] != 1152 or result["guard_cases"] != 244 or result["fp_cases"] != (25 if result["has_avx2"] else 17):
        raise ValueError("Wrong focused-case counts")
    if (result["comparisons"] != result["dispatcher_calls"] + result["sse_calls"] + result["avx_calls"]
            or result["dispatcher_calls"] != 1111585 or result["sse_calls"] != 1111584
            or result["avx_calls"] != (1111584 if result["has_avx2"] else 0)):
        raise ValueError("Backend execution accounting mismatch")
    return result


def fixed_records(directory, report, api, build_only):
    """Keep the one-size compilation independent of the generic dispatcher."""
    source = ROOT / "tools/tests/exact_bytes_record_test.c"
    header = ROOT / "src/qcommon/cod1_exact_bytes_r242.h"
    report["records"] = []
    for label, frame in (("retain", "/Oy-"), ("omit", "/Oy")):
        d = directory / label
        d.mkdir()
        exe = d / "record.exe"
        deps = d / "record-includes.json"
        command = [shutil.which("cl"), "/nologo", "/std:c11", "/O2", "/Ob2", frame, "/MT", "/Gy",
                   "/fp:precise", "/W3", "/GL", "/arch:SSE2", str(source), "/Fo:" + str(d) + "\\",
                   "/sourceDependencies", str(deps), "/Fe:" + str(exe), "/link", "/OPT:REF", "/incremental:no"]
        item = {"frame": frame, "source_sha256": sha256(source), "header_sha256": sha256(header), "command": command}
        report["records"].append(item)
        compiled = measure(command, d, "compile", api)
        report["steps"].append(compiled)
        if compiled["exit_code"]:
            raise RuntimeError(f"Fixed-size compile failed for {frame}")
        require_x86(exe)
        data = json.loads(deps.read_text(encoding="utf-8-sig"))["Data"]
        if Path(data["Source"]).resolve() != source or header not in {Path(p).resolve() for p in data["Includes"]}:
            raise RuntimeError(f"Wrong fixed-size source or header for {frame}")
        item.update(binary_sha256=sha256(exe), dependencies_sha256=sha256(deps))
        if not build_only:
            executed = measure([str(exe)], d, "functional", api)
            report["steps"].append(executed)
            avx = int(report["result"]["has_avx2"])
            marker = f"PASS record 128 pairs 19300 bytes align 4 AVX2 {avx}"
            if (executed["exit_code"] or Path(executed["stderr"]).read_bytes()
                    or Path(executed["stdout"]).read_text(encoding="ascii").splitlines() != [marker]):
                raise RuntimeError(f"Fixed-size exact-byte mismatch for {frame}")
            item.update(comparisons=256, has_avx2=bool(avx))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-dir", type=Path)
    parser.add_argument("--build-only", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--asan", action="store_true")
    mode.add_argument("--ltcg", action="store_true", help="include both fixed-size x86 compiler configurations")
    args = parser.parse_args()
    if os.name != "nt" or os.environ.get("VSCMD_ARG_TGT_ARCH", "").lower() != "x86" or not shutil.which("cl"):
        parser.error("use an MSVC x86 developer environment on Windows")
    if args.build_only and not args.build_dir:
        parser.error("--build-only requires --build-dir")
    with tempfile.TemporaryDirectory(prefix="exact-bytes-build-") as temporary:
        directory = (args.build_dir or Path(temporary)).resolve()
        if directory.exists() and (not directory.is_dir() or any(directory.iterdir())):
            parser.error("--build-dir must be new or empty; existing files are kept")
        if directory == ROOT or directory in ROOT.parents or directory.is_relative_to(ROOT / "src") or directory.is_relative_to(ROOT / ".git"):
            parser.error("choose a build directory outside production sources and Git metadata")
        directory.mkdir(parents=True, exist_ok=True)
        report = {"schema": 1, "status": "running", "steps": []}
        try:
            api = windows_api()
            compiled = measure(build_command(directory, args.asan, args.ltcg), directory, "compile", api)
            report["steps"].append(compiled)
            if compiled["exit_code"]:
                raise RuntimeError("Compilation failed; see retained compiler logs")
            exe = directory / "exact-bytes.exe"
            require_x86(exe)
            report["binary_sha256"] = sha256(exe)
            dependencies = directory / "exact-bytes-includes.json"
            parsed = json.loads(dependencies.read_text(encoding="utf-8-sig"))
            header = (ROOT / "src/qcommon/cod1_exact_bytes_r242.h").resolve()
            if Path(parsed["Data"]["Source"]).resolve() != (ROOT / "tools/tests/exact_bytes_test.c").resolve():
                raise RuntimeError("Wrong compiler dependency source")
            if not any(Path(path).resolve() == header for path in parsed["Data"]["Includes"]):
                raise RuntimeError("Actual production header absent from compiler dependencies")
            report["dependencies_sha256"] = sha256(dependencies)
            if not args.build_only:
                executed = measure([str(exe)], directory, "functional", api)
                report["steps"].append(executed)
                if executed["exit_code"] or Path(executed["stderr"]).read_bytes():
                    raise RuntimeError("Exact-byte child failed; see retained logs")
                report["result"] = validate_output(Path(executed["stdout"]).read_text(encoding="utf-8"))
            if args.ltcg:
                fixed_records(directory, report, api, args.build_only)
            report["status"] = "passed"
        except BaseException as error:
            report.update(status="failed", error=f"{type(error).__name__}: {error}")
            raise
        finally:
            (directory / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"PASS {directory / 'report.json'}")


if __name__ == "__main__":
    main()
