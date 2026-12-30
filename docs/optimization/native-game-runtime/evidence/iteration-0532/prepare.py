from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0532')
prev=w.parent/'iteration-0531'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0531/BUILD_INPUTS.json').read_bytes())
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
assert aggregate(before)==b['source']['after'] and len(before)==1938
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    if b'\r\n' in (base/name).read_bytes():t=t.replace('\n','\r\n')
    put(root/name,t.encode())
source=Path(__file__).parent
def prior(n,f):
    p=d/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw.decode()
def inc(name):return read(source/name).strip()+'\n'
def before_line(anchor,data):
    return anchor,data+anchor

def block(name,a,b):
    s=read(base/name);start=s.index(a)
    return s[start:s.index(b,start)]
# One original ENGINE name table, shared with the existing trace adapter.
g='src/game/'
trace=g+'bg_cod1_bullet_trace14.h'
names=block(trace,'static const char*const c1bt14Surfaces','static const char*C1BT14_Surface')
old=block(trace,'static const char*const c1bt14Surfaces','static int C1BT14_Vector')
assert old.endswith('return c1bt14Surfaces[i<23?i:0];}\n')
surface='''#ifndef BG_COD1_SURFACE14_H
#define BG_COD1_SURFACE14_H
#include <stdint.h>
/* Original ENGINE material name lookup, 4317F0. */
'''+names.replace('c1bt14Surfaces','c1Surface14Names')+'''static unsigned C1Surface14_Index(uint32_t flags){return (flags>>20)&31;}
static const char*C1Surface14_Name(int32_t n){return c1Surface14Names[(unsigned)n<23?(unsigned)n:0];}
#endif
'''
put(root/g/'bg_cod1_surface14.h',surface.encode())
edit(trace,(old,'''#include "bg_cod1_surface14.h"
static const char*C1BT14_Surface(uint32_t flags){return C1Surface14_Name((int32_t)C1Surface14_Index(flags));}
'''))
edit(g+'bg_cod1_vehicle14.h',before_line('#include <float.h>','#include "bg_cod1_surface14.h"\n'),
     ('wheelB[6],wheelC[6];','wheelB[6];int32_t wheelSurface[6];'),
     before_line('static int C1V14_Equal(',inc('query_math.inc')))
edit(v+'gsc_fixture.h',
    ('GSC_VEHICLE_TARGET_CLEAR,GSC_VEHICLE_CONVERT};','GSC_VEHICLE_TARGET_CLEAR,GSC_VEHICLE_CONVERT,\n GSC_VEHICLE_SPEED_MPH,GSC_VEHICLE_WHEEL_SURFACE};'),
    (block(v+'gsc_fixture.h','typedef struct {void*user;int(*invoke)(void*,const GscVehicleMethodRequest*','int gsc_program_select_vehicle_methods('),inc('query_header.inc')))
