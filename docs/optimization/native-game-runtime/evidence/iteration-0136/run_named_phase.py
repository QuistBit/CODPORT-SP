"""Actual named general-clock command/Core/phase owner, original resource inputs."""
from pathlib import Path
import argparse,sys,json,shutil,re,zipfile,hashlib
ROOT=Path(__file__).resolve().parents[5];sys.path.insert(0,str(ROOT/'tools/tests'));import run_actor_look_phase_test as phase
from native_game_eye_face_assets import prepare_assets
from run_native_game_runtime import measure,windows_api
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--main',required=True,type=Path);p.add_argument('--expect-accept',required=True,type=int,choices=[0,1]);p.add_argument('--asan',action='store_true');a=p.parse_args();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False)
r={'status':'running','expected_acceptance':a.expect_accept,'asan':a.asan,'steps':[],'resource_inputs':[]}
try:
 command,r['proof']=phase.build(d,a.asan,a.expect_accept)
 command[command.index(str(ROOT/'tools/tests/actor_look_phase_test.c'))]=str(Path(__file__).with_name('named_phase_test.c'));command.insert(1,'/DNAMED_EXPECT_ACCEPT='+str(a.expect_accept));command[command.index('/sourceDependencies')+1]=str(d/'named-dependencies.json')
 f=d/'phase_fixture.inc';text=f.read_text();replacements=[]
 for name in ['ActorPhaseCommandBegin','ActorPhaseCommandCurrent']:
  body=phase.base.base.function(text,'static int '+name+'(');declaration=body[:body.index('{')].rstrip()+';\n';assert text.count(body)==1;text=text.replace(body,declaration);replacements.append([body,declaration])
 old='static int ActorGeneralClockActive(const C1GARecord *r){(void)r;return 0;}';assert text.count(old)==1;text=text.replace(old,'static int namedGeneralClock=1;\n'+old.replace('return 0;','return namedGeneralClock;'));f.write_text(text)
 core=(phase.HOST/'g_cod1_actor_generic_host.inc').read_text();(d/'phase_command_actual.inc').write_text(phase.base.base.function(core,'static int ActorGenericReadOwnerCurrent(')+'\n'+(phase.HOST/'g_cod1_actor_phase_command.inc').read_text())
 base=(ROOT/'tools/tests/actor_phase_command_test.c').read_text();assert base.count('int main(void){')==1;(d/'named_phase_base.inc').write_text(base.replace('int main(void){','int NamedUnusedPhaseMain(void){'))
 r['fixture_boundary']='Existing phase fixture, actual owner/Core/Generic/Locomotion mutator/active-assets/closure; authored Session phase/controller classification/outer selected-frame closure. Not complete GAME tick/VM.';r['command']=command
 step=measure(command,d,'compile',windows_api());r['steps'].append(step);assert not step['exit_code']and not step.get('timed_out',False)
 if a.asan:shutil.copyfile(Path(shutil.which('cl.exe')).parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
 with prepare_assets(a.main,d,r)as inputs:
  target=inputs/'named-face.clip';found=[]
  for archive in sorted(a.main.glob('pak*.pk3')):
   with zipfile.ZipFile(archive)as z:
    for name in z.namelist():
     if name.lower()=='xanim/training_facial_foley_01_listenup':target.write_bytes(z.read(name));found.append({'archive':archive.name,'member':name,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()})
  assert len(found)==1;r['extra_original_clip']=found
  step=measure([str(d/'phase.exe')],d,'run',windows_api(),cwd=inputs);r['steps'].append(step)
 assert not step['exit_code']and not step.get('timed_out',False)and not Path(step['stderr']).read_bytes();r['output']=Path(step['stdout']).read_text();assert re.search(r'NAMED_PHASE_RESULT cases=\d+ methods=2 expected='+str(a.expect_accept),r['output']);r['status']='passed';r['generated']=[phase.pin(q)for q in sorted(d.glob('*.inc'))];r['sources']=[phase.pin(phase.HOST/x)for x in ['g_cod1_actor_generic_host.inc','g_cod1_actor_phase_command.h','g_cod1_actor_phase_command.inc','g_cod1_actor_locomotion_resources.inc']];print(r['output'].splitlines()[-1])
finally:(d/'report.json').write_text(json.dumps(r,indent=2)+'\n')
