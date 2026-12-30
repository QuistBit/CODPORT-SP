"""Pinned original native3D EAL bridge, authored manager and property observers."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',required=True,type=Path);p.add_argument('--engine-image',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);a=p.parse_args();root=a.proposal_root.resolve();sys.path.insert(0,str(root/'tools/tests'));import run_gsc_float32_randomfloat_test as w
assert hashlib.sha256(a.engine_image.read_bytes()).hexdigest()=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375'
d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);source=Path(__file__).with_name('channel_route_oracle.c');cc=Path(shutil.which('cl.exe'));r=dict(status='running',channel_header_sha256=hashlib.sha256((root/'src/game/bg_cod1_sound_channel.h').read_bytes()).hexdigest(),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),original_image_sha256=hashlib.sha256(a.engine_image.read_bytes()).hexdigest(),steps=[])
try:
 for label,cmd in [('compile',[str(cc),'/nologo','/W4','/O2','/Oy-','/MT','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS','/I'+str(root/'src/client'),'/I'+str(root/'src/game'),str(source),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\']),('run',[str(d/'test.exe'),str(a.engine_image.resolve())])]:
  step=w.measure(cmd,d,label,w.windows_api(),100);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']
 r['result']=(d/'run.stdout.log').read_text();assert 'PASS 120 original alias/class/route cases'in r['result'];assert not(d/'run.stderr.log').read_bytes();r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
