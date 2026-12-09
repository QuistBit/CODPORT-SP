"""Focused production-owner check; run in an x86 MSVC developer environment."""
from pathlib import Path
import argparse,sys,json,hashlib,shutil
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args()
R=a.root.resolve();E=Path(__file__).parent;d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);(d/'dependencies').mkdir();sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
cc=Path(shutil.which('cl.exe'));steps=[]
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
cmd=[str(cc),'/nologo','/std:c11','/O2','/Gy','/MT','/fp:precise','/D_CRT_SECURE_NO_WARNINGS','/I'+str(R/'src/game/cod1_gsc'),'/Fo'+str(d)+'/',*(['/fsanitize=address','/Zi']if a.asan else[]),str(E/'argument_lifetime_test.c'),str(R/'src/game/cod1_gsc/gsc_native_imports.c'),str(R/'src/game/cod1_gsc/gsc_session.c'),'/sourceDependencies',str(d/'dependencies')+'/', '/Fe:'+str(d/'lifetime.exe'),'/link','/OPT:REF','/STACK:8388608']
r=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),fixture_sha256=sha(E/'argument_lifetime_test.c'),steps=steps)
try:
 for name,c in [('build',cmd),('run',[str(d/'lifetime.exe')])]:
  x=w.measure(c,d,name,w.windows_api(),180);steps.append(x);assert not x['exit_code'] and not x['timed_out'] and x['owned_child_reaped'] and not Path(x['stderr']).read_bytes(),x
 r.update(status='PASS',result=Path(steps[-1]['stdout']).read_text(),exe_sha256=sha(d/'lifetime.exe'),dependencies=[dict(path=str(p),sha256=sha(p))for p in (d/'dependencies').glob('*.json')])
 assert 'PASS lifetime_groups=7' in r['result'];print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
