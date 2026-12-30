"""One isolated Pathfinder process, with the original start menu and no campaign transition."""
from pathlib import Path
import json,sys,hashlib
work=Path(__file__).parent.resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((work/'PAIR.json').read_bytes())
prior=work.parent/b['game_iteration']
assert work.parent==Path('build/native-game-runtime').resolve()
assert prior==work and work.name=="iteration-0642"
source=ev/'iteration-0401/run_contact_entry.py'
raw=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(raw).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files'][source.name]['sha256']
a=raw.decode()
def change(old,new):
    global a
    assert a.count(old)==1,old
    a=a.replace(old,new)
change('iteration-0401',prior.name)
change('game-final/bin','game-fields/bin')
change('iteration-0386/engine-candidate','iteration-0626/pcm')
change('for name in ("ui_e0337ClickPregame",):','for name in ("s_e0331Pcm","ui_e0337ClickPregame"):')
change('4f328fbcd88c28bf6dabb6999d0ab842b7a71824c398c388b1f950ae675b0594',b['artifacts']['qagamex86.dll']['sha256'])
change('84b3419c9c6fd8653bfea89d29e7de8a7a180e338ef8185c3d60088e02ea5922',b['artifacts']['WolfSP.exe']['sha256'])
change('ABI 78 candidate, prior CGAME/UI with the same client ABI.', 'ABI 86 GAME with map observation, paired E0626 engine with PCM output, E0607 CGAME and original pregame UI observers. Paired 61.')
change('E0403',b['experiment'])
change('dc8ee1186e481bb6fe761b2dd44fe6f0b5cdfcc4',b['parent'])
change('8e0b5d957ce1f74d737f132708723fa6c7d054f8fd7d6bcbf7f18191a4477050',b['candidate'])

change('selected={game.name:game,engine.name:engine}',"""selected={game.name:game,engine.name:engine}
for name in ('cgamex86.dll','uix86.dll'):
    selected[name]=(observe/'observer/bin'/name).resolve()
assert set(selected)==set(b['artifacts'])==set(row['name'] for row in old['binaries'])
for k,v in selected.items():
    assert native.pin(v)['sha256'].lower()==b['artifacts'][k]['sha256']
assert out.name==b['trial'] and out.parent==root/'build/native-campaign-runtime'
assert native.git("rev-parse","HEAD")==b['parent']
assert native.git("branch","--show-current")=="optimization/native-game-runtime"
assert not native.git("status","--porcelain")
""")
change('manifest_path.write_text(', 'assert not manifest_path.exists()\nmanifest_path.write_text(')
change('Does the full prediction family pass E0390 death:352 in the current physical GAME binding pass?', 'Does the committed destination survive terminal registration retirement and the adjacent return to state four? Report the first observed control boundary, raw position, radius and ownership.')
change('Pass BeginPrediction and EndPrediction and record the next actual runtime preparation stop, or initial root evidence.', 'Record the map, actor clocks, committed node, record lifetime, MAIN, audio state and exact stop or failure. No GSC, input or tick change.')
change('Direct startup only. No campaign transition, hardware measurement or runtime prediction claim.', 'Direct startup only. No campaign transition, hardware-performance or full mission claim.')
change('sys.stdin=earlier["CommandFiles"](commands)',"""class StageObserver(earlier['CommandFiles']):
    def __iter__(self):
        import time
        log=out/'profile/main/console.log'
        while not log.exists() or b'[E0337 UI]' not in log.read_bytes():
            if any(self.directory.glob("*.cmd")):break
            time.sleep(.25)
        yield 'status'
        yield from super().__iter__()
sys.stdin=StageObserver(commands)""")
observe=work.parent/b["observer_iteration"]
assert observe==work.parent/'iteration-0605'
exec(compile(a,str(source),'exec'))
