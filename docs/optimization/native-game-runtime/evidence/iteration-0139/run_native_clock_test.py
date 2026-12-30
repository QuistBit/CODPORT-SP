"""Actual sound-frame clock/lifetime producer and S_Update body, x86 MSVC."""
from pathlib import Path
import argparse,sys,json,shutil,hashlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--asan',action='store_true');a=p.parse_args();root=a.proposal_root.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False)
sys.path.insert(0,str(root/'tools/tests'));import run_gsc_float32_randomfloat_test as w
from run_actor_eye_query_test import function
dma=(root/'src/client/snd_dma.c').read_text();body=function(dma,'void S_Update(');(d/'native_clock_update_actual.inc').write_text(body)
init=function(dma,'void S_Init(');assert init.index('S_StopAllSounds();')<init.index('S_ChannelSetup();')<init.index('S_Cod1NativeClockBegin();')
shutdown=function(dma,'void S_Shutdown(');assert shutdown.index('Sys_EnterCriticalSection(')<shutdown.index('S_Cod1NativeClockRetire();')<shutdown.index('S_AL_LabShutdown();')
cc=Path(shutil.which('cl.exe'));source=Path(__file__).with_name('native_clock_test.c')
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
flags=['/nologo','/W4','/O2','/MT','/std:c11','/fp:precise','/DWIN32','/D_CRT_SECURE_NO_WARNINGS','/I'+str(root/'src/client'),'/I'+str(d),*(['/fsanitize=address','/Zi']if a.asan else[])]
paths=['src/client/snd_dma.c','src/client/snd_cod1_native_clock.h','src/client/snd_cod1_native_clock.inc'];r=dict(status='running',asan=a.asan,inputs=[dict(path=x,sha256=hashlib.sha256((root/x).read_bytes()).hexdigest())for x in paths],actual_S_Update_sha256=hashlib.sha256(body.encode()).hexdigest(),lifecycle_hooks_verified=True,steps=[])
try:
 for label,cmd in [('compile',[str(cc),*flags,str(source),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link',*(['/DEBUG']if a.asan else[])]),('run',[str(d/'test.exe')])]:
  step=w.measure(cmd,d,label,w.windows_api(),100);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']
 r['result']=(d/'run.stdout.log').read_text().strip();assert 'actual native sound clock groups'in r['result'];r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
