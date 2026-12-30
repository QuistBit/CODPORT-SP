"""Actual registered native alias/source/clock fresh preparation, x86 MSVC."""
from pathlib import Path
import argparse,sys,json,shutil,hashlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--asan',action='store_true');a=p.parse_args();root=a.proposal_root.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False)
sys.path.insert(0,str(root/'tools/tests'));import run_gsc_float32_randomfloat_test as w
from run_cod1_loaded_owner_test import prepare_fragments
from run_actor_eye_query_test import function
prepare_fragments(d);(d/'register_sound.inc').write_text(function((root/'src/client/snd_dma.c').read_text(),'sfxHandle_t S_RegisterSound('));(d/'resource_trap.inc').write_text(function((root/'src/cgame/cg_syscalls.c').read_text(),'int trap_Cod1NativeSoundRegister('))
base=Path(__file__).resolve().parents[1]/'iteration-0137/native_resource_test.c';t=base.read_text();assert t.count('int main(void){')==1;t=t.replace('int main(void){','static int InheritedResourceMain(void){').replace('#include "snd_cod1_native_alias.inc"','#define rand counted_rand\n#include "snd_cod1_native_alias.inc"\n#undef rand');(d/'native_fresh_base.inc').write_text(t)
cc=Path(shutil.which('cl.exe'));source=Path(__file__).with_name('native_fresh_test.c')
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
flags=['/nologo','/W4','/O2','/MT','/std:c11','/fp:precise','/DWIN32','/D_CRT_SECURE_NO_WARNINGS',*['/I'+str(root/x)for x in ['src/client','src/cgame','src/qcommon','src/game','tools/tests']],'/I'+str(d),*(['/fsanitize=address','/Zi']if a.asan else[])]
r=dict(status='running',asan=a.asan,steps=[])
try:
 for label,cmd in [('compile',[str(cc),*flags,str(source),str(root/'src/game/q_math.c'),str(root/'src/game/q_shared.c'),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link',*(['/DEBUG']if a.asan else[])]),('run',[str(d/'test.exe')])]:
  step=w.measure(cmd,d,label,w.windows_api(),100);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']
 r['result']=(d/'run.stdout.log').read_text().strip();assert 'PASS 15 actual native fresh groups'in r['result'];r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
