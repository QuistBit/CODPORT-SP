"""Run actual typed tag Core with the retained original-resource read fixture."""
import argparse,json,os,re,shutil
from pathlib import Path
import run_actor_eye_cache_test as cache
import run_actor_eye_query_test as abi
from run_actor_look_phase_test import pin
from native_game_eye_face_assets import prepare_assets
from run_native_game_runtime import measure,windows_api
ROOT,HOST=abi.ROOT,abi.HOST

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--main',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args();d=a.build_dir.resolve()
 if os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86' or not d.is_relative_to(ROOT/'build/native-game-runtime')or(d.exists()and any(d.iterdir())):p.error('MSVC x86 and fresh build required')
 d.mkdir(parents=True,exist_ok=True);report={'status':'running','asan':a.asan,'steps':[],'resource_inputs':[],'runner':pin(__file__),'whole_GAME_ASan':False}
 try:
  command,exe,report['proof']=cache.build(d,True,a.asan);source=ROOT/'tools/tests/actor_tag_read_test.c';report['primary']=pin(source)
  command[command.index(str(ROOT/'tools/tests/actor_eye_head_resource_test.c'))]=str(source)
  command[command.index('/sourceDependencies')+1]=str(d/'tag-dependencies.json')
  setup_source=ROOT/'tools/tests/actor_eye_prephase_test.c';setup=setup_source.read_text();setup=setup[setup.index('static unsigned preCases;'):setup.index('int main(void){')]
  (d/'tag_phase_setup.inc').write_text(setup,encoding='utf-8');report['phase_setup']={'source':pin(setup_source),'body':setup}
  look=(HOST/'g_cod1_actor_look_host.inc').read_text();body=abi.function(look,'static int ActorLookInvokeCore(')
  # Other typed dispatch branches cannot run in this bounded tag fixture.
  leaves=['ActorTraverseMethod','ActorCheckProne','ActorMayMoveToPoint','ActorAimAtPos','ActorShoot','ActorCanShoot','ActorControllerLookSourcePure']
  text='static int TagUnselectedDispatch(void){CHECK(0);return 0;}\n'
  text+=''.join('#define '+name+'(...) TagUnselectedDispatch()\n'for name in leaves)+body+''.join('#undef '+name+'\n'for name in leaves)
  (d/'tag_read_core.inc').write_text(text,encoding='utf-8');report['typed_core']={'source':pin(HOST/'g_cod1_actor_look_host.inc'),'body':body,'unselected_refusing_leaves':leaves,'sourceOwned':0}
  report['command']=command;step=measure(command,d,'compile',windows_api());report['steps'].append(step);assert step['exit_code']==0
  if a.asan:shutil.copy2(Path(shutil.which('cl')).parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
  with prepare_assets(a.main,d,report)as inputs:step=measure([str(exe)],d,'run',windows_api(),cwd=inputs);report['steps'].append(step)
  assert step['exit_code']==0 and not Path(step['stderr']).read_bytes()
  output=Path(step['stdout']).read_text();assert re.search(r'TAG_READ_RESULT cases=45 typed_core=1 host_now=1000 tree_tick=950 output_atomic=1 tracked_live=0\s*$',output)
  report.update(status='passed',output=output,binary=pin(exe),dependencies=json.loads((d/'tag-dependencies.json').read_text(encoding='utf-8-sig')),generated=[pin(q)for q in sorted(d.glob('*.inc'))]);print(output.splitlines()[-1])
 finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':main()
