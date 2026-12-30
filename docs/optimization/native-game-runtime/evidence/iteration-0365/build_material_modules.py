"""Build the configured GAME and CGAME for the material event candidate."""
from pathlib import Path
import os

root=Path.cwd()
w=Path(__file__).resolve().parent
os.environ["CODPORT_PROPOSAL_ROOT"]=str(w/"candidate-src")
builder=root/"docs/optimization/native-game-runtime/evidence/iteration-0101/build_proposal_game.py"
source=builder.read_text(encoding="utf-8")
old='if name not in ("game",): continue'
assert source.count(old)==1
source=source.replace(old,'if name not in ("game", "cgame"): continue')
exec(compile(source,str(builder),"exec"),{"__name__":"__main__"})
