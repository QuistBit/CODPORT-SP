"""Private E0410 dynamic animation definitions on the exact E0409 source."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0408')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0407/candidate-src'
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
assert aggregate(source)['sha256']=='46aa64d8b310d9081b5fed6deefc91b7f5a89f8dc08d3e203db4a46a49d2553c'
if not stage.exists():shutil.copytree(base,stage)
def before(x,y):return x,y+'\n'+x
def part(name):return (e/(name+'.inc')).read_text(encoding='utf-8').strip()+'\n'
v='game/cod1_gsc/'
apply(v+'gsc_fixture.h',[
 ('uint32_t method,tree_index,declared_count;', 'uint32_t method,tree_index,declared_count,compiled_count;'),
 (' * not the compiled native size. Tree indices are one-based in this namespace.', ' * compiled_count includes the root and retained implicit leaves. Tree indices are one-based.')])
apply(v+'gsc_fixture.c',[
 ('typedef struct {char tree[64];uint32_t declared_count;uint64_t source_token;} AnimationNamespaceCatalog;',
  part('type')+'typedef struct {char tree[64];uint32_t declared_count;uint64_t source_token;DynamicTreeDefinition definition;} AnimationNamespaceCatalog;'),
 ('    return q->method==GSC_ANIMATION_USE_TREE&&def&&def->token==q->definition_identity&&',
  '''    if(!q->tree_index||q->tree_index>r->program->map_animation_names.count)return 0;
    const AnimationNamespaceCatalog *c=&r->animation_namespace.catalogs[q->tree_index-1];
    return q->method==GSC_ANIMATION_USE_TREE&&def&&def->token==c->source_token&&
        c->definition.identity==q->definition_identity&&c->definition.count==q->compiled_count&&'''),
 ('        q.definition_identity=c->source_token;q.declared_count=c->declared_count;',
  '''        q.definition_identity=c->definition.identity;q.declared_count=c->declared_count;
        q.compiled_count=c->definition.count;
        if(!q.compiled_count||q.compiled_count>DYNAMIC_TREE_MAX)
            return rfail(r,line,"useAnimTree compiled size %u outside dynamic limit",q.compiled_count);''')])
apply(v+'gsc_vm_animation_namespace.inc',[
 before('static int animation_namespace_select_full(',part('prune')),
 before('    /* No borrowed catalog/input access follows the callback. */',
        '    if(r->program->entity_tree_selected&&!dynamic_tree_definitions(staged,catalogs))goto refused;')])
apply('game/gsc_host/g_cod1_gsc_test.c',[
 ('/* The provider owns the final compiled node count.', '/* The sealed request carries the compiled node count.'),
 ('GscTreeModelApply(GscTreeModel *m,unsigned nodes,const GscSession *s,','GscTreeModelApply(GscTreeModel *m,const GscSession *s,'),
 ('    if(!m||!q||!s||!current||!ctx||nodes>32|| (!!nodes != !!q->definition_identity))return 0;',
  '''    if(!m||!q||!s||!current||!ctx||q->compiled_count>32||
       (!!q->compiled_count != !!q->definition_identity))return 0;'''),
 ('input.nodes=nodes;input.gameTime=time;', 'input.nodes=q->compiled_count;input.gameTime=time;'),
 ('(nodes&&!result.revision)', '(q->compiled_count&&!result.revision)'),
 ('GscScriptModelTreeApply(unsigned nodes,const GscSession *s,','GscScriptModelTreeApply(const GscSession *s,'),
 ('    if (!q || nodes>32 || (!!nodes != !!q->definition_identity) ||',
  '    if (!q || q->compiled_count>32 || (!!q->compiled_count != !!q->definition_identity) ||'),
 ('GscTreeModelApply(m,nodes,s,q,current,ctx)', 'GscTreeModelApply(m,s,q,current,ctx)')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
