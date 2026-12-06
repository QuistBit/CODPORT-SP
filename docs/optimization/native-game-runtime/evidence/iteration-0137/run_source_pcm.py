"""Actual accepted PCM loader/resampler source provenance, x86 MSVC."""
from pathlib import Path
import argparse,sys,json,shutil,hashlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--asan',action='store_true');a=p.parse_args();root=a.proposal_root.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False)
sys.path.insert(0,str(root/'tools/tests'));import run_gsc_float32_randomfloat_test as w
from run_actor_eye_query_test import function
names=['GetLittleShort','GetLittleLong','FindNextChunk','FindChunk','GetWavinfo','ResampleSfx','ResampleSfxRaw','S_LoadSound'];returns=['static short','static int','static void','static void','static wavinfo_t','static void','static int','qboolean'];path=root/'src/client/snd_mem.c';fragments=[function(path.read_text(),t+' '+n+'(')for n,t in zip(names,returns)];(d/'source_pcm_actual.inc').write_text('\n'.join(fragments));cc=Path(shutil.which('cl.exe'));source=Path(__file__).with_name('source_pcm_test.c')
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
flags=['/nologo','/W4','/O2','/MT','/std:c11','/fp:precise','/DWIN32','/D_CRT_SECURE_NO_WARNINGS','/I'+str(root/'src/client'),'/I'+str(d),*(['/fsanitize=address','/Zi']if a.asan else[])]
r=dict(status='running',asan=a.asan,source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),functions=names,fragment_sha256=hashlib.sha256((d/'source_pcm_actual.inc').read_bytes()).hexdigest(),steps=[])
try:
 for label,cmd in [('compile',[str(cc),*flags,str(source),str(root/'src/game/q_shared.c'),str(root/'src/game/q_math.c'),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link',*(['/DEBUG']if a.asan else[])]),('run',[str(d/'test.exe')])]:
  step=w.measure(cmd,d,label,w.windows_api(),100);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']
 r['result']=(d/'run.stdout.log').read_text().strip();assert 'PASS 21 actual PCM loader'in r['result'];r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
