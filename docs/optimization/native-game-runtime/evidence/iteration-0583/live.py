"""Fresh, isolated startup only. Do not treat this as a transition."""
from pathlib import Path
import json
p=Path('docs/optimization/native-game-runtime/evidence/iteration-0401/run_contact_entry.py')
w=Path('build/native-game-runtime/iteration-0583')
b=json.loads((w/'BUILD_INPUTS.json').read_bytes())
a=p.read_text(encoding="utf-8")
def sub(old,new):
    global a
    assert a.count(old)==1,old
    a=a.replace(old,new)
sub('iteration-0401','iteration-0583')
sub('game-final/bin','game-fields/bin')
sub('iteration-0386/engine-candidate','iteration-0581/game-fields')
sub('4f328fbcd88c28bf6dabb6999d0ab842b7a71824c398c388b1f950ae675b0594',b['artifacts']['qagamex86.dll']['sha256'])
sub('84b3419c9c6fd8653bfea89d29e7de8a7a180e338ef8185c3d60088e02ea5922',b['artifacts']['WolfSP.exe']['sha256'])
sub('ABI 78','ABI 85')
sub('E0403','E0585')
sub('Does the full prediction family pass E0390 death:352 in the current physical GAME binding pass?',
    'Does the original flare_think find its BSP trigger group through the selected native text fields? How far does the mission get before the next concrete error or normal suspension?')
sub('Pass BeginPrediction and EndPrediction and record the next actual runtime preparation stop, or initial root evidence.',
    'Get past the original line 1141 in this mission without changing any GSC or the order of its entities. Check for both objective calls and the actual next Session or playback result. No requirement to finish the mission.')
sub('No campaign transition, hardware measurement or runtime prediction claim.',
    'No forced transition, campaign acceptance, hardware measurement or general NPC readiness claim.')
sub('dc8ee1186e481bb6fe761b2dd44fe6f0b5cdfcc4',b['parent'])
sub('8e0b5d957ce1f74d737f132708723fa6c7d054f8fd7d6bcbf7f18191a4477050',b['source']['after']['sha256'])
sub('prior CGAME/UI with the same client ABI.', 'E0583 ENGINE, CGAME and UI with E0585 GAME, ABI 85/61. E0504 pre-send negotiation is outside this scope.')
sub('selected={game.name:game,engine.name:engine}',"""selected={game.name:game,engine.name:engine}
for name in ['cgamex86.dll','uix86.dll']:
    path=(w.parent/'iteration-0581/game-fields/bin'/name if name=='cgamex86.dll' else engine.with_name(name)).resolve()
    assert native.pin(path)['sha256'].lower()==b['artifacts'][name]['sha256']
    selected[name]=path
assert set(selected)==set(row['name'] for row in old['binaries'])""")
sub('manifest_path.write_text(', 'assert not manifest_path.exists()\nmanifest_path.write_text(')
sub('plan=native.make_plan(config)',"""assert native.git("rev-parse","HEAD")==b['parent']
assert not out.with_name(out.name+'-commands').exists()
plan=native.make_plan(config)""")
sub('sys.stdin=earlier["CommandFiles"](commands)',"""class SourceObserver(earlier['CommandFiles']):
    def __iter__(self):
        import time
        log=out/'profile/main/console.log'
        while not log.exists() or b'[Actor catalog]' not in log.read_bytes():
            if any(self.directory.glob("*.cmd")):break
            time.sleep(.2)
        yield 'status'
        yield from super().__iter__()
sys.stdin=SourceObserver(commands)""")
sub('for name in ("ui_e0337ClickPregame",):','for name in ("ui_e0337ClickPregame","g_cod1OptNavProfile"):')
exec(a)
