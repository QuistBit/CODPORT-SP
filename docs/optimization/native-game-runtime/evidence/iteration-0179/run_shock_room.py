"""Pinned original214 ENGINE handler and CG projection with explicit observer leaves."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',required=True,type=Path);p.add_argument('--image',required=True,type=Path);p.add_argument('--cgame',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);a=p.parse_args();root=a.proposal_root.resolve();sys.path.insert(0,str(root/'tools/tests'));import run_gsc_float32_randomfloat_test as w
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375'and sha(a.cgame)=='6e51c61f3780654cbaecdef149810ccf3ab665aaeafa5ae75a13f714abc0f29b'
d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);cc=Path(shutil.which('cl.exe'));r=dict(status='running',image_sha256=sha(a.image),CGAME_sha256=sha(a.cgame),compiler=dict(path=str(cc),sha256=sha(cc)),source_sha256={},steps=[])
try:
 for name,arg in [('shock_room_oracle',a.image),('shock_room_cgame',a.cgame)]:
  source=Path(__file__).with_name(name+'.c');r['source_sha256'][name]=sha(source);flags=['/nologo','/W4','/O2','/Oy-','/MT','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS']
  for label,cmd in [('compile',[str(cc),*flags,str(source),'/Fe:'+str(d/(name+'.exe')),'/Fo:'+str(d)+'\\']),('run',[str(d/(name+'.exe')),str(arg.resolve())])]:
   step=w.measure(cmd,d,name+'-'+label,w.windows_api(),100);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped'],step;assert not Path(step['stderr']).read_bytes()
  assert'C4013'not in(d/(name+'-compile.stdout.log')).read_text(errors='replace');r[name]=(d/(name+'-run.stdout.log')).read_text();print(r[name])
 assert'PASS 3605 original room214 setter/frame cases/12CW'in r['shock_room_oracle']and'PASS 4752 original CG214 projections/12CW'in r['shock_room_cgame'];r['status']='passed'
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