edit(v+'gsc_session.h',before_line('int gsc_session_vehicle_claim(','''int gsc_session_vehicle_read_begin(const GscVehicleRead*,uint64_t,int);
int gsc_session_vehicle_read_check(const GscVehicleRead*,uint64_t,int);
int gsc_session_vehicle_read_publish(const GscVehicleRead*,uint64_t,int,const GscVehicleReading*);
'''))
descriptor=v+'gsc_vehicle_methods_descriptor.inc'
edit(descriptor,(read(base/descriptor),inc('query_descriptor.inc')))
ordinary='''    if(e->kind==E_METHOD_CALL&&e->receiver_binding_kind==GSC_RECEIVER_TARGET_ENTITY_NATIVE&&vehicle_method_read(e->receiver_native_target)){
        if(!r->program->vehicle_reads_selected||e->module[0]||!entity_method_argc_valid(e->receiver_native_target,e->argc)||
           vehicle_method_descriptor(r->program,e->name)!=e->receiver_native_target||e->receiver_script_target!=-1||e->receiver_event_target!=-1)
           return rfail(r,line,"invalid ordinary vehicle query binding");
        if(!eval(r,f,e->a,depth+1,&a,line))return 0;
        for(int k=0;k<e->argc;k++)if(!eval(r,f,e->args[k],depth+1,args+k,line))return 0;
        return vehicle_read_invoke(r,&a,e->receiver_native_target,args,e->argc,line,out);
    }
'''
expression='''             (g->vehicle_reads_selected&&e->receiver_binding_kind==GSC_RECEIVER_TARGET_ENTITY_NATIVE&&
              vehicle_method_read(e->receiver_native_target)&&e->receiver_script_target==-1&&e->receiver_event_target==-1&&
              !e->module[0]&&vehicle_method_descriptor(g,e->name)==e->receiver_native_target&&
              entity_method_argc_valid(e->receiver_native_target,e->argc))||
'''
edit(v+'gsc_fixture.c',
 ('vehicle_methods_selected,model_part_selected','vehicle_methods_selected,vehicle_reads_selected,model_part_selected'),
 ('if(vehicle_method_kind(descriptor))return 0;', 'if(vehicle_method_kind(descriptor))return vehicle_method_read(descriptor);'),
 before_line('    if(e->kind==E_METHOD_CALL&&e->receiver_binding_kind==GSC_RECEIVER_TARGET_ENTITY_NATIVE&&R243ActorFloatMask(e->receiver_native_target)){',ordinary),
 before_line('             (g->player_natives_selected&&e->receiver_binding_kind==GSC_RECEIVER_TARGET_ENTITY_NATIVE&&',expression))
edit(v+'gsc_vm_vehicle_methods.inc',
 ('!r->program->vehicle_methods_selected||','!r->program->vehicle_methods_selected||(r->program->vehicle_reads_selected&&!h->read)||'),
 before_line('static int vehicle_method_invoke(',inc('query_vm.inc')),
 before_line(' if(kind==GSC_VEHICLE_CONVERT){',' if(vehicle_method_read(descriptor))return vehicle_read_invoke(r,receiver,descriptor,args,argc,line,NULL);\n'))
edit(v+'gsc_vm_results.inc',before_line('                } else if(player_method_kind(e->receiver_native_target)) {','''                } else if(vehicle_method_read(e->receiver_native_target)) {
                    if(e->receiver_script_target!=-1||e->receiver_event_target!=-1||e->module[0]||
                       vehicle_method_descriptor(r->program,e->name)!=e->receiver_native_target||
                       !R55B_CALL(r,R55B_NATIVE_EXPR,vehicle_read_invoke(r,&node->receiver,e->receiver_native_target,node->args,argc,line,&value)))return 0;
'''))
edit(v+'gsc_stack_host.inc',before_line('    if (player_method_kind(id)) return player_native_invoke(',
 '    if (vehicle_method_read(id)) return vehicle_read_invoke(r,self,id,args,argc,line,out);\n'))
edit(v+'gsc_session.c',('GscVehicleMethodHost h={s,session_vehicle_method};',
 'GscVehicleMethodHost h={s,session_vehicle_method,s->vehicle_methods.read?session_vehicle_read:NULL};'))
session=v+'gsc_session_vehicle_methods.inc'
edit(session,(read(base/session),read(base/session).rstrip()+'\n'+inc('query_session.inc')))
edit(v+'gsc_session_modules.inc',
 ('s->vehicle_methods_enabled&&!gsc_program_select_vehicle_methods(s->program)',
  's->vehicle_methods_enabled&&(!gsc_program_select_vehicle_methods(s->program)||(s->vehicle_methods.read&&!gsc_program_select_vehicle_reads(s->program)))'))
edit(h+'g_cod1_vehicle_methods.inc',
 ('static const GscVehicleMethodHost gscVehicleMethods={NULL,GscVehicleMethod};',
   inc('query_game.inc')+'static const GscVehicleMethodHost gscVehicleMethods={NULL,GscVehicleMethod,GscVehicleReadState};'))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==14,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
