"""Bounded new original pause/scale/MSS PCM duration provenance; no audio driver."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib,os
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--engine-image',required=True,type=Path);p.add_argument('--mss-dll',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);a=p.parse_args();root=Path(__file__).resolve().parents[5];sys.path.insert(0,str(root/'tools/tests'));import run_gsc_float32_randomfloat_test as w
assert os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()=='x86'
inputs=[]
for path,digest in zip([a.engine_image.resolve(),a.mss_dll.resolve()],['16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375','7855b8fbae917cb8449f2d4361ab61b5ecec4df0a11130d797cb0aa99b4260ea']):
 assert hashlib.sha256(path.read_bytes()).hexdigest()==digest;inputs.append(dict(path=str(path),sha256=digest))
d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);source=Path(__file__).with_name('native_clock_boundary_probe.c');cc=Path(shutil.which('cl.exe'));r=dict(status='running',original_inputs=inputs,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),steps=[])
try:
 for label,cmd in [('compile',[str(cc),'/nologo','/W4','/O2','/Oy-','/MT','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS',str(source),'/Fe:'+str(d/'probe.exe'),'/Fo:'+str(d)+'\\','/link','/BASE:0x10000000','/DYNAMICBASE:NO','/FIXED']),('run',[str(d/'probe.exe'),str(a.engine_image.resolve()),str(a.mss_dll.resolve())])]:
  step=w.measure(cmd,d,label,w.windows_api(),100);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']
 r['result']=(d/'run.stdout.log').read_text();assert 'PASS 8 original pause/resume groups, 60 original scale cases, 144 actual MSS PCM ms-position cases'in r['result'];r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
