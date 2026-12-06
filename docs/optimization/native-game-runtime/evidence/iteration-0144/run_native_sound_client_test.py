"""Bounded actual publisher/service/VM-metadata component, x86 MSVC."""
from pathlib import Path
import argparse,sys,json,shutil,hashlib,re
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--asan',action='store_true');a=p.parse_args();root=a.proposal_root.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False)
sys.path.insert(0,str(root/'tools/tests'));import run_gsc_float32_randomfloat_test as w
def fragment(path,name):
    text=path.read_text(encoding='utf-8')
    masked=re.sub(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',lambda m:' '*len(m[0]),text,flags=re.S)
    match=re.search(r'^(?:static )?(?:int|void) (?:QDECL )?'+re.escape(name)+r'\s*\(',masked,re.M)
    if not match:raise ValueError(name)
    start=match.start();opened=masked.index('{',start);depth=0
    for end in range(opened,len(masked)):
        if masked[end]=='{':depth+=1
        elif masked[end]=='}':
            depth-=1
            if not depth:return text[start:end+1]+'\n'
    raise ValueError('Unclosed '+name)
cc=Path(shutil.which('cl.exe'));source=Path(__file__).with_name('native_sound_client_test.c')
(d/'game_trap.inc').write_text(fragment(root/'src/game/g_syscalls.c','trap_Cod1NativeSoundIndex'))
(d/'game_producer.inc').write_text(fragment(root/'src/game/gsc_host/g_cod1_turret_factory.inc','GscTurretFactorySoundPublish')+fragment(root/'src/game/gsc_host/g_cod1_turret_factory.inc','GscTurretFactorySoundSet'))
(d/'vm_before_free.inc').write_text(fragment(root/'src/qcommon/vm.c','VM_BeforeFree'))
retained=Path(__file__).parents[1]/'iteration-0133/sound_bank_test.c'
t=retained.read_text().replace('void*dllHandle,*entryPoint;} vm_t;','void*dllHandle,*entryPoint;void(*beforeFree)(struct vm_s*);} vm_t;')
t=t.replace('#include "vm_invocation.inc"','#include "vm_invocation.inc"\n#include "vm_before_free.inc"')
t=t.replace('static void SV_SetConfigstring(int index,const char*value){','static void lifecycle_callback(int);\nstatic void record_write(int);\nstatic void SV_SetConfigstring(int index,const char*value){')
t=t.replace('store(index,value);writes++;','store(index,value);writes++;record_write(index);')
t=t.replace('else if(fault==4 && index==CS_SOUNDS+1){fault=0;currentOK=0;}','else if(fault==4 && index==CS_SOUNDS+1){fault=0;currentOK=0;}\n    lifecycle_callback(index);')
t=t.replace('static void reset(GscTurretFactoryLease*l){int i;','static void reset(GscTurretFactoryLease*l){int i;\n    if(module.beforeFree)VM_BeforeFree(&module);')
t=t.replace('VM_Cod1InvocationAssign(gvm);VM_Cod1InvocationEnter(gvm,args);\n    writes=', 'VM_Cod1InvocationAssign(gvm);assert(SV_Cod1NativeSoundBeginGameModule(0));VM_Cod1InvocationEnter(gvm,args);\n    writes=',1)
t=t.replace('#include "bg_cod1_native_sound_bank.h"','#include "q_shared.h"\n#include "bg_cod1_native_sound_bank.h"')
t=t.replace('int state,restarting,serverId;char*configstrings','int state,restarting,serverId;void*gentities;int num_entities,gentitySize;char*configstrings')
t=t.replace('#include "sv_cod1_native_sound_bank.inc"','#include "sv_cod1_native_sound_bank.inc"\ntypedef struct {entityState_t s;} sharedEntity_t;\nstatic sharedEntity_t nativeEntities[MAX_GENTITIES];\nstatic sharedEntity_t*SV_GentityNum(int num){return (sharedEntity_t*)((byte*)sv.gentities+sv.gentitySize*num);}\n#include "sv_cod1_native_sound_entity.inc"')
t=t.replace('assert(operation==C1NS_SYSCALL);','assert(operation==C1NS_SYSCALL||operation==C1NE_SYSCALL);if(operation==C1NE_SYSCALL){const c1neRequest_t*n;va_start(ap,operation);n=va_arg(ap,const c1neRequest_t*);va_end(ap);return SV_Cod1NativeSoundEntity(n);}')
t=t.replace('#include "game_trap.inc"','#include "game_trap.inc"\n#include "game_entity_trap.inc"')
t=t.replace('sv.state=SS_GAME;sv.restarting=0;', 'sv.gentities=nativeEntities;sv.gentitySize=sizeof(sharedEntity_t);sv.num_entities=MAX_GENTITIES;memset(nativeEntities,0,sizeof(nativeEntities));sv.state=SS_GAME;sv.restarting=0;')
(d/'game_entity_trap.inc').write_text(fragment(root/'src/game/g_syscalls.c','trap_Cod1NativeSoundEntity'))
life=Path(__file__).parents[1]/'iteration-0141/native_sound_lifetime_test.c'
(d/'lifetime_fixture.inc').write_text(life.read_text().replace('int main(void)','int retained_lifetime_main(void)'))
t=t.replace('void*dllHandle,*entryPoint;void(*beforeFree)(struct vm_s*);','void*dllHandle;int (__cdecl*entryPoint)(int,...);int compiled;void(*beforeFree)(struct vm_s*);')
t=t.replace('#include "vm_before_free.inc"','#include "vm_before_free.inc"\nstatic vm_t*lastVM;static int vm_debugLevel;\nvoid QDECL Com_Printf(const char*f,...){(void)f;}\nvoid QDECL Com_Error(int code,const char*f,...){(void)code;(void)f;abort();}\nstatic int VM_CallCompiled(vm_t*v,int*a){(void)v;(void)a;abort();return 0;}\nstatic int VM_CallInterpreted(vm_t*v,int*a){(void)v;(void)a;abort();return 0;}\n#define ERR_FATAL 0\n#include "vm_call_production.inc"')
(d/'vm_call_production.inc').write_text(fragment(root/'src/qcommon/vm.c','VM_Call'))
entity=Path(__file__).parents[1]/'iteration-0142/native_sound_entity_test.c'
(d/'entity_fixture.inc').write_text(entity.read_text().replace('int main(void)','int retained_entity_main(void)').replace('SV_Cod1NativeSoundEntityRead(','C1NE_AllocationRead('))
t=t.replace('#include "bg_cod1_native_sound_bank.h"','#include "bg_cod1_native_sound_bank.h"\n#include "bg_cod1_native_sound_client.h"')
t=t.replace('static int dispatch(int operation,...){','static int native_client_dispatch(const void*);\nstatic int dispatch(int operation,...){')
t=t.replace('assert(operation==C1NS_SYSCALL||operation==C1NE_SYSCALL);','assert(operation==C1NS_SYSCALL||operation==C1NE_SYSCALL||operation==C1NC_SYSCALL);if(operation==C1NC_SYSCALL){const void*p;va_start(ap,operation);p=va_arg(ap,const void*);va_end(ap);return native_client_dispatch(p);}')
live=Path(__file__).parents[1]/'iteration-0143/native_sound_current_test.c'
(d/'live_fixture.inc').write_text(live.read_text().replace('int main(void)','int retained_current_main(void)').replace('module.entryPoint=live_game_entry','module.entryPoint=client_game_entry'))
client=(root/'src/client/client.h').read_text();start=client.index('typedef struct {',client.index('// snapshots are a view'));end=client.index('} clSnapshot_t;',start)+len('} clSnapshot_t;');(d/'client_snapshot_type.inc').write_text(client[start:end]+'\n')
resource=(root/'src/client/cl_cod1_native_sound_resource.inc').read_text().split('static int CL_Cod1NativeSoundRegister',1)[0];(d/'client_resource_scope.inc').write_text(resource)
(d/'client_trap.inc').write_text(fragment(root/'src/cgame/cg_syscalls.c','trap_Cod1NativeSoundEntityCurrent'))
(d/'retained_bank_test.inc').write_text(t)
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
flags=['/nologo','/W4','/O2','/Oy-','/MT','/std:c11','/D_CRT_SECURE_NO_WARNINGS','/I'+str(root/'src/game'),'/I'+str(root/'src/qcommon'),'/I'+str(root/'src/server'),'/I'+str(root/'src/client'),'/I'+str(root/'src/cgame'),'/I'+str(d),*(['/fsanitize=address','/Zi']if a.asan else[])]
inputs=['src/game/bg_cod1_native_sound_client.h','src/client/cl_cod1_native_sound_entity.inc','src/cgame/cg_cod1_native_sound_entity.inc','src/client/client.h','src/cgame/cg_syscalls.c','src/game/bg_cod1_native_sound_entity.h','src/server/sv_cod1_native_sound_entity.inc','src/game/bg_cod1_native_sound_bank.h','src/server/sv_cod1_native_sound_bank.inc','src/qcommon/vm_invocation.inc','src/qcommon/vm.c','src/server/sv_game.c','src/game/g_syscalls.c','src/game/gsc_host/g_cod1_turret_factory.inc']
r={'status':'running','asan':a.asan,'inputs':[{'path':x,'sha256':hashlib.sha256((root/x).read_bytes()).hexdigest()}for x in inputs],'test_source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'steps':[]}
try:
    for label,cmd in [('compile',[str(cc),*flags,str(source),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\']),('run',[str(d/'test.exe')])]:
        step=w.measure(cmd,d,label,w.windows_api(),120);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']
    r['result']=(d/'run.stdout.log').read_text().strip();assert r['result'].endswith('PASS 20 CG snapshot scope groups');r['status']='passed'
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
print(r['result'])
