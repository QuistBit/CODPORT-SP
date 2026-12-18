"""Use the existing normal buttons, stop Training input on refusal or mission end."""
from pathlib import Path
import runpy,sys,json,hashlib
if not __debug__: raise RuntimeError('checks required')
w=Path(__file__).resolve().parent/'candidate'
pair=json.loads((w/'PAIR.json').read_bytes())
controls=w/'controls'
name=sys.argv.pop(1)
assert name in pair['controls']['generated']
assert sys.argv[1]==pair['trial']=='e0667-training-bound'
assert Path(name).name==name and name.endswith('.py')
for k,h in pair['controls']['generated'].items():
    assert hashlib.sha256((controls/k).read_bytes()).hexdigest()==h
sys.path.insert(0,str(controls))
from range_driver import Driver
original=Driver.send
def allowed(self,action,milliseconds=0):
    current=self.tail()
    if any(signal in current for signal in (b'[R229] ORIGINAL_MISSION_FADE_STARTED',b'[R229] ORIGINAL_VICTORY_SCREEN_REQUESTED',
           b'[R229] ORIGINAL_NEXT_MAP_QUEUED',b'Server: us_intro',b'Server: pathfinder',b'[R229] finale frame refused',
           b'[GSC R77] frame failed:',b'[E0330 ROUTE] refused',b'[R227] sound completion failed:',b'----- Server Shutdown')):
        print('Training input stopped at boundary',flush=True)
        raise SystemExit(4)
    return original(self,action,milliseconds)
Driver.send=allowed
old_tail=Driver.tail
def guarded_tail(self):
    data=old_tail(self)
    if any(v in data for v in (b'[R229] ORIGINAL_MISSION_FADE_STARTED',b'[R229] ORIGINAL_VICTORY_SCREEN_REQUESTED',
        b'[R229] ORIGINAL_NEXT_MAP_QUEUED',b'Server: us_intro',b'Server: pathfinder')):
        print('Training input stopped at boundary',flush=True)
        raise SystemExit(4)
    return data
Driver.tail=guarded_tail
runpy.run_path(str(controls/name),run_name='__main__')
