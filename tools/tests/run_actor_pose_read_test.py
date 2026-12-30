"""Phase-owned GAME pose reads: actual receipt validator and original resources."""
import argparse,json,os,re,shutil
from pathlib import Path
import run_actor_eye_cache_test as cache
import run_actor_eye_query_test as abi
from run_actor_look_phase_test import pin
from native_game_eye_face_assets import prepare_assets
from run_native_game_runtime import measure,windows_api
ROOT,HOST=abi.ROOT,abi.HOST

def build(d,suite,asan):
 if suite=='phase':
  command=abi.build_command(d);source=ROOT/'tools/tests/actor_read_phase_test.c'
  command[command.index(str(ROOT/'tools/tests/actor_eye_query_test.c'))]=str(source)
  exe=d/'actor-eye-query.exe';proof={'primary':pin(source),'phase_source':pin(HOST/'g_cod1_native_thread_frame.inc')}
  gsc=(HOST/'g_cod1_gsc_test.c').read_text();native=(HOST/'g_cod1_native_thread_frame.inc').read_text()
  start=gsc.index('enum { GSC_FRAME_BEGIN');end=gsc.index('static void GscTestDrop(',start)
  nstart=native.index('enum { NATIVE_BEGIN');nend=native.index('#include "../g_cod1_actor_read_phase.h"',nstart)
  actual=abi.function(native,'int G_Cod1GscActorReadPhase(')
  (d/'read_phase_actual.inc').write_text(gsc[start:end]+native[nstart:nend]+actual,encoding='utf-8');proof['actual_function']=actual
  if asan:command=['/Od'if s=='/O2'else s for s in command];command[1:1]=['/fsanitize=address','/Zi']
 else:
  command,exe,proof=cache.build(d,suite!='abi',asan)
  if suite=='resources':
   source=ROOT/'tools/tests/actor_eye_prephase_test.c'
   command[command.index(str(ROOT/'tools/tests/actor_eye_head_resource_test.c'))]=str(source);proof['primary']=pin(source)
 command[command.index('/sourceDependencies')+1]=str(d/'pose-dependencies.json')
 return command,exe,proof

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--suite',choices=['abi','phase','resources'],required=True);p.add_argument('--main',type=Path);p.add_argument('--asan',action='store_true');a=p.parse_args();d=a.build_dir.resolve()
 if os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86' or not d.is_relative_to(ROOT/'build/native-game-runtime')or(d.exists()and any(d.iterdir()))or a.suite=='resources'and not a.main:p.error('MSVC x86/fresh build and --main for resources required')
 d.mkdir(parents=True,exist_ok=True);report={'status':'running','suite':a.suite,'asan':a.asan,'steps':[],'resource_inputs':[],'runner':pin(__file__),'adapter':pin(Path(__file__).with_name('actor_pose_read_fixture.py'))}
 try:
  command,exe,report['proof']=build(d,a.suite,a.asan);report['command']=command
  step=measure(command,d,'compile',windows_api());report['steps'].append(step);assert step['exit_code']==0
  if a.asan:shutil.copy2(Path(shutil.which('cl')).parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
  if a.suite=='resources':
   with prepare_assets(a.main,d,report)as inputs:
    step=measure([str(exe)],d,'run',windows_api(),cwd=inputs);report['steps'].append(step)
  else:step=measure([str(exe)],d,'run',windows_api());report['steps'].append(step)
  assert step['exit_code']==0 and not Path(step['stderr']).read_bytes()
  output=Path(step['stdout']).read_text()
  expected={'abi':r'EYE_CACHE_RESULT cases=41 inherited_cases=834 retained_allocations=0','phase':r'ACTOR_READ_PHASE_RESULT cases=38 stages=10 rejected_output_unchanged=1 instance_identity=1','resources':r'EYE_PREPHASE_RESULT cases=26 host_now=1000 tree_tick=950 unchanged_numeric_tree=1 tracked_live=0'}[a.suite]
  assert re.search(expected+r'\s*$',output)
  report.update(status='passed',output=output,binary=pin(exe),dependencies=json.loads((d/'pose-dependencies.json').read_text(encoding='utf-8-sig')),generated=[pin(q)for q in sorted(d.glob('*.inc'))]);print(output.splitlines()[-1])
 finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':main()
