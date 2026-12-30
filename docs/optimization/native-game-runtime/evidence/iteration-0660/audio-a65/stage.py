from pathlib import Path
import sys,json,hashlib
if not __debug__:
    raise RuntimeError('Assertions required')
here=Path(__file__).resolve().parent
src,out=map(Path,sys.argv[1:])
assert src.resolve() not in out.resolve().parents
out.mkdir()
(out/'temp').mkdir()
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
for name,h in json.loads((here/'pins.json').read_bytes()).items():
    assert sha(src/name)==h
    if name.endswith('.h'):
        (out/Path(name).name).write_bytes((src/name).read_bytes())
(out/'test.c').write_bytes((here/'probe.c').read_bytes())
print(json.dumps({p.name:sha(p) for p in out.iterdir() if p.is_file()}))
