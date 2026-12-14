from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0462')
prev=w.parent/'iteration-0460'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0460/BUILD_INPUTS.json').read_bytes())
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
assert aggregate(before)==b['source']['after'] and len(before)==1922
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
new(v+'gsc_world_event.h','world.h')
new(v+'gsc_vm_world_event.inc','vm.inc')
new(v+'gsc_session_world_event.inc','session.inc')
new(h+'g_cod1_world_event.inc','host.inc')
edit(v+'gsc_fixture.c',
    add('int structs_enabled,training_tower_bootstrap_waited; uint32_t struct_count;',
        '                    uint64_t world_epoch;uint32_t world_issued;int world_cached;'),
    before_line('const char *gsc_runtime_error(const GscRuntime *r) {return r?r->error:"null runtime";}',
        '#include "gsc_vm_world_event.inc"'),
    before_line('    stack_strings_destroy(&runtime->stack_strings);','    world_directory_retire(runtime);'),
    before_line('#include "gsc_vm_struct.inc"','static void world_directory_retire(GscRuntime *);'))
edit(v+'gsc_session.c',add('#include "gsc_session_hint.inc"','#include "gsc_session_world_event.inc"'))
edit(v+'gsc_vm_struct.inc',
    before_line('static int struct_identity_valid(const GscRuntime *r,uint32_t object,uint64_t token) {',
'''/* V_STRUCT is the port's runtime-owned object transport. The class
 * directory and spawnstruct share identity semantics, not permissions.
 * Class-0 WORLD is the sole supported class key here. */
static int world_handle(const GscRuntime *r,uint32_t id){
    return r&&r->world_epoch&&id>UINT32_MAX-r->world_issued;
}'''),
    ('object&&object<=(uint32_t)r->struct_count;','object&&(object<=r->struct_count||world_handle(r,object));'),
    ('if(r->struct_count==UINT32_MAX ||','if(r->struct_count>=UINT32_MAX-r->world_issued ||'))
edit(v+'gsc_vm_native_bridge.inc',
    ('''(!r->structs_enabled||args[0].object.runtime_token!=r->array_token||
        !args[0].object.handle||args[0].object.handle>r->struct_count)''',
     '''!struct_identity_valid(r,args[0].object.handle,args[0].object.runtime_token)'''))
edit(v+'gsc_vm_event_payloads.inc',
    add('      case V_ENTITY:return v->entity.epoch&&v->entity.generation;',
        '      case V_STRUCT:return world_handle(r,v->object)&&struct_value_valid(r,v);'),
    before_line('            if(!struct_value_valid(r,receiver))return rfail(r,line,"invalid structure event owner");',
        '            if(world_handle(r,receiver->object))return rfail(r,line,"world event owner requires class authority");'))
edit(v+'gsc_vm_state.inc',
    before_line('    if(receiver->kind==V_STRUCT)return struct_value_valid(r,receiver)?1:',
        '''    if(receiver->kind==V_STRUCT&&world_handle(r,receiver->object))
        return rfail(r,line,"world receiver requires class field authority");'''))
edit(v+'gsc_vm_r243_thread_start.inc',
    ('owned_self.kind==V_STRUCT&&struct_value_valid(r,&owned_self)',
     'owned_self.kind==V_STRUCT&&!world_handle(r,owned_self.object)&&struct_value_valid(r,&owned_self)'))
edit(h+'g_cod1_combat_events.inc',
    before_line('static int GscTestCombatEvent( const GscCombatEventTicket *ticket,','#include "g_cod1_world_event.inc"'),
    ('    if (G_Cod1MapEntities() && g_gametype.integer == GT_SINGLE_PLAYER &&',
'''    if(snapshot.sourceTracked==1&&snapshot.source.kind==COD1_DAMAGE_SOURCE_WORLD)
        accepted=GscTestWorldEvent(&snapshot,take,damage,&awakened);
    else if (G_Cod1MapEntities() && g_gametype.integer == GT_SINGLE_PLAYER &&'''))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1926 and len(changes)==12,len(changes)
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
