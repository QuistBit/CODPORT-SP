"""Build only the private route-control CGAME overlay using production x86 inputs."""
import os
from pathlib import Path
import runpy
import sys
import types

ROOT = Path.cwd()
WORK = Path(__file__).resolve().parent
BASE = ROOT / "docs/optimization/native-game-runtime/evidence"
os.environ["CODPORT_PROPOSAL_ROOT"] = str(ROOT)
sys.modules["proposal_sources"] = types.SimpleNamespace(ROOT=ROOT, all_sources=lambda: {})
common = runpy.run_path(str(BASE / "iteration-0308/build_candidate.py"))
common["msvc_environment"]()
builder = BASE / "iteration-0101/build_proposal_game.py"
source = builder.read_text(encoding="utf-8")
source = source.replace('if name not in ("game",): continue',
                        'if name != "cgame": continue', 1)
build = compile(source, str(builder), "exec")
namespace = {"__name__": "e0330_build"}
exec(build, namespace)
copytree = namespace["shutil"].copytree


def copy_inputs(source, destination, **kwargs):
    copied = Path(copytree(source, destination, **kwargs))
    view = copied / "cgame/cg_view.c"
    text = view.read_text(encoding="utf-8")
    mark = "\nvoid CG_DrawActiveFrame(int serverTime,stereoFrame_t stereoView,qboolean demoPlayback){"
    assert text.count(mark) == 1
    text = text.replace(mark, '\n#include "cg_e0330_route.inc"\n' + mark)
    mark = "    CG_DrawActiveFrameUntracedR241(serverTime,stereoView,demoPlayback);\n"
    assert text.count(mark) == 1
    text = text.replace(mark, mark + "    CG_E0330RouteFrame(serverTime, demoPlayback);\n")
    view.write_text(text, encoding="utf-8", newline="\n")
    (view.parent / "cg_e0330_route.inc").write_bytes((WORK / "cg_e0330_route.inc").read_bytes())
    return copied


namespace["shutil"] = types.SimpleNamespace(
    **{name: getattr(namespace["shutil"], name) for name in ("copyfile", "ignore_patterns", "which")},
    copytree=copy_inputs,
)
namespace["main"]()
