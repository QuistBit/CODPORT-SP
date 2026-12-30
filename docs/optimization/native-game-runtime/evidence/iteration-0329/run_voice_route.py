"""Run the exact Training route with observed real mixed PCM and voice receipts."""
from pathlib import Path

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
earlier=DOCS/"iteration-0328/run_route.py"
source=earlier.read_text(encoding="utf-8")
changes = (
    ('prior = BASE / "delivery-fa1c2ac/windows-x86/bin"\n', ''),
    ('game = (WORK / "gate-game/bin/qagamex86.dll" if args.gate_observer\n        else BASE / "iteration-0313/observed-final/bin/qagamex86.dll")',
     'assert args.gate_observer\nengine = WORK / "engine-pcm/bin/WolfSP.exe"\ngame = WORK / "voice-game/bin/qagamex86.dll"'),
    ('[prior / "WolfSP.exe", game, WORK / "route-cgame-final/bin/cgamex86.dll", ui]',
     '[engine, game, WORK / "voice-cgame/bin/cgamex86.dll", ui]'),
    ('experiment="E0330"', 'experiment="E0331"'),
    ('("ui_e0313AcknowledgePause", "cg_e0330Route")',
     '("ui_e0313AcknowledgePause", "cg_e0330Route", "s_e0331Pcm")'),
    ('Private CGAME button-and-snapshot observer with previously qualified GAME Look observer.',
     'Private software PCM output and exact stock voice/route observers, no hardware output.'),
    ('Can the current Training architecture progress through its native sign, touch and Elder-to-Foley boundaries using ordinary accepted client commands?',
     'Does the stock Elder voice cross real PCM consumption, return an exact dialog_done, and advance the original go_gate call into Foley GetEye?'),
    ('Observe server-backed view/motion, objective progression and, if reached, the stock Look notification at training::go_gate.',
     'Observe normal Training objectives and native c1v receive, RIFF opening, mixed PCM clock, exact drain and GAME notification.'),
    ('The diagnostic uses ordinary client commands with a private CGAME driver and startup menu acknowledgement. Full Training/us_intro and production admission remain separate.',
     'The isolated opt-in PCM sink consumes actually submitted software output. It does not certify playback at a hardware endpoint, full Training/us_intro, sparse profiles, or production GetEye admission.'),
)
for old,new in changes:
    assert source.count(old)==1,old
    source=source.replace(old,new)
exec(compile(source,str(earlier),"exec"),{"__file__":__file__,"__name__":"__main__"})
