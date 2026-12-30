"""X01 diagnostic edit list. Read a frozen candidate, never write its files."""
import hashlib
import json
from pathlib import Path
import sys

BASE = "48eed5f143f75f3d133927f5203aab8f1ff4c0123339892f3cbc4b850a31ce95"
LOCO = "src/game/gsc_host/g_cod1_actor_locomotion_resources.inc"
CLOCK = "src/game/gsc_host/g_cod1_actor_map_clock.inc"
LOCO_SHA = "7a0bcc2894057fae8c56d9a61cac903ad1719188f336c1bc55c2258f3ab17f4a"
CLOCK_SHA = "59dc6896244bdc2248902b3f680dac40f85248e179339c3f754745ff1ae5c312"
OBSERVED_SHA = "3a697499c57a7de99956565d6e86258e2eaa27bc2e5182a8fc5e3631cbf543ae"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def sub(src, before, after):
    if src.count(before) != 1:
        raise ValueError(f"X01 ambiguous or missing anchor {before!r}")
    return src.replace(before, after)


def patch(loco, clock):
    if sha(loco) != LOCO_SHA or sha(clock) not in (CLOCK_SHA, OBSERVED_SHA):
        raise ValueError("X01 requires the E0638 files or the E0639 diagnostic pair")
    capture = Path(__file__).with_name("capture.inc").read_text(encoding="utf-8").rstrip()
    a, b = loco.decode(), clock.decode()
    target = "static int ActorXAnimFrameAdvance(const C1GARecord*r,C1FaceFrame*f,float dt,c1XAnimTxn_t *tx){"
    u = sub(a, target, capture + "\n" + target)
    site = " if(ok)ok=ActorLocomotionDecodeFrame(r,f,step);"
    u = sub(u, site, site + "\n if(ok&&x01.armed)X01Capture(tx,dt,step);")
    site = "    o->operation=C1MC_STEP_CALL;"
    v = sub(b, site, site + """
    X01Arm(q->now,q->generation,owner.slot,owner.epoch,owner.generation,
           q->expected.lease.serial,q->expected.identity,
           cod1MapTrees.projection[i].queued.selection?cod1MapTrees.projection[i].queued.ordinal:0);""")
    # Discard any failed proposal. Preparation and skipped rows issue no X01 output.
    site = "    cod1MapActorCall=&operation;"
    v = sub(v, site, "    x01.ready=x01.armed=0;\n" + site)
    site = "    cod1MapActorCall=NULL;"
    v = sub(v, site, site + "\n    x01.armed=0;")
    site = "    *out=result;"
    v = sub(v, site, site + "\n    if(x01.ready)X01Publish();")
    return {"new": [], "edits": {LOCO: [[a, u]], CLOCK: [[b, v]]}}


def plan(candidate):
    return patch((candidate / LOCO).read_bytes(), (candidate / CLOCK).read_bytes())


def emit(candidate, out):
    edits = plan(candidate)
    out.mkdir(parents=True, exist_ok=False)
    (out / "edits.json").write_bytes((json.dumps(edits, sort_keys=True, indent=1) + "\n").encode())
    hashes = {k: [sha(v.encode()) for v in rows[0]] for k, rows in edits["edits"].items()}
    (out / "hashes.json").write_bytes((json.dumps(hashes, indent=2) + "\n").encode())
    return hashes


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("python -B observe.py <candidate-src> <new directory under build/worker>")
    work = Path("build/worker").resolve()
    target = Path(sys.argv[2]).resolve()
    if work not in target.parents:
        raise SystemExit("Use a new subdirectory of build/worker")
    print(json.dumps(emit(Path(sys.argv[1]), target), indent=2))
