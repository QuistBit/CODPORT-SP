"""Extract all retained ordinary MAIN selections and the two pertinent assets."""
import argparse
import hashlib
import json
from pathlib import Path
import re

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("log", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    owners, resources = {}, []
    sha = hashlib.sha256()
    with a.log.open("rb") as f:
        for index, line in enumerate(f, 1):
            sha.update(line)
            match = re.search(rb"\[464 owned MAIN\] tick=(\d+) owner=(\d+) source=(\S+) task=(\d+) selection=(\d+) receipt=(\d+)", line)
            if match:
                time, owner, src, task, selection, receipt = match.groups()
                owners.setdefault(int(owner), []).append(dict(
                    line=index, time=int(time), src=src.decode(), task=int(task),
                    selection=int(selection), receipt=int(receipt)))
            if b"[377 locomotion resource]" in line and any(
                token in line for token in (b"name=leaderwalk_cocky_idle ", b"name=unarmed_run_officer ")):
                resources.append(dict(line=index, record=line.strip().decode("ascii")))
    assert len(resources) == 2 and len(owners) == 7
    assert all([s["src"] for s in v] == ["animscripts/stop", "animscripts/run", "animscripts/stop"]
               for v in owners.values())
    result = dict(input="native-stage2-b03a-visual/profile/main/rtcwconsole.log",
                  sha256=sha.hexdigest(), resources=resources, owners=owners)
    a.output.write_text(json.dumps(result, indent=2)+"\n", encoding="utf8")
    print("7 actor owners, 14 stop selections, 7 run selections, 2 resource loads.")

if __name__ == "__main__":
    main()
