"""Bound the original registered knob-all caller and current selected-clock refusal."""
import argparse,json,os,re,shutil
from pathlib import Path
import run_actor_look_phase_test as phase
from native_game_eye_face_assets import prepare_assets
from run_native_game_runtime import measure,windows_api
ROOT,HOST=phase.ROOT,phase.HOST
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--main',type=Path,required=True);p.add_argument('--original-game',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args();d=a.build_dir.resolve()
 if os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86' or not d.is_relative_to(ROOT/'build/native-game-runtime')or(d.exists()and any(d.iterdir())):p.error('Fresh private build and MSVC x86 required')
 d.mkdir(parents=True,exist_ok=True);report={'status':'running','steps':[],'resource_inputs':[],'asan':a.asan,'production_fix':False,'original_DLL_ASan':False,'runner':phase.pin(__file__),'original_GAME':phase.pin(a.original_game)}
 assert report['original_GAME']['sha256']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
 try:
  command,report['proof']=phase.build(d,a.asan,1);source=ROOT/'tools/tests/actor_knob_phase_contract_test.c';report['primary']=phase.pin(source)
  command[command.index(str(ROOT/'tools/tests/actor_look_phase_test.c'))]=str(source);command[command.index('/sourceDependencies')+1]=str(d/'knob-dependencies.json');report['command']=command
  step=measure(command,d,'compile',windows_api());report['steps'].append(step);assert step['exit_code']==0
  if a.asan:shutil.copy2(Path(shutil.which('cl')).parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
  with prepare_assets(a.main,d,report)as inputs:step=measure([str(d/'phase.exe'),str(a.original_game)],d,'run',windows_api(),cwd=inputs);report['steps'].append(step)
  assert step['exit_code']==0 and not Path(step['stderr']).read_bytes()
  output=Path(step['stdout']).read_text();assert re.search(r'KNOB_PHASE_CONTRACT_RESULT original_calls=8 component_cases=12 original_command_only=1 production_fix=0\s*$',output)
  assert phase.pin(a.original_game)==report['original_GAME']
  report.update(status='passed',output=output,binary=phase.pin(d/'phase.exe'),generated=[phase.pin(q)for q in sorted(d.glob('*.inc'))],dependencies=json.loads((d/'knob-dependencies.json').read_text(encoding='utf-8-sig')),boundary='Actual unmodified registered GAME method with authored VM accessors/ENGINE101 backend; component real Core/Mutate/clone/face-owner predicates, authored resource/controller/classifier/closure leaves. Not complete selected scripted numeric tree, ENGINE step or full GAME.')
  print(output.splitlines()[-1])
 finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
