"""Execute original GAME ring producer and CG cursor/restoration, with explicit leaves."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--repo-root',required=True,type=Path);p.add_argument('--game-dll',required=True,type=Path);p.add_argument('--cgame-dll',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);a=p.parse_args();R=a.repo_root.resolve();sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
for file,digest in [(a.game_dll,'27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'),(a.cgame_dll,'6e51c61f3780654cbaecdef149810ccf3ab665aaeafa5ae75a13f714abc0f29b')]:assert hashlib.sha256(file.read_bytes()).hexdigest()==digest
d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);source=Path(__file__).with_name('native_event_probe.c');cc=Path(shutil.which('cl.exe'));r=dict(status='running',source=w.pin(source),runner=w.pin(__file__),originals=[w.pin(a.game_dll),w.pin(a.cgame_dll)],steps=[])
try:
 for label,cmd in [('compile',[str(cc),'/nologo','/W4','/O2','/Oy-','/MT','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS',str(source),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link','/BASE:0x10000000','/DYNAMICBASE:NO','/FIXED']),('run',[str(d/'test.exe'),str(a.game_dll.resolve()),str(a.cgame_dll.resolve())])]:
  step=w.measure(cmd,d,label,w.windows_api(),100);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']
 r['result']=(d/'run.stdout.log').read_text();assert 'PASS producer=96 cursor=146 original event transitions'in r['result'];assert not(d/'run.stderr.log').read_bytes();r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
