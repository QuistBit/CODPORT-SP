from pathlib import Path
w=Path('build/native-game-runtime/iteration-0445')
script=Path('docs/optimization/native-game-runtime/evidence/iteration-0101/build_proposal_game.py')
source=script.read_text(encoding="utf-8-sig")
mark='        if name not in ("game",): continue'
assert source.count(mark)==1
exec(compile(source.replace(mark,'        if name not in ("game","cgame"): continue'),str(script),'exec'))
