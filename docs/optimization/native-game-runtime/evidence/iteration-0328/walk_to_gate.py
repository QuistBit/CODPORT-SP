"""Run the bounded authored start-gate route using ordinary view and walk input."""
import argparse
from pathlib import Path
import re
import struct
import subprocess
import sys
import time
import zipfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("trial")
parser.add_argument("--main", type=Path, required=True, help="Local original Main resource directory")
args = parser.parse_args()
log = Path("build/native-campaign-runtime") / args.trial / "profile/main/console.log"
tools = Path(__file__).parent

for archive in sorted(args.main.glob("pak*.pk3"), reverse=True):
    with zipfile.ZipFile(archive) as source:
        if "maps/training.bsp" in source.namelist():
            bsp = source.read("maps/training.bsp")
            break
else:
    raise RuntimeError("The installed Training world is required for local waypoint lookup")
assert bsp[:8] == b"IBSP;\0\0\0"


def lump(index):
    size, offset = struct.unpack_from("<ii", bsp, 8 + 8 * index)
    return bsp[offset:offset + size]


models = lump(27)
world = []
for block in re.findall(rb"\{([^}]*)\}", lump(29)):
    info = dict(re.findall(rb'"([^"]+)"\s*"([^"]*)"', block))
    if info.get(b"targetname") not in (b"sign", b"obj2", b"start_gate"):
        continue
    origin = tuple(map(int, info[b"origin"].split()))
    model = int(info[b"model"][1:])
    bounds = struct.unpack_from("<6f", models, 48 * model)
    center = tuple(round(origin[axis] + (bounds[axis] + bounds[axis + 3]) / 2)
                   for axis in range(3))
    world.append((info[b"targetname"], model, origin, center))


def run(tool, *values):
    subprocess.run([sys.executable, "-B", str(tools / tool), args.trial, *map(str, values)],
                   timeout=200, check=True)


def aim(point, *, walk=False):
    if walk:
        run("aim_route.py", *point, "--flat", "--walk")
    else:
        run("aim_route.py", *point)


def log_tail():
    try:
        with log.open("rb") as stream:
            stream.seek(max(0, log.stat().st_size - 400_000))
            return stream.read()
    except FileNotFoundError:
        return b""


def active_objective(index):
    rows = list(re.finditer(rb"\[E0330 OBJ\] seq=\d+ index=" + str(index).encode() +
                           rb" state=(\d+) org=(-?\d+) (-?\d+) (-?\d+)", log_tail()))
    if not rows:
        raise RuntimeError(f"No snapshot for objective {index}")
    state, x, y, z = (int(value) for value in rows[-1].groups())
    return state, (x, y, z)


def sample():
    steps = log.parent / "e0330route"
    seq = max((int(path.stem[4:]) for path in steps.glob("step*.bin")), default=0) + 1
    run("send_route_step.py", seq, "P", 0)
    deadline = time.monotonic() + 40
    token = f"[E0330 OBJ] seq={seq} index=4".encode()
    while time.monotonic() < deadline:
        if token in log_tail():
            return
        time.sleep(0.35)
    raise RuntimeError("No current objective snapshot")


deadline = time.monotonic() + 420
while time.monotonic() < deadline:
    if b"[E0313 UI] pause=0 catcher=0" in log_tail():
        break
    time.sleep(0.6)
else:
    raise RuntimeError("No startup acknowledgement from the existing supervised UI")
sample()
time.sleep(5)
signs = {model: center for kind, model, _, center in world if kind == b"sign"}
for model in (57, 52, 51, 50, 53):
    aim(signs[model])
sample()
if active_objective(1)[0] != 3:
    raise RuntimeError("Five aimed sign brushes did not yet complete objective 1")
state, selected = active_objective(2)
if state != 4:
    raise RuntimeError("Objective 2 is not current")
point = next(center for kind, _, origin, center in world if kind == b"obj2" and origin == selected)
aim(point, walk=True)
sample()
if active_objective(2)[0] != 3:
    raise RuntimeError("The numbered objective did not transition on ordinary contact")
gate = next(center for kind, _, _, center in world if kind == b"start_gate")
aim(gate, walk=True)
sample()
if active_objective(3)[0] != 3:
    aim((gate[0] + 18, gate[1] + 30, gate[2]), walk=True)
    sample()
print(f"Final snapshot objective states: {[active_objective(i)[0] for i in range(1, 5)]}", flush=True)
