"""Rebuild existing archive tests, changing only the white-box archive owner counter name."""
from pathlib import Path
import argparse,sys,json,hashlib,subprocess
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args();R=a.root.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
report=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),counter_mapping='retained_owner_refs -> retained_archive_refs for archive-only assertions; expected counts/guards/scenarios unchanged',cases=[])
try:
 for iteration in [241,242,243]:
  old=R/f'docs/optimization/native-game-runtime/evidence/iteration-{iteration:04d}';case=d/f'E{iteration+2:04d}';case.mkdir();fixture=old/'stack_wait_archive_test.c';runner=old/'run_stack_wait_archive.py';source=fixture.read_text();adapted=source.replace('retained_owner_refs','retained_archive_refs');(case/fixture.name).write_text(adapted);(case/runner.name).write_bytes(runner.read_bytes())
  st=w.measure([sys.executable,str(case/runner.name),'--root',str(R),'--build-dir',str(case/'compiled'),*(['--asan']if a.asan else[])],case,'supervisor',w.windows_api(),300);receipt=json.loads((case/'compiled/receipt.json').read_text());assert not st['exit_code']and not st['timed_out']and receipt['status']=='PASS'
  report['cases'].append(dict(original_iteration=iteration,original_fixture_sha256=sha(fixture),original_runner_sha256=sha(runner),adapted_fixture_sha256=sha(case/fixture.name),renamed_occurrences=source.count('retained_owner_refs'),steps=[st],receipt=receipt));print(iteration,'PASS',flush=True)
 report['status']='PASS'
finally:(d/'receipt.json').write_text(json.dumps(report,indent=2)+'\n')
