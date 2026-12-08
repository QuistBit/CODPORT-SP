"""Pinned original ENGINE bootstrap/MSS quantum boundary; optional real device probe."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',required=True,type=Path);p.add_argument('--image',required=True,type=Path);p.add_argument('--mss',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--device-probe',action='store_true');p.add_argument('--control',action='store_true');a=p.parse_args();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375'and sha(a.mss)=='7855b8fbae917cb8449f2d4361ab61b5ecec4df0a11130d797cb0aa99b4260ea'
P=a.proposal_root.resolve();sys.path.insert(0,str(P/'tools/tests'));import run_gsc_float32_randomfloat_test as w
d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False)
native=P/'src/win32/win_snd.c';text=native.read_text();start=text.index('if ( s_khz->integer == 44 )');end=text.index('\n\tmemset( &format',start);(d/'native_rate_selection.inc').write_text(text[start:end])
source=Path(__file__).with_name('original_driver_quantum.c'if a.device_probe else'original_quantum_boundary.c');cc=Path(shutil.which('cl.exe'));r=dict(status='running',device_probe=a.device_probe,control=a.control,native_source_sha256=sha(native),source_sha256=sha(source),ENGINE_sha256=sha(a.image),MSS_sha256=sha(a.mss),compiler=dict(path=str(cc),sha256=sha(cc)),steps=[])
try:
 flags=['/nologo','/W4','/O2','/Oy-','/MT','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS','/I'+str(d),*(['/DCONTROL']if a.control else[])];args=[str(a.mss.resolve())]if a.device_probe else[str(a.image.resolve()),str(a.mss.resolve())]
 for label,cmd in [('compile',[str(cc),*flags,str(source),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d/'test.obj')]),('run',[str(d/'test.exe'),*args])]:
  step=w.measure(cmd,d,label,w.windows_api(),100);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes()
 r['result']=(d/'run.stdout.log').read_text();assert('PASS DRIVER_QUANTUM local_device_success='if a.device_probe else'PASS QUANTUM_SIZING wave_cases=48 DS_cases=36')in r['result'];assert'C4013'not in(d/'compile.stdout.log').read_text(errors='replace');r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
