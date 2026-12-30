"""E0431. Direct-parent order over the existing candidate."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0429')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0427/clock/candidate-src'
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
assert aggregate(source)['sha256']=='d439d5f3276416e035054b14d9e4566e9cf831fc3e8ad02b9149d720b98deb00'
if __name__=='verify':assert stage.is_dir()
elif not stage.exists():shutil.copytree(base,stage)
def read(name):return (e/name).read_text(encoding="utf-8-sig").rstrip()
v='game/cod1_gsc/'
h='game/gsc_host/'
def before(tag,s):return (tag,s+'\n'+tag)
def add(tag,s):return (tag,tag+'\n'+s)
apply(h+'g_cod1_entity_links.inc',[
 before('static int EntityLinkPrivate(',read('turn.inc')),
 add('static int EntityLinkPrivate(const void*p,size_t n){return',' ActorOverlap(p,n,entityVisits,sizeof(entityVisits))||'),
 add('static void EntityLinksReset(void){',' memset(entityVisits,0,sizeof(entityVisits));')])
apply(h+'g_cod1_entity_host.c',[
 before('static int EntityLinksRetire(const GscEntityRef*,int);','static void EntityVisitBorn(const GscEntityRef*);'),
 add('    ++cod1EntityGeneration[slot];','    EntityVisitBorn(&previous);')])
apply('game/g_cod1_entity_host.h',[
 add('int G_Cod1EntityLinkRunEntity(gentity_t*);','int G_Cod1EntityFrameSlot(int,void (*)(int,gentity_t *));')])
s=(base/'src/game/g_main.c').read_text(encoding="utf-8")
a=s.index('    if (g_frameSliceStage == G_FRAME_ENTITIES) {')
b=s.index('    if (g_frameSliceBudget) return COD1_FRAME_TAIL;',a)
old=s[a:b].rstrip()
new=old.replace('g_frameSliceEntity','g_frameSliceCursor').replace('            G_RunFrameEntity(i,ent);',read('loop.inc'))
assert old.count('g_frameSliceEntity')==5 and "G_Cod1EntityFrameSlot" in new
apply('game/g_main.c',[
 ('static int g_frameSliceStage,g_frameSliceTime,g_frameSliceEntity;', 'static int g_frameSliceStage,g_frameSliceTime,g_frameSliceCursor;\nstatic int g_frameSliceEntity=-1;'),
 ('    g_frameSliceEntity = 0;', '    g_frameSliceCursor = 0;'),
 before('\tg_frameSliceStage = G_FRAME_CLOSED;\n#if defined(COD1_GSC_TEST_WIP)', '\tg_frameSliceEntity = -1;'),
 before('static int G_RunFrameSliceImpl(int levelTime,int budgetMs) {',read('owner.inc')+'\n'),
 before('    if (g_frameSliceStage == G_FRAME_CLOSED || g_frameSliceTime != levelTime) {','    if (g_frameSliceEntity>=0) return COD1_FRAME_MORE;'),
 (old,new)])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
if __name__=='verify':assert manifest==json.loads((w/'source.json').read_bytes())
else:(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
