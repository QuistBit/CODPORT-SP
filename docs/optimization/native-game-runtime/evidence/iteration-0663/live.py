"""One owned Training process through the stock UI at 20 Hz."""
from pathlib import Path
import json,sys,hashlib
if not __debug__:raise RuntimeError('assertions required')
folder=Path(__file__).parent.resolve()
if __name__!='review':which=sys.argv.pop(1)
assert which =='cadence'
work=folder
ev=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((work/'PAIR.json').read_bytes())
prior=folder.parent/b['game_iteration']
assert folder.parent==Path('build/native-game-runtime').resolve()
assert prior==work and folder.name=='iteration-0663' and b['side']==which
source=ev/'iteration-0401/run_contact_entry.py'
raw=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(raw).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files'][source.name]['sha256']
a=raw.decode()
def change(old,new):
    global a
    assert a.count(old)==1,old
    a=a.replace(old,new)
change('iteration-0401',b['game_iteration'])
change('game-final/bin','game-fields/bin')
change('iteration-0386/engine-candidate',b['observer_iteration']+'/observer')
change('map="pathfinder"','map="training"')
change('["+spmap","pathfinder"]','["+spmap","training"]')
change('seconds=900','seconds=1800')
change('for name in ("ui_e0337ClickPregame",):','for name,value in (("cg_e0330Route","maps/training.bsp"),("s_e0331Pcm","1"),("ui_e0337ClickPregame","1"),("g_cod1FrameProfile","1"),("g_cod1AnimProfile","1"),("g_cod1VmProfile","1"),("cl_anglespeedkey","0.1")):')
change('["+set",name,"1"]','["+set",name,value]')
change('plan["settings"][name]="1"','plan["settings"][name]=value')
change('4f328fbcd88c28bf6dabb6999d0ab842b7a71824c398c388b1f950ae675b0594',b['artifacts']['qagamex86.dll']['sha256'])
change('84b3419c9c6fd8653bfea89d29e7de8a7a180e338ef8185c3d60088e02ea5922',b['artifacts']['WolfSP.exe']['sha256'])
change('ABI 78 candidate, prior CGAME/UI with the same client ABI.', 'ABI 86 GAME A42/A43/A46/A68/A76 with A38 and X71 CGAME 61, E0649 UI and A33 ENGINE.')
change('E0403',b['experiment'])
change('dc8ee1186e481bb6fe761b2dd44fe6f0b5cdfcc4',b['parent'])
change('8e0b5d957ce1f74d737f132708723fa6c7d054f8fd7d6bcbf7f18191a4477050',b['candidate'])

change('selected={game.name:game,engine.name:engine}',"""selected={game.name:game,engine.name:engine}
for name in ('cgamex86.dll','uix86.dll'):
    selected[name]=((work/'x71-fields/bin' if name=='cgamex86.dll' else observe/'observer/bin')/name).resolve()
assert set(selected)==set(b['artifacts'])==set(row['name'] for row in old['binaries'])
for k,v in selected.items():
    assert native.pin(v)['sha256'].lower()==b['artifacts'][k]['sha256']
assert out.name==b['trial'] and out.parent==root/'build/native-campaign-runtime'
assert native.git("rev-parse","HEAD")==b['parent']
assert native.git("branch","--show-current")=="optimization/native-game-runtime"
assert not native.git("status","--porcelain")
""")
change('manifest_path.write_text(', 'assert not manifest_path.exists()\nmanifest_path.write_text(')
change('Does the full prediction family pass E0390 death:352 in the current physical GAME binding pass?', 'How much early SOURCE work lies on the peak GAME ticks and which poses follow a single 229/273 publication?')
change('Pass BeginPrediction and EndPrediction and record the next actual runtime preparation stop, or initial root evidence.', 'Check A68 conservation, A76 tick keys, X71 submissions and all previous profile and ownership checks. Keep server and client clocks and scripts independent.')
change('Direct startup only. No campaign transition, hardware measurement or runtime prediction claim.', 'Training only. No gameplay changes, hardware-performance or campaign completion claim.')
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
observe=folder.parent/b["observer_iteration"]
assert observe==folder.parent/'iteration-0656'
assert b==json.loads((work/'BUILD_INPUTS.json').read_bytes()) and b['experiment']=='E0665'
assert b['trial']=='e0665-training-'+which
assert hashlib.sha256(Path('tools/automation/native_campaign_runtime.py').read_bytes().replace(b'\r\n',b'\n')).hexdigest()=='3cbfaedc36b8d88a28970de0cf22f6f7f54a932680d501c4c84c97bb114cc67c'
change('assert not manifest_path.exists()',"""assert manifest['production_src_tree']=='5ce825f4a3a0d8ca2055551ee51560e830866e92'
assert len(manifest['binaries'])==4 and len(old['binaries'])==4
where={'qagamex86.dll':work/'game-fields/bin','cgamex86.dll':work/'x71-fields/bin','uix86.dll':observe/'observer/bin','WolfSP.exe':observe/'observer/bin'}
expected=[dict(name=k,path=str((where[k]/k).resolve()),**h) for k,h in b['artifacts'].items()]
assert sorted(manifest['binaries'],key=lambda x:x['name'])==sorted(expected,key=lambda x:x['name'])
assert not manifest_path.exists()""")
change('config=argparse',"""assert json.loads(manifest_path.read_bytes())==manifest
config=argparse""")
change('native.run(plan)',"""assert json.loads(manifest_path.read_bytes())==manifest
for row in expected:
    assert dict(name=row['name'],**native.pin(selected[row['name']]))==row
native.run(plan)""")
if __name__!='review':exec(compile(a,str(source),'exec'))
else:compile(a,str(source),'exec')
