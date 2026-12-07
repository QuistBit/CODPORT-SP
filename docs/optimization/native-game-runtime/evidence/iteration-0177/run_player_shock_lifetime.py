"""Source-pinned private GAME lifetime diagnostic; does not execute ClientBegin or audio."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--proposal-root',required=True,type=Path)
p.add_argument('--build-dir',required=True,type=Path)
p.add_argument('--asan',action='store_true')
a=p.parse_args();root=a.proposal_root.resolve();sys.path.insert(0,str(root/'tools/tests'))
import run_gsc_float32_randomfloat_test as w
d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False)
source=Path(__file__).with_name('player_shock_lifetime_test.c');cc=Path(shutil.which('cl.exe'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
inputs=[root/'src/game/g_cod1_player_lifetime.inc',root/'src/game/g_cod1_player_lifetime.h',root/'src/game/cod1_gsc/gsc_fixture.h']
r=dict(status='running',asan=a.asan,source_sha256=sha(source),compiler=dict(path=str(cc),sha256=sha(cc)),production_inputs=[dict(path=str(q),sha256=sha(q))for q in inputs],steps=[])
try:
 flags=['/nologo','/W4','/O2','/Oy-','/MT','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS','/I'+str(root/'src/game')]
 if a.asan:flags+=['/fsanitize=address','/Zi']
 for label,cmd in [('compile',[str(cc),*flags,str(source),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\']),('run',[str(d/'test.exe')])]:
  step=w.measure(cmd,d,label,w.windows_api(),100);r['steps'].append(step)
  assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped'],step
  assert not Path(step['stderr']).read_bytes()
 assert 'C4013'not in(d/'compile.stdout.log').read_text(errors='replace')
 assert all(sha(q)==v['sha256']for q,v in zip(inputs,r['production_inputs']))
 r['result']=(d/'run.stdout.log').read_text();assert 'PLAYER_SHOCK_LIFETIME groups=12 passed'in r['result']
 r.update(status='passed',executable_sha256=sha(d/'test.exe'));print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
