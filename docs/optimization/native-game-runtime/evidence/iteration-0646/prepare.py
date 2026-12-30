from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0646')
prev=w.parent/'iteration-0644'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0644/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0646' and b['source']['after']['sha256']=='c91f137eface433d15b11f07f649fb1c0f4a5b6edaf557d1d1070b554ad04e56'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def put(p,data):
    if __name__=='verify':assert p.read_bytes()==data,p
    elif not p.is_file() or p.read_bytes()!=data:p.write_bytes(data)
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
before=scan(base)
assert aggregate(before)==b['source']['after'] and len(before)==1999
if not root.exists() and __name__!='verify':shutil.copytree(base,root)

where=Path(__file__).parent
plan=json.loads(read(where/'edits.json'))
edits=plan['edits']
new=plan['new']
for path in new:
    assert path not in before
    put(root/path,(read(where/Path(path).name).rstrip()+'\n').encode())
for path,patch in edits.items():
    data=read(base/path)
    for first,last in patch:data=sub(data,first,last)
    restored=data
    for a,z in reversed(patch):restored=sub(restored,z,a)
    assert restored==read(base/path)
    raw=(base/path).read_bytes()
    code=data.encode('utf-8')
    if b'\r\n' in raw and raw.count(b'\r\n')!=raw.count(b'\n'):
        assert path.endswith('/g_cod1_actor_scripted_record.inc')
        assert not raw.startswith(b'\xef\xbb\xbf')
        code=raw
        for first,last in patch:
            assert '\n' not in first
            pos=code.index(first.encode())
            ending=b'\r\n' if code[pos:].split(b'\n',1)[0].endswith(b'\r') else b'\n'
            code=sub(code,first.encode(),last.encode().replace(b'\n',ending))
        assert code.replace(b'\r\n',b'\n')==data.encode()
    elif b'\r\n' in raw:
        assert raw.count(b'\r\n')==raw.count(b'\n')
        code=code.replace(b'\n',b'\r\n')
    if raw.startswith(b'\xef\xbb\xbf'):code=b'\xef\xbb\xbf'+code
    put(root/path,code)
after=scan(root)
changes={k:v for k,v in sorted(after.items())if before.get(k)!=v}
assert set(changes)==set(edits)|set(new) and set(before)<=set(after)
revision_headers=b['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
