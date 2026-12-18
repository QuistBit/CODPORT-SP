"""Corrupt only the in-memory Training slice after checking the closed inputs."""
from pathlib import Path
import runpy
import sys

c = runpy.run_path(str(Path(__file__).with_name('clocks.py')))
training = c['load'](Path(sys.argv[1]))
assert c['check'](training)['deltas'] == [9965, 9950, 10145, 10000]
for line, old, bad in [
    (130583, 'selected=191', 'selected=175'),
    (130608, 'snap=518850', 'snap=518800'),
    (131257, '11676303', '11481158'),
    (131279, 'woken=1', 'woken=0'),
    (131290, 'generation=1', 'generation=2'),
    (131422, 'slot=175', 'slot=191'),
    (131423, '10554', '10555'),
    (131424, 'owner=174', 'owner=173'),
    (131448, 'state=3', 'state=4'),
    (131469, '1689', '1688'),
    (131480, 'sound completion', 'missing'),
]:
    data = training.copy()
    assert old in data[line-167]
    data[line-167] = data[line-167].replace(old, bad)
    try:
        c['check'](data)
    except AssertionError:
        print('rejected', line)
    else:
        raise AssertionError(line)
