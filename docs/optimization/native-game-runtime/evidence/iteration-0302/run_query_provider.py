"""Join actual native VM context to resource-backed Look/GetEye reads.

Session views and input row states are fixtures. The real ordinary Face sample,
resource loader, bone plan/pose and head matrix are executed, not success leaves.
"""
from pathlib import Path
import argparse,sys,subprocess,os,json,re,shutil,hashlib
ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT/'tools/tests'))
import run_actor_eye_cache_test as cache
from native_game_eye_face_assets import prepare_assets
from run_native_game_runtime import measure,windows_api

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--main',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--control-phase');p.add_argument('--asan',action='store_true');a=p.parse_args();d=a.build_dir.resolve()
 assert d.is_relative_to(ROOT/'build/native-game-runtime') and not d.exists()
 if a.control_phase:assert re.fullmatch('[0-9a-f]{40}',a.control_phase)
 d.mkdir(parents=True)
 dev=Path('C:/Program Files/Microsoft Visual Studio/18/Community/Common7/Tools/VsDevCmd.bat');q=subprocess.run('cmd.exe /d /u /v:off /s /c "call "%CODPORT_VSDEVCMD%" -arch=x86 -host_arch=x86 >nul && set"',env=dict(os.environ,CODPORT_VSDEVCMD=str(dev)),capture_output=True,check=True)
 for line in q.stdout.decode('utf-16-le').splitlines():
  if '='in line and not line.startswith('='):k,v=line.split('=',1);os.environ[k]=v
 for k in list(os.environ):
  if k=='GIT_CONFIG_COUNT'or k.startswith(('GIT_CONFIG_KEY_','GIT_CONFIG_VALUE_')):os.environ.pop(k)
 command,exe,proof=cache.build(d,True,a.asan);host=ROOT/'src/game/gsc_host';native=(host/'g_cod1_native_thread_frame.inc').read_text();gsc=(host/'g_cod1_gsc_test.c').read_text();source_path='src/game/gsc_host/g_cod1_native_thread_frame.inc'
 context_text=subprocess.check_output(['git','show',a.control_phase+':'+source_path],cwd=ROOT).decode()if a.control_phase else native
 actual=cache.abi.function(context_text,'int G_Cod1GscActorReadPhase(')
 enums=re.search(r'enum \{ NATIVE_BEGIN,.*?\};',native,re.S)[0]+'\n'+re.search(r'enum \{ GSC_FRAME_BEGIN,.*?\};',gsc,re.S)[0]
 support='''#include "gsc_session.h"
static int queryToken,querySelected=1;
static GscSession *gscTestSession=(GscSession*)&queryToken;
static uint64_t gscTestId=9;
static int gscTestStopRequested,gscTestCompleted;
static struct {int stage,nativeStage;uint64_t sessionId,generation;} gscFrameCursor;
static GscSessionSnapshot querySession;
static GscR237FrameView queryFrame;
int gsc_session_r237_frame_buckets_selected(const GscSession*s){return s==gscTestSession&&querySelected;}
int gsc_session_snapshot(const GscSession*s,GscSessionSnapshot*out){if(!out||s!=gscTestSession)return 0;*out=querySession;return 1;}
int gsc_session_r237_frame_view(const GscSession*s,uint64_t id,GscR237FrameView*out){if(!out||s!=gscTestSession||id!=gscTestId)return 0;*out=queryFrame;return 1;}
'''
 (d/'query_context_actual.inc').write_text(enums+'\n'+support+'\n'+actual+'\n',encoding='utf-8')
 fragment=d/'eye_face_frame.inc';text=fragment.read_text();stub='int G_Cod1GscActorReadPhase(cod1ActorReadPhase_t*out){if(!out||!c1TestReadLive)return 0;*out=c1TestReadPhase;return 1;}'
 assert text.count(stub)==1;fragment.write_text(text.replace(stub,'#include "query_context_actual.inc"'),encoding='utf-8')
 fixture=d/'eye_head_face_fixture.inc';text=fixture.read_text();before='case 7:++c1TestReadPhase.generation;break;case 8:c1TestReadLive=0;break;';after='case 7:gscFrameCursor.nativeStage=NATIVE_EXCLUSIVE;break;case 8:queryFrame.frame_open=0;break;';assert text.count(before)==1;fixture.write_text(text.replace(before,after),encoding='utf-8')
 # The old resource generator predates the accepted Look node-command helpers.
 # Supply their exact bodies and prototypes, never a successful substitute.
 extra=[];look_path=host/'g_cod1_actor_look_host.inc';look=look_path.read_text()
 fragment=d/'eye_face_setanim.inc';text=fragment.read_text();anchor='static int ActorLookStateOnlyProposal(int(*)(C1GARecord*,void*),void*);';assert text.count(anchor)==1
 fragment.write_text(text.replace(anchor,anchor+'\nstatic int ActorLookNodeCommandProposal(int(*)(C1GARecord*,void*),void*);\nstatic int ActorLookCommandPreservesNamed(const C1GARecord*,const C1GARecord*);'),encoding='utf-8')
 fragment=d/'look_functions.inc';text=fragment.read_text()
 for name in ['ActorLookNodeCommandProposal','ActorLookCommandPreservesNamed']:
  body=cache.abi.function(look,'static int '+name+'(');text+='\n'+body;extra.append(dict(source=str(look_path.relative_to(ROOT)),signature='static int '+name+'(',normalized_sha256=sha(body.encode()),fragment=fragment.name))
 fragment.write_text(text+'\n',encoding='utf-8')
 core_path=host/'g_cod1_actor_generic_host.inc';core=cache.abi.function(core_path.read_text(),'static int ActorGenericTransactionCore(');(d/'setanim_ActorGenericTransactionCore.inc').write_text(core+'\n',encoding='utf-8');extra.append(dict(source=str(core_path.relative_to(ROOT)),signature='static int ActorGenericTransactionCore(',normalized_sha256=sha(core.encode()),fragment='setanim_ActorGenericTransactionCore.inc'))
 command[command.index(str(ROOT/'tools/tests/actor_eye_head_resource_test.c'))]=str(Path(__file__).with_name('query_provider_test.c'))
 command[1:1]=['/DQUERY_CONTEXT_CANDIDATE='+str(int(not a.control_phase)),'/I'+str(ROOT/'src/game/cod1_gsc')]
 functions=[dict(source=source_path,signature='int G_Cod1GscActorReadPhase(',normalized_sha256=sha(actual.encode()),fragment='query_context_actual.inc',ref=a.control_phase),*extra]
 m=json.loads((d/'actor-eye-face-manifest.json').read_text())
 for item in m['actual_bodies']:
  body=cache.abi.function((ROOT/item['source']).read_text(),item['signature']);assert body==item['body'];assert body in (d/item['fragment']).read_text();functions.append({k:item[k]for k in ['source','signature','normalized_sha256','fragment']})
 for item in proof['read_adapter']['actual_bodies']:
  body=cache.abi.function((ROOT/item['source']).read_text(),item['signature']);assert body==item['body'];matches=[f.name for f in d.glob('*.inc')if body in f.read_text()];assert len(matches)==1;functions.append(dict(source=item['source'],signature=item['signature'],normalized_sha256=sha(body.encode()),fragment=matches[0]))
 report=dict(status='RUNNING',source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),source_src_tree=subprocess.check_output(['git','rev-parse','HEAD:src'],cwd=ROOT,text=True).strip(),control_phase=a.control_phase,asan=a.asan,steps=[],resource_inputs=[],actual_functions=functions,whole_GAME=False,original_native_execution=False,performance_claim=False)
 try:
  step=measure(command,d,'compile',windows_api());report['steps'].append(step);assert step['exit_code']==0,step
  if a.asan:shutil.copy2(Path(shutil.which('cl')).parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
  with prepare_assets(a.main,d,report)as inputs:
   step=measure([str(exe)],d,'run',windows_api(),cwd=inputs);report['steps'].append(step);assert step['exit_code']==0,step
  assert not Path(step['stderr']).read_bytes();out=Path(step['stdout']).read_text();assert 'QUERY_PROVIDER_RESULT' in out
  deps=json.loads((d/'final-dependencies.json').read_text(encoding='utf-8-sig'))['Data'];includes={Path(x).as_posix().lower()for x in deps['Includes']}
  for f in ['query_context_actual.inc','eye_face_eye.inc','eye_face_sample.inc','eye_face_face_functions.inc']:assert (d/f).as_posix().lower()in includes
  assert (host/'g_cod1_actor_pose_read.inc').as_posix().lower()in includes
  report.update(status='PASS',stdout=out,compiler_inputs_verified=True,source_sha256=sha(Path(__file__).with_name('query_provider_test.c').read_bytes()),runner_sha256=sha(Path(__file__).read_bytes()),proof_fixture_changes=[['phase stub','actual producer with controlled Session views'],[before,after]],scope='Non-scripted ordinary Face/query only; scripted/sourcePose/MG fail-fast leaves, no Session/VM or real clock Begin/Step')
  print(out.splitlines()[-1])
 finally:(d/'report.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
if __name__=='__main__':main()
