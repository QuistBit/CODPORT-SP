"""E0447 isolated matched modules proposal. Apply only to the pinned prior candidate."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0445')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0443/candidate-src'
stage=w/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
source=index(base)
assert aggregate(source)['sha256']=='354de97ba087c10c261e06a4d4f7cfe95f7a2a60d8ed977d6801ed42546687d8'
if not stage.exists() and __name__!='verify':shutil.copytree(base,stage)
def change(name,pairs):
    p=Path(name) if name.startswith('tools/') else Path('src')/name
    data=(base/p).read_bytes()
    for before,after in pairs:
        old=before.encode()
        if old not in data:old=old.replace(b'\n',b'\r\n')
        assert data.count(old)==1,(name,before[:50],data.count(old))
        data=data.replace(old,after.encode())
    if __name__=='verify':assert (stage/p).read_bytes()==data
    else:(stage/p).write_bytes(data)
def body(k):return (e/k).read_text(encoding="utf-8-sig").rstrip()
versions=['tools/source-revisions/'+rev+'/game/q_shared.h' for rev in ('118C','453A')]
for name in versions:assert (base/name).read_bytes()==(base/'src/game/q_shared.h').read_bytes()
p='game/g_client.c'
src=(base/'src'/p).read_text(encoding='latin1')
a=src.index('VectorCopy( playerMins, ent->r.mins );',src.index('void ClientSpawn( gentity_t *ent ) {'))
b=src.index(';',src.index('client->ps.crouchMaxZ =',a))+1
mark='vec3_t playerMaxs = {18, 18, 48};'
change(p,[(mark,mark+'\n\n'+body('dimensions.inc')),(src[a:b],'G_PlayerSpawnDimensions( ent, client );')])
# The ordinary branch previously substituted a shorter standing box on
# return from a link and on the trace used when rising from crouch.
change('game/bg_cod1_stance_move.h',[
    ('static const float height[3]={70,50,24};','const float height[3]={s->maxs[2]-s->mins[2],50,24};')])
candidate=index(stage)
manifest={'revision_headers':{k:pin((stage/k).read_bytes()) for k in versions},'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
if __name__=='verify':assert manifest==json.loads((w/'source.json').read_bytes())
else:(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
