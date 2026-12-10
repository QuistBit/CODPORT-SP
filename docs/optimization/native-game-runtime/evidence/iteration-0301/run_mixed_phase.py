"""Actual GAME phase receipt -> actual command/query row consumers.

Reuses E0299 production transaction and original resource preparation. Session
snapshot/view services are controlled leaves; no VM or GAME frame is simulated.
"""
from pathlib import Path
import sys,importlib.util,json,hashlib,subprocess,re
ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT/'tools/tests'))
import run_actor_look_phase_test as phase
spec=importlib.util.spec_from_file_location('e0299_resource_runner',Path(__file__).parents[1]/'iteration-0297/run_phase_operation.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
control=None
if '--control-phase' in sys.argv:
 i=sys.argv.index('--control-phase');control=sys.argv[i+1];del sys.argv[i:i+2]
 assert re.fullmatch('[0-9a-f]{40}',control)
measure=prior.__dict__.get('measure')
import run_native_game_runtime as runtime
original_measure=runtime.measure

def pin_function(path,signature,ref=None):
 text=subprocess.check_output(['git','show',ref+':'+path],cwd=ROOT).decode() if ref else (ROOT/path).read_text()
 body=phase.base.base.function(text,signature)
 return body,dict(path=path,signature=signature,body_sha256=hashlib.sha256(body.encode()).hexdigest(),ref=ref)

def measured(command,d,label,*args,**kwargs):
 if label=='compile':
  d=Path(d);host=ROOT/'src/game/gsc_host';native=(host/'g_cod1_native_thread_frame.inc').read_text();gsc=(host/'g_cod1_gsc_test.c').read_text()
  enums=re.search(r'enum \{ NATIVE_BEGIN,.*?\};',native,re.S)[0]+'\n'+re.search(r'enum \{ GSC_FRAME_BEGIN,.*?\};',gsc,re.S)[0]
  actual,proof=pin_function('src/game/gsc_host/g_cod1_native_thread_frame.inc','int G_Cod1GscActorReadPhase(',control)
  support='''#include "gsc_session.h"
static int contextToken,contextSelected=1,contextSnapshotOk=1,contextFrameOk=1;
static GscSession *gscTestSession=(GscSession*)&contextToken;
static uint64_t gscTestId=9;
static int gscTestStopRequested,gscTestCompleted;
static struct {int stage,nativeStage;uint64_t sessionId,generation;} gscFrameCursor;
static GscSessionSnapshot contextSnapshot;
static GscR237FrameView contextFrame;
int gsc_session_r237_frame_buckets_selected(const GscSession*s){return s==gscTestSession&&contextSelected;}
int gsc_session_snapshot(const GscSession*s,GscSessionSnapshot*out){if(!out||s!=gscTestSession||!contextSnapshotOk)return 0;*out=contextSnapshot;return 1;}
int gsc_session_r237_frame_view(const GscSession*s,uint64_t id,GscR237FrameView*out){if(!out||s!=gscTestSession||id!=gscTestId||!contextFrameOk)return 0;*out=contextFrame;return 1;}
'''
  (d/'phase_context_actual.inc').write_text(enums+'\n'+support+'\n'+actual+'\n',encoding='utf-8')
  retained=(d/'phase_retained.inc').read_text();stub='int G_Cod1GscActorReadPhase(cod1ActorReadPhase_t*out){if(!commandLive||!out)return 0;*out=commandPhase;return 1;}'
  assert retained.count(stub)==1;retained=retained.replace(stub,'#include "phase_context_actual.inc"')
  (d/'phase_retained.inc').write_text(retained,encoding='utf-8')
  old=(Path(__file__).parents[1]/'iteration-0297/phase_operation_test.c').read_text();assert old.count('int main(void){')==1
  (d/'later_operation_support.inc').write_text(old.replace('int main(void){','int E0299UnusedMain(void){'),encoding='utf-8')
  (d/'pose_read_actual.inc').write_text((host/'g_cod1_actor_pose_read.inc').read_text(),encoding='utf-8')
  command=list(command);command[1:1]=['/DLATER_PHASE_CANDIDATE='+str(int(not control)),'/I'+str(ROOT/'src/game/cod1_gsc')]
  funcs=[proof]
  # The reused generator inserts optional profiling wrappers in this function.
  # This qualification compiles the exact production transaction body instead.
  core,core_proof=pin_function('src/game/gsc_host/g_cod1_actor_generic_host.inc','static int ActorGenericTransactionCore(')
  (d/'setanim_ActorGenericTransactionCore.inc').write_text(core+'\n',encoding='utf-8');funcs.append(core_proof)
  for name in ['ActorPhaseCommandResources','ActorPhaseCommandBegin','ActorPhaseCommandCurrent']:
   _,p=pin_function('src/game/gsc_host/g_cod1_actor_phase_command.inc',('static void ' if name.endswith('Resources') else 'static int ')+name+'(');funcs.append(p)
  for name in ['ActorPoseReadBegin','ActorPoseReadAllowed']:
   _,p=pin_function('src/game/gsc_host/g_cod1_actor_pose_read.inc','static int '+name+'(');funcs.append(p)
  (d/'mixed-actual-source.json').write_text(json.dumps(dict(functions=funcs,control_phase_ref=control,enum_sha256=hashlib.sha256(enums.encode()).hexdigest(),authored_leaves=['Session snapshot/frame view/selection return controlled values; VM scheduler not executed','E0299 fixture controller/resource admission and prospective closure services retained','Outer GAME Begin/POST/AI/publication and real pose matrix sampling unexecuted']),indent=2)+'\n')
 return original_measure(command,d,label,*args,**kwargs)

runtime.measure=measured
prior.__file__=__file__
if __name__=='__main__':prior.main()
