"""Actual registered native alias/source/clock fresh preparation, x86 MSVC."""
from pathlib import Path
import argparse,sys,json,shutil,hashlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--asan',action='store_true');a=p.parse_args();root=a.proposal_root.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False)
sys.path.insert(0,str(root/'tools/tests'));import run_gsc_float32_randomfloat_test as w
from run_cod1_loaded_owner_test import prepare_fragments
from run_actor_eye_query_test import function
prepare_fragments(d);(d/'register_sound.inc').write_text(function((root/'src/client/snd_dma.c').read_text(),'sfxHandle_t S_RegisterSound('));(d/'resource_trap.inc').write_text(function((root/'src/cgame/cg_syscalls.c').read_text(),'int trap_Cod1NativeSoundRegister('))
base=Path(__file__).resolve().parents[1]/'iteration-0137/native_resource_test.c';t=base.read_text();assert t.count('int main(void){')==1;t=t.replace('int main(void){','static int InheritedResourceMain(void){').replace('#include "snd_cod1_native_alias.inc"','#define rand counted_rand\n#include "snd_cod1_native_alias.inc"\n#undef rand');t=t.replace('#define rand counted_rand\n#include "snd_cod1_native_alias.inc"\n#undef rand','#define rand counted_rand\n#define calloc binding_calloc\n#define free binding_free\n#include "snd_cod1_native_alias.inc"\n#undef free\n#undef calloc\n#undef rand')
t=t.replace('static int dispatch(int operation,...){','static int binding_dispatch(int,const void*);\nstatic int dispatch(int operation,...){')
t=t.replace('assert(operation==C1NR_SYSCALL);','if(operation==C1NC_SYSCALL||operation==C1NB_SYSCALL){const void*p;va_start(ap,operation);p=va_arg(ap,const void*);va_end(ap);return binding_dispatch(operation,p);}assert(operation==C1NR_SYSCALL);')
(d/'client_trap.inc').write_text(function((root/'src/cgame/cg_syscalls.c').read_text(),'int trap_Cod1NativeSoundEntityCurrent('))
(d/'bind_trap.inc').write_text(function((root/'src/cgame/cg_syscalls.c').read_text(),'int trap_Cod1NativeSoundBind('))
fresh=Path(__file__).resolve().parents[1]/'iteration-0140/native_fresh_test.c'
(d/'fresh_support.inc').write_text(fresh.read_text().replace('native_fresh_base.inc','native_bind_base.inc').replace('int main(void)','static int UnusedFreshMain(void)'))
(d/'native_bind_base.inc').write_text(t)
cc=Path(shutil.which('cl.exe'));source=Path(__file__).parent.parent/'iteration-0145/native_sound_bind_test.c';t=source.read_text();needle='#include \"cg_cod1_native_sound_entity.inc\"';assert t.count(needle)==1;source=d/'binding_fixture.c';source.write_text(t.replace(needle,'static int CG_Cod1NativeSnapshotContext(const centity_t*c,c1nfQuery_t*q,c1nfSource_t*v){(void)c;(void)q;(void)v;return 0;}\n'+needle))
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
flags=['/nologo','/W4','/O2','/MT','/std:c11','/fp:precise','/DWIN32','/D_CRT_SECURE_NO_WARNINGS',*['/I'+str(root/x)for x in ['src/client','src/cgame','src/qcommon','src/game','tools/tests']],'/I'+str(d),*(['/fsanitize=address','/Zi']if a.asan else[])]
r=dict(status='running',asan=a.asan,steps=[])
try:
 for label,cmd in [('compile',[str(cc),*flags,str(source),str(root/'src/game/q_math.c'),str(root/'src/game/q_shared.c'),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link',*(['/DEBUG']if a.asan else[])]),('run',[str(d/'test.exe')])]:
  step=w.measure(cmd,d,label,w.windows_api(),100);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']
 r['result']=(d/'run.stdout.log').read_text().strip();assert 'PASS 20 current alias binding groups'in r['result'];r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
