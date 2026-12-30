"""Bounded actual publisher/service/VM-metadata component, x86 MSVC."""
from pathlib import Path
import argparse,sys,json,shutil,hashlib,re
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--asan',action='store_true');a=p.parse_args();root=a.proposal_root.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False)
sys.path.insert(0,str(root/'tools/tests'));import run_gsc_float32_randomfloat_test as w
def fragment(path,name):
    text=path.read_text(encoding='utf-8')
    masked=re.sub(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',lambda m:' '*len(m[0]),text,flags=re.S)
    match=re.search(r'^(?:static )?(?:int|void) '+re.escape(name)+r'\s*\(',masked,re.M)
    if not match:raise ValueError(name)
    start=match.start();opened=masked.index('{',start);depth=0
    for end in range(opened,len(masked)):
        if masked[end]=='{':depth+=1
        elif masked[end]=='}':
            depth-=1
            if not depth:return text[start:end+1]+'\n'
    raise ValueError('Unclosed '+name)
cc=Path(shutil.which('cl.exe'));source=Path(__file__).with_name('native_sound_lifetime_test.c')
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
(d/'retained_bank_test.inc').write_text(t)
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
flags=['/nologo','/W4','/O2','/MT','/std:c11','/D_CRT_SECURE_NO_WARNINGS','/I'+str(root/'src/game'),'/I'+str(root/'src/qcommon'),'/I'+str(root/'src/server'),'/I'+str(d),*(['/fsanitize=address','/Zi']if a.asan else[])]
inputs=['src/game/bg_cod1_native_sound_bank.h','src/server/sv_cod1_native_sound_bank.inc','src/qcommon/vm_invocation.inc','src/qcommon/vm.c','src/server/sv_game.c','src/game/g_syscalls.c','src/game/gsc_host/g_cod1_turret_factory.inc']
r={'status':'running','asan':a.asan,'inputs':[{'path':x,'sha256':hashlib.sha256((root/x).read_bytes()).hexdigest()}for x in inputs],'test_source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'steps':[]}
try:
    for label,cmd in [('compile',[str(cc),*flags,str(source),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\']),('run',[str(d/'test.exe')])]:
        step=w.measure(cmd,d,label,w.windows_api(),120);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']
    r['result']=(d/'run.stdout.log').read_text().strip();assert r['result'].endswith('PASS 22 native namespace lifetime groups');r['status']='passed'
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
print(r['result'])
