"""Compare the new production sound projection against the original CG constructor using private installed assets."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib,zipfile
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',required=True,type=Path);p.add_argument('--cgame',required=True,type=Path);p.add_argument('--pk3',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);a=p.parse_args();root=a.proposal_root.resolve();sys.path.insert(0,str(root/'tools/tests'));import run_gsc_float32_randomfloat_test as w
assert hashlib.sha256(a.cgame.read_bytes()).hexdigest()=='6e51c61f3780654cbaecdef149810ccf3ab665aaeafa5ae75a13f714abc0f29b'
d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);source=Path(__file__).with_name('shock_resource_oracle.c');cc=Path(shutil.which('cl.exe'));assets=[]
with zipfile.ZipFile(a.pk3)as z:
 for name in sorted(n for n in z.namelist()if n.endswith('.shock')):
  data=z.read(name);target=d/('private-'+Path(name).name);target.write_bytes(data);assets.append(dict(name=name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),private_path=str(target)))
assert len(assets)==6
r=dict(status='running',source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),production_parse_sha256=hashlib.sha256((root/'src/client/cod1_shock_parse.h').read_bytes()).hexdigest(),original_CGAME_sha256=hashlib.sha256(a.cgame.read_bytes()).hexdigest(),assets=assets,steps=[])
try:
 flags=['/nologo','/W4','/O2','/Oy-','/MT','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS',*['/I'+str(root/x)for x in ['src/client','src/game','src/qcommon']]]
 for label,cmd in [('compile',[str(cc),*flags,str(source),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\']),('run',[str(d/'test.exe'),str(a.cgame.resolve()),*[x['private_path']for x in assets]])]:
  step=w.measure(cmd,d,label,w.windows_api(),100);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']
 r['result']=(d/'run.stdout.log').read_text();assert 'PASS 720 production shock projections'in r['result'];assert not(d/'run.stderr.log').read_bytes();r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
