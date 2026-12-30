"""New original software2D wet state/lifetime chain, not unchanged DSP math."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',required=True,type=Path);p.add_argument('--image',required=True,type=Path);p.add_argument('--mss',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--asan',action='store_true');a=p.parse_args()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375'and sha(a.mss)=='7855b8fbae917cb8449f2d4361ab61b5ecec4df0a11130d797cb0aa99b4260ea'
P=a.proposal_root.resolve();sys.path.insert(0,str(P/'tools/tests'));import run_gsc_float32_randomfloat_test as w
source=Path(__file__).with_name('native_software_compare.c');d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);cc=Path(shutil.which('cl.exe'));r=dict(status='running',host_asan=a.asan,source_sha256=sha(source),ENGINE_sha256=sha(a.image),MSS_sha256=sha(a.mss),production_inputs=[dict(path=str(P/x),sha256=sha(P/x))for x in ['src/client/snd_cod1_software_core.h','src/client/snd_cod1_native_source.h','src/client/snd_cod1_native_levels.h','src/client/snd_cod1_source_pcm.h']],steps=[])
try:
 flags=['/nologo','/W4','/O2','/Oy-','/MT','/std:c11','/I'+str(P/'src/client'),'/DWIN32','/D_CRT_SECURE_NO_WARNINGS']
 if a.asan:flags+=['/fsanitize=address','/Zi'];shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
 for label,cmd in [('compile',[str(cc),*flags,str(source),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d/'test.obj')]),('run',[str(d/'test.exe'),str(a.image.resolve()),str(a.mss.resolve())])]:
  step=w.measure(cmd,d,label,w.windows_api(),150);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes()
 r['result']=(d/'run.stdout.log').read_text();assert 'PASS NATIVE_DSP cases=6240/12CW'in r['result'];assert 'C4013'not in(d/'compile.stdout.log').read_text(errors='replace');r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
