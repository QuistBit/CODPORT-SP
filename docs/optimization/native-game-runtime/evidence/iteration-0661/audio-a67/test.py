"""Edit selected lines in memory only. The outer pin check precedes all edits."""
from pathlib import Path
import runpy
import sys
a = runpy.run_path(str(Path(__file__).with_name('audio.py')))
root = Path(sys.argv[1])
raw = a['read'](root, 0)
tags = tuple('['+k+']' for k in a['GRAMMAR']) + (
    '[417 prone]', '[E0337 INVENTORY]', '[E0331 PCM]', '[actor retired]',
    '[GSC R77]', '[native frame]', '[Foley note] owner=223/1', '[Foley note bucket] owner=223/1')
data = [s for s in raw if s.startswith(tags) or s.strip().endswith('got1carbine')]
assert a['analyse'](data, True) == a['analyse'](raw, True)
cases = [
    ('[E0331 ENGINE_START]', 'generation=228', 'generation=227'),
    ('[E0331 ENGINE_START]', 'duration=5451', 'duration=5450'),
    ('[E0331 CG_RECEIVE]', 'scope=1', 'scope=0'),
    ('[E0331 CG_FINISH]', 'result=f', 'result=x'),
    ('[sound completion]', 'woken=1', 'woken=0'),
    ('[sound completion]', 'tick=9500', 'tick=9400'),
    ('[native frame]', 'phase=6', 'phase=5'),
    ('[Foley note] owner=223/1 tick=54100', 'woken=1', 'woken=0'),
    ('[E0331 ENGINE_DRAIN]', '', 'remove'),
    ('[voice start]', '', 'duplicate'),
    ('[voice start] owner=174 tick=199950', '', 'remove'),
]
for index, (tag, old, new) in enumerate(cases):
    trial = data.copy()
    i = next(i for i,s in enumerate(trial) if s.startswith(tag) and old in s)
    if old:
        trial[i] = trial[i].replace(old,new)
    elif new == 'remove':
        trial.pop(i)
    else:
        trial.insert(i,trial[i])
    try:
        a['analyse'](trial, True)
    except (AssertionError, KeyError, ValueError):
        continue
    raise RuntimeError(index)
print('rejected', len(cases))
