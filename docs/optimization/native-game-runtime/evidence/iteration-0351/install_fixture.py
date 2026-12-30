"""Wire the E0351 and E0353 witnesses into a private E0353 source copy."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("candidate_copy", type=Path)
parser.add_argument("--evidence-root", type=Path, default=Path(__file__).resolve().parent.parent)
parser.add_argument("--asan", action="store_true")
args = parser.parse_args()
game = args.candidate_copy / "src/game"
owner = args.evidence_root / "iteration-0349"
subprocess.run([sys.executable, owner/"install_fixture.py", args.candidate_copy], check=True)
fixture = game / "gsc_host/actor_grenade_fixture.inc"
with fixture.open("ab") as f:
    f.write(b'\n#include "grenade_factory_fixture.inc"\n')
shutil.copyfile(Path(__file__).with_name("grenade_factory_fixture.inc"),
                fixture.with_name("grenade_factory_fixture.inc"))
if args.asan:
    settings = args.candidate_copy / "tools/windows-x86.json"
    products = json.loads(settings.read_text(encoding="utf-8-sig"))
    recipe = products["game"]
    for group in recipe["compile"]:
        group["flags"] = [flag for flag in group["flags"] if flag not in ("/GL", "/O2")]
        group["flags"].extend(["/O1", "/fsanitize=address", "/Zi"])
    recipe["link"] = [flag for flag in recipe["link"] if flag != "/LTCG"]
    settings.write_text(json.dumps(products, indent=2), encoding="utf-8")
