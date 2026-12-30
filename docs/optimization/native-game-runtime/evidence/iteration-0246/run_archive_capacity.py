"""Build the real VM archive unit and natural nested wait/resume check."""
from pathlib import Path
import argparse,sys,json,hashlib,shutil,re
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');p.add_argument('--fixed',action='store_true');a=p.parse_args()
R=a.root.resolve();E=Path(__file__).parent;d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);(d/'dependencies').mkdir();sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
canonical=R/'tools/tests/gsc_stack_compare.c';prefix=canonical.read_text().split('static void relay(')[0]
prefix=re.sub(r'#include "([^"]+)"',lambda m:'#include "'+(canonical.parent/m[1]).resolve().as_posix()+'"',prefix)
names=['require','prepare_profile','prepare','frame','finish','expect','lookup','record','validate','fog','owner','sink']
prefix='\n'.join('#define '+x+' archive_trial_'+x for x in names)+'\n'+prefix+'\n'+'\n'.join('#undef '+x for x in names)+'\n'
(d/'archive_trial.inc').write_text(prefix)
cc=Path(shutil.which('cl.exe'));steps=[]
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
cmd=[str(cc),'/nologo','/std:c11','/O2','/Gy','/MT','/fp:precise','/D_CRT_SECURE_NO_WARNINGS','/I'+str(R/'src/game/cod1_gsc'),'/I'+str(d),'/Fo'+str(d)+'/',*(['/fsanitize=address','/Zi']if a.asan else[]),*(['/DTEST_CAPACITY_FIXED']if a.fixed else[]),str(E/'archive_capacity_test.c'),str(R/'src/game/cod1_gsc/gsc_native_imports.c'),str(R/'src/game/cod1_gsc/gsc_session.c'),'/sourceDependencies',str(d/'dependencies')+'/', '/Fe:'+str(d/'archive.exe'),'/link','/OPT:REF','/STACK:8388608']
r=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),fixture_sha256=sha(E/'archive_capacity_test.c'),canonical_harness_sha256=sha(canonical),generated_trial_sha256=sha(d/'archive_trial.inc'),steps=steps)
try:
 for name,c in [('build',cmd),('run',[str(d/'archive.exe')])]:
  x=w.measure(c,d,name,w.windows_api(),180);steps.append(x);assert not x['exit_code'] and not x['timed_out'] and x['owned_child_reaped'] and not Path(x['stderr']).read_bytes(),x
 r.update(status='PASS',result=Path(steps[-1]['stdout']).read_text(),exe_sha256=sha(d/'archive.exe'),dependencies=[dict(path=str(p),sha256=sha(p))for p in (d/'dependencies').glob('*.json')])
 assert 'PASS archive_capacity ' in r['result'];print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
