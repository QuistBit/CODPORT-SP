"""Inject a real synthetic-only exit-0 child into the central resource suite.

Run with the same central CLI arguments in an MSVC x86 environment. Expected
exit 1 and a retained failed report, with private original inputs removed.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "tools/tests"))
import run_native_game_runtime as runtime

original_measure = runtime.measure


def synthetic_only(command, directory, label, api, *, cwd=None):
    # The unmodified bone EXE succeeds with only its synthetic checks when the
    # exact --witness argument is absent. Exercise that genuine false-PASS risk.
    if label.startswith("run-") and "--witness" in command:
        command = [argument for argument in command if argument != "--witness"]
    return original_measure(command, directory, label, api, cwd=cwd)


runtime.measure = synthetic_only
if __name__ == "__main__":
    sys.exit(runtime.main())
