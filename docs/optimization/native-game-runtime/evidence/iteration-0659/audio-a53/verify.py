"""Verify the checked outputs, preserved source inputs and actual compiler include route."""
from pathlib import Path
import collections
import hashlib
import json
import re
import sys

if not __debug__:
    raise RuntimeError('assertions required')
here = Path(__file__).parent
overlay, unit, depmap, trace, run = map(Path, sys.argv[1:])
m = json.loads((here/'manifest.json').read_bytes())
deps = json.loads(depmap.read_bytes())
for name, h in deps.items():
    assert hashlib.sha256((unit/name).read_bytes()).hexdigest() == h
for name, h in m['delta'].items():
    assert deps[name] == hashlib.sha256((overlay/name).read_bytes()).hexdigest() == h
key = 'src/qcommon/cod1_actor_aim_weight14.h'
assert deps[key] == hashlib.sha256((overlay/key).read_bytes()).hexdigest() == m['unchanged'][key]
log = trace.read_bytes()
assert log.count(b'g_cod1_actor_private_weight.inc') == 1
assert b'cod1_actor_aim_weight14.h' not in log
messages = [line for line in log.splitlines() if b'warning C' in line]
assert not any(b'g_cod1_actor_aim_at_pos.inc' in x or b'g_cod1_actor_private_weight.inc' in x
               for x in messages)
assert run.read_bytes().strip() == b'cases=532 commits=24 refusals=484 synthetic_epoch_only=24 block=266008'
print(json.dumps(dict(owner_cases=532, unit_inputs=len(deps),
                      warnings=collections.Counter(re.findall(r'warning (C\d+)', log.decode(errors='replace'))),
                      owner_object=hashlib.sha256((unit/'game_owner.obj').read_bytes()).hexdigest())))
