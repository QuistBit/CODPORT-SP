"""Actual private clock-dispatch/course-cursor control and candidate witness."""
from pathlib import Path
import argparse,sys,subprocess,os,json,hashlib,shutil
ROOT=Path(__file__).resolve().parents[5];sys.path.insert(0,str(ROOT/'tools/tests'))
from run_actor_look_phase_test import base
from run_native_game_runtime import measure,windows_api

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--control',action='store_true');p.add_argument('--asan',action='store_true');a=p.parse_args();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False)
 env=dict(os.environ,CODPORT_VSDEVCMD='C:/Program Files/Microsoft Visual Studio/18/Community/Common7/Tools/VsDevCmd.bat');q=subprocess.run('cmd.exe /d /u /v:off /s /c "call "%CODPORT_VSDEVCMD%" -arch=x86 -host_arch=x86 >nul && set"',env=env,capture_output=True,check=True)
 for line in q.stdout.decode('utf-16-le').splitlines():
  if '='in line and not line.startswith('='):k,v=line.split('=',1);os.environ[k]=v
 for k in list(os.environ):
  if k=='GIT_CONFIG_COUNT'or k.startswith(('GIT_CONFIG_KEY_','GIT_CONFIG_VALUE_')):os.environ.pop(k)
 source=ROOT/'src/game/gsc_host/g_cod1_turret_host.inc';current=source.read_text();control=subprocess.check_output(['git','show','f11976c5dfe9a4c7b02f92a140d1507474e70633:src/game/gsc_host/g_cod1_turret_host.inc'],cwd=ROOT).decode();selected=control if a.control else current
 body=base.base.function;end=current.index('} C1ActorClockContinuation;')+len('} C1ActorClockContinuation;');start=current.rfind('typedef struct {',0,end);dispatch=current[start:end]+'\n'
 phase=ROOT/'src/game/gsc_host/g_cod1_actor_phase_command.inc';dispatch+=body(phase.read_text(),'static void ActorPhaseCommandResources(')+'\n';identities=[]
 for name in (['FoleyDispatchFrame','FoleyPrivateSelectedBeforeVm']if a.control else['ActorClockContinuationCurrent','ActorClockContinuationSave','FoleyDispatchFrameSliceCore','FoleyDispatchFrameSlice','FoleyDispatchFrame','FoleyPrivateSelectedBeforeVm']):
  f=body(selected,'static int '+name+'(');dispatch+=f+'\n';identities.append(dict(name=name,sha256=hashlib.sha256(f.encode()).hexdigest()))
 (d/'slice_dispatch.inc').write_text(dispatch,encoding='utf-8')
 end=current.index('} CourseClockCursor;')+len('} CourseClockCursor;');start=current.rfind('typedef struct {',0,end);course=current[start:end]+'\n'
 course+='static int CourseClockRunner(CourseClockCursor*c,unsigned i,int n,uint64_t f,int(*cb)(void*),void*u){CHECK(n==1000&&f==3&&cb(u));if(i>0&&i<3){CHECK(c->count<COD1_ACTOR_CAPACITY);c->speaking[c->count++]=cod1GenericActors[i].lease;}return 1;}\n'
 for name in (['TrainingCourseClockSteps']if a.control else['TrainingCourseClockStepsCore','TrainingCourseClockSteps']):
  f=body(selected,'static int '+name+'(');course+=f+'\n';identities.append(dict(name=name,sha256=hashlib.sha256(f.encode()).hexdigest()))
 f=body(selected,'int TrainingCourseClocksBeforeVmSlice(');course+=f+'\n';identities.append(dict(name='TrainingCourseClocksBeforeVmSlice',sha256=hashlib.sha256(f.encode()).hexdigest()));(d/'slice_course.inc').write_text(course,encoding='utf-8')
 src=Path(__file__).with_name('course_slice_test.c');cmd=['cl','/nologo','/std:c11','/O2','/Oy-','/D_CRT_SECURE_NO_WARNINGS','/DSLICE_CANDIDATE='+str(int(not a.control)),'/MD'if a.asan else'/MT','/I'+str(d),str(src),'/Fo:'+str(d/'slice.obj'),'/Fe:'+str(d/'slice.exe'),'/sourceDependencies',str(d/'dependencies.json')]
 if a.asan:cmd[1:1]=['/fsanitize=address','/Zi']
 report=dict(status='RUNNING',source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),production_source_sha256=hashlib.sha256(current.encode()).hexdigest(),control=a.control,asan=a.asan,source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),functions=identities,authored_leaves=['Minimal record layouts;no ABI claim','Clock begin/step/drain,VM/deadline/current/lease and role collection services','Superset cursor layout in control;extra fields unused by old algorithm'],steps=[])
 try:
  step=measure(cmd,d,'compile',windows_api(),cwd=d);report['steps'].append(step);assert step['exit_code']==0,step
  if a.asan:shutil.copy2(Path(shutil.which('cl')).parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
  step=measure([str(d/'slice.exe')],d,'run',windows_api(),cwd=d);report['steps'].append(step);assert step['exit_code']==0,step
  output=Path(step['stdout']).read_text();assert not Path(step['stderr']).read_bytes();report.update(status='PASS',stdout=output);print(output,end='')
 finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
