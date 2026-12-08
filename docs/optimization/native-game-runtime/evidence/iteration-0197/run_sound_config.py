"""Actual Cvar/S_Init/restart/archive/Win32 rate consumer versus pinned original bootstrap."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',required=True,type=Path);p.add_argument('--image',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--asan',action='store_true');a=p.parse_args();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375';P=a.proposal_root.resolve();sys.path.insert(0,str(P/'tools/tests'));import run_gsc_float32_randomfloat_test as w
from run_actor_eye_query_test import function
d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);source=Path(__file__).with_name('sound_config_test.c');cc=Path(shutil.which('cl.exe'));native=(P/'src/win32/win_snd.c').read_text();start=native.index('if ( s_khz->integer == 44 )');end=native.index('\n\tmemset( &format',start);(d/'native_rate_selection.inc').write_text(native[start:end])
for name,rel,signature in [('native_sound_init.inc','src/client/snd_dma.c','void S_Init('),('native_sound_shutdown.inc','src/client/snd_dma.c','void S_Shutdown('),('native_sound_restart.inc','src/client/cl_main.c','void CL_Snd_Restart_f(')]: (d/name).write_text(function((P/rel).read_text(),signature))
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
flags=['/nologo','/W4','/O2','/Gy','/Oy-','/MT','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS',*['/I'+str(P/x)for x in ['src/game','src/qcommon','src/client']],'/I'+str(d),*(['/fsanitize=address','/Zi']if a.asan else[])];r=dict(status='running',asan=a.asan,source_sha256=sha(source),original_bootstrap_sha256=sha(source.with_name('original_bootstrap.inc')),ENGINE_sha256=sha(a.image),production_inputs=[dict(path=x,sha256=sha(P/x))for x in ['src/qcommon/cvar.c','src/qcommon/qcommon.h','src/qcommon/cvar_metadata.h','src/client/snd_cod1_menu.inc','src/client/snd_cod1_digital_format.h','src/client/snd_dma.c','src/client/cl_main.c','src/win32/win_snd.c','src/game/q_shared.h','src/game/q_shared.c']],steps=[])
try:
 for label,cmd in [('compile',[str(cc),*flags,str(source),str(P/'src/game/q_shared.c'),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link','/OPT:REF','user32.lib']),('run',[str(d/'test.exe'),str(a.image.resolve())])]:
  step=w.measure(cmd,d,label,w.windows_api(),120);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes()
 r['result']=(d/'run.stdout.log').read_text();assert 'PASS SOUND_CONFIG groups=28'in r['result'];assert'C4013'not in(d/'compile.stdout.log').read_text(errors='replace');r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
