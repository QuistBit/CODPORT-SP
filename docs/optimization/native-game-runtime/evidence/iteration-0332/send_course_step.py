"""Submit one bounded ordinary button pulse or snapshot read to the owned trial."""
import argparse
from pathlib import Path
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("trial")
parser.add_argument("sequence", type=int)
parser.add_argument("action", choices=list("PULRDFBASCNTJ"))
parser.add_argument("milliseconds", type=int)
args = parser.parse_args()
root = Path("build/native-campaign-runtime").resolve()
trial = root / args.trial
if trial.resolve().parent != root or not trial.name.startswith("e0330-") or not trial.is_dir():
    parser.error("Expected an existing E0330 trial directory")
if not 1 <= args.sequence <= 9999:
    parser.error("Sequence must be 1..9999")
msec = args.milliseconds
if (args.action in "PCNT" and msec != 0) or (args.action not in "PCNT" and (msec % 10 or not 20 <= msec <= 3000)):
    parser.error("Use a bounded 20..3000 ms pulse in 10 ms increments, or 0 for a snapshot read or stance command")
target = trial / "profile/main/e0330route"
if not target.parent.is_dir():
    parser.error("The owned supervisor has yet to initialize the private profile")
target.mkdir(exist_ok=True)
step = target / f"step{args.sequence:04d}.bin"
with tempfile.NamedTemporaryFile(dir=target, suffix=".tmp", delete=False) as handle:
    handle.write(f"{args.action}{msec // 10:03d}\n".encode("ascii"))
pending = Path(handle.name)
try:
    pending.rename(step)
finally:
    pending.unlink(missing_ok=True)
