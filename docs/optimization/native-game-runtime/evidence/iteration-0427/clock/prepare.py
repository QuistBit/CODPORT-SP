"""Preserve logical time and send a physical copy only to the selected map host."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0427/clock')
e=Path(__file__).resolve().parent
base=w.parent/'joint/candidate-src'
stage=w/'candidate-src'
game=Path('src')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
def apply(name, changes):
    p=game/name
    data=(base/p).read_bytes()
    for before,after in changes:
        x=before.encode()
        if x not in data:
            x=x.replace(b'\n',b'\r\n')
        if x not in data:
            import re
            hits=re.findall(rb'\r?\n'.join(re.escape(part) for part in before.encode().split(b'\n')),data)
            assert len(hits)==1,(p,before[:60])
            x=hits[0]
        assert data.count(x)==1,(p,before)
        y=after.encode()
        if b'\r\n' in x:y=y.replace(b'\n',b'\r\n')
        data=data.replace(x,y)
    if (stage/p).read_bytes() not in (data,(base/p).read_bytes()):
        raise RuntimeError(f'Preserving different local file {p}')
    if __name__=='verify':assert (stage/p).read_bytes()==data,p
    else:(stage/p).write_bytes(data)
source=index(base)
assert aggregate(source)['sha256']=='ebc5ebfbed57498f9ad9f319c76f16a7b4d1a4be4299cb5ebb8c0395373feebe'
if __name__=='verify':assert stage.is_dir()
elif not stage.exists():shutil.copytree(base,stage)
def read(name):return (e/name).read_text(encoding="utf-8-sig").rstrip()
v='game/cod1_gsc/'
h='game/gsc_host/'
def before(tag,s):return (tag,s+'\n'+tag)
apply(v+'gsc_session_entity_links.inc',[
 before('static int session_entity_link(',read('adapter.inc')),
 before(' lease.session=s;lease.id=', ' if(s->root_map_enabled)return session_map_entity_link(s,input,error,cap,current,context);')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
if __name__=='verify':assert manifest==json.loads((w/'source.json').read_bytes())
else:(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
