"""Private E0418 private playback transport on exact E0417 inputs."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0416')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0415/candidate-src'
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
assert aggregate(source)['sha256']=='ca407e892095a07193853aa6f9e3873411e22d51b22caf1e6fa8b1c104006c46'
if not stage.exists():shutil.copytree(base,stage)
def read(name):return (e/name).read_text(encoding="utf-8-sig").rstrip()
def create(name,text):
    p=game/name
    data=text.rstrip().encode()+b'\n'
    assert not (base/p).exists()
    if (stage/p).exists():assert (stage/p).read_bytes()==data
    (stage/p).write_bytes(data)
import re
kernel=Path("docs/optimization/native-game-runtime/evidence/iteration-0412/normal.h").read_text(encoding="utf-8")
kernel=kernel[kernel.index('#include'):].replace('#include "cod1_', '#include "../qcommon/cod1_')
kernel=re.sub(r'\b(EntityScripted|EntityCatalog|NormalStart|Cancel|ValidTree|SelectLeaf|NormalConstruct|NormalStop)\b',r'CDP\1',kernel)
create('server/sv_cod1_play_api.inc',kernel+'\n'+read('assets.inc')+'\n'+read('ops.inc'))
create('game/gsc_host/g_cod1_entity_playback.inc',read('game.inc'))
apply('game/q_shared.h',[('#define COD1_STATE_ABI 80 /* Paired script model refresh and tree ownership. */',
                           '#define COD1_STATE_ABI 81 /* Script tree commands, resources and clock. */')])
apply('game/cod1_dobj.h',[('#define COD1_DOBJ_VERSION 1u',read('wire.h')+'\n\n#define COD1_DOBJ_VERSION 1u')])
args='(const cod1PlayRequest_t *,const cod1PlayLayout_t *,cod1PlayResult_t *,cod1PlayBatch_t *);'
for path,prefix in [('game/g_local.h','trap'),('server/server.h','SV')]:
    key='int '+prefix+'_Cod1DObjScriptModel('
    apply(path,[(key,'int '+prefix+'_Cod1DObjPlayback'+args+'\n'+key)])
apply('game/g_syscalls.c',[('int trap_Cod1DObjScriptModel(',
    '''int trap_Cod1DObjPlayback(const cod1PlayRequest_t *input,const cod1PlayLayout_t *layout,
                          cod1PlayResult_t *out,cod1PlayBatch_t *batch) {
    return syscall(G_COD1_DOBJ_PLAYBACK,input,layout,out,batch);
}

int trap_Cod1DObjScriptModel(''')])
apply('server/sv_game.c',[('\tcase G_COD1_DOBJ_SCRIPT_MODEL:',
    '''\tcase G_COD1_DOBJ_PLAYBACK:
\t\tif (!gvm || currentVM != gvm || !gvm->dllHandle || !gvm->entryPoint)
\t\t\treturn COD1_DOBJ_UNAVAILABLE;
\t\treturn SV_Cod1DObjPlayback(VMA(1),args[2]?VMA(2):NULL,VMA(3),args[4]?VMA(4):NULL);
\tcase G_COD1_DOBJ_SCRIPT_MODEL:''')])
apply('server/sv_cod1_dobj.inc',[
    ('typedef struct cdPlayback_s cdPlayback_t;','''typedef struct cdAssets_s cdAssets_t;
static void CDPA_Release(cdAssets_t *);
typedef struct cdPlayback_s cdPlayback_t;'''),
    ('    cdPlayback_t *playback;','    cdPlayback_t *playback;\n    cdAssets_t *assets;'),
    ('        tree->playback = NULL;','        tree->playback = NULL;tree->assets = NULL;'),
    ('        CDP_Destroy(cdRetired->playback);','        CDP_Destroy(cdRetired->playback);\n        CDPA_Release(cdRetired->assets);'),
    ('#include "sv_cod1_dobj_query.inc"','#include "sv_cod1_dobj_query.inc"\n#include "sv_cod1_play_api.inc"')])
apply('server/sv_cod1_script_playback.inc',[('struct cdPlayback_s {','''struct cdPlayback_s {
    uint64_t cursor;
    unsigned activeClip,stepped,pending;
    int time;''')])
apply('game/g_cod1_entity_host.h',[('} GscTreeModel;','} GscTreeModel;\n'+read('state.h'))])
apply('game/gsc_host/g_cod1_script_model_thread.inc',[
    ('GscTreeModel tree;} ScriptModelThreadOwner;','GscTreeModel tree;GscScriptPlayback playback;} ScriptModelThreadOwner;'),
    ('    r->releasing=r->loading=0;','    memset(&r->playback,0,sizeof(r->playback));\n    r->releasing=r->loading=0;'),
    ('GscTreeModel *G_Cod1ScriptTreeAcquire(const GscEntityRef *input) {',
     '''GscScriptPlayback *G_Cod1ScriptPlayback(const GscEntityRef *ref,const GscTreeModel *model) {
    if (!G_Cod1ScriptTreeCurrent(ref,model)) return NULL;
    return &scriptModelThreads[ref->slot].playback;
}
GscTreeModel *G_Cod1ScriptTreeAcquire(const GscEntityRef *input) {''')])
apply('game/gsc_host/g_cod1_gsc_test.c',[
    ('    else m->revision=result.revision;', '''    else {
        if (result.revision!=seal.revision) {
            GscScriptPlayback *play=G_Cod1ScriptPlayback(&q->entity,m);
            if (!play) return 0;
            play->cursor=0;
            memset(&play->space,0,sizeof(play->space));
        }
        m->revision=result.revision;
    }'''),
    ('#include "g_cod1_map_animation_namespace.inc"','#include "g_cod1_entity_playback.inc"\n#include "g_cod1_map_animation_namespace.inc"')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
