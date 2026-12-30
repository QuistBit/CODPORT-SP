"""Private E0409 script model ownership on the exact E0408 source."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0407')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0406/candidate-src'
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
assert aggregate(source)['sha256']=='7386b1dba82107abdf3520bb80e72739c34c8c1ca5c470797f9a3a27ecc632fe'
if not stage.exists():shutil.copytree(base,stage)
def before(x,y):return x,y+'\n'+x
def part(name):return (e/(name+'.inc')).read_text(encoding='utf-8').strip()+'\n'
def span(name,a,b):
    t=(base/game/name).read_text(encoding="utf-8")
    n=t.index(a)
    return t[n:t.index(b,n+len(a))]
apply('game/cod1_dobj.h',[before('#define COD1_DOBJ_VERSION 1u',part('api'))])
apply('game/q_shared.h',[('#define COD1_STATE_ABI 79 /* Paired Entity DObj trees and full frame completion. */',
    '#define COD1_STATE_ABI 80 /* Paired script model refresh and tree ownership. */')])
apply('game/g_local.h',[before('int trap_Cod1DObjBuild(', 'int trap_Cod1DObjScriptModel(const cod1ScriptModelRequest_t *, cod1ScriptModelResult_t *);')])
apply('game/g_syscalls.c',[before('int trap_Cod1DObjBuild(','''int trap_Cod1DObjScriptModel(const cod1ScriptModelRequest_t *request, cod1ScriptModelResult_t *out) {
    return syscall(G_COD1_DOBJ_SCRIPT_MODEL, request, out);
}
''')])
apply('server/server.h',[before('int SV_Cod1DObjBuild(','int SV_Cod1DObjScriptModel(const cod1ScriptModelRequest_t *, cod1ScriptModelResult_t *);')])
apply('server/sv_game.c',[before('\tcase G_COD1_DOBJ_TREE:', '''\tcase G_COD1_DOBJ_SCRIPT_MODEL:
\t\tif (!gvm || currentVM != gvm || !gvm->dllHandle || !gvm->entryPoint)
\t\t\treturn COD1_DOBJ_UNAVAILABLE;
\t\treturn SV_Cod1DObjScriptModel(VMA(1),VMA(2));''')])
dobj='server/sv_cod1_dobj.inc'
apply(dobj,[
 before('#include "sv_cod1_dobj_pool.h"','#include "../game/bg_cod1_script_entity.h"'),
 ('    unsigned nodes;\n    unsigned char regions[];', '    unsigned nodes, available;\n    unsigned char regions[];'),
 before('    cdTreeView_t server, client;', '''    cdTree_t *owner;
    sharedEntity_t *script;
    cod1SpatialActorKey_t scriptKey;
    int scriptIndex;'''),
 ('static int CDT_Active(unsigned slot) { return cdTrees[slot].server.tree != NULL; }',
 '''static uint64_t cdScriptEpoch;
static unsigned cdScriptCount;
static int CDT_Active(unsigned slot) { return cdTrees[slot].owner || cdTrees[slot].script; }'''),
 (span(dobj,'static void CDT_Set(','/* Selection changes'),part('bank')+'\n'),
 (span(dobj,'    if (!key || !CS_KeyValid(key)','    if (cod1DObjMutation == UINT64_MAX)'),part('select')),
 ('        tree->nodes = nodes;', '        tree->nodes = nodes; tree->available = 0;'),
 before('        s->client = s->server;', '''        if (s->client.tree && (s->client.tree!=s->server.tree ||
            s->client.bank!=s->server.bank)) s->client.tree->available=s->client.bank;'''),
 ('    if (s->server.tree) CDT_Set(slot, model ? s->server.tree : NULL, model);',
  '    if (s->owner) CDT_Set(slot, model ? s->owner : NULL, model);'),
 before('static int CD_Eligible(',part('server')),
 before('    if (cdChangedEpoch && cdChangedEpoch != key->epoch)', '''    if (cdTrees[slot].script || (cdScriptEpoch && cdScriptEpoch!=key->epoch))
        return COD1_DOBJ_STALE;'''),
 ('        CD_Eligible(key, &current) == COD1_DOBJ_OK && current == entity;',
  '''        (cdScriptBuild ? CD_ScriptEligible(cdScriptBuild,&current) : CD_Eligible(key, &current)) == COD1_DOBJ_OK &&
        current == entity;'''),
 before('        CDT_ReplaceModel(i, NULL);','        CD_ScriptRelease(&cdTrees[i]);'),
 ('int SV_Cod1DObjBuild(const cod1DObjBuild_t *request, cod1DObjSummary_t *summary) {',
  '''static int CD_BuildModel(const cod1DObjBuild_t *request, cod1DObjSummary_t *summary,
                         const cod1ScriptModelRequest_t *script) {'''),
 ('    status = CD_Eligible(&input.key, &entity);',
  '    status = script ? CD_ScriptEligible(script,&entity) : CD_Eligible(&input.key, &entity);'),
 before('    cod1DObjPendingKey = input.key;', '''    cdScriptBuild=script;
    cdScriptFrame=script ? SV_Cod1DObjFrameWorkCurrent().generation : 0;'''),
 before('    cod1DObjBuildBusy = 0; cod1DObjBuildCancelled = 0;', '    cdScriptBuild=NULL;cdScriptFrame=0;'),
 before('int SV_Cod1DObjFree(',part('apply')),
 before('    /* Absence is a cancellation', '''    if (cdTrees[input.key.slot].script) {
        cdTreeSlot_t *s=&cdTrees[input.key.slot];
        if (!CS_KeyEqual(&s->scriptKey,&input.key) || !CS_TableReady() ||
            input.key.slot>=(unsigned)sv.num_entities || SV_GentityNum(input.key.slot)!=s->script ||
            s->script->s.number!=(int)input.key.slot || (object && !CD_Associated(object)))
            return COD1_DOBJ_STALE;
        CD_ScriptRelease(s);
        if (!object) { CDT_ReplaceModel(input.key.slot,NULL); CD_Mutated(); }
    }'''),
 ('    if (!cod1DObjEpoch && !cod1DObjBuildBusy && !cdChangedCount) return COD1_DOBJ_OK;',
  '''    if (cdScriptEpoch && input.epoch!=cdScriptEpoch) return COD1_DOBJ_STALE;
    if (!cod1DObjEpoch && !cod1DObjBuildBusy && !cdChangedCount && !cdScriptCount) return COD1_DOBJ_OK;''')])
eh='game/gsc_host/g_cod1_entity_host.c'
gt='game/gsc_host/g_cod1_gsc_test.c'
apply('game/g_cod1_entity_host.h',[before('#include "g_cod1_actor.h"', '''typedef struct {
    cod1SpatialActorKey_t key;
    uint64_t topology, revision;
    int script;
} GscTreeModel;
GscTreeModel *G_Cod1ScriptTreeAcquire(const GscEntityRef *);
int G_Cod1ScriptTreeCurrent(const GscEntityRef *,const GscTreeModel *);''')])
apply(gt,[
 (span(gt,'/* Owner storage must survive current()', 'static int GscTreeModelCurrent('),
  '''/* The provider owns the final compiled node count. A script lease can exist
 * without topology. Other owners still require the resident model. */
'''),
 ('        m->key.lease && m->topology && G_Cod1EntitySameAllocation(&q->entity) &&',
  '''        m->key.lease && (m->script ? G_Cod1ScriptTreeCurrent(&q->entity,m) : m->topology!=0) &&
        G_Cod1EntitySameAllocation(&q->entity) &&'''),
 before('#include "g_cod1_actor_methods_game.inc"',part('route'))])
apply('game/gsc_host/g_cod1_script_model_thread.inc',[
 ('unsigned nativeContents;} ScriptModelThreadOwner;', 'unsigned nativeContents;int loading,releasing;GscTreeModel tree;} ScriptModelThreadOwner;'),
 before('/* Actual supported spawn(model/origin)',part('owner'))])
apply('game/gsc_host/g_cod1_actor_dobj.inc',[
 before('    if ( !present ) return 1;', '    if (epoch && scriptModelScene==epoch) present=1;')])
apply(eh,[
 before('#include "g_cod1_script_model_thread.inc"','#include "../g_cod1_actor_read_phase.h"'),
 before('        /* A reset callback may have explicitly freed every old lease first.',
        '        if (scriptModelScene==epoch) return 0;'),
 before('    G_Cod1PlayerLifetimeBeforeBirth(ent,&previous);',
        '''    if (!ScriptTreeRelease(&previous)) { G_Error("script model cleanup refused before birth"); return; }'''),
 before('         !G_Cod1EntityLinksBeforeFree(&entity) ||','         !ScriptTreeRelease(&entity) ||'),
 before('static int EntitySetModel( void *user, const GscEntityRef *ref,',part('model')),
 before('    index = G_Cod1TurretFactorySetModel( ref, model, error, size );',
        '''    if (scriptModelThreads[ref->slot].tree.key.lease) {
        if (ScriptTreeSetModel(ref,model)) return 1;
        EntityError(error,size,"script model owner refused model refresh");
        return 0;
    }''')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
