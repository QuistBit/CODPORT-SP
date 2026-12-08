"""Qualify original bootstrap gates/config providers without a game or device."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',required=True,type=Path);p.add_argument('--image',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--asan',action='store_true');a=p.parse_args();R=a.root.resolve();sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
from test_startup_logging import function
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);source=Path(__file__).with_name('bootstrap_contract.c');cc=Path(shutil.which('cl.exe'));assert sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375'
for path,sig,out in [('src/client/cl_ui.c','void CL_InitUI(','actual_port_ui_init.inc'),('src/cgame/cg_main.c','const char *CG_ConfigString(','actual_port_configstring.inc')]:
 (d/out).write_text(function((R/path).read_text(),sig))
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
flags=['/nologo','/W4','/we4013','/O2','/MT','/Gy','/Oy-','/fp:strict','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS','/I'+str(d),*['/I'+str(R/x)for x in ['src/game','src/cgame','src/ui']],*(['/fsanitize=address','/Zi']if a.asan else[])]
r=dict(status='running',asan=a.asan,source_sha256=sha(source),runner_sha256=sha(Path(__file__)),production_inputs=[dict(path=x,sha256=sha(R/x))for x in ['src/client/cl_ui.c','src/cgame/cg_main.c','src/game/q_shared.h','src/cgame/tr_types.h','src/ui/ui_public.h']],original_ENGINE_sha256=sha(a.image),steps=[],scope='Complete original ENGINE UI bootstrap/API gate and original configuration-string getter, two real renderer-copy basic blocks with authored terminal return/calling frames; actual port CL_InitUI/CG_ConfigString and layout headers. Platform/menu-tokenization/VM/create/error endpoints and storage authored. No actual UI/CG/GAME init internals, renderer, native string allocation/refcount ownership or full module ABI acceptance. Original machine code is not ASan-instrumented.')
try:
 for label,cmd in [('compile',[str(cc),*flags,str(source),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d/'test.obj'),'/link','/OPT:REF']),('run',[str(d/'test.exe'),str(a.image.resolve())])]:
  step=w.measure(cmd,d,label,w.windows_api(),120);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes(),step
 r['result']=(d/'run.stdout.log').read_text();assert 'PASS BOOTSTRAP groups=49 original_UI_API=6 port_UI_API=4 original_GL_copy=160'in r['result'];assert 'C4013'not in(d/'compile.stdout.log').read_text(errors='replace');r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
