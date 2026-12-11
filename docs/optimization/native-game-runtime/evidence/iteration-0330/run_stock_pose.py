"""Run the retained E0328 composition on the ordinary Elder/Foley route."""
from pathlib import Path
import sys

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
earlier=DOCS/"iteration-0329/run_voice_route.py"
source=earlier.read_text(encoding="utf-8")
sparse="--sparse" in sys.argv
if sparse:
    sys.argv.remove("--sparse")
assert source.count('exec(compile(source,str(earlier),"exec"),{"__file__":__file__,"__name__":"__main__"})')==1
token='exec(compile(source,str(earlier),"exec"),{"__file__":__file__,"__name__":"__main__"})'
compose="""
source=source.replace('engine = WORK / "engine-pcm/bin/WolfSP.exe"', 'engine = ROOT / "build/native-game-runtime/iteration-0329/engine-pcm/bin/WolfSP.exe"')
source=source.replace('WORK / "voice-cgame/bin/cgamex86.dll"','ROOT / "build/native-game-runtime/iteration-0329/voice-cgame/bin/cgamex86.dll"')
source=source.replace('game = WORK / "voice-game/bin/qagamex86.dll"','game = ROOT / "build/native-game-runtime/iteration-0330/stock-pose/bin/qagamex86.dll"')
source=source.replace('experiment="E0331"','experiment="E0332"')
source=source.replace('Does the stock Elder voice cross real PCM consumption, return an exact dialog_done, and advance the original go_gate call into Foley GetEye?',
 'Does E0328 admit the original Elder/Foley eyes on the real GAME frames and the real ASB selector in the chosen profile?')
source=source.replace('Observe normal Training objectives and native c1v receive, RIFF opening, mixed PCM clock, exact drain and GAME notification.',
 'Connect ordinary start_gate and original voice notifications to exact VM dispatch, actual GAME matrix/ASB provider, cache and Step/Drain/resume.')
source=source.replace('It does not certify playback at a hardware endpoint, full Training/us_intro, sparse profiles, or production GetEye admission.',
 'The report distinguishes original open reads and any actual controller-issued partial read. Full Training/us_intro and production admission remain separate.')
source=source.replace('gate_observer=args.gate_observer,','gate_observer=args.gate_observer,\\n    profile='+repr(profile)+',')
if profile=="sparse_dobj":
 source=source.replace('"cg_e0330Route", "s_e0331Pcm")',
  '"cg_e0330Route", "s_e0331Pcm", "g_cod1NativeAnimTree", "g_cod1NativeDObj")')
"""
source=source.replace(token,compose+"\n"+token)
exec(compile(source,str(earlier),"exec"),{"__file__":__file__,"__name__":"__main__","profile":"sparse_dobj" if sparse else "dense"})
