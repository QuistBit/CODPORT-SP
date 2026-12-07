"""Actual canonical PCM producer and loader consumer, bounded ownership cases."""
from pathlib import Path
import argparse,sys,json,shutil,hashlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--asan',action='store_true');a=p.parse_args()
P=a.proposal_root.resolve();sys.path.insert(0,str(P/'tools/tests'));from run_actor_eye_query_test import function;import run_gsc_float32_randomfloat_test as w
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);source=Path(__file__).with_name('canonical_pcm_test.c');cc=Path(shutil.which('cl.exe'));mem=(P/'src/client/snd_mem.c').read_text();dma=(P/'src/client/snd_dma.c').read_text()
control=P.parents[1]/'iteration-0181/proposal/src/client/snd_mem.c'
generated={'canonical_owner_actual.inc':(P/'src/client/snd_cod1_original_pcm.inc').read_text(),
 'canonical_wave_actual.inc':mem[mem.index('static byte    *data_p;'):mem.index('static int ResampleSfx(')],
 'canonical_resample_actual.inc':function(mem,'static int ResampleSfx(')+'\n'+function(mem,'static int ResampleSfxRaw('),
 'canonical_load_actual.inc':function(mem,'qboolean S_LoadSound('),
 'canonical_memoryload_actual.inc':function(dma,'void S_memoryLoad('),
 'canonical_evict_actual.inc':function(dma,'void S_FreeOldestSound('),
 'canonical_resample_control.inc':function(control.read_text(),'static void ResampleSfx(').replace('static void ResampleSfx(','static void ControlResampleSfx(',1)}
for n,text in generated.items():(d/n).write_text(text,encoding='utf-8')
r=dict(status='running',asan=a.asan,source_sha256=sha(source),generated_sha256={n:sha(d/n)for n in generated},production_inputs=[dict(path=str(P/x),sha256=sha(P/x))for x in ['src/client/snd_mem.c','src/client/snd_dma.c','src/client/snd_cod1_original_pcm.inc','src/client/snd_local.h','src/client/snd_cod1_source_pcm.h','src/client/snd_cod1_loaded_owner.inc','src/qcommon/common.c']],steps=[])
try:
 flags=['/nologo','/W4','/O2','/MT','/fp:precise','/DWIN32','/D_CRT_SECURE_NO_WARNINGS','/I'+str(P/'src/client'),'/I'+str(d)]
 if a.asan:flags+=['/fsanitize=address','/Zi'];shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
 for label,cmd in [('compile',[str(cc),*flags,str(source),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d/'test.obj')]),('run',[str(d/'test.exe')])]:
  step=w.measure(cmd,d,label,w.windows_api(),180);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes()
 r['result']=(d/'run.stdout.log').read_text();assert r['result'].startswith('CANONICAL_PCM groups=');assert'C4013'not in(d/'compile.stdout.log').read_text(errors='replace');r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
