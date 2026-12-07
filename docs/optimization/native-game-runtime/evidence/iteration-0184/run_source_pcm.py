"""Pinned original source pipeline and actual production PCM/cache boundary."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',required=True,type=Path);p.add_argument('--mss',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--cache-only-asan',action='store_true');a=p.parse_args()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(a.mss)=='7855b8fbae917cb8449f2d4361ab61b5ecec4df0a11130d797cb0aa99b4260ea'
P=a.proposal_root.resolve();sys.path.insert(0,str(P/'tools/tests'));import run_gsc_float32_randomfloat_test as w;from run_actor_eye_query_test import function
d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);source=Path(__file__).with_name('mss_source_pcm.c');cc=Path(shutil.which('cl.exe'));actual=P/'src/client/snd_mem.c'
body=function(actual.read_text(),'static void ResampleSfx(');(d/'actual_resample.inc').write_text(body,encoding='utf-8')
r=dict(status='running',cache_only_asan=a.cache_only_asan,mss_sha256=sha(a.mss),source_sha256=sha(source),compiler=dict(path=str(cc),sha256=sha(cc)),production_inputs=[dict(path=str(P/x),sha256=sha(P/x))for x in ['src/client/snd_cod1_pcm_cursor.inc','src/client/snd_cod1_alias.h','src/client/snd_local.h','src/client/snd_mem.c']],extracted_body_sha256=hashlib.sha256(body.encode()).hexdigest(),steps=[])
try:
 flags=['/nologo','/W4','/O2','/MT','/fp:precise','/DWIN32','/D_CRT_SECURE_NO_WARNINGS','/I'+str(P/'src/client'),'/I'+str(d)]
 if a.cache_only_asan:flags+=['/fsanitize=address','/Zi'];shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
 for label,cmd in [('compile',[str(cc),*flags,str(source),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d/'test.obj')]),('run',[str(d/'test.exe'),'--cache-only'if a.cache_only_asan else str(a.mss.resolve())])]:
  step=w.measure(cmd,d,label,w.windows_api(),180);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes()
 r['result']=(d/'run.stdout.log').read_text();assert r['result'].startswith('PASS ');assert'C4013'not in(d/'compile.stdout.log').read_text(errors='replace');r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
