"""Alternate the sealed E0278 fixed archive executable and its live-depth successor."""
from pathlib import Path
import argparse,json,hashlib,sys,shutil,importlib.util
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--control-build',type=Path,required=True);p.add_argument('--candidate-build',type=Path,required=True);p.add_argument('--output-dir',type=Path,required=True);a=p.parse_args()
R=a.root.resolve();E=Path(__file__).parent;d=a.output_dir.resolve();d.mkdir(parents=True,exist_ok=False)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
# Import only the existing private-catalog context, without executing its CLI.
source=(E/'run_archive_cost.py').read_text().split('p=argparse.ArgumentParser()')[0];scope={'__file__':str(E/'run_archive_cost.py')};exec(source,scope)
control=json.loads((a.control_build/'receipt.json').read_text());candidate=json.loads((a.candidate_build/'receipt.json').read_text())
for x,b in ((control,a.control_build),(candidate,a.candidate_build)):
 assert x['status']=='PASS' and not x['asan'] and sha(b/'archive.exe')==x['exe_sha256']
 for dep in x['dependencies']:assert sha(dep['path'])==dep['sha256']
assert control['fixture_sha256']==sha(E.parent/'iteration-0276/archive_cost_test.c') and candidate['fixture_sha256']==sha(E/'archive_cost_test.c')
r=dict(status='RUNNING',comparison='A existing fixed MAX_FRAMES archive; B variable actual-depth archive; both profile1, same real public Actor-plan/owned-wait producer',control_receipt_sha256=sha(a.control_build/'receipt.json'),candidate_receipt_sha256=sha(a.candidate_build/'receipt.json'),control_exe_sha256=control['exe_sha256'],candidate_exe_sha256=candidate['exe_sha256'],runner_sha256=sha(__file__),order=['A','B','B','A','B','A','A','B'],steps=[],results=[])
try:
 with scope['private_catalogs'](R,d,r) as private:
  for depth in (2,4,8,14):
   for trial,kind in enumerate(r['order']):
    exe=(a.control_build if kind=='A' else a.candidate_build)/'archive.exe'
    step=w.measure([str(exe),'1',str(depth),'100'],private,'run-'+str(depth)+'-'+str(trial),w.windows_api(),120)
    for key in ('stdout','stderr'):
     target=d/Path(step[key]).name;shutil.copyfile(step[key],target);step[key]=str(target)
    r['steps'].append(step);assert not step['exit_code'] and not step['timed_out'] and step['owned_child_reaped'] and not Path(step['stderr']).read_bytes()
    row=json.loads(Path(step['stdout']).read_text());assert row['status']=='PASS' and row['profile']==1 and row['depth']==depth and row['repetitions']==100 and row['warmup_Sessions']==2 and row['snapshots']==200 and row['held_cells']==3 and row['outputs_per_Session']==4
    assert row['child_storage_bytes']==(776 if kind=='A' else 168+32*depth+96)
    r['results'].append(dict(variant=kind,trial=trial,**row))
 r['status']='PASS';print(json.dumps(dict(status='PASS',trials=len(r['results']),Sessions=3264)))
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
