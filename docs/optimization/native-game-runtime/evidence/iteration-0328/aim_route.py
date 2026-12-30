"""Drive one closed-loop aim using snapshot readback and the owned button actuator."""
import argparse
from pathlib import Path
import math
import re
import subprocess
import sys
import time

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("trial")
parser.add_argument("x", type=float)
parser.add_argument("y", type=float)
parser.add_argument("z", type=float)
parser.add_argument("--height", type=float, default=36)
parser.add_argument("--flat", action="store_true")
parser.add_argument("--walk", action="store_true")
args = parser.parse_args()
profile = Path("build/native-campaign-runtime") / args.trial / "profile/main"
log = profile / "console.log"
sender = Path(__file__).with_name("send_route_step.py")
seq = max((int(p.stem[4:]) for p in (profile / "e0330route").glob("step*.bin")), default=0)
sample_re = re.compile(rb"\[E0330 ROUTE\] sample seq=(\d+) time=\d+ snap=\d+ cmd=\d+ xyz=([-0-9. ]+) eye=([-0-9. ]+) pitch=([-0-9.]+) yaw=([-0-9.]+)")


def step(action, milliseconds):
    global seq
    seq += 1
    subprocess.run([sys.executable, "-B", str(sender), args.trial, str(seq), action, str(milliseconds)], check=True)


def sample():
    step("P", 0)
    deadline = time.monotonic() + 120
    while time.monotonic() < deadline:
        try:
            with log.open("rb") as stream:
                stream.seek(max(0, log.stat().st_size - 250_000))
                data = stream.read()
        except FileNotFoundError:
            time.sleep(0.35)
            continue
        for row in reversed(list(sample_re.finditer(data))):
            if int(row[1]) == seq:
                x, y, z = [float(v) for v in row[2].split()]
                return x, y, z, float(row[4]), float(row[5])
        time.sleep(0.35)
    raise RuntimeError(f"No ordinary client snapshot receipt for step {seq}")


def angle_delta(target, current):
    return (target - current + 180) % 360 - 180


last_walk_position = None
for attempt in range(24):
    x, y, z, pitch, yaw = sample()
    dx, dy, dz = args.x - x, args.y - y, args.z - (z + args.height)
    target_yaw = math.degrees(math.atan2(dy, dx))
    target_pitch = 0 if args.flat else -math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    distance = math.hypot(dx, dy)
    if args.walk and distance <= 24:
        break
    angles = [(angle_delta(target_yaw, yaw), "L", "R"),
              (angle_delta(target_pitch, pitch), "D", "U")]
    print(f"seq={seq} xyz={x:.2f},{y:.2f},{z:.2f} pitch={pitch:.3f} yaw={yaw:.3f} "
          f"target_pitch={target_pitch:.3f} target_yaw={target_yaw:.3f}", flush=True)
    for delta, positive, negative in angles:
        if abs(delta) >= 3.8:
            msec = min(1400, max(20, 10 * round(abs(delta) / 1.4)))
            step(positive if delta > 0 else negative, msec)
            break
    else:
        if not args.walk:
            break
        if last_walk_position and math.dist(last_walk_position, (x, y)) < 8:
            raise RuntimeError("The ordinary forward command did not clear the local route")
        last_walk_position = (x, y)
        msec = min(2900, max(120, 10 * round(distance / 1.65)))
        step("F", msec)
else:
    raise RuntimeError("The ordinary client controls did not settle to the requested position or aim")
