from pathlib import Path
import subprocess,json,hashlib
w=Path('build/native-game-runtime/iteration-0447').resolve()
s=w/'candidate-src'
obj=w/'pair/obj/wolf'
root=obj.parent/'inputs'
src='src/qcommon/msg.c'
old=(root/src).read_bytes()
assert hashlib.sha256(old).hexdigest()=='5c241c9bd196fe785b60fdf3f0de474b9ec6614445ddef44715dad62cdd63338'
assert old.replace(b'key & kbitmask[bits]',b'key & kbitmask[bits - 1]')==(s/src).read_bytes()
sets=json.loads((s/'tools/windows-headers.json').read_bytes())['118C']
group=json.loads((s/'tools/windows-x86.json').read_bytes())['wolf']['compile'][2]
assert src in group['sources'] and group['headers']=='118C' and not any(x.startswith('/I') for x in group['flags'])
assert not any('msg.c(' in row.lower() for row in (obj/'compile-2.log').read_text(encoding="latin1").splitlines())
deps=obj/'dependencies/msg.c.json'
olddeps=json.loads(deps.read_bytes())['Data']
restore={}
try:
    for k in olddeps['Includes']:
        path=Path(k)
        if not path.is_relative_to(root):continue
        rel=path.relative_to(root).as_posix()
        desired=(s/sets.get(rel,rel)).read_bytes()
        if path.read_bytes()!=desired:
            restore[path]=path.read_bytes()
            path.write_bytes(desired)
    (root/src).write_bytes((s/src).read_bytes())
    with (obj/'final-msg.log').open('wb') as log:
        subprocess.run(['cl.exe',*group['flags'],'/MP2','/sourceDependencies',str(obj/'dependencies'),str(root/src)],cwd=obj,stdout=log,stderr=subprocess.STDOUT,check=True)
    assert olddeps==json.loads(deps.read_bytes())['Data']
finally:
    for path,prior in restore.items():path.write_bytes(prior)
with (obj/'link.log').open('wb') as log:
    subprocess.run(['link.exe','@link.rsp'],cwd=obj,stdout=log,stderr=subprocess.STDOUT,check=True)
print('Recompiled msg.c under 118C, same dependencies and link inputs')
