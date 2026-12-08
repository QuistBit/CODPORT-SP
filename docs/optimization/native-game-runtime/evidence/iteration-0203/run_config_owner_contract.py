"""Actual original string-service and bank owner with authored arena/command leaves."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',required=True,type=Path);p.add_argument('--image',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--asan',action='store_true');a=p.parse_args();R=a.root.resolve();sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);source=Path(__file__).with_name('config_owner_contract.c');cc=Path(shutil.which('cl.exe'));assert sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375'
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
flags=['/nologo','/W4','/we4013','/O2','/MT','/Gy','/Oy-','/fp:strict','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS',*(['/fsanitize=address','/Zi']if a.asan else[])]
r=dict(status='running',asan=a.asan,source_sha256=sha(source),runner_sha256=sha(Path(__file__)),original_ENGINE_sha256=sha(a.image),steps=[],scope='Complete actual original hash/table-init/intern/remove-reference/destroy and config-bank initializer/command-setter/clear functions. Authored8-byte arena allocate/free/reset, memory copy/atoi, fatal/menu-command/VM/reset/tail leaves and storage. Original arena placement/buddy algorithm, reset4458a0 effects, network update40fb and full game/string-user/map lifecycle unqualified. Original machine code is not ASan-instrumented; authored observers/arena are.')
try:
 for label,cmd in [('compile',[str(cc),*flags,str(source),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d/'test.obj'),'/link','/OPT:REF']),('run',[str(d/'test.exe'),str(a.image.resolve())])]:
  step=w.measure(cmd,d,label,w.windows_api(),120);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes(),step
 r['result']=(d/'run.stdout.log').read_text();assert 'PASS CONFIG_OWNER groups=18 native_config_slots=2048 empty_ref_word=2047'in r['result'];assert 'C4013'not in(d/'compile.stdout.log').read_text(errors='replace');r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
