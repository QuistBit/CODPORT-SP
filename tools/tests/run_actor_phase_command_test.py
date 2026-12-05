"""Actual phase-owned untagged node transaction over original resources."""
import argparse,json,os,re,shutil
from pathlib import Path
import run_actor_look_phase_test as phase
from native_game_eye_face_assets import prepare_assets
from run_native_game_runtime import measure,windows_api
ROOT,HOST=phase.ROOT,phase.HOST
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--main',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args();d=a.build_dir.resolve()
 if os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86' or not d.is_relative_to(ROOT/'build/native-game-runtime')or(d.exists()and any(d.iterdir())):p.error('Fresh private build and MSVC x86 required')
 d.mkdir(parents=True,exist_ok=True);report={'status':'running','steps':[],'resource_inputs':[],'asan':a.asan,'whole_GAME_ASan':False,'runner':phase.pin(__file__)}
 try:
  command,report['proof']=phase.build(d,a.asan,1);source=ROOT/'tools/tests/actor_phase_command_test.c';report['primary']=phase.pin(source)
  command[command.index(str(ROOT/'tools/tests/actor_look_phase_test.c'))]=str(source);command[command.index('/sourceDependencies')+1]=str(d/'phase-command-dependencies.json');report['command']=command
  f=d/'phase_fixture.inc';text=f.read_text();replacements=[]
  for name in ['ActorPhaseCommandBegin','ActorPhaseCommandCurrent']:
   body=phase.base.base.function(text,'static int '+name+'(');declaration=body[:body.index('{')].rstrip()+';\n';assert text.count(body)==1;text=text.replace(body,declaration);replacements.append([body,declaration])
  old='static int ActorGeneralClockActive(const C1GARecord *r){(void)r;return 0;}'
  assert text.count(old)==1;text=text.replace(old,old.replace('return 0;','return 1;'));replacements.append([old,old.replace('return 0;','return 1;')]);f.write_text(text,encoding='utf-8');report['phase_fixture_edits']=replacements
  generic=(HOST/'g_cod1_actor_generic_host.inc').read_text();body=phase.base.base.function(generic,'static int ActorGenericReadOwnerCurrent(');actual=(HOST/'g_cod1_actor_phase_command.inc').read_text();(d/'phase_command_actual.inc').write_text(body+'\n'+actual,encoding='utf-8');report['actual_command_owner']={'source':phase.pin(HOST/'g_cod1_actor_phase_command.inc'),'generic_owner_body':body}
  step=measure(command,d,'compile',windows_api());report['steps'].append(step);assert step['exit_code']==0
  if a.asan:shutil.copy2(Path(shutil.which('cl')).parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
  with prepare_assets(a.main,d,report)as inputs:step=measure([str(d/'phase.exe')],d,'run',windows_api(),cwd=inputs);report['steps'].append(step)
  assert step['exit_code']==0 and not Path(step['stderr']).read_bytes();output=Path(step['stdout']).read_text();assert re.search(r'PHASE_COMMAND_RESULT cases=43 methods=5 host_now=1000 tree_tick=950 no_extra_step=1\s*$',output)
  report.update(status='passed',output=output,binary=phase.pin(d/'phase.exe'),generated=[phase.pin(q)for q in sorted(d.glob('*.inc'))],dependencies=json.loads((d/'phase-command-dependencies.json').read_text(encoding='utf-8-sig')),boundary='Actual phase command capture/Core/provider mutation/active-assets/closure functions; authored Session phase, resource revisions and inherited controller/classification/selected-frame closure leaves. Real47original clips/metadata, not complete GAME tick.')
  print(output.splitlines()[-1])
 finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
