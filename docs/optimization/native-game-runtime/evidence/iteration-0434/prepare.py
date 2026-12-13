"""E0436 isolated paired proposal. Apply only to the pinned prior candidate."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0434')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0433/candidate-src'
stage=w/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
source=index(base)
assert aggregate(source)['sha256']=='51f82f3490f07feb33e2ea688478772bcc875eb3e7e0aca3c35f4894f37e4ee3'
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
def prefix(path,mark,text):change(path,[(mark,text+'\n'+mark)])
previous=Path('docs/optimization/native-game-runtime/evidence/iteration-0433/read.inc').read_text(encoding='utf-8-sig').rstrip()
change('server/sv_cod1_play_api.inc',[(previous,body('server.inc'))])
change('game/q_shared.h',[('#define COD1_STATE_ABI 82 /* Script tree commands, resources and clock. */','#define COD1_STATE_ABI 83 /* Paired script tag queries. */')])
prefix('game/cod1_dobj.h','#define COD1_DOBJ_VERSION 1u',body('api.inc')+'\n')
for name,mark,key in [('server/server.h','SV','SV'),('game/g_local.h','trap','trap')]:
    prefix(name,'int '+mark+'_Cod1DObjPlayback(', 'int '+key+'_Cod1DObjScriptTag(const cod1ScriptTagRequest_t *,cod1ScriptTagResult_t *);')
prefix('server/sv_game.c','\tcase G_COD1_DOBJ_PLAYBACK:','''\tcase G_COD1_DOBJ_SCRIPT_TAG:
\t\tif (!gvm || currentVM != gvm || !gvm->dllHandle || !gvm->entryPoint)
\t\t\treturn COD1_DOBJ_UNAVAILABLE;
\t\treturn SV_Cod1DObjScriptTag(VMA(1),VMA(2));''')
prefix('game/g_syscalls.c','int trap_Cod1DObjPlayback(','''int trap_Cod1DObjScriptTag(const cod1ScriptTagRequest_t *in,cod1ScriptTagResult_t *out) {
    return syscall(G_COD1_DOBJ_SCRIPT_TAG,in,out);
}
''')
prefix('game/g_cod1_entity_host.h','int G_Cod1ScriptPlayingSet(','''int G_Cod1ScriptTag(const GscEntityRef *,const GscTreeModel *,const char *,int,cod1ScriptTagResult_t *);''')
h='game/gsc_host/'
prefix(h+'g_cod1_script_model_thread.inc','/* Actual supported spawn',body('game.inc')+'\n')
mark='static int GscTreeModelApply('
change(h+'g_cod1_gsc_test.c',[(mark,body('owner.inc')+'\n\n'+mark),('''    else {
        if (result.revision!=seal.revision) {
            GscScriptPlayback *play=G_Cod1ScriptPlayback(&q->entity,m);
            if (!play) return 0;
            play->cursor=0;play->pending=0;
            if(!G_Cod1ScriptPlayingSet(&q->entity,m))return 0;
            memset(&play->space,0,sizeof(play->space));
        }
        m->revision=result.revision;
    }''','''    else return GscTreeCommit(m,q,result.revision);''')])
change(h+'g_cod1_entity_playback.inc',[
('''        in.space.runtime=q->runtime_identity;in.space.program=q->program_identity;
        in.space.catalog=q->catalog_identity;in.space.index=q->tree_index;
        in.space.nodes=q->compiled_count;in.space.definition=q->definition_identity;''','''        cod1PlaySpace_t selected=GscTreeSpace(q);
        if (memcmp(&selected,&in.space,sizeof(selected))) return 0;'''),
('state!=G_Cod1ScriptPlayback(&q->entity,model) || state->cursor!=in.cursor) return 0;',
 'state!=G_Cod1ScriptPlayback(&q->entity,model) || state->cursor!=in.cursor ||\n        memcmp(&state->space,&in.space,sizeof(in.space))) return 0;'),
('''        state->cursor!=in.cursor) return 0;
    state->cursor=out.cursor;state->space=in.space;''','''        state->cursor!=in.cursor || memcmp(&state->space,&in.space,sizeof(in.space))) return 0;
    state->cursor=out.cursor;''')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
if __name__=='verify':assert manifest==json.loads((w/'source.json').read_bytes())
else:(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
