from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser();p.add_argument('--proposal-root',required=True,type=Path);p.add_argument('--image',required=True,type=Path);p.add_argument('--mss',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--asan',action='store_true');a=p.parse_args();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375'and sha(a.mss)=='7855b8fbae917cb8449f2d4361ab61b5ecec4df0a11130d797cb0aa99b4260ea';P=a.proposal_root.resolve();sys.path.insert(0,str(P/'tools/tests'));import run_gsc_float32_randomfloat_test as w
from run_actor_eye_query_test import function
d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);source=Path(__file__).with_name('bits_contract.c');(d/'actual_add_software.inc').write_text(function((P/'src/client/snd_cod1_native_voice.inc').read_text(),'static int SNV_AddSoftware('));cc=Path(shutil.which('cl.exe'));r=dict(status='running',asan=a.asan,source_sha256=sha(source),bootstrap_sha256=sha(source.with_name('original_bootstrap.inc')),ENGINE_sha256=sha(a.image),MSS_sha256=sha(a.mss),production_inputs=[dict(path='src/client/snd_cod1_native_voice.inc',sha256=sha(P/'src/client/snd_cod1_native_voice.inc'))],steps=[])
try:
 flags=['/nologo','/W4','/O2','/MT','/Oy-','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS','/I'+str(d)]
 if a.asan:flags+=['/fsanitize=address','/Zi'];shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
 for label,cmd in [('compile',[str(cc),*flags,str(source),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d/'test.obj')]),('run',[str(d/'test.exe'),str(a.image.resolve()),str(a.mss.resolve())])]:
  step=w.measure(cmd,d,label,w.windows_api(),60);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes()
 r['result']=(d/'run.stdout.log').read_text();assert 'PASS BITS_CONTRACT engine_cases=9 direct_MSS_cases=8'in r['result']and 'actual_device_calls=0 copy_cases=1280'in r['result'];assert 'C4013'not in(d/'compile.stdout.log').read_text(errors='replace');r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
