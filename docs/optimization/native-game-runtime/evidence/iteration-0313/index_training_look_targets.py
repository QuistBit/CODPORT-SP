"""Pin stock Training Look events and actor-to-actor call-site metadata."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZipFile

MAP = "maps/training.gsc"
LINES = {
    "gate_objective_wait": (287, r'\blevel\s+waittill\s*\(\s*"objective2_complete"'),
    "gate_activation_wait": (292, r'\bstart_gate_trigger\s+waittill\s*\(\s*"trigger"'),
    "elder_to_player": (304, r'\blevel\.elder\s+animscripts\\shared::lookatentity\s*\(\s*level\.player\b'),
    "elder_dialogue_wait": (309, r'\blevel\.elder\s+waittill\s*\(\s*"dialog_done"'),
    "elder_to_foley": (316, r'\blevel\.elder\s+animscripts\\shared::lookatentity\s*\(\s*level\.foley\b'),
    "foley_look_notification": (349, r'\blevel\.foley\s+notify\s*\(\s*"look_at_all"'),
    "foley_initial_player": (1630, r'\blevel\.foley\s+animscripts\\shared::lookatentity\s*\(\s*level\.player\b'),
    "foley_look_wait": (1632, r'\blevel\.foley\s+waittill\s*\(\s*"look_at_all"'),
    "foley_to_player": (1640, r'\blevel\.foley\s+animscripts\\shared::lookatentity\s*\(\s*level\.player\b'),
    "foley_to_runner": (1642, r'\blevel\.foley\s+animscripts\\shared::lookatentity\s*\(\s*runners\[num\]'),
}


def index(main):
    candidates = []
    for path in sorted(main.glob("*.pk3")):
        with ZipFile(path) as archive:
            select = {entry.filename.lower(): entry for entry in archive.infolist()}
            if MAP in select:
                candidates.append((path.name, archive.read(select[MAP])))
    name,data=candidates[-1]
    src=data.decode("latin-1").splitlines()
    for purpose,(line,pattern) in LINES.items():
        assert re.search(pattern,src[line-1],re.I), (purpose,line)
    return dict(module=MAP, archive=name, source_bytes=len(data), source_sha256=hashlib.sha256(data).hexdigest(),
                sites={name:line for name,(line,_) in LINES.items()},
                scope="Lexical prerequisite ordering and receivers; no gameplay or closed controller timing claim.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args=parser.parse_args()
    args.out.write_text(json.dumps(index(args.main),indent=2)+"\n", encoding="utf-8",newline="\n")
