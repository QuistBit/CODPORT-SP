"""Run only the previously unqualified original alias selector and RNG boundary."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--repo-root',required=True,type=Path);p.add_argument('--engine-image',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);a=p.parse_args();root=a.repo_root.resolve();sys.path.insert(0,str(root/'tools/tests'));import run_gsc_float32_randomfloat_test as w
assert hashlib.sha256(a.engine_image.read_bytes()).hexdigest()=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375'
d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);source=Path(__file__).with_name('native_alias_choice_oracle.c');cc=Path(shutil.which('cl.exe'));r=dict(status='running',oracle_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),steps=[])
try:
 for label,cmd in [('compile',[str(cc),'/nologo','/W4','/O2','/Oy-','/MT','/std:c11','/I'+str(root/'src/client'),'/DWIN32','/D_CRT_SECURE_NO_WARNINGS',str(source),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link','/BASE:0x10000000','/DYNAMICBASE:NO','/FIXED']),('run',[str(d/'test.exe'),str(a.engine_image.resolve())])]:
  step=w.measure(cmd,d,label,w.windows_api(),100);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']
 r['result']=(d/'run.stdout.log').read_text();assert 'PASS 7200 original/production selector comparisons' in r['result'];r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
