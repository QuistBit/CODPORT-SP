"""Private E0408 paired tree bridge on the exact E0407 source."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0406')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0405/candidate-src'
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
assert aggregate(source)['sha256']=='b374b60f62cec7f894f71c2a95c83b2a9671c9d55d8a2862a0b9234f4ab17a45'
if not stage.exists():shutil.copytree(base,stage)
def before(x,y):return x,y+'\n'+x
def part(name):return (e/(name+'.inc')).read_text(encoding='utf-8').strip()+'\n'
apply('game/cod1_dobj.h',[before('#define COD1_DOBJ_VERSION 1u',part('api'))])
apply('game/q_shared.h',[('#define COD1_STATE_ABI 78 /* Paired positive-volume sight. No snapshot layout change. */',
    '#define COD1_STATE_ABI 79 /* Paired Entity DObj trees and full frame completion. */')])
apply('game/g_local.h',[before('int trap_Cod1DObjBuild(', 'int trap_Cod1DObjTree(const cod1TreeSelect_t *, cod1TreeResult_t *);')])
apply('game/g_syscalls.c',[before('int trap_Cod1DObjBuild(','''int trap_Cod1DObjTree(const cod1TreeSelect_t *request, cod1TreeResult_t *out) {
    return syscall(G_COD1_DOBJ_TREE, request, out);
}
''')])
apply('game/cod1_gsc/gsc_session.h',[before('int gsc_session_select_entity_tree(','''int gsc_session_entity_tree_physical(const GscSession *,const GscEntityTreeRequest *,
    GscEntityTreeCurrent,void *,int,int);''')])
apply('game/cod1_gsc/gsc_session.c',[
    ('GscEntityTreeHost entity_tree;', 'GscEntityTreeHost entity_tree;void *entity_tree_call;'),
    ('    int checking,cancelled;\n} SessionEntityTreeCall;', '    int checking,cancelled,claimed;\n} SessionEntityTreeCall;'),
    before('static int session_entity_tree_invoke(',part('session')),
    ('    if(!session_entity_tree_scope(&l,input))return 0;\n    ok=l.host.invoke(l.host.user,input,error,cap,session_entity_tree_current,&l);',
    '''    if(s->entity_tree_call||!session_entity_tree_scope(&l,input))return 0;
    s->entity_tree_call=&l;
    ok=l.host.invoke(l.host.user,input,error,cap,session_entity_tree_current,&l);
    s->entity_tree_call=NULL;''')])
apply('game/gsc_host/g_cod1_gsc_test.c',[before('#include "g_cod1_actor_methods_game.inc"',part('game'))])
apply('game/g_main.c',[
 ('void G_RunFrame( int levelTime );','int G_RunFrame( int levelTime );'),
 ('\t\tG_RunFrame( arg0 );\n\t\treturn 0;', '\t\treturn G_RunFrame( arg0 );'),
 ('void G_RunFrame(int levelTime){','int G_RunFrame(int levelTime){'),
 ('    if (G_OpenFrame(levelTime)) G_RunFrameSlice(levelTime,0);',
  '    return G_OpenFrame(levelTime) ? G_RunFrameSlice(levelTime,0) : COD1_FRAME_MORE;')])
apply('server/server.h',[before('int SV_Cod1DObjBuild(','''int SV_Cod1DObjTree(const cod1TreeSelect_t *, cod1TreeResult_t *);
int SV_Cod1TransferEntityTrees(void);''')])
apply('server/sv_game.c',[before('\tcase G_COD1_DOBJ_BUILD:', '''\tcase G_COD1_DOBJ_TREE:
\t\tif (!gvm || currentVM != gvm || !gvm->dllHandle || !gvm->entryPoint)
\t\t\treturn COD1_DOBJ_UNAVAILABLE;
\t\treturn SV_Cod1DObjTree(VMA(1),VMA(2));''')])
apply('server/sv_cod1_dobj.inc',[before('static void CD_CancelPending(void) {',part('server'))])
apply('server/sv_cod1_frame_work.inc',[
 ('    } else if (gvm && gvm->dllHandle && gvm->entryPoint &&', '''    } else if ((command == GAME_RUN_FRAME || command == GAME_RUN_FRAME_SLICE) &&
               gvm && gvm->dllHandle && gvm->entryPoint &&'''),
 ('    SV_ClearDObjFrameWork();\n    return result;', '''    /* The VM has returned, so currentVM may already be restored. Only
     * the unchanged physical owner may transfer on actual completion. */
    if (result == COD1_FRAME_DONE && svFrameSlice.running &&
        svDObjFrameWork.receipt.generation && svDObjFrameWork.vm == gvm &&
        svDObjFrameWork.receipt.serverId == sv.serverId && sv.state == SS_GAME &&
        !sv.restarting && svDObjFrameWork.receipt.gameTime == time &&
        svDObjFrameWork.receipt.command == command) {
        SV_ClearDObjFrameWork();
        if (!SV_Cod1TransferEntityTrees())
            Com_Error(ERR_DROP, "Entity tree transfer refused at completed frame %d", time);
    } else SV_ClearDObjFrameWork();
    return result;''')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
