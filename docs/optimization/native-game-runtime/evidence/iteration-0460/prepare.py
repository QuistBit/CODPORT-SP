from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0460')
prev=w.parent/'iteration-0459'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0459/BUILD_INPUTS.json').read_bytes())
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
assert aggregate(before)==b['source']['after'] and len(before)==1919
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
new(v+'gsc_vm_hint.inc','vm.inc')
new(v+'gsc_session_hint.inc','session.inc')
new(h+'g_cod1_map_hint.inc','host.inc')
edit(v+'gsc_fixture.h',add('int gsc_runtime_select_entity_links(GscRuntime*,const GscEntityLinkHost*);','''typedef struct {GscEntityRef owner;int now_ms,clear;char message[1024];} GscHintRequest;
typedef struct GscHintHost_s {void *user;int (*invoke)(void *,const GscHintRequest *,char *,size_t,int (*)(void *),void *);} GscHintHost;
int gsc_program_select_hints(GscProgram *);
int gsc_runtime_select_hints(GscRuntime *,const GscHintHost *);'''))
edit(v+'gsc_session.h',add('int gsc_session_select_entity_links(GscSession*,const GscEntityLinkHost*,char*,size_t);',
     'int gsc_session_select_hints(GscSession *,const GscHintHost *,char *,size_t);'))
member=add('    GscEntityLinkHost entity_links;int entity_links_enabled;','    GscHintHost hints;')
edit(v+'gsc_session.c',member,add('#include "gsc_session_entity_links.inc"','#include "gsc_session_hint.inc"'),
    before_line('    if(s->entity_links_enabled){GscEntityLinkHost links=', '''    if(s->hints.invoke){
        GscHintHost hint={s,session_hint_dispatch};
        if(!gsc_runtime_select_hints(s->runtime,&hint))return session_failed(s,"hint runtime selection failed",err,cap);
    }'''))
edit(v+'gsc_session_modules.inc',before_line('    if(s->entity_links_enabled&&!gsc_program_select_entity_links',
    '    if(s->hints.invoke&&!gsc_program_select_hints(s->program)){session_message(error,cap,"hint program selection failed");return 0;}'))
edit(v+'gsc_fixture.c',member,('entity_links_selected,entity_operations_selected','entity_links_selected,hints_selected,entity_operations_selected'),
    add('#include "gsc_entity_links_descriptor.inc"','enum { ENTITY_METHOD_MAP_HINT=13091 };'),
    before_line('    if(g->carbine_items_selected==2&&callable_name_equal(g,name,"sethintstring"))return 504;',
                '    if(g->hints_selected&&callable_name_equal(g,name,"sethintstring"))return ENTITY_METHOD_MAP_HINT;'),
    ('if(entity_link_method(descriptor))return -1;','if(descriptor==ENTITY_METHOD_MAP_HINT||entity_link_method(descriptor))return -1;'),
    before_line('    if(entity_link_method(descriptor))return argc>=0&&argc<=MAX_PARAMS;',
                '    if(descriptor==ENTITY_METHOD_MAP_HINT)return argc>=1&&argc<=MAX_PARAMS;'),
    ('if(entity_link_method(descriptor))return 0;','if(descriptor==ENTITY_METHOD_MAP_HINT||entity_link_method(descriptor))return 0;'),
    ('||actor_method_kind(descriptor)||entity_link_method(descriptor)||vehicle_method_kind(descriptor)',
     '||actor_method_kind(descriptor)||descriptor==ENTITY_METHOD_MAP_HINT||entity_link_method(descriptor)||vehicle_method_kind(descriptor)'),
    before_line('                 descriptor==504?entity_method_invoke(',
        '                 descriptor==ENTITY_METHOD_MAP_HINT?entity_hint_invoke(r,&v,args,i->argc,i->line):'),
    before_line('    if(r->program->entity_links_selected&&!r->entity_links_enabled)',
        '    if(r->program->hints_selected&&!r->hints.invoke)return rfail(r,0,"selected hints require typed host");'))
edit(v+'gsc_vm_entity_methods.inc',add('#include "gsc_vm_entity_links.inc"','#include "gsc_vm_hint.inc"'))
edit(v+'gsc_vm_results.inc',before_line('                     descriptor==504?R55B_CALL(',
    '                     descriptor==ENTITY_METHOD_MAP_HINT?R55B_CALL(r,R55B_NATIVE_STMT,entity_hint_invoke(r,&p->receiver,p->args,i->argc,i->line)):'))
edit(v+'gsc_stack_host.inc',before_line('    case 504: return entity_method_invoke(',
    '    case ENTITY_METHOD_MAP_HINT: return entity_hint_invoke(r,self,args,argc,line);'))
edit('src/game/g_cod1_entity_host.h',add('const GscEntityLinkHost*G_Cod1EntityLinkHost(void);','struct GscHintHost_s;\nconst struct GscHintHost_s *G_Cod1HintHost(void);'))
edit(h+'g_cod1_entity_hints.inc',('int index;char key[128];','int index;char key[128];uint64_t serial;int kind;'),
    before_line('int G_Cod1HintIndex(const gentity_t *entity){','#include "g_cod1_map_hint.inc"'),
    (''' if(cod1HintBusy||!G_Cod1EntityCapture(entity,&ref)||!HintOwnerCurrent(&ref)||cod1HintMap!=ref.epoch)return 0;
 row=&cod1HintOwners[ref.slot];return !memcmp(&ref,&row->owner,sizeof(ref))?row->index:0;''',
''' if(cod1HintBusy||!G_Cod1EntityCapture(entity,&ref)||cod1HintMap!=ref.epoch)return 0;
 row=&cod1HintOwners[ref.slot];
 if(memcmp(&ref,&row->owner,sizeof(ref)))return 0;
 if(row->kind)return HintReadWire(&ref,row);
 return HintOwnerCurrent(&ref)?row->index:0;'''))
edit(h+'g_cod1_gsc_test.c',('!gsc_session_select_root_map(gscTestSession,&map,error,sizeof(error))||!gsc_session_select_r237_frame_buckets(',
    '''!gsc_session_select_root_map(gscTestSession,&map,error,sizeof(error))||
            !gsc_session_select_hints(gscTestSession,G_Cod1HintHost(),error,sizeof(error))||
            !gsc_session_select_r237_frame_buckets('''))
edit('src/cgame/cg_cod1_prompts.h',("""            if (raw[0]=='L' && raw[1]==':') {
                const char *hint=CG_Cod1LocaleLookupObjective(raw+2);""",
"""            if ((raw[0]=='L' || (raw[0]=='H' && index<=32)) && raw[1]==':') {
                const char *hint=raw[0]=='H'?CG_Cod1MessageLocalize(raw+2):CG_Cod1LocaleLookupObjective(raw+2);"""))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1922 and len(changes)==15,len(changes)
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
