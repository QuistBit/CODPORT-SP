from pathlib import Path
import argparse
import re
import subprocess
import sys
import time

ROOT = Path("build/native-campaign-runtime")
SENDER = Path(__file__).with_name("send_course_step.py")
ROW = re.compile(rb"\[E0334 STANCE\] (?:sample|release) seq=(\d+) snap=(\d+) mode=(\w+) flags=(\w+) ground=(\d+) viewheight=(-?\d+)")
ROUTE = re.compile(rb"\[E0330 ROUTE\] (?:sample|release) seq=(\d+) time=\d+ snap=\d+ cmd=\d+ xyz=([-0-9. ]+) eye=([-0-9. ]+) pitch=([-0-9.]+) yaw=([-0-9.]+)")


def main():
    parser = argparse.ArgumentParser(description="Send ordinary stance or forward jump and capture authoritative snapshots.")
    parser.add_argument("trial")
    parser.add_argument("action", choices=list("PCNTJFABSLRUD"))
    parser.add_argument("milliseconds", type=int, nargs="?", default=0)
    args = parser.parse_args()
    profile = ROOT / args.trial / "profile/main"
    log = profile / "console.log"
    steps = profile / "e0330route"
    seq = max((int(path.stem[4:]) for path in steps.glob("step*.bin")), default=0)

    def send(action, milliseconds):
        nonlocal seq
        seq += 1
        subprocess.run([sys.executable, "-B", str(SENDER), args.trial, str(seq), action,
                        str(milliseconds)], check=True)
        return seq

    def snapshot(*ids):
        deadline = time.monotonic() + 135
        while time.monotonic() < deadline:
            with log.open("rb") as stream:
                stream.seek(max(0, log.stat().st_size - 1000000))
                tail = stream.read()
            stances = {int(row[1]): row[0].decode() for row in ROW.finditer(tail)}
            poses = {int(row[1]): row[0].decode() for row in ROUTE.finditer(tail)}
            if all(number in stances and number in poses for number in ids):
                for number in ids:
                    print(stances[number], poses[number], flush=True)
                for row in tail.splitlines():
                    if re.match(rb"\[E0330 OBJ\] seq=" + str(ids[-1]).encode() + rb"(?: |$)", row):
                        print(row.decode(), flush=True)
                return
            time.sleep(.25)
        raise TimeoutError(f"Missing ordinary input snapshot receipt {ids}")

    if args.action == "P":
        snapshot(send("P", 0))
    elif args.action in "CNT":
        send(args.action, args.milliseconds)
        snapshot(send("P", 0))
    else:
        snapshot(send(args.action, args.milliseconds), send("P", 0))


if __name__ == "__main__":
    main()
