"""Run the current local clock against the archived 20 Hz server and camera rows."""
from bisect import bisect_left
import gzip
import importlib.util
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from run_cod1_snapshot_command_order import function

TESTS = Path(__file__).resolve().parent
ROOT = TESTS.parents[1]
EVIDENCE = ROOT / "docs/optimization/evidence"

def replay_rows():
    folder = EVIDENCE / "native-client-runtime/clock"
    spec = importlib.util.spec_from_file_location("clock_rows", folder / "shadow_rows.py")
    trace = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(trace)
    witness = json.loads((folder / "shadow-rows.json").read_bytes())
    if trace.observe() != witness:
        raise ValueError("Archived source hashes or timings differ")
    _, _, _, scopes, *_ = trace.parse(gzip.decompress((trace.AUDIT / "phases/b01-v3-qpc.bin.gz").read_bytes()))
    spans = scopes["frame"]
    starts = [s[0] for s in spans]
    for engine in sorted((trace.AUDIT / "routes/b01-60").glob("*-engine.csv.gz")):
        camera = engine.with_name(engine.name.replace("-engine.", "-cgame."))
        info, frames = trace.join(engine, camera)
        residual = witness[str(info["id"])]["initial_residual_ms"]
        for frame, cg in frames:
            i = bisect_left(starts, info["start"] + int(frame["sv_enter"]))
            before, after = spans[i][2:4]
            elapsed = int(frame["frame_msec"])
            yield (info["id"], before, after, elapsed, residual, cg["snap_time"], cg["next_time"])
            residual += elapsed - (after - before)

def main():
    client = (ROOT / "src/client/cl_cgame.c").read_text(encoding="latin1")
    helpers = ["static int clLocalClockCommandFloor;",
               "static cod1ClockSnap_t clLocalClockProof;", "static uint64_t clLocalClockEpoch;"]
    for signature in ("int CL_LocalClockHost(", "void CL_LocalClockClear(",
                      "void CL_LocalClockParsed(", "static int CL_UseLocalClock(", "qboolean CL_GetUserCmd("):
        helpers.append(function(client, signature))
    with TemporaryDirectory(prefix="cod1-local-clock-") as tmp:
        directory = Path(tmp)
        (directory / "local_clock_client.inc").write_bytes("\n".join(helpers).encode("latin1"))
        rows = directory / "rows"
        rows.write_text("".join(" ".join(map(str,r)) + "\n" for r in replay_rows()), encoding="ascii")
        test = TESTS / "cod1_local_clock_test.c"
        if os.name == "nt":
            exe = directory / "clock.exe"
            args = ["cl", "/nologo", "/std:c11", "/O2", "/I"+tmp, str(test), "/Fe:"+str(exe)]
        else:
            exe = directory / "clock"
            args = [os.environ.get("CC", "cc"), "-std=c11", "-O2", "-I",tmp,str(test),"-o",str(exe)]
        subprocess.run(args, cwd=directory, check=True)
        subprocess.run([str(exe),str(rows)], cwd=directory, check=True)

if __name__ == "__main__":
    main()
