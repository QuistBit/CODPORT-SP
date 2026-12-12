"""Private E0417 script tree playback owner on exact E0416 inputs."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0415')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0414/candidate-src'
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
        assert data.count(x)==1,(p,before)
        y=after.encode()
        if b'\r\n' in x:y=y.replace(b'\n',b'\r\n')
        data=data.replace(x,y)
    if (stage/p).read_bytes() not in (data,(base/p).read_bytes()):
        raise RuntimeError(f'Preserving different local file {p}')
    (stage/p).write_bytes(data)
source=index(base)
assert aggregate(source)['sha256']=='f13b9f0d7ad22d3d97be2400d5920c3cadee160c75cfff1806a0172e3ba6b9e5'
if not stage.exists():shutil.copytree(base,stage)
p=game/'server/sv_cod1_script_playback.inc'
data=(e/p.name).read_text(encoding="utf-8-sig").rstrip().encode()+b'\n'
assert not (base/p).exists()
if (stage/p).exists():assert (stage/p).read_bytes()==data
(stage/p).write_bytes(data)
apply('server/sv_cod1_dobj.inc',[
 ('typedef struct cdTree_s {','typedef struct cdPlayback_s cdPlayback_t;\ntypedef struct cdTree_s {\n    cdPlayback_t *playback;'),
 ('static int CDT_Select(','''#include "sv_cod1_dobj_frame_work.h"
#include "sv_cod1_script_playback.inc"

static int CDT_Select('''),
 ('        tree->next = NULL;','        tree->playback = NULL;\n        tree->next = NULL;'),
 ('        Z_Free(cdRetired);','        CDP_Destroy(cdRetired->playback);\n        Z_Free(cdRetired);'),
 ('#include "sv_cod1_dobj_frame_work.h"\n\nint SV_Cod1DObjTree','int SV_Cod1DObjTree')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
