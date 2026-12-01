"""Replay archived B01 clock crossings and two controlled startup sequences."""
from bisect import bisect_left
import gzip
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parents[1]
ROOT = EVIDENCE.parents[2]
BASE = "e54c9d0a797ec34cc055c499f41e7161e65ebb23"


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def source(path):
    return subprocess.check_output(
        ["git", "-C", str(ROOT), "show", f"{BASE}:{path}"]
    ).decode("latin1")


def only(pattern, text):
    matches = list(re.finditer(pattern, text, re.M | re.S))
    if len(matches) != 1:
        raise ValueError(f"Expected one source block matching {pattern!r}")
    return matches[0].group()


def crossing_rows():
    clock = EVIDENCE / "native-client-runtime/clock"
    shadow = load_module("shadow_replay", clock / "shadow_rows.py")
    expected = json.loads((clock / "shadow-rows.json").read_bytes())
    # The existing verifier checks the compressed V3 and all eight decompressed CSV digests.
    if shadow.observe() != expected:
        raise ValueError("Source traces disagree with the committed B01 clock receipt")
    audit = EVIDENCE / "client-audit"
    _, hz, _, scopes, *_ = shadow.parse(gzip.decompress((audit / "phases/b01-v3-qpc.bin.gz").read_bytes()))
    server = scopes["frame"]
    begins = [entry[0] for entry in server]
    rows = []
    seen = forward = 0
    for engine in sorted((audit / "routes/b01-60").glob("*-engine.csv.gz")):
        camera = engine.with_name(engine.name.replace("-engine.", "-cgame."))
        meta, pairs = shadow.join(engine, camera)
        recorded = expected[str(meta["id"])]
        if meta["frequency"] != hz or len(pairs) != recorded["usable_server_rows"]:
            raise ValueError(f"Missing clock samples in {engine.name}")
        residual = recorded["initial_residual_ms"]
        for frame, cg in pairs:
            enter = meta["start"] + int(frame["sv_enter"])
            leave = meta["start"] + int(frame["sv_exit"])
            i = bisect_left(begins, enter)
            if i == len(server) or server[i][1] > leave or (i + 1 < len(server) and begins[i + 1] <= leave):
                raise ValueError(f"Ambiguous SV interval in frame {frame['frame']}")
            before, after = server[i][2:4]
            residual += int(frame["frame_msec"]) - (after - before)
            if not 0 <= residual < 50:
                raise ValueError(f"Invalid residual in frame {frame['frame']}")
            local = after + residual - 50
            a, b = int(cg["snap_time"]), int(cg["next_time"])
            seen += 1
            if a < b:
                forward += 1
                if local >= b:
                    rows.append([meta["id"], frame["frame"], a, b, frame["cg0_time"], local])
        if residual != recorded["last_residual_ms"]:
            raise ValueError(f"Incorrect final residual for {engine.name}")
    if (seen, forward, len(rows), sum(row[-1] == row[3] for row in rows)) != (2329, 2322, 77, 47):
        raise ValueError("Changed recorded crossing counts")
    print(f"B01: {seen} retained camera samples, {forward} forward pairs, {len(rows)} crossings", flush=True)
    return rows


def bootstrap_source(function):
    snapshot = source("src/server/sv_snapshot.c")
    signed_time = only(
        r"// send over the current server time[^\n]*\n\s*// its view[^\n]*\n\s*MSG_WriteLong\( msg, svs.time \);",
        snapshot,
    )
    blocks = [
        function(source("src/game/g_main.c"), "static int G_OpenFrame("),
        function(snapshot, "qboolean SV_SendClientMessagesForPublish("),
        function(source("src/client/cl_cgame.c"), "void CL_FirstSnapshot("),
        f"static void write_actual_header(void) {{ void *msg = NULL;\n{signed_time}\n}}",
    ]
    for filename, label in (("sv_init.c", "map"), ("sv_ccmds.c", "restart")):
        text = source("src/server/" + filename)
        settle = only(r"// run a few frames to allow everything to settle\s+for \( i = 0 ; i < 3 ; i\+\+ \) \{[^}]+\}", text)
        last = only(
            r"// run another frame to allow things to look at all the players\s+"
            r"VM_Call\( gvm, GAME_RUN_FRAME, svs.time \);\s+(?:SV_BotFrame\( svs.time \);\s+)?svs.time \+= 100;",
            text,
        )
        blocks.append(f"static void {label}_settle(void) {{ int i;\n{settle}\n{last}\n}}")
    return "\n\n".join(blocks)


def run():
    rows = crossing_rows()
    function = load_module("command_fixture", ROOT / "tools/tests/run_cod1_snapshot_command_order.py").function
    cg = source("src/cgame/cg_snapshot.c")
    commands = source("src/cgame/cg_servercmds.c")
    functions = [function(commands, "void CG_ExecuteNewServerCommands(")]
    for name in ("static void CG_TransitionSnapshot(", "static qboolean CG_SetNextSnap(", "void CG_ProcessSnapshots("):
        functions.append(function(cg, name))
    inputs = {
        "bootstrap_actual.inc": bootstrap_source(function),
        "cod1_snapshot_command_order_test.c": source("tools/tests/cod1_snapshot_command_order_test.c"),
        "cg_cod1_mission_transition.inc": source("src/cgame/cg_cod1_mission_transition.inc"),
        "snapshot_command_order.inc": "\n\n".join(functions),
        "pairs": "".join(" ".join(map(str, row)) + "\n" for row in rows),
    }
    with TemporaryDirectory(prefix="local-clock-proof-") as tmp:
        work = Path(tmp)
        for filename, content in inputs.items():
            (work / filename).write_bytes(content.encode("latin1"))
        for name, arguments in (("clock_bootstrap_test", []), ("clock_boundary_test", ["pairs"])):
            test = str(HERE / (name + ".c"))
            if os.name == "nt":
                exe = work / (name + ".exe")
                command = ["cl", "/nologo", "/O2", "/std:c11", "/I" + tmp, test, "/Fe:" + str(exe)]
            else:
                exe = work / name
                command = [os.environ.get("CC", "cc"), "-std=c11", "-O2", "-I", tmp, test, "-o", str(exe)]
            subprocess.run(command, cwd=work, check=True)
            subprocess.run([str(exe), *arguments], cwd=work, check=True)


if __name__ == "__main__":
    run()
