"""Collect the single owner TU and its quoted Git includes in a fresh private directory."""
from pathlib import Path
import json
import posixpath
import re
import runpy
import subprocess
import sys

if not __debug__:
    raise RuntimeError("assertions required")
m = runpy.run_path(str(Path(__file__).with_name('prepare.py')))
v, sha = m['V'], m['sha']
directory, dest = map(Path, sys.argv[1:])
assert not dest.exists() and Path('src').resolve() not in dest.resolve().parents
rev = v['REV']
git = v['git']
pins = json.loads((m['A48']/'PINS.json').read_bytes())
recipe = json.loads(m['read']('tools/windows-x86.json', pins['blobs']['tools/windows-x86.json']))
tu = 'src/game/gsc_host/g_cod1_entity_host.c'
group, = [g for d in recipe.values() for g in d['compile'] if tu in g['sources']]
assert not group.get('headers') and '/DGAMEDLL' in group['flags']
entries = set(git('ls-tree', '-r', '--name-only', rev, '--', 'src').decode().splitlines())
delta = {k: (directory/k).read_bytes() for k in (m['AIM'], m['INLINE'])}
assert {k: sha(b) for k, b in delta.items()} == json.loads(Path(__file__).with_name('manifest.json').read_bytes())['delta']
entries.update(delta)
pending = [tu]
blobs = {}
with subprocess.Popen(['git', 'cat-file', '--batch'], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as pipe:
    while pending:
        path = pending.pop()
        if path in blobs:
            continue
        if path in delta:
            data = delta[path]
        else:
            pipe.stdin.write(f'{rev}:{path}\n'.encode())
            pipe.stdin.flush()
            _, kind, size = pipe.stdout.readline().split()
            assert kind == b'blob'
            data = pipe.stdout.read(int(size))
            assert pipe.stdout.read(1) == b'\n'
        blobs[path] = data
        for match in re.findall(rb'(?m)^\s*#\s*include\s*"([^"]+)"', data):
            for folder in (posixpath.dirname(path), 'src/game'):
                k = posixpath.normpath(folder+'/'+match.decode('ascii').replace('\\', '/'))
                if k in entries:
                    pending.append(k)
                    break
    pipe.stdin.close()
    assert pipe.wait() == 0
assert all(k in blobs for k in delta)
for name, data in blobs.items():
    p = dest/name
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('xb') as f:
        f.write(data)
(dest/'temp').mkdir()
(dest/'unit.rsp').write_text(' '.join(group['flags']+['/MP1', '/showIncludes', '/Fogame_owner.obj', tu]))
print(json.dumps({k: sha(b) for k, b in blobs.items()}))
