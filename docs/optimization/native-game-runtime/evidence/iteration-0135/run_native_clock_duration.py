"""Run bounded original clock/duration spans and pure MSS WAV-info; x86 MSVC."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib,os
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--engine-image',required=True,type=Path);p.add_argument('--mss-dll',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);a=p.parse_args()
root=Path(__file__).resolve().parents[5];sys.path.insert(0,str(root/'tools/tests'));import run_gsc_float32_randomfloat_test as w
expected=['16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375','7855b8fbae917cb8449f2d4361ab61b5ecec4df0a11130d797cb0aa99b4260ea']
assert os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()=='x86','Use x86 MSVC developer environment'
inputs=[]
for path,digest in zip([a.engine_image.resolve(),a.mss_dll.resolve()],expected):
    actual=hashlib.sha256(path.read_bytes()).hexdigest();assert actual==digest,(str(path),'unexpected original input hash');inputs.append({'path':str(path),'sha256':actual})
d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);source=Path(__file__).with_name('native_clock_duration_probe.c');cc=Path(shutil.which('cl.exe'));r={'status':'running','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'original_inputs':inputs,'steps':[]}
try:
    commands=[('compile',[str(cc),'/nologo','/W4','/O2','/Oy-','/MT','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS',str(source),'/Fe:'+str(d/'probe.exe'),'/Fo:'+str(d)+'\\','/link','/BASE:0x10000000','/DYNAMICBASE:NO','/FIXED']),('run',[str(d/'probe.exe'),str(a.engine_image.resolve()),str(a.mss_dll.resolve())])]
    for label,cmd in commands:
        step=w.measure(cmd,d,label,w.windows_api(),90);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']
    r['output']=(d/'run.stdout.log').read_text();assert 'PASS 3 original clock groups, 12 actual MSS WAV-info cases, 84 original duration cases' in r['output'];r['status']='passed';print(r['output'].splitlines()[-1])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
