"""Apply the E0406 typed tree route over the E0405 source."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0404')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0403/candidate-src'
stage=w/'candidate-src'
game=Path('src/game')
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
assert aggregate(source)['sha256']=='49ebef539d1e39684123997532225a0e6d45160fd63a0c6ea5a145609f4aae29'
if not stage.exists():shutil.copytree(base,stage)
v='cod1_gsc/'
def insert(name,anchor):
    text=(e/name).read_text(encoding='utf-8').strip()
    return (anchor,text+'\n'+anchor)
apply(v+'gsc_fixture.h',[insert('tree_api.inc','int gsc_program_select_map_animation_namespace(')])
apply(v+'gsc_session.h',[
    ('int gsc_session_select_map_animation_namespace(', 'int gsc_session_select_entity_tree(GscSession *,const GscEntityTreeHost *,char *,size_t);\nint gsc_session_select_map_animation_namespace(')])
fields='GscEntityTreeHost entity_tree;'
key='GscTurretAnimationHost turret_animations;int turret_animations_enabled;'
apply(v+'gsc_fixture.c',[
    ('int turret_animations_selected,training_rigs_selected;', 'int turret_animations_selected,training_rigs_selected,entity_tree_selected;'),
    (key,key+fields+'const void *entity_tree_active;'),
    (' if(!g->turret_animations_selected)return -1;for(i=0;i<4;i++)',
     ''' /* Only the two dynamic tree descriptors are shared across providers. */
 if(!g->turret_animations_selected&&!g->entity_tree_selected)return -1;
 for(i=g->entity_tree_selected?2:0;i<4;i++)'''),
    ('    if(r->program->turret_animations_selected&&!r->turret_animations_enabled)',
     '''    if(r->program->entity_tree_selected&&!r->entity_tree.invoke)return rfail(r,0,"selected entity trees require a live provider");
    if(r->program->turret_animations_selected&&!r->turret_animations_enabled)'''),
    insert('tree_vm.inc','#include "gsc_vm_r232_turret_animations.inc"')])
apply(v+'gsc_vm_r232_turret_animations.inc',[
    ('    method=turret_animation_kind(descriptor);',
     '''    if(r->program->entity_tree_selected)
        return entity_tree_invoke(r,receiver,descriptor,args,argc,line);
    method=turret_animation_kind(descriptor);''')])
apply(v+'gsc_session_modules.inc',[
    ('    if(s->training_rigs&&!gsc_program_select_training_rigs(s->program))return 0;',
     '''    if(s->entity_tree.invoke&&!gsc_program_select_entity_tree(s->program)){
        session_message(error,cap,"entity tree program selection refused");return 0;
    }
    if(s->training_rigs&&!gsc_program_select_training_rigs(s->program))return 0;''')])
apply(v+'gsc_session.c',[
    (key,key+fields),
    insert('tree_session.inc','#include "gsc_session_r232_turret_animations.inc"'),
    ('    if(s->float32_randomfloat_enabled&&!gsc_runtime_select_float32_randomfloat(',
     '''    if(s->entity_tree.invoke&&!session_entity_tree_runtime(s))
        return session_failed(s,"entity tree runtime selection refused",err,cap);
    if(s->float32_randomfloat_enabled&&!gsc_runtime_select_float32_randomfloat(''')])
apply(v+'gsc_session_animation_namespace.inc',[
    ('    s->training_rigs=0;memset(&s->training_rig_map,0,sizeof(s->training_rig_map));',
     '''    memset(&s->entity_tree,0,sizeof(s->entity_tree));
    s->training_rigs=0;memset(&s->training_rig_map,0,sizeof(s->training_rig_map));''')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
