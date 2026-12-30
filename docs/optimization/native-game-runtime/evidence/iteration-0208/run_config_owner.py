"""Original startup/archive caller windows and paired user-config proposal.

Native instructions remain local input/snapshots. Outer Cbuf/FS/key/Cvar leaves
record ordering; complete command execution and serialization are not inferred.
"""
from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description=__doc__)
for name in ['root','candidate','image','build-dir']:p.add_argument('--'+name,required=True,type=Path)
p.add_argument('--asan',action='store_true');a=p.parse_args();R=a.root.resolve();P=a.candidate.resolve();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);E=Path(__file__).parent
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
from run_actor_eye_query_test import function
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375'
common=(P/'src/qcommon/common.c').read_text(encoding='latin1');fs=(P/'src/qcommon/files.c').read_text(encoding='latin1');start=common.index('Cbuf_AddText( "exec default.cfg');end=common.index('Cbuf_Execute();',start)+len('Cbuf_Execute();');startup=common[start:end];start=fs.index('// bk010116 - new check before safeMode');end=fs.index('Q_strncpyz( lastValidBase',start);restart=fs[start:end]
actual='\n'.join(['#include "cod1_user_config_owner.h"',*[function(common[common.rindex(x):],x)for x in ['void Com_WriteConfigToFile(','void Com_WriteConfiguration(','void Com_WriteConfig_f(']],'static void port_startup(void){'+startup+'}\nstatic void port_restart_selection(void){'+restart+'}'])
source=(E/'config_owner_test.c').read_text().replace('/* ACTUAL_PORT_FUNCTIONS */',actual);f=d/'test.c';f.write_text(source);cc=Path(shutil.which('cl.exe'))
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
cmd=[str(cc),'/nologo','/W4','/we4013','/wd4505','/O2','/MT','/Gy','/Oy-','/fp:strict','/std:c11','/DWIN32','/DDEDICATED','/D_CRT_SECURE_NO_WARNINGS','/I'+str(P/'src/qcommon'),*(['/fsanitize=address','/Zi']if a.asan else[]),str(f),str(P/'src/game/q_shared.c'),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\','/link','/OPT:REF']
r=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),fixture_sha256=sha(E/'config_owner_test.c'),generated_source_sha256=sha(f),original_ENGINE_sha256=sha(a.image),production_inputs=[dict(path=x,sha256=sha(P/x))for x in ['src/qcommon/common.c','src/qcommon/files.c','src/qcommon/cod1_user_config_owner.h','src/game/q_shared.c','src/game/q_shared.h']],steps=[],scope='Actual native42ff07..42ff47 startup window/4303b0writer/430440automatic guard with authored safe-result/Cbuf/FS/key/Cvar leaves; native instructions not ASan instrumented. Actual port startup/FS-restart selections and writers, dedicated component excludes unchanged CD-key side effects. No whole startup/safe/recommended policy, VFS/config serialization or gameplay acceptance.')
try:
 for label,args in [('compile',cmd),('run',[str(d/'test.exe'),str(a.image.resolve())])]:
  x=w.measure(args,d,label,w.windows_api(),120);r['steps'].append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes(),x
 r['result']=(d/'run.stdout.log').read_text();assert 'PASS CONFIG_OWNER groups=35'in r['result'];r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
