"""Actual sparse clock/drain -> typed command -> same-tree partial resume."""
from pathlib import Path
import sys,importlib.util,json,hashlib
ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT/'tools/tests'))
import run_actor_look_phase_test as phase
spec=importlib.util.spec_from_file_location('e0299_resource_runner',Path(__file__).parents[1]/'iteration-0297/run_phase_operation.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
original_build=phase.build

def build(d,*args,**kwargs):
 command,proof=original_build(d,*args,**kwargs)
 command[1:1]=['/I'+str(ROOT/'src/qcommon'),'/I'+str(ROOT/'src/game/gsc_host')]
 host=ROOT/'src/game/gsc_host';face=(host/'g_cod1_actor_face_frame.inc').read_text();loco=(host/'g_cod1_actor_locomotion_resources.inc').read_text();body=phase.base.base.function
 start=face.index('typedef struct {\n GscEntityRef owner;');end=face.index('} C1FaceFrameCall;',start)+len('} C1FaceFrameCall;')
 text='#include "g_cod1_anim_profile31.inc"\n#include "g_cod1_phase_profile46.h"\n#include "cod1_xanim_clock.h"\n#define C1CP_FRAME_ENTER 3\nstatic int ActorControllerProviderEnter(int k,const GscEntityRef*r,int n,int(*c)(void*),void*u){(void)r;(void)n;(void)c;(void)u;return k==3;}\nstatic int ActorScriptedReady(uint64_t e){return saFrameReady&&e==cod1EntityEpoch;}\n'+face[start:end]+'\n#include "g_cod1_face_frame_workspace45.h"\nstatic C1FaceFrameCall*cod1FaceFrameOperation;\n'
 functions=[('face','static int '+n+'(')for n in ['ActorFaceFrameFence','ActorFaceFrameReadCurrent']]+[('face','static void ActorFaceFrameLeave('),('face','static C1FaceFrameCall *ActorFaceFrameRead('),('face','static void ActorFaceFramePublish('),('face','static int ActorFaceFrameCommitMetadata('),('loco','static int ActorLocomotionDecodeFrame('),('loco','static int ActorXAnimFrameAdvance(')]+[('face','static int ActorXAnimFrameStart('),('face','static void ActorXAnimFrameMirror('),('face','static int ActorXAnimFrameCommit('),('face','static int ActorXAnimRunFrame('),('face','static void ActorFaceFramePoison('),('face','int G_Cod1ActorFaceFrameDrain(')]
 identities=[]
 for which,signature in functions:
  source=host/('g_cod1_actor_face_frame.inc'if which=='face'else'g_cod1_actor_locomotion_resources.inc');f=body(face if which=='face'else loco,signature);text+=f+'\n';identities.append(dict(path=str(source.relative_to(ROOT)),signature=signature,body_sha256=hashlib.sha256(f.encode()).hexdigest()))
 support=(Path(__file__).parents[1]/'iteration-0297/phase_operation_test.c').read_text();assert support.count('int main(void){')==1;support=support.replace('int main(void){','int E0299UnusedMain(void){');(d/'partial_operation_support.inc').write_text(support,encoding='utf-8')
 (d/'partial_actual.inc').write_text(text,encoding='utf-8');(d/'partial-actual-source.json').write_text(json.dumps(dict(functions=identities,call_layout_sha256=hashlib.sha256(face[start:end].encode()).hexdigest(),authored_leaves=['Session/controller receipt/selectors inherited from E0299','Frame provider permit/readiness','Face closure entry inherited actual LocomotionClosure; native closure callback remains fixture leaf','Test drives exact ActorXAnimRunFrame; outer public Begin/Step dispatcher not executed']),indent=2)+'\n')
 return command,proof
phase.build=build
prior.__file__=__file__
if __name__=='__main__':prior.main()
