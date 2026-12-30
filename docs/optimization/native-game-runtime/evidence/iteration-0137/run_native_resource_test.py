"""Bounded real CG resource publisher/ENGINE registry/cache component, x86 MSVC."""
from pathlib import Path
import argparse,sys,json,shutil,hashlib,re
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--asan',action='store_true');a=p.parse_args();root=a.proposal_root.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False)
sys.path.insert(0,str(root/'tools/tests'));import run_gsc_float32_randomfloat_test as w
from run_cod1_loaded_owner_test import prepare_fragments
prepare_fragments(d)
def fragment(path,name):
    text=path.read_text();masked=re.sub(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',lambda m:' '*len(m[0]),text,flags=re.S)
    m=re.search(r'^(?:static )?\w+\s+'+re.escape(name)+r'\s*\(',masked,re.M)
    if not m:raise ValueError(name)
    start=m.start();opened=masked.index('{',start);depth=0
    for end in range(opened,len(masked)):
        if masked[end]=='{':depth+=1
        elif masked[end]=='}':
            depth-=1
            if not depth:return text[start:end+1]+'\n'
    raise ValueError('Unclosed '+name)
(d/'register_sound.inc').write_text(fragment(root/'src/client/snd_dma.c','S_RegisterSound'))
(d/'resource_trap.inc').write_text(fragment(root/'src/cgame/cg_syscalls.c','trap_Cod1NativeSoundRegister'))
cc=Path(shutil.which('cl.exe'));source=Path(__file__).with_name('native_resource_test.c')
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
flags=['/nologo','/W4','/O2','/MT','/std:c11','/fp:precise','/DWIN32','/D_CRT_SECURE_NO_WARNINGS',*['/I'+str(root/x)for x in ['src/client','src/cgame','src/qcommon','src/game','tools/tests']],'/I'+str(d),*(['/fsanitize=address','/Zi']if a.asan else[])]
inputs=['src/game/bg_cod1_native_sound_resource.h','src/client/snd_cod1_native_alias.h','src/client/snd_cod1_native_alias.inc','src/client/cl_cod1_native_sound_resource.inc','src/cgame/cg_cod1_native_sound_resource.inc','src/cgame/cg_syscalls.c','src/client/snd_dma.c','src/client/snd_cod1_loaded_owner.inc','src/game/bg_cod1_script_sound.h','src/qcommon/vm_invocation.inc','tools/tests/cod1_loaded_owner_test.c']
r={'status':'running','asan':a.asan,'inputs':[{'path':x,'sha256':hashlib.sha256((root/x).read_bytes()).hexdigest()}for x in inputs],'test_source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'steps':[]}
try:
    for label,cmd in [('compile',[str(cc),*flags,str(source),str(root/'src/game/q_math.c'),str(root/'src/game/q_shared.c'),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link',*(['/DEBUG']if a.asan else[])]),('run',[str(d/'test.exe')])]:
        step=w.measure(cmd,d,label,w.windows_api(),120);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']
    r['result']=(d/'run.stdout.log').read_text().strip();assert 'PASS 26 actual CGAME/ENGINE native resource groups' in r['result'];r['status']='passed'
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
print(r['result'])
