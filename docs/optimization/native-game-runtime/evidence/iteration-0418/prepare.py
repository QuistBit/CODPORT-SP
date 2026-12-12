"""Strict mixed receiver program on exact E0419 candidate."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0418')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0417/candidate-src'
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
assert aggregate(source)['sha256']=='078a0313f9d23def3d00c8617e5a82e6e97f287b7b3bbc3e206df9c7f3ec70d0'
if not stage.exists():shutil.copytree(base,stage)
def read(name):return (e/name).read_text(encoding="utf-8-sig").rstrip()
def create(name,text):
    p=game/name
    data=text.rstrip().encode()+b'\n'
    assert not (base/p).exists()
    if (stage/p).exists():assert (stage/p).read_bytes()==data
    (stage/p).write_bytes(data)

def body(path,start,end=''):
    raw=(base/game/path).read_text(encoding="utf-8")
    n=raw.index(start)
    return raw[n:raw.index(end,n) if end else len(raw)].rstrip()
v='game/cod1_gsc/'
create(v+'gsc_vm_scripted_receiver.inc',read('receiver.inc'))
create(v+'gsc_session_map_scripted_pair.inc',read('pair.inc'))
apply(v+'gsc_fixture.c',[
    ('int gsc_runtime_select_entity_tree(GscRuntime *r,','#include "gsc_vm_scripted_receiver.inc"\nint gsc_runtime_select_entity_tree(GscRuntime *r,'),
    ('host->scripted==host->invoke||r->program->r243_scripted_prefix_selected',
     '''host->scripted==host->invoke||
        (r->program->r243_scripted_prefix_selected &&
         (!mixed_scripted_program(r->program)||!r->program->r243_scripted_start_selected))'''),
    ('       state_entity_live(r,&q->entity)==1&&entity_tree_scope(l,q)&&',
     '''       state_entity_live(r,&q->entity)==1&&entity_tree_scope(l,q)&&
       (!entity_normal_method(q->method)||!r->program->r243_scripted_prefix_selected||
        (mixed_scripted_current(r,&q->entity,0)&&entity_tree_scope(l,q)))&&'''),
    ('    q.entity=receiver->entity;q.runtime_identity=r->array_token;\n    q.program_identity=gsc_runtime_program_identity(r);',
     '''    if(scripted && r->program->r243_scripted_prefix_selected){
        uint64_t serial;
        if(!mixed_scripted_role(r,&receiver->entity,&serial))
            return rfail(r,line,"scripted receiver unavailable or retired");
        if(serial){
            if(descriptor!=GSC_ENTITY_NORMAL_START)
                return rfail(r,line,"Actor stop requires AI stack and record ownership");
            return r243_routed_prefix(r,receiver,args,argc,line,serial);
        }
    }
    q.entity=receiver->entity;q.runtime_identity=r->array_token;
    q.program_identity=gsc_runtime_program_identity(r);''')])
apply(v+'gsc_vm_resource_bootstrap.inc',[
    ('    !r->program->function_admission_selected||\n    (module=find_module(r->program,"animscripts/scripted"))',
     '    (module=find_module(r->program,"animscripts/scripted"))'),
    (' return function_admission_runtime_current(r,fn,why,sizeof(why));',
     ''' if(!r->program->function_admission_selected)
  return mixed_scripted_program(r->program) && r->program->r243_scripted_prefix_selected &&
         r->program->r243_scripted_start_selected && !r->program->invalid &&
         r->entity_tree.scripted && r->actor_presence_enabled &&
         r->map_actor_animations_enabled && r->r243_script_state_enabled &&
         r->r243_thread_start_enabled && animation_namespace_scope(r);
 return function_admission_runtime_current(r,fn,why,sizeof(why));''')])
apply(v+'gsc_vm_r243_scripted_prefix.inc',[
    ('g->module_count||!g->function_admission_selected||','g->module_count||\n    (!g->function_admission_selected&&!mixed_scripted_program(g))||'),
    ('GscRuntime*r;Task*caller;uint64_t serial,instance,catalog,time_root;', 'GscRuntime*r;Task*caller;uint64_t serial,instance,catalog,time_root,actor;'),
    ('animation_namespace_scope(r)&&state_entity_live(r,&l->request.entity)==1&&',
     '''animation_namespace_scope(r)&&state_entity_live(r,&l->request.entity)==1&&
    (!l->actor||(r243_scripted_prefix_scope(l)&&mixed_scripted_current(r,&l->request.entity,l->actor)))&&'''),
    ('static int r243_scripted_prefix_invoke(GscRuntime*r,const Value*receiver,\n const Value*args,int argc,int line){',
     '''static int r243_scripted_prefix_invoke(GscRuntime*r,const Value*receiver,
 const Value*args,int argc,int line){
 return r243_routed_prefix(r,receiver,args,argc,line,0);
}
static int r243_routed_prefix(GscRuntime*r,const Value*receiver,
 const Value*args,int argc,int line,uint64_t actor){'''),
    (' if(!r->r243_scripted_prefix_enabled||!receiver', ' if(!!actor!=!!r->program->entity_scripted_selected||!r->r243_scripted_prefix_enabled||!receiver'),
    ('l.r=r;l.caller=caller;', 'l.r=r;l.actor=actor;l.caller=caller;'),
    (' if((admitted!=0&&admitted!=1)||!target.serial||!target.current||',
     ' if((admitted!=0&&admitted!=1)||!target.serial||(actor&&target.serial!=actor)||!target.current||')])
apply(v+'gsc_vm_r243_scripted_start.inc',[
    ('uint64_t serial,instance,catalog,time_root;','uint64_t serial,instance,catalog,time_root,actor;'),
    ('state_entity_live(l->r,&l->q.entity)==1&&r243_scripted_start_scope(l);',
     '''state_entity_live(l->r,&l->q.entity)==1&&r243_scripted_start_scope(l)&&
  (!l->actor||(mixed_scripted_current(l->r,&l->q.entity,l->actor)&&r243_scripted_start_scope(l)));'''),
    (' ++task->host_entry_pins;', ''' uint64_t actor=0;
 if(r->program->entity_scripted_selected &&
    (!mixed_scripted_role(r,&q.entity,&actor)||!actor))
  return rfail(r,line,"direct scripted start requires live Actor");
 ++task->host_entry_pins;'''),
    ('l.r=r;l.task=task;', 'l.r=r;l.actor=actor;l.task=task;')])
apply(v+'gsc_session.h',[
    ('int gsc_session_select_map_actor_animations(','''int gsc_session_select_map_scripted_pair(GscSession *,const GscActorScriptedPrefixHost *,
     const GscActorScriptedStartHost *,char *,size_t);
int gsc_session_select_map_actor_animations(''')])
apply(v+'gsc_session.c',[
    ('#include "gsc_session_map_actor_animations.inc"', '#include "gsc_session_map_actor_animations.inc"\n#include "gsc_session_map_scripted_pair.inc"'),
    ('GscActorScriptedPrefixHost prefix={s,session_scripted_prefix_invoke};',
     'GscActorScriptedPrefixHost prefix={s,s->map_actor_animations_enabled?session_map_prefix_invoke:session_scripted_prefix_invoke};'),
    ('GscActorScriptedStartHost start={s,session_scripted_start_invoke};',
     'GscActorScriptedStartHost start={s,s->map_actor_animations_enabled?session_map_start_invoke:session_scripted_start_invoke};')])
a='game/gsc_host/g_cod1_actor_scripted_prefix.inc'
old=body(a,'static int FreshBootstrapTarget(','static int FreshBindings(')
apply(a,[(old,'''static int FreshBootstrapTarget(const cod1ActorLease_t*l){
 return G_Cod1ActorBootstrapPlacedMatch(l);
}''')])
decl='int G_Cod1ActorBootstrapRead('
apply('game/g_cod1_actor_bootstrap.h',[(decl,'int G_Cod1ActorBootstrapPlacedMatch(const cod1ActorLease_t *);\n'+decl)])
apply('game/gsc_host/g_cod1_actor_bootstrap_host.inc',[(decl,read('placed.inc')+'\n'+decl)])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
