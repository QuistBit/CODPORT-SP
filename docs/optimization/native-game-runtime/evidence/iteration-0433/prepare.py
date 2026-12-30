"""E0435 isolated ENGINE proposal. Apply only to the pinned prior candidate."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0433')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0432/compact/candidate-src'
stage=w/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
source=index(base)
assert aggregate(source)['sha256']=='5689bfefe683a9f126661e95da05e84ba8daffa99c2d12550cd6baa10ecd5262'
if not stage.exists() and __name__!='verify':shutil.copytree(base,stage)
def change(name,pairs):
    p=Path('src')/('qcommon' if name=='cod1_dobj_bone_query.h' else 'server')/name
    data=(base/p).read_bytes()
    for before,after in pairs:
        old=before.encode()
        if old not in data:old=old.replace(b'\n',b'\r\n')
        assert data.count(old)==1,(name,before[:50],data.count(old))
        data=data.replace(old,after.encode())
    if __name__=='verify':assert (stage/p).read_bytes()==data
    else:(stage/p).write_bytes(data)
previous=Path('docs/optimization/native-game-runtime/evidence/iteration-0432/rows.inc').read_text(encoding='utf-8-sig')
before=previous[previous.index('/* Return a borrowed row'):].rstrip()
after=(e/'read.inc').read_text(encoding='utf-8-sig').rstrip()
change('sv_cod1_play_api.inc',[(before,after)])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
if __name__=='verify':assert manifest==json.loads((w/'source.json').read_bytes())
else:(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
