"""Qualify the pinned original integrated MSS software reverb component."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',required=True,type=Path);p.add_argument('--mss',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);a=p.parse_args();sys.path.insert(0,str(a.proposal_root.resolve()/'tools/tests'));import run_gsc_float32_randomfloat_test as w
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(a.mss)=='7855b8fbae917cb8449f2d4361ab61b5ecec4df0a11130d797cb0aa99b4260ea'
d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);source=Path(__file__).with_name('mss_software_oracle.c');cc=Path(shutil.which('cl.exe'));r=dict(status='running',mss_sha256=sha(a.mss),source_sha256=sha(source),compiler=dict(path=str(cc),sha256=sha(cc)),steps=[])
try:
 for label,cmd in [('compile',[str(cc),'/nologo','/W4','/O2','/Oy-','/MT','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS',str(source),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\']),('run',[str(d/'test.exe'),str(a.mss.resolve())])]:
  step=w.measure(cmd,d,label,w.windows_api(),180);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped'];assert not Path(step['stderr']).read_bytes()
 assert 'C4013'not in(d/'compile.stdout.log').read_text(errors='replace');r['result']=(d/'run.stdout.log').read_text();assert 'PASS original MSS software 'in r['result'] and 'VOLUME original MSS internal volume/pan cases=300/12CW'in r['result'];r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
