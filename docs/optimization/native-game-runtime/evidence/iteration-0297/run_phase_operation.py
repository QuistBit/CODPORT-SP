"""Exercise actual typed command admission across existing row/phase boundaries."""
from pathlib import Path
import argparse,sys,subprocess,os,json,re,shutil,hashlib,zipfile
ROOT=Path(__file__).resolve().parents[5]
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--main',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--control-ref');p.add_argument('--asan',action='store_true');a=p.parse_args();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False)
 oldcore=oldmethods=None
 if a.control_ref:
  oldcore=subprocess.check_output(['git','show',a.control_ref+':src/game/gsc_host/g_cod1_actor_generic_host.inc'],cwd=ROOT).decode();oldmethods=subprocess.check_output(['git','show',a.control_ref+':src/game/gsc_host/g_cod1_actor_phase_command.h'],cwd=ROOT).decode()
 dev=Path('C:/Program Files/Microsoft Visual Studio/18/Community/Common7/Tools/VsDevCmd.bat');q=subprocess.run('cmd.exe /d /u /v:off /s /c "call "%CODPORT_VSDEVCMD%" -arch=x86 -host_arch=x86 >nul && set"',env=dict(os.environ,CODPORT_VSDEVCMD=str(dev)),capture_output=True,check=True)
 for line in q.stdout.decode('utf-16-le').splitlines():
  if '='in line and not line.startswith('='):k,v=line.split('=',1);os.environ[k]=v
 for k in list(os.environ):
  if k=='GIT_CONFIG_COUNT'or k.startswith(('GIT_CONFIG_KEY_','GIT_CONFIG_VALUE_')):os.environ.pop(k)
 sys.path.insert(0,str(ROOT/'tools/tests'));import run_actor_look_phase_test as phase
 from native_game_eye_face_assets import prepare_assets
 from native_game_setanim_assets import archive_receipt,PIN
 from run_native_game_runtime import measure,windows_api
 cmd,proof=phase.build(d,a.asan,0 if a.control_ref else 1);source=Path(__file__).with_name('phase_operation_test.c');cmd[cmd.index(str(ROOT/'tools/tests/actor_look_phase_test.c'))]=str(source)
 f=d/'phase_fixture.inc';text=f.read_text()
 def replace(x,y):
  nonlocal text
  assert text.count(x)==1,x[:80];text=text.replace(x,y)
 for name in ['ActorPhaseCommandBegin','ActorPhaseCommandCurrent']:
  body=phase.base.base.function(text,'static int '+name+'(');replace(body,body[:body.index('{')].rstrip()+';')
 replace('static int ActorGeneralClockActive(const C1GARecord *r){(void)r;return 0;}','static int ActorGeneralClockActive(const C1GARecord *r){(void)r;return 1;}')
 replace('static int ActorFaceFrameClosure(const C1GARecord*r){return r!=NULL;}','static int ActorLocomotionClosure(const C1GARecord*);static int saClosureReady=1,saPostClosureReject;\nstatic int ActorFaceFrameClosure(const C1GARecord*r){return saClosureReady&&!(saPostClosureReject&&r->notify->flags[164].token)&&ActorLocomotionClosure(r);}')
 for name in ['MapCommandSessionTake','R243CommandSessionTake']:
  body=phase.base.base.function(text,'int '+name+'(');replace(body,body.replace('return 0;','return saAdmission;'))
 replace('int MapCommandSessionTake(', 'static int saAdmission=1;\nint MapCommandSessionTake(')
 face=(phase.HOST/'g_cod1_actor_face_frame.inc').read_text();body=phase.base.base.function(text,'static int ActorFaceMutate(');replace(body,'#include "'+str(ROOT/'src/qcommon/cod1_actor_flagged_knob14.h').replace('\\','/')+'"\nstatic struct {uint64_t revision;const c1anm14Metadata_t *byOrdinal[C1GA_COUNT];}cod1FaceResources;\n'+phase.base.base.function(face,'static int ActorFaceMutate('))
 f.write_text(text,encoding='utf-8');(d/'phase_face_invoke.inc').write_text(phase.base.base.function(face,'static int ActorFaceInvoke('),encoding='utf-8')
 retained=(ROOT/'tools/tests/actor_phase_command_test.c').read_text().replace('int main(void){','int PhaseRetainedMain(void){',1).replace('static struct {uint64_t revision;} cod1FaceResources,cod1ScriptedResources,cod1JumperResources;','static struct {uint64_t revision;} cod1ScriptedResources,cod1JumperResources;').replace('CHECK(stage.tick==950);','CHECK(stage.tick==cod1GenericActors[0].tick);').replace('SAWorld(1,mode);','SAWorld(2,mode);')
 (d/'phase_retained.inc').write_text(retained,encoding='utf-8');generic=(phase.HOST/'g_cod1_actor_generic_host.inc').read_text();(d/'phase_command_actual.inc').write_text(phase.base.base.function(generic,'static int ActorGenericReadOwnerCurrent(')+'\n'+(phase.HOST/'g_cod1_actor_phase_command.inc').read_text(),encoding='utf-8')
 if oldcore:
  legacy='\n'.join(phase.base.base.function(oldmethods,'static int '+n+'(')for n in ['ActorPhaseCommandMethod','ActorPhaseNamedCommandMethod']);(d/'setanim_ActorGenericTransactionCore.inc').write_text(legacy+'\n'+phase.base.base.function(oldcore,'static int ActorGenericTransactionCore('),encoding='utf-8')
 report=dict(status='RUNNING',source_commit=a.control_ref,proof=proof,steps=[],resource_inputs=[],asan=a.asan,whole_GAME=False,original_native_execution=False)
 try:
  step=measure(cmd,d,'compile',windows_api());report['steps'].append(step);assert step['exit_code']==0,step
  if a.asan:shutil.copy2(Path(shutil.which('cl')).parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
  with prepare_assets(a.main,d,report)as inputs:
   header=(ROOT/'src/qcommon/cod1_actor_source_pose_profile14.h').read_text();ordinals=list(map(int,re.search(r'c1asp14Source\[C1ASP14_RESOURCES\]=\{([^}]+)',header)[1].split(',')));names=re.findall(r'"([^"]+)"',header.split('c1asp14Name[C1ASP14_RESOURCES]=')[1]);needed={'xanim/'+names[ordinals.index(n)]:f'run-{n}.clip'for n in range(166,177)};pins={x['name']:x for x in json.loads(PIN.read_text())['original_pk3']};extra=[]
   for archive_path in sorted(a.main.glob('*.pk3'),reverse=True):
    if not needed:break
    with zipfile.ZipFile(archive_path)as z:
     matches=[n for n in z.namelist()if n.lower()in needed]
     if not matches:continue
     pin=archive_receipt(archive_path,pins)
     for n in matches:
      b=z.read(n);dest=needed.pop(n.lower());(inputs/dest).write_bytes(b);extra.append(dict(path=n,local=dest,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),**pin))
   assert not needed and len(extra)==11;report['run_assets']=extra
   step=measure([str(d/'phase.exe')],d,'run',windows_api(),cwd=inputs);report['steps'].append(step);assert step['exit_code']==0,step
  report.update(status='PASS',stdout=Path(step['stdout']).read_text(),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest());print(report['stdout'].splitlines()[-1])
 finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
