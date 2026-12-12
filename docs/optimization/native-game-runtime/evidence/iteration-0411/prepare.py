"""Private E0413 script model lifetime on the exact E0412 source."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0411')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0410/candidate-src'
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
assert aggregate(source)['sha256']=='435cfb9c5da9e977d9b26a5385fd50827bcc798e4be3c70e2ed4c35190dfd8c8'
if not stage.exists():shutil.copytree(base,stage)
apply('game/g_cod1_entity_host.h',[
 ('int G_Cod1EntityFree( const GscEntityRef *entity );',
  '''int G_Cod1EntityFree( const GscEntityRef *entity );
/* Last rejectable resource operation before the allocation is cleared. */
int G_Cod1ScriptTreeBeforeClear(const GscEntityRef *);''')])
apply('game/gsc_host/g_cod1_entity_host.c',[
 ('         !ScriptTreeRelease(&entity) ||\n',''),
 ('    if ( cod1ActorEngineSceneBusyEpoch == epoch ) cod1ActorEngineSceneBusyEpoch = 0;',
  '''    /* A completed map end and the following map begin can see the same
     * numeric epoch. Only the successful owner consumes its scene mark. */
    if (status && cod1EntityEpoch==epoch && cod1EntityActive==active && scriptModelScene==epoch)
        scriptModelScene=0;
    if ( cod1ActorEngineSceneBusyEpoch == epoch ) cod1ActorEngineSceneBusyEpoch = 0;'''),
 ('int G_Cod1EntityFree( const GscEntityRef *input ) {',
  '''int G_Cod1ScriptTreeBeforeClear(const GscEntityRef *ref) {
    /* The caller checked the allocation after all other free guards. The
     * paired free cannot re-enter GAME. Check ownership after any dispatch. */
    if (!ref || ref->slot>=MAX_GENTITIES) return 0;
    if (!scriptModelThreads[ref->slot].tree.key.lease) return 1;
    return ScriptTreeRelease(ref) && G_Cod1EntitySameAllocation(ref) &&
        !g_entities[ref->slot].neverFree;
}

int G_Cod1EntityFree( const GscEntityRef *input ) {''')])
apply('game/g_utils.c',[
 ('        G_Cod1NativeGrenadeBeforeFree(&cod1FreeRef);',
  '''        if (!G_Cod1ScriptTreeBeforeClear(&cod1FreeRef)) return;
        G_Cod1NativeGrenadeBeforeFree(&cod1FreeRef);''')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
