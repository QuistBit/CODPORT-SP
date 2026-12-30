"""Actual end-entry and native dispatch-loop owner continuation witness."""
from pathlib import Path
import sys,argparse,subprocess,os,json,hashlib,shutil
ROOT=Path(__file__).resolve().parents[5];sys.path.insert(0,str(ROOT/'tools/tests'))
from run_actor_look_phase_test import base
from run_native_game_runtime import measure,windows_api

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--control',action='store_true');p.add_argument('--asan',action='store_true');a=p.parse_args();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False)
 q=subprocess.run('cmd.exe /d /u /v:off /s /c "call "%CODPORT_VSDEVCMD%" -arch=x86 -host_arch=x86 >nul && set"',env=dict(os.environ,CODPORT_VSDEVCMD='C:/Program Files/Microsoft Visual Studio/18/Community/Common7/Tools/VsDevCmd.bat'),capture_output=True,check=True)
 for line in q.stdout.decode('utf-16-le').splitlines():
  if '='in line and not line.startswith('='):k,v=line.split('=',1);os.environ[k]=v
 for k in list(os.environ):
  if k=='GIT_CONFIG_COUNT'or k.startswith(('GIT_CONFIG_KEY_','GIT_CONFIG_VALUE_')):os.environ.pop(k)
 host=ROOT/'src/game/gsc_host';path=host/'g_cod1_turret_host.inc';current=path.read_text();nativepath=host/'g_cod1_native_thread_frame.inc';native=nativepath.read_text();control=subprocess.check_output(['git','show','ceab0e506da65ac66655a38cb55a3767b043d02c:src/game/gsc_host/g_cod1_native_thread_frame.inc'],cwd=ROOT).decode();body=base.base.function
 support=(Path(__file__).parents[1]/'iteration-0299/course_slice_test.c').read_text();assert support.count('int main(void){')==1;support=support.replace('int main(void){','int E0301NotRunMain(void){').replace('static int MoodyIdleTree(const C1GARecord*r){(void)r;return 0;}','static int MoodyIdleTree(const C1GARecord*r);');(d/'end_support.inc').write_text(support)
 end=current.index('} C1ActorClockContinuation;')+len('} C1ActorClockContinuation;');start=current.rfind('typedef struct {',0,end);dispatch=current[start:end]+'\n'+body((host/'g_cod1_actor_phase_command.inc').read_text(),'static void ActorPhaseCommandResources(')+'\n';ids=[]
 for name in ['ActorClockContinuationCurrent','ActorClockContinuationSave','FoleyDispatchFrameSliceCore','FoleyDispatchFrameSlice','FoleyDispatchFrame','FoleyPrivateSelectedBeforeVm']:
  f=body(current,'static int '+name+'(');dispatch+=f+'\n';ids.append(dict(path=str(path.relative_to(ROOT)),name=name,sha256=hashlib.sha256(f.encode()).hexdigest()))
 (d/'slice_dispatch.inc').write_text(dispatch)
 end=current.index('} CourseClockCursor;')+len('} CourseClockCursor;');start=current.rfind('typedef struct {',0,end);course=current[start:end]+'\nstatic int CourseClockRunner(CourseClockCursor*c,unsigned i,int n,uint64_t f,int(*cb)(void*),void*u){CHECK(n==1000&&f==3&&cb(u));if(i>0&&i<3)c->speaking[c->count++]=cod1GenericActors[i].lease;return 1;}\n'
 for name in ['TrainingCourseClockStepsCore','TrainingCourseClockSteps']:
  course+=body(current,'static int '+name+'(')+'\n'
 course+=body(current,'int TrainingCourseClocksBeforeVmSlice(');(d/'slice_course.inc').write_text(course)
 entries='static int MoodyIdleTree(const C1GARecord*r){return moodyRoleOK&&r&&r->lease.actorIndex==1;}\n'
 for name in ['TrainingJumperClock','TrainingMoodyFrame']+([]if a.control else['TrainingJumperClockEndSlice','TrainingMoodyEndSlice']):
  f=body(current,'int '+name+'(');entries+=f+'\n';ids.append(dict(path=str(path.relative_to(ROOT)),name=name,sha256=hashlib.sha256(f.encode()).hexdigest()))
 selected=control if a.control else native
 for name in ['TrainingMoodyBeforeVm']+([]if a.control else['TrainingMoodyEndBeforeVm']):
  f=body(selected,'static int '+name+'(');entries+=f+'\n';ids.append(dict(path=str(nativepath.relative_to(ROOT)),name=name,sha256=hashlib.sha256(f.encode()).hexdigest()))
 (d/'end_entries_actual.inc').write_text(entries)
 enum=selected[selected.index('enum { NATIVE_BEGIN'):selected.index('};',selected.index('enum { NATIVE_BEGIN'))+2]
 advance=body(selected,'static int GscTestNativeFrameAdvance(');tail=advance[advance.index(' for(;;){'):];(d/'native_end_dispatch.inc').write_text(enum+'\nstatic int NativeEndPump(int now,int(*expired)(void),char*error,size_t cap){GscSessionSnapshot s;int result;\n'+tail)
 src=Path(__file__).with_name('native_end_test.c');cmd=['cl','/nologo','/std:c11','/O2','/Oy-','/D_CRT_SECURE_NO_WARNINGS','/DSLICE_CANDIDATE=1','/DEND_CANDIDATE='+str(int(not a.control)),'/MD'if a.asan else'/MT','/I'+str(d),str(src),'/Fo:'+str(d/'end.obj'),'/Fe:'+str(d/'end.exe'),'/sourceDependencies',str(d/'dependencies.json')]
 if a.asan:cmd[1:1]=['/fsanitize=address','/Zi']
 report=dict(status='RUNNING',source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),control=a.control,asan=a.asan,source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),functions=ids,native_loop_sha256=hashlib.sha256(tail.encode()).hexdigest(),steps=[],authored_leaves=['E0301 minimal GAME/clock/VM/lease model and role selectors','Exact native for-loop;initial NativeBegin Session/clock admission not executed','Profiler/late VM and unexecuted native stages are fixture services','No whole GAME/ABI/real GSC campaign claim'])
 try:
  step=measure(cmd,d,'compile',windows_api(),cwd=d);report['steps'].append(step);assert step['exit_code']==0,step
  if a.asan:shutil.copy2(Path(shutil.which('cl')).parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
  step=measure([str(d/'end.exe')],d,'run',windows_api(),cwd=d);report['steps'].append(step);assert step['exit_code']==0,step;assert not Path(step['stderr']).read_bytes();report.update(status='PASS',stdout=Path(step['stdout']).read_text());print(report['stdout'],end='')
 finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
