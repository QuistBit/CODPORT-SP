"""Read the retained receipts without executing the component or inspecting binaries."""
import sys,json,hashlib
from pathlib import Path
if not __debug__:
    raise RuntimeError('Assertions required')
here=Path(__file__).resolve().parent
base=Path(sys.argv[1]).resolve()
d=base/'set5'
logs=base/'logs'
read=lambda p: json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for name in ['prior','prepset5','clset5','runset5']:
    rec=read(logs/(name+'.json'))
    assert rec.get('actual',rec.get('rc'))==0
    assert sha(logs/(name+'.log'))==rec['log']['sha256']
    for entry in rec['inputs']:
        p=Path(entry['path'])
        if p.suffix.lower() not in {'.obj','.exe'}:
            assert sha(p)==entry['sha256'],p
assert sha(logs/'runset5.log')=='9c6603c9fc4b0e621347a2666069d20ba8ba4830767e79e517a1273faea2ffd0'
assert b'C4013' not in (logs/'clset5.log').read_bytes()
assert b'/we4013' in (here/'probe.cmd').read_bytes()
deps=[Path(x) for x in read(d/'deps.json')['Data']['Includes']]
assert len(deps)==269 and sum(x.is_relative_to(d) for x in deps)==207
assert all(x.is_relative_to(d) or x.is_relative_to('C:/Program Files') or
           x.is_relative_to('C:/Program Files (x86)') for x in deps)
for name,h in read(logs/'prepset5.log').items():
    assert sha(d/name)==h
for name,h in read(here.parent/'audio-a58/expected.json')['p2']['sources'].items():
    if name not in {'test.c','src/game/gsc_host/owner.inc'}:
        assert hashlib.sha256((d/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==h
print('A59 receipts PASS')
