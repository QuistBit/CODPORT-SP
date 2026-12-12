"""Private E0416 model before tree on exact E0415 inputs."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0414')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0413/candidate-src'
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
assert aggregate(source)['sha256']=='783b6cabba1f7aff5749aace7f1f2e62f69019b8332e85445af8766308a4ed86'
if not stage.exists():shutil.copytree(base,stage)
apply('game/gsc_host/g_cod1_script_model_thread.inc',[
 ('GscTreeModel *G_Cod1ScriptTreeAcquire(const GscEntityRef *input) {',
  '''/* Both SetModel and the tree selector may be first. Reserve only the
 * identity here. The first refresh publishes the actual fields once. */
static int ScriptTreeBeginLease(const GscEntityRef *ref,ScriptModelThreadOwner *r) {
    if (r->tree.key.lease || scriptModelSerial==UINT64_MAX) return 0;
    r->tree.key.epoch=ref->epoch;r->tree.key.generation=ref->generation;
    r->tree.key.slot=ref->slot;r->tree.key.lease=++scriptModelSerial;r->tree.script=1;
    return 1;
}
GscTreeModel *G_Cod1ScriptTreeAcquire(const GscEntityRef *input) {'''),
 ('''        if (scriptModelSerial==UINT64_MAX) return NULL;
        r->tree.key.epoch=ref.epoch;r->tree.key.generation=ref.generation;
        r->tree.key.slot=ref.slot;r->tree.key.lease=++scriptModelSerial;r->tree.script=1;''',
  '''        if (!ScriptTreeBeginLease(&ref,r)) return NULL;''')])
apply('game/gsc_host/g_cod1_entity_host.c',[
 ('/* Only a bound owner enters here. Registration failures are before the',
  '''static int ScriptSetModelReady(const GscEntityRef *ref,ScriptModelThreadOwner *r) {
    if (!G_Cod1ScriptFrameEntered()) return 0;
    if (r->tree.key.lease) return G_Cod1ScriptTreeCurrent(ref,&r->tree);
    return !r->loading && !r->releasing && r->kind==1 &&
        ScriptModelThreadCurrent(ref,ref->generation);
}

/* A spawn receipt is required. Registration failures are before the'''),
 ('if (!model || !G_Cod1ScriptFrameEntered() || !G_Cod1ScriptTreeCurrent(&ref,&r->tree)) return 0;',
  'if (!model || !ScriptSetModelReady(&ref,r)) return 0;'),
 ('if (!r->loading || lease!=r->tree.key.lease) return 0;',
  '''if (!r->loading || lease!=r->tree.key.lease ||
            memcmp(&r->owner,&ref,sizeof(ref))) return 0;'''),
 ('''        if (index<=0 || index>=MAX_MODELS || !path || !G_Cod1ScriptFrameEntered() ||
            level.time!=now || level.framenum!=frame || r->tree.revision!=revision ||
            !G_Cod1ScriptTreeCurrent(&ref,&r->tree)) return 0;
    }
    ActorNativeStaticInvalidateSource(&ref);''',
  '''        if (index<=0 || index>=MAX_MODELS || !path || strlen(path)>=sizeof(((cod1ScriptModelRequest_t*)0)->path) ||
            level.time!=now || level.framenum!=frame || r->tree.revision!=revision ||
            !ScriptSetModelReady(&ref,r)) return 0;
    }
    if (!lease) {
        if (!ScriptTreeBeginLease(&ref,r)) return 0;
        lease=r->tree.key.lease;
    }
    ActorNativeStaticInvalidateSource(&ref);'''),
 ('''    if (scriptModelThreads[ref->slot].tree.key.lease) {
        if (ScriptTreeSetModel(ref,model)) return 1;
        EntityError(error,size,"script model owner refused model refresh");
        return 0;
    }
    index = G_Cod1TurretFactorySetModel( ref, model, error, size );
    if ( index >= 0 ) return index;''',
  '''    if (!scriptModelThreads[ref->slot].tree.key.lease) {
        index = G_Cod1TurretFactorySetModel( ref, model, error, size );
        if ( index >= 0 ) return index;
    }
    if (scriptModelThreads[ref->slot].tree.key.lease || scriptModelThreads[ref->slot].born) {
        if (ScriptTreeSetModel(ref,model)) return 1;
        EntityError(error,size,"script model owner refused model refresh");
        return 0;
    }''')])
apply('server/sv_cod1_dobj.inc',[
 ('    cdChangedEpoch = tree ? tree->key.epoch : old->key.epoch;',
  '''    /* A script model can be published before it has any tree. On
     * removal the previous server view still owns the live reference. */
    cdChangedEpoch = tree ? tree->key.epoch : old ? old->key.epoch :
        model ? model->key.epoch : s->server.model->key.epoch;'''),
 ('(s->server.tree && s->server.model != m)', '((s->server.tree || s->script) && s->server.model != m)'),
 ('CDT_Set(key->slot, tree, tree ? m : NULL);','CDT_Set(key->slot, tree, (tree || s->script) ? m : NULL);'),
 ('            !CS_KeyEqual(&v->tree->key,&v->model->key) ||',
  '''            (v->tree ? !CS_KeyEqual(&v->tree->key,&v->model->key) :
                (!cdTrees[slot].script || cdTrees[slot].script!=v->model->entity ||
                 !CS_KeyEqual(&cdTrees[slot].scriptKey,&v->model->key))) ||'''),
 ('    if (s->owner) CDT_Set(slot, model ? s->owner : NULL, model);',
  '    if (s->owner || s->server.model) CDT_Set(slot, model ? s->owner : NULL, model);'),
 ('    CDT_ReplaceModel(input.key.slot, cod1DObjInstances[input.key.slot]);',
  '''    if (script && !cdTrees[input.key.slot].owner)
        CDT_Set(input.key.slot, NULL, cod1DObjInstances[input.key.slot]);
    else CDT_ReplaceModel(input.key.slot, cod1DObjInstances[input.key.slot]);'''),
 ('if (s->owner && old) CDT_Set(q.key.slot,s->owner,NULL);',
  'if (old) CDT_Set(q.key.slot,s->owner,NULL);')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
