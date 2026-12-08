"""Check the isolated server-owner proposal against native MT/SL and real SV callers.

Use the x86 MSVC developer environment. --candidate is an isolated source tree
at the recorded parent with proposed-complete-owner.patch applied; never retail
assets or a mixed native DLL runtime. Private native snapshots stay in BUILD.
"""
from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description=__doc__)
for name in ['root','candidate','image','build-dir']:p.add_argument('--'+name,required=True,type=Path)
p.add_argument('--asan',action='store_true');a=p.parse_args();R=a.root.resolve();P=a.candidate.resolve();E=Path(__file__).parent;B=a.build_dir.resolve();B.mkdir(parents=True,exist_ok=False)
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
from run_actor_eye_query_test import function
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375'
cc=Path(shutil.which('cl.exe'));prior=E.parent/'iteration-0203/config_owner_contract.c'
oldE=E.parent/'iteration-0204';generator=(oldE/'run_native_arena_contract.py').read_text();scope=dict(prior=prior,function=function)
exec(generator[generator.index('s=prior.read_text()'):generator.index("source=d/'native_arena_contract.c'")],scope)
native=scope['s'].split('int main(int argc,char**argv)')[0]+'\n'+(E/'oracle_tail.c').read_text()
native=native.replace('#include <setjmp.h>','#include <setjmp.h>\n#undef assert\n#define assert(x) ((x)?(void)0:(fprintf(stderr,"FAIL %s line %d\\n",#x,__LINE__),ExitProcess(3)))')
sv=(P/'src/server/sv_init.c').read_text(encoding='cp1252');loc=(P/'src/server/sv_cod1_localized_map.inc').read_text();shared=(P/'src/game/q_shared.c').read_text(encoding='cp1252')
functions='\n'.join([function(shared,'void Q_strncpyz('),function(sv,'void SV_SetConfigstring('),function(sv,'void SV_GetConfigstring('),function(sv,'void SV_ClearServer('),function(loc,'static int C1LocalizedCommit('),'#include "sv_cod1_hud_marker.inc"'])
server=(E/'server_test.c').read_text().replace('/* GENERATED_ACTUAL_FUNCTIONS */',functions)
inputs=['src/qcommon/cod1_native_string_pool.h','src/server/sv_cod1_config_owner.inc','src/server/sv_init.c','src/server/sv_cod1_localized_map.inc','src/server/sv_cod1_hud_marker.inc','src/server/server.h','src/game/q_shared.c','src/game/q_shared.h','src/game/bg_cod1_script_hud.h']
r=dict(status='running',asan=a.asan,runner_sha256=sha(__file__),original_ENGINE_sha256=sha(a.image),production_inputs=[dict(path=x,sha256=sha(P/x))for x in inputs],steps=[],results={},generated_sources={},limits='Native instructions not ASan instrumented; C pool ASan covers its arena, not individual allocations. Explicit native tree/header/bucket/ID comparisons supplement this. SV transport/publication predicates are authored leaves; real queue encoder/whole server/map/save/VM unwind remain integration acceptance.')
try:
 for kind,source in [('oracle',native),('server',server)]:
  d=B/kind;d.mkdir();f=d/'test.c';f.write_text(source);r['generated_sources'][kind]=sha(f)
  for name in ['native_arena_boundary.inc','mt_relocations.inc']:shutil.copyfile(oldE/name,d/name)
  if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
  flags=['/nologo','/W4','/we4013','/wd4505','/O2','/MT','/Gy','/Oy-','/fp:strict','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS','/I'+str(P/'src/server'),'/I'+str(P/'src/qcommon'),*(['/fsanitize=address','/Zi']if a.asan else[])]
  for label,cmd in [('compile',[str(cc),*flags,str(f),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d/'test.obj'),'/link','/OPT:REF']),('run',[str(d/'test.exe'),*([str(a.image.resolve())]if kind=='oracle'else[])])]:
   x=w.measure(cmd,d,label,w.windows_api(),120);r['steps'].append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes(),x
  assert 'warning C'not in(d/'compile.stdout.log').read_text(errors='replace');r['results'][kind]=(d/'run.stdout.log').read_text();assert 'PASS'in r['results'][kind]
 assert 'operation_snapshots=11028'in r['results']['oracle']and 'groups=22'in r['results']['server'];r['status']='passed';print(json.dumps(r['results']))
finally:(B/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
