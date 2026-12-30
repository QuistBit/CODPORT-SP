"""Actual non-SourcePose ASB query, frame reader, closure and idle gate."""
from pathlib import Path
import sys,importlib.util,json,hashlib,re
ROOT=Path(__file__).resolve().parents[5]
spec=importlib.util.spec_from_file_location('e0305_source',Path(__file__).parents[1]/'iteration-0303/run_source_query.py');prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
original_build=prior.prior.cache.build
sha=lambda b:hashlib.sha256(b).hexdigest()

def build(d,*args,**kwargs):
 command,exe,proof=original_build(d,*args,**kwargs);host=ROOT/'src/game/gsc_host';fn=prior.prior.cache.abi.function;records=[]
 def definition(text,signature):
  match=re.search(re.escape(signature)+r'[^;{]*\{',text);assert match,signature
  return fn(text[match.start():],signature)
 def body(file,signature):
  b=definition((host/file).read_text(),signature);records.append(dict(source='src/game/gsc_host/'+file,signature=signature,normalized_sha256=sha(b.encode())));return b
 def replace_file(file,signature,replacement):
  p=d/file;t=p.read_text();old=definition(t,signature);assert t.count(old)==1;p.write_text(t.replace(old,'\n'+replacement+'\n'),encoding='utf-8')
 replace_file('eye_face_setanim.inc','static int ActorRunnerFaceOwner(','static int ActorRunnerFaceOwner(const C1GARecord*);')
 p=d/'eye_face_setanim.inc';t=p.read_text();anchor='#include "'+str(ROOT/'tools/tests/actor_float_query_test.c').replace('\\','/')+'"';assert t.count(anchor)==1
 t=t.replace(anchor,'#define TrainingCurrentRoute ASBUnusedTrainingCurrentRoute\n'+anchor+'\n#undef TrainingCurrentRoute\nstatic int TrainingCurrentRoute(const GscEntityRef*r){(void)r;return 0;}');p.write_text(t,encoding='utf-8')
 replace_file('eye_face_setanim.inc','static int ActorScriptedIndex(','static int ActorScriptedIndex(unsigned);')
 replace_file('eye_face_setanim.inc','static int ActorFaceLeafIndex(',body('g_cod1_actor_face_frame.inc','static int ActorFaceLeafIndex('))
 replace_file('eye_head_face_fixture.inc','static int ActorScriptedSamplerBank(',body('g_cod1_actor_scripted_resources.inc','static int ActorScriptedSamplerBank('))
 frame=(host/'g_cod1_actor_face_frame.inc').read_text();i=frame.index('typedef struct {\n GscEntityRef owner;');j=frame.index('} C1FaceFrameCall;',i)+len('} C1FaceFrameCall;')
 record=(host/'g_cod1_actor_scripted_record.inc').read_text();i1=record.index('typedef struct {');j1=record.index('typedef struct {',i1+1)
 controller=(host/'g_cod1_actor_scripted_controller.inc').read_text();i2=controller.index('enum {C1CTRL_INIT');j2=controller.index('/* Fully private expected output',i2)
 i3=controller.index('typedef struct {\n int pending,parent,entered,frames;');j3=controller.index('static int ActorControllerProviderDeny(',i3)
 animation=(host/'g_cod1_actor_controller_animation.inc').read_text();i4=animation.index('typedef struct {');j4=animation.index('static int ActorControllerAnimationDeny(',i4)
 native=(host/'g_cod1_entity_native_static.inc').read_text();i5=native.index('typedef struct {');j5=native.index('static cod1EntityNativeStaticRecord_t',i5)
 text='#include <emmintrin.h>\n#include "g_cod1_actor_scripted_record.h"\n'+native[i5:j5]+record[i1:j1]+controller[i2:j2]+controller[i3:j3]+animation[i4:j4]
 for name in ['ActorControllerAnimationDeny','ActorControllerAnimationMutationAllowed','ActorControllerAnimationFrameEnter']:
  text+=body('g_cod1_actor_controller_animation.inc','static int '+name+'(')+'\n'
 for name in ['ActorControllerProviderDeny','ActorControllerProviderEnter']:
  text+=body('g_cod1_actor_scripted_controller.inc','static int '+name+'(')+'\n'
 text+='''static int MoodyQueuedIdle(const C1GARecord*r){(void)r;CHECK(0);return 0;}
static int FoleyNormalIdleOwner(const C1GARecord*r){(void)r;CHECK(0);return 0;}
'''
 text+=body('g_cod1_turret_host.inc','static int ActorHasNormalRecord(')+'\n'
 for name in ['MoodyIdleTree','MoodyStopped','MoodyNamedIdle']:
  text+=body('g_cod1_turret_host.inc','static int '+name+'(')+'\n'
 for name in ['ActorRunnerFaceOwner','ActorStandingBody','ActorFaceFourDormant']:
  text+=body('g_cod1_actor_face_frame.inc','static int '+name+'(')+'\n'
 text+=body('g_cod1_actor_scripted_resources.inc','static int ActorScriptedIndex(')+'\n'
 for name in ['ActorFaceFrameClosureView','ActorFaceFrameClosureInner','ActorFaceFrameClosureNative','ActorFaceFrameClosure']:
  text+=body('g_cod1_actor_face_frame.inc','static int '+name+'(')+'\n'
 text+=frame[i:j]+'\n#include "g_cod1_face_frame_workspace45.h"\nstatic C1FaceFrameCall*cod1FaceFrameOperation;\n'
 for name,signature in [('ActorFaceFrameFence','static int '),('ActorFaceFrameReadCurrent','static int '),('ActorFaceFrameLeave','static void '),('ActorFaceFrameRead','static C1FaceFrameCall *')]:
  text+=body('g_cod1_actor_face_frame.inc',signature+name+'(')+'\n'
 text+=body('g_cod1_actor_scripted_frame.inc','static int ActorScriptedSampleFullRead(')+'\n'
 (d/'asb_actual.inc').write_text(text,encoding='utf-8')
 replace_file('eye_head_face_fixture.inc','static int ActorFaceFrameClosure(','static int ActorFaceFrameClosure(const C1GARecord*);')
 replace_file('eye_head_face_fixture.inc','static int ActorScriptedSampleFullRead(','#include "asb_actual.inc"')
 support=(Path(__file__).parents[1]/'iteration-0303/query_provider_test.c').read_text();assert support.count('int main(void){')==1
 (d/'source_support.inc').write_text(support.replace('int main(void){','int E0305UnusedMain(void){'),encoding='utf-8')
 command[1:1]=['/I'+str(host)]
 layouts=dict(frame_call=frame[i:j],normal_record=record[i1:j1],controller_operation=controller[i2:j2],provider_gate=controller[i3:j3],animation_operation=animation[i4:j4])
 (d/'asb-extra.json').write_bytes((json.dumps(dict(functions=records,layouts={k:sha(v.encode())for k,v in layouts.items()},boundaries=['Full actual controller operation/gate/animation layouts, idle/default provider path only; no fabricated armed permit','TrainingCurrentRoute is an unselected refusing fixture; remaining named-role fallbacks fail-fast. Actual General closure is inherited and unselected by these inputs','ActorFaceTreeValid retained actual C1AGT numeric validator adapter; not optimized SIMD validator coverage','Actual ASB bank/frame sampler/closure/read/workspace execute; no clock Begin/Step/native bootstrap']),indent=2)+'\n').encode())
 return command,exe,proof

prior.prior.cache.build=build;prior.prior.__file__=__file__
if __name__=='__main__':prior.prior.main()
