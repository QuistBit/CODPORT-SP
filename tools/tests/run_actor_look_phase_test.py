"""Actual Generic/Look transaction before its selected face-clock phase.

Reuses the full2078-ordinal fixture and resource preparation. The face owner
record/predicates and queue kernel are production; VM/resource services remain
authored leaves. This does not execute a GAME tick, pose or full campaign.
"""
import argparse,hashlib,json,os,re,shutil,sys,subprocess
from pathlib import Path
import run_actor_setanim_transaction_test as base
from native_game_setanim_assets import prepare_setanim_assets
from run_native_game_runtime import measure,windows_api
ROOT,HOST=base.ROOT,base.HOST
def pin(p):
 p=Path(p);b=p.read_bytes();return {'path':str(p.resolve()),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def build(d,asan,expected,control_ref=None):
 command=base.build_command(d,asan=asan);fixture=ROOT/'tools/tests/actor_setanim_transaction_test.c';s=fixture.read_text();replacements=[]
 def replace(a,b):
  nonlocal s
  if s.count(a)!=1:raise ValueError('Unique fixture support anchor: '+a[:70])
  replacements.append((a,b));s=s.replace(a,b)
 replace('int main(int argc,char **argv){','int PhaseUnusedSetanimMain(int argc,char **argv){')
 face=(HOST/'g_cod1_actor_face_frame.inc').read_text();i=face.index('typedef struct {');j=face.index('} C1FaceFrame;',i)+len('} C1FaceFrame;')
 support='#include "g_cod1_actor_face_frame.h"\n#include "../qcommon/cod1_actor_scripted_bank14.h"\n#include "../qcommon/cod1_actor_named_clock14.h"\n'+face[i:j]+'\nstatic C1FaceFrame cod1FaceFrames[COD1_ACTOR_CAPACITY];\n'
 support+='static int ActorFaceReady(uint64_t e){return saFrameReady&&e==cod1EntityEpoch;}\nstatic int ActorFaceFrameClosure(const C1GARecord*r){return r!=NULL;}\nstatic int ActorFaceFrameClosureNative(const C1GARecord*r,const c1XAnimTxn_t*t){return r&&t;}\nstatic void ActorFaceFrameFinishSelection(const C1GARecord*,int);\nstatic int ActorFaceClockSelected(unsigned);\nstatic int ActorFaceFrameCanMutateProposal(const C1GARecord*,int,const c1XAnimTxn_t*);\n'
 for name in ['ActorFaceClockSelected','ActorScriptedClockSelected','ActorFaceFrameFinishSelection','ActorFaceFrameCanMutateProposal','ActorFaceFrameCanMutate']:
  prefix='static void 'if name=='ActorFaceFrameFinishSelection'else'static int '
  old=base.base.function(fixture.read_text(),prefix+name+'(');actual=base.base.function(face,prefix+name+'(');replace(old,(support if name=='ActorScriptedClockSelected'else'')+actual)
 replace('#define ActorGenericTransactionCore SAOriginalCore','static int ActorLookStateOnlyProposal(int(*)(C1GARecord*,void*),void*);\nstatic int ActorLookNodeCommandProposal(int(*)(C1GARecord*,void*),void*);\nstatic int ActorLookCommandPreservesNamed(const C1GARecord*,const C1GARecord*);\n#define ActorGenericTransactionCore SAOriginalCore')
 if control_ref:
  if not re.fullmatch('[0-9a-f]{40}',control_ref):raise ValueError('Full baseline SHA required')
  core_path='src/game/gsc_host/g_cod1_actor_generic_host.inc';look_path='src/game/gsc_host/g_cod1_actor_look_host.inc'
  oldcore=subprocess.check_output(['git','show',control_ref+':'+core_path],cwd=ROOT).decode();oldlook=subprocess.check_output(['git','show',control_ref+':'+look_path],cwd=ROOT).decode()
  body=base.base.function(oldcore,'static int ActorGenericTransactionCore(');(d/'setanim_ActorGenericTransactionCore.inc').write_text(body,encoding='utf-8')
  prototype=body.split('{',1)[0]
  live=base.base.function((HOST/'g_cod1_actor_generic_host.inc').read_text(),'static int ActorGenericTransactionCore(').split('{',1)[0]
  if live.count(',int vmAnimationCommand')!=1:raise ValueError('Current Core declaration changed')
  if prototype==live.replace(',int vmAnimationCommand',''):
   replace('ok=SAOriginalCore(ref,runtime,catalog,now,borrowed,bytes,error,cap,current,ctx,mutate,user,vmAnimationCommand);',
           '(void)vmAnimationCommand;ok=SAOriginalCore(ref,runtime,catalog,now,borrowed,bytes,error,cap,current,ctx,mutate,user);')
  elif prototype!=live:raise ValueError('Unsupported historical Core declaration')
 reverse=s
 for a,b in reversed(replacements):reverse=reverse.replace(b,a,1)
 assert reverse==fixture.read_text()
 for relative in re.findall(r'^#include "([^"]+)"',s,re.M):
  p=fixture.parent/relative
  if p.is_file():s=s.replace('#include "'+relative+'"','#include "'+str(p.resolve()).replace('\\','/')+'"')
 # Support headers are resolved from the actual source tree.
 s=s.replace('"../qcommon/','"'+str(ROOT/'src/qcommon').replace('\\','/')+'/')
 (d/'phase_fixture.inc').write_text(s,encoding='utf-8')
 look=(HOST/'g_cod1_actor_look_host.inc').read_text();typedef=look[look.index('typedef struct {GscActorLookRequest q;'):look.index('static int ActorLookApply(')]
 functions='\n'.join(base.base.function(look,'static int '+n+'(')for n in ['ActorLookBinding','ActorLookApply','ActorLookStateOnlyProposal','ActorLookNodeCommandProposal','ActorLookCommandPreservesNamed'])
 control=None
 if control_ref:
  functions='\n'.join(base.base.function(oldlook,'static int '+n+'(')for n in ['ActorLookBinding','ActorLookApply','ActorLookStateOnlyProposal'])
  control={'ref':control_ref,'core_path':core_path,'look_path':look_path,'core_body_sha256':hashlib.sha256(body.encode()).hexdigest(),'look_functions_sha256':hashlib.sha256(functions.encode()).hexdigest(),'scope':'Exact historical Core and Look functions override the generated candidate fragments; unchanged helpers/layout remain current. No baseline profiling insertion.'}
 (d/'phase_look.inc').write_text(typedef+functions,encoding='utf-8')
 source=ROOT/'tools/tests/actor_look_phase_test.c';command[command.index(str(fixture))]=str(source);command[command.index('/sourceDependencies')+1]=str(d/'dependencies.json');command[command.index('/Fe:'+str(d/'actor-setanim-transaction.exe'))]='/Fe:'+str(d/'phase.exe');command.insert(1,'/DPHASE_EXPECT_ACCEPT='+str(expected))
 return command,{'fixture_reverse_exact':True,'authored_support_replacements':[{'before':a,'after':b}for a,b in replacements],'production_face_source':pin(HOST/'g_cod1_actor_face_frame.inc'),'production_look_source':pin(HOST/'g_cod1_actor_look_host.inc'),'core_source':pin(HOST/'g_cod1_actor_generic_host.inc'),'control_override':control}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--main',type=Path,required=True);p.add_argument('--original-game',type=Path,required=True);p.add_argument('--expect-accept',type=int,choices=[0,1],required=True);p.add_argument('--control-ref');p.add_argument('--asan',action='store_true');a=p.parse_args();d=a.build_dir.resolve()
 if os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86' or not d.is_relative_to(ROOT/'build/native-game-runtime')or(d.exists()and any(d.iterdir())):p.error('Fresh private build directory and MSVC x86 required')
 d.mkdir(parents=True,exist_ok=True);report={'status':'running','steps':[],'resource_inputs':[],'expected_acceptance':a.expect_accept,'source':pin(Path(__file__).with_name('actor_look_phase_test.c')),'runner':pin(__file__),'original_GAME':pin(a.original_game),'whole_GAME':False}
 assert report['original_GAME']['sha256']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
 try:
  command,proof=build(d,a.asan,a.expect_accept,a.control_ref);report['proof']=proof;report['commands']=[command];step=measure(command,d,'compile',windows_api());report['steps'].append(step);assert step['exit_code']==0
  if a.asan:shutil.copy2(Path(shutil.which('cl')).parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
  with prepare_setanim_assets(a.main,d,report)as cwd:
   step=measure([str(d/'phase.exe'),str(a.original_game)],d,'run',windows_api(),cwd=cwd);report['steps'].append(step);assert step['exit_code']==0 and not Path(step['stderr']).read_bytes()
  out=Path(step['stdout']).read_text();assert re.fullmatch(r'LOOK_PHASE_RESULT cases=\d+ original_target_cases=8 expected_accept='+str(a.expect_accept)+r' passed unchanged_tree_clock=1\s*',out)
  report.update(status='passed',output=out,binary=pin(d/'phase.exe'),dependencies=json.loads((d/'dependencies.json').read_text(encoding='utf-8-sig')),generated=[pin(q)for q in sorted(d.glob('*.inc'))]);assert pin(a.original_game)==report['original_GAME'];print(out,end='')
 finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
