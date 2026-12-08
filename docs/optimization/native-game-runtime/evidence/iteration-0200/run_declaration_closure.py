from pathlib import Path
import argparse,sys,shutil,json,hashlib,re,subprocess
p=argparse.ArgumentParser();p.add_argument('--root',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--asan',action='store_true');a=p.parse_args();R=a.root.resolve();sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
from test_startup_logging import function
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);E=Path(__file__).parent;q=R/'src/qcommon';cc=Path(shutil.which('cl.exe'));common=(q/'cod1_actor_generic_tree14.h').read_text();clock=(q/'cod1_actor_tree_clock14.h').read_text();active=(q/'cod1_actor_active_paths37.h').read_text();leaf=(q/'cod1_actor_sibling_paths49.h').read_text();helper=leaf[leaf.index('/* The sibling clears'):leaf.rindex('#endif')];deps=re.search(r'^static int C1ATL14_Finite\(.*$',clock,re.M).group()+'\n'+common[common.index('static int C1AGT14_Descendant('):common.index('#include "cod1_actor_active_paths37.h"')]+active[active.index('static void C1AGT37_ActivePaths('):active.rindex('#endif')]+clock[clock.index('static C1ATL14_NOINLINE int C1ATL14_ClearGoalInner('):clock.index('static int C1ATL14_ClearGoal(')].replace('static C1ATL14_NOINLINE int','static int')
blob=lambda s:hashlib.sha1(b'blob '+str(len(s.encode())).encode()+b'\0'+s.encode()).hexdigest();assert blob(helper)=='11f7a8ff5c920713c269a578e4866a8913b62789'and blob(deps)=='50ff7cd26b964c37ddf3ad7b6e6917a7b3fce3cb'
(d/'deps.inc').write_text(deps);(d/'helper.inc').write_text(helper);(d/'valid.inc').write_text(common[common.index('static int C1AGT14_ValidScalar('):common.index('/* Exact per-thread topology proof')]);(d/'goal.inc').write_text(clock[clock.index('static C1ATL14_NOINLINE int C1ATL14_SetGoalInner('):clock.index('static C1ATL14_NOINLINE int C1ATL14_AdvanceWeightInner(')])
for base,target in [('cod1_actor_knob_all14.h','knob'),('cod1_actor_ancestor_knob14.h','ancestor')]:
 (d/(target+'.old')).write_bytes(subprocess.check_output(['git','show','1312d9afd3fca91846887a44f75f0c210434e294:src/qcommon/'+base],cwd=R))
 (d/(target+'.new')).write_bytes((q/base).read_bytes())
for name in ['cod1_actor_generic_tree14.h','cod1_actor_knob_all14.h','cod1_actor_sibling_paths49.h']:(d/name).write_text('/* Existing isolated numerical fixture: exact helper body comes from helper.inc. */\n')
(d/'pinned').mkdir();shutil.copyfile(R/'tools/source-revisions/541A/qcommon/cod1_actor_generic_tree14.h',d/'pinned/cod1_actor_generic_tree14.h');shutil.copyfile(q/'cod1_actor_knob_all14.h',d/'pinned/cod1_actor_knob_all14.h')
# Full-header consumers bypass the numerical-fixture shadows via an explicit
# absolute include of the actual current/pinned caller, leaving nested includes real.
src=(E/'header_closure_test.c').read_text().replace('#include "cod1_actor_knob_all14.h"','#include "'+str(q/'cod1_actor_knob_all14.h').replace('\\','/')+'"');(d/'header.c').write_text(src)
# The pinned caller resolves the new helper from the real current qcommon directory.
# Remove only the local header-shadow lookup from its include path by naming it absolute.
pinned=(d/'pinned/cod1_actor_knob_all14.h').read_text().replace('#include "cod1_actor_sibling_paths49.h"','#include "'+str(q/'cod1_actor_sibling_paths49.h').replace('\\','/')+'"');(d/'pinned/cod1_actor_knob_all14.h').write_text(pinned)
actor=(R/'src/cgame/cg_cod1_turret_actor.inc').read_text();look=(R/'src/cgame/cg_cod1_turret_actor_look.inc').read_text();declaration=re.search(r'^static int CGTA2_Detached\([^\n]+;',actor,re.M).group();(d/'actual_detached_declaration.inc').write_text(declaration+'\n');(d/'actual_detached_definition.inc').write_text(function(look,'static int CGTA2_Detached('));route=function(actor,'static int CG_Cod1TurretActorEntity(');(d/'actual_routing_prefix.inc').write_text(route[route.index(' if(!cent||'):route.index(' if(!cgs.cod1MapEntities')])
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
flags=['/nologo','/W4','/we4013','/O2','/MT','/Gy','/Oy-','/fp:strict','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS',*['/I'+str(R/x)for x in ['src/qcommon','src/game']],'/I'+str(d),*(['/fsanitize=address','/Zi']if a.asan else[])]
r=dict(status='running',asan=a.asan,production_inputs=[dict(path=x,sha256=sha(R/x))for x in ['src/cgame/cg_cod1_turret_actor.inc','src/cgame/cg_cod1_turret_actor_look.inc','src/qcommon/cod1_actor_knob_all14.h','src/qcommon/cod1_actor_generic_tree14.h','src/qcommon/cod1_actor_sibling_paths49.h','tools/source-revisions/541A/qcommon/cod1_actor_generic_tree14.h']],helper_blob=blob(helper),deps_blob=blob(deps),steps=[],results={})
try:
 for label,source,defines in [('r49b',R/'tools/tests/opt_r49b_sibling_paths_test.c',[]),('r49c',R/'tools/tests/opt_r49c_disposable_knob_test.c',[]),('current',d/'header.c',[]),('pinned',d/'header.c',['/DPINNED_CONTEXT']),('detached',E/'detached_closure_test.c',[])]:
  for phase,cmd in [('compile',[str(cc),*flags,*defines,str(source),'/Fe:'+str(d/(label+'.exe')),'/Fo:'+str(d/(label+'.obj')),'/link','/OPT:REF']),('run',[str(d/(label+'.exe'))])]:
   x=w.measure(cmd,d,label+'-'+phase,w.windows_api(),180);r['steps'].append(x);assert not x['exit_code']and not x['timed_out']and x['owned_child_reaped']and not Path(x['stderr']).read_bytes(),x
  r['results'][label]=(d/(label+'-run.stdout.log')).read_text();assert 'PASS'in r['results'][label];assert 'C4013'not in(d/(label+'-compile.stdout.log')).read_text(errors='replace')
 r['status']='passed';print(json.dumps(r['results']))
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
