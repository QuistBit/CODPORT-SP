"""Compare changed production wet/controller/CG math with pinned local originals."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description=__doc__)
for name in ['proposal-root','provider','image','cgame','build-dir']:p.add_argument('--'+name,required=True,type=Path)
a=p.parse_args();root=a.proposal_root.resolve();sys.path.insert(0,str(root/'tools/tests'));import run_gsc_float32_randomfloat_test as w
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(a.provider)=='37faa064ea1e5ae4909ab97f96a43f1d8fc5e40380c0d30ee78e61560daed264' and sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375' and sha(a.cgame)=='6e51c61f3780654cbaecdef149810ccf3ab665aaeafa5ae75a13f714abc0f29b'
d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);cc=Path(shutil.which('cl.exe'));r=dict(status='running',inputs={name:dict(path=str(path),sha256=sha(path))for name,path in [('provider',a.provider),('ENGINE',a.image),('CGAME',a.cgame)]},compiler=dict(path=str(cc),sha256=sha(cc)),source_sha256={},steps=[],results={})
try:
 for name,arg in [('wet_provider_numeric',a.provider),('wet_controller_numeric',a.image),('wet_cgame_numeric',a.cgame),('wet_targets_numeric',a.cgame)]:
  source=Path(__file__).with_name(name+'.c');r['source_sha256'][name]=sha(source)
  flags=['/nologo','/W4','/O2','/Oy-','/MT','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS','/I'+str(root/'src/client'),'/I'+str(root/'src/game')]
  for label,cmd in [('compile',[str(cc),*flags,str(source),'/Fe:'+str(d/(name+'.exe')),'/Fo:'+str(d)+'\\']),('run',[str(d/(name+'.exe')),str(arg.resolve())])]:
   step=w.measure(cmd,d,name+'-'+label,w.windows_api(),100);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped'];assert not Path(step['stderr']).read_bytes()
  assert 'C4013'not in (d/(name+'-compile.stdout.log')).read_text(errors='replace');r['results'][name]=(d/(name+'-run.stdout.log')).read_text();assert r['results'][name].startswith('PASS ');print(r['results'][name])
 r['status']='passed'
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
