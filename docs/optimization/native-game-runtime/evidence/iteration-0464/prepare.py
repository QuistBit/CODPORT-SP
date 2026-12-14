from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0464')
prev=w.parent/'iteration-0463'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0463/BUILD_INPUTS.json').read_bytes())
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def put(p,data):
    if __name__=='verify':assert p.read_bytes()==data,p
    elif not p.exists() or p.read_bytes()!=data:p.write_bytes(data)
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
before=scan(base)
assert aggregate(before)==b['source']['after'] and len(before)==1927
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def new(name,file):
    put(root/name,(read(w/file).rstrip()+'\n').encode())
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    put(root/name,t.encode())
def add(marker,after):return marker,marker+'\n'+after
def before_line(marker,pre):return marker,pre+'\n'+marker
new(v+'gsc_damage_command.h','api.h')
new(v+'gsc_vm_damage_command.inc','vm.inc')
new(v+'gsc_session_damage_command.inc','session.inc')
new(h+'g_cod1_damage_command.inc','host.inc')
p=d/'iteration-0461/damage_plan.h'
assert pin(p.read_bytes().replace(b'\r\n',b'\n'))==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]
put(root/h/'g_cod1_script_damage_plan.h',p.read_bytes().replace(b'\r\n',b'\n'))
api=before_line('#include "gsc_native_turret_events.h"','#include "gsc_damage_command.h"')
member=add('    GscHintHost hints;','    GscDamageHost damage;')
edit(v+'gsc_session.c',api,member,add('#include "gsc_session_world_event.inc"','#include "gsc_session_damage_command.inc"'),
    before_line('    if(s->hints.invoke){','''    if(s->damage.invoke){
        GscDamageHost damage={s,damage_session_dispatch};
        if(!gsc_runtime_select_damage(s->runtime,&damage))return session_failed(s,"damage runtime selection failed",err,cap);
    }'''))
edit(v+'gsc_session_modules.inc',before_line('    if(s->hints.invoke&&!gsc_program_select_hints',
    '    if(s->damage.invoke&&!gsc_program_select_damage(s->program)){session_message(error,cap,"damage program selection failed");return 0;}'))
edit(v+'gsc_fixture.c',api,member,('hints_selected,entity_operations_selected','hints_selected,damage_selected,entity_operations_selected'),
    add('enum { ENTITY_METHOD_MAP_HINT=13091 };','enum { ENTITY_METHOD_DO_DAMAGE=13092 };'),
    before_line('    if(g->hints_selected&&callable_name_equal(g,name,"sethintstring"))return ENTITY_METHOD_MAP_HINT;',
                '    if(g->damage_selected&&callable_name_equal(g,name,"dodamage"))return ENTITY_METHOD_DO_DAMAGE;'),
    ('if(descriptor==ENTITY_METHOD_MAP_HINT||entity_link_method(descriptor))return -1;',
     'if(descriptor==ENTITY_METHOD_DO_DAMAGE||descriptor==ENTITY_METHOD_MAP_HINT||entity_link_method(descriptor))return -1;'),
    before_line('    if(descriptor==ENTITY_METHOD_MAP_HINT)return argc>=1&&argc<=MAX_PARAMS;',
                '    if(descriptor==ENTITY_METHOD_DO_DAMAGE)return argc==2;'),
    ('if(descriptor==ENTITY_METHOD_MAP_HINT||entity_link_method(descriptor))return 0;',
     'if(descriptor==ENTITY_METHOD_DO_DAMAGE||descriptor==ENTITY_METHOD_MAP_HINT||entity_link_method(descriptor))return 0;'),
    ('||actor_method_kind(descriptor)||descriptor==ENTITY_METHOD_MAP_HINT||entity_link_method(descriptor)',
     '||actor_method_kind(descriptor)||descriptor==ENTITY_METHOD_DO_DAMAGE||descriptor==ENTITY_METHOD_MAP_HINT||entity_link_method(descriptor)'),
    before_line('                 descriptor==ENTITY_METHOD_MAP_HINT?entity_hint_invoke(',
        '                 descriptor==ENTITY_METHOD_DO_DAMAGE?entity_damage_invoke(r,&v,args,i->argc,i->line):'),
    before_line('    if(r->program->hints_selected&&!r->hints.invoke)',
        '    if(r->program->damage_selected&&!r->damage.invoke)return rfail(r,0,"selected damage requires typed host");'),
    before_line('#include "gsc_vm_actor_methods.inc"',
        'static int entity_damage_invoke(GscRuntime *,const Value *,const Value *,int,int);'),
    add('#include "gsc_vm_world_event.inc"','#include "gsc_vm_damage_command.inc"'))
edit(v+'gsc_vm_results.inc',before_line('                     descriptor==ENTITY_METHOD_MAP_HINT?R55B_CALL(',
    '                     descriptor==ENTITY_METHOD_DO_DAMAGE?R55B_CALL(r,R55B_NATIVE_STMT,entity_damage_invoke(r,&p->receiver,p->args,i->argc,i->line)):'))
edit(v+'gsc_stack_host.inc',before_line('    case ENTITY_METHOD_MAP_HINT: return entity_hint_invoke(',
    '    case ENTITY_METHOD_DO_DAMAGE: return entity_damage_invoke(r,self,args,argc,line);'))
edit(v+'gsc_vm_event_payloads.inc',
    ('static int payload_deliver_owner(GscRuntime *r,const GscEntityRef *owner,const char *event,',
     'static int payload_deliver_guarded(GscRuntime *r,const GscEntityRef *owner,const char *event,'),
    ('const GscBlastWaiterSet *selected,uint32_t object) {',
     'const GscBlastWaiterSet *selected,uint32_t object,\n    GscDamageFence final,void *context) {'),
    before_line('    if(r->r237_frame_buckets_enabled&&!r237_queue_available(r,queued,line))return -1;',
'''    /* A waiter certificate may retire the source command. Check before
     * changing any subscription, continuation or queue entry. */
    if(final&&(final(context)!=1||r->error[0]))return -1;'''),
    before_line('static int payload_deliver_selected(GscRuntime *r,const GscEntityRef *owner,const char *event,',
'''static int payload_deliver_owner(GscRuntime *r,const GscEntityRef *owner,const char *event,
    const Value *values,int count,int line,const GscBlastWaiterSet *selected,uint32_t object){
    return payload_deliver_guarded(r,owner,event,values,count,line,selected,object,NULL,NULL);
}'''))
edit(h+'g_cod1_gsc_test.c',add('#include "g_cod1_combat_events.inc"','#include "g_cod1_damage_command.inc"'))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1932 and len(changes)==12,len(changes)
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
