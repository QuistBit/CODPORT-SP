"""E0438 isolated GAME proposal. Apply only to the pinned prior candidate."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0436')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0435/candidate-src'
stage=w/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
source=index(base)
assert aggregate(source)['sha256']=='34b8ef233ce4bbdcfef4fc69674fc303ffc07128ed6476f68f9fcb34a7dc6613'
if not stage.exists() and __name__!='verify':shutil.copytree(base,stage)
def change(name,pairs):
    p=Path('src')/name
    data=(base/p).read_bytes()
    for before,after in pairs:
        old=before.encode()
        if old not in data:old=old.replace(b'\n',b'\r\n')
        assert data.count(old)==1,(name,before[:50],data.count(old))
        data=data.replace(old,after.encode())
    if __name__=='verify':assert (stage/p).read_bytes()==data
    else:(stage/p).write_bytes(data)
def body(k):return (e/k).read_text(encoding="utf-8-sig").rstrip()
change('game/g_cod1_player_lifetime.inc',[
    (' uint32_t previous_generation;', ''' uint32_t previous_generation;
 struct {
    uint64_t revision;
    float previous[3],scale[3],accumulated[3];
 } link;'''),
    ('#endif',body('owner.inc')+'\n#endif')])
change('game/g_client.c',[
    ('\tclient->ps.persistant[PERS_SPAWN_COUNT]++;','''\tclient->ps.persistant[PERS_SPAWN_COUNT]++;
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
\tCod1LinkPlayerSpawn( ent, cod1LifeSpawn );
#endif''')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
if __name__=='verify':assert manifest==json.loads((w/'source.json').read_bytes())
else:(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
