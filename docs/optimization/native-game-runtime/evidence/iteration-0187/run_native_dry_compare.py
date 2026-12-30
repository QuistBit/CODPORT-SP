"""Changed native source kernel compared to pinned local MSS sample/merge."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',required=True,type=Path);p.add_argument('--mss',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);a=p.parse_args()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(a.mss)=='7855b8fbae917cb8449f2d4361ab61b5ecec4df0a11130d797cb0aa99b4260ea'
P=a.proposal_root.resolve();sys.path.insert(0,str(P/'tools/tests'));import run_gsc_float32_randomfloat_test as w
source=Path(__file__).with_name('native_dry_compare.c');d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);cc=Path(shutil.which('cl.exe'))
r=dict(status='running',mss_sha256=sha(a.mss),source_sha256=sha(source),compiler=dict(path=str(cc),sha256=sha(cc)),production_inputs=[dict(path=str(P/x),sha256=sha(P/x))for x in ['src/client/snd_cod1_native_levels.h','src/client/snd_cod1_native_source.h','src/client/snd_cod1_source_pcm.h','src/client/snd_cod1_native_voice.inc','src/client/snd_mix.c']],steps=[])
try:
 flags=['/nologo','/W4','/O2','/MT','/fp:precise','/DWIN32','/D_CRT_SECURE_NO_WARNINGS','/I'+str(P/'src/client')]
 for label,cmd in [('compile',[str(cc),*flags,str(source),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d/'test.obj')]),('run',[str(d/'test.exe'),str(a.mss.resolve())])]:
  step=w.measure(cmd,d,label,w.windows_api(),100);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes()
 r['result']=(d/'run.stdout.log').read_text();assert 'original_compare=11520 cases/12CW scalar_mismatch=0 states=46080'in r['result'];assert 'C4013'not in(d/'compile.stdout.log').read_text(errors='replace');r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
