"""Compare actual original mono ready service against the connected native mono candidate, including finite EOF/tail."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',required=True,type=Path);p.add_argument('--mss',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--asan',action='store_true');a=p.parse_args()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(a.mss)=='7855b8fbae917cb8449f2d4361ab61b5ecec4df0a11130d797cb0aa99b4260ea'
P=a.proposal_root.resolve();sys.path.insert(0,str(P/'tools/tests'));import run_gsc_float32_randomfloat_test as w
source=Path(__file__).with_name('original_mono_service.c');d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);cc=Path(shutil.which('cl.exe'));r=dict(status='running',host_asan=a.asan,control=False,source_sha256=sha(source),MSS_sha256=sha(a.mss),production_inputs=[dict(path=str(P/x),sha256=sha(P/x))for x in ['src/client/snd_cod1_software_core.h','src/client/snd_cod1_native_source.h','src/client/snd_cod1_native_levels.h','src/client/snd_cod1_source_pcm.h']],steps=[])
try:
 flags=['/nologo','/W4','/O2','/Oy-','/MT','/std:c11','/I'+str(P/'src/client'),'/DWIN32','/D_CRT_SECURE_NO_WARNINGS']
 if a.asan:flags+=['/fsanitize=address','/Zi'];shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
 for label,cmd in [('compile',[str(cc),*flags,str(source),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d/'test.obj')]),('run',[str(d/'test.exe'),str(a.mss.resolve())])]:
  step=w.measure(cmd,d,label,w.windows_api(),150);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes()
 r['result']=(d/'run.stdout.log').read_text();assert 'PASS MONO_SERVICE cases=84 different_cases=0 source_or_DSP_scalar_differences=0 phase_differences=0 stopped=24 copies=3840'in r['result'];assert 'dry_differences=0 wet_checks='in r['result']and 'wet_differences=0 mono16_copy_checks='in r['result']and 'guard_suffix=PASS'in r['result'];assert 'C4013'not in(d/'compile.stdout.log').read_text(errors='replace');r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
