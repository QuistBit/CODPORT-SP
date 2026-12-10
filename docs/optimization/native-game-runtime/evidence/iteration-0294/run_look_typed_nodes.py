"""Check a registered named clip followed by the connected Generic/Look transaction."""
from pathlib import Path
import argparse,sys,json,shutil,re,zipfile,hashlib,subprocess
ROOT=Path(__file__).resolve().parents[5];sys.path.insert(0,str(ROOT/'tools/tests'));import run_actor_look_phase_test as phase
from native_game_eye_face_assets import prepare_assets
from run_native_game_runtime import measure,windows_api
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--main',required=True,type=Path);p.add_argument('--expect-accept',required=True,type=int,choices=[0,1]);p.add_argument('--asan',action='store_true');p.add_argument('--control-ref');a=p.parse_args();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False)
r=dict(status='running',expected_acceptance=a.expect_accept,asan=a.asan,steps=[],resource_inputs=[])
try:
 command,r['proof']=phase.build(d,a.asan,a.expect_accept)
 if a.control_ref:
  assert a.expect_accept==0 and re.fullmatch('[0-9a-f]{40}',a.control_ref)
  baseline=subprocess.check_output(['git','show',a.control_ref+':src/game/gsc_host/g_cod1_actor_look_host.inc'],cwd=ROOT,text=True)
  f=d/'phase_look.inc';text=f.read_text();signature='static int ActorLookStateOnlyProposal('
  before=phase.base.base.function(text,signature);body=phase.base.base.function(baseline,signature);assert text.count(before)==1
  f.write_text(text.replace(before,body,1),encoding='utf-8');r['control_ref']=a.control_ref;r['control_classifier_sha256']=hashlib.sha256(body.encode()).hexdigest()
 if a.control_ref:
  oldcore=subprocess.check_output(['git','show',a.control_ref+':src/game/gsc_host/g_cod1_actor_generic_host.inc'],cwd=ROOT,text=True);body=phase.base.base.function(oldcore,'static int ActorGenericTransactionCore(');(d/'setanim_ActorGenericTransactionCore.inc').write_text(body,encoding='utf-8');r['control_core_sha256']=hashlib.sha256(body.encode()).hexdigest()
  body=phase.base.base.function(oldcore,'static int ActorIndependentNamedSet(');(d/'setanim_ActorIndependentNamedSet.inc').write_text(body,encoding='utf-8');r['control_set_sha256']=hashlib.sha256(body.encode()).hexdigest()
 if a.control_ref:
  f=d/'phase_look.inc';text=f.read_text();signature='static int ActorLookApply(';before=phase.base.base.function(text,signature);body=phase.base.base.function(baseline,signature);assert text.count(before)==1;f.write_text(text.replace(before,body,1),encoding='utf-8');r['control_apply_sha256']=hashlib.sha256(body.encode()).hexdigest()
 observer_file=d/'setanim_ActorGenericMutate.inc';original_mutator=observer_file.read_text()
 observer_anchor='if(ActorGenericNamedActive(stage)&&!ActorIndependentIdleLook(stage,q)){'
 assert original_mutator.count(observer_anchor)==1
 observed_mutator=original_mutator.replace(observer_anchor,observer_anchor+'++familyNamedBranch;',1)
 assert observed_mutator.replace(observer_anchor+'++familyNamedBranch;',observer_anchor,1)==original_mutator
 observer_file.write_text(observed_mutator,encoding='utf-8');r['named_guard_observer']=dict(original_sha256=hashlib.sha256(original_mutator.encode()).hexdigest(),observed_sha256=hashlib.sha256(observed_mutator.encode()).hexdigest(),reverse_exact=True,semantics='Counter only at the actual named-active branch; no branch/callback/state decision changed.')
 original_fixture=Path(__file__).parent.parent/'iteration-0183/scripted_phase_test.c'
 fixture_text=original_fixture.read_text();assert fixture_text.count('int main(void){')==1
 (d/'family_scripted_base.inc').write_text(fixture_text.replace('int main(void){','int HistoricalScriptedPhaseMain(void){',1),encoding='utf-8')
 command[command.index(str(ROOT/'tools/tests/actor_look_phase_test.c'))]=str(Path(__file__).with_name('look_typed_nodes_test.c'));command.insert(1,'/DSCRIPTED_EXPECT_ACCEPT='+str(a.expect_accept));command.insert(1,'/DCOD1_TOWER_GREETING')
 command[command.index('/sourceDependencies')+1]=str(d/'scripted-dependencies.json')
 f=d/'phase_fixture.inc';text=f.read_text();replacements=[]
 def replace(old,new):
  global text
  assert text.count(old)==1,old[:80]
  replacements.append([old,new]);text=text.replace(old,new)
 fun=phase.base.base.function
 for name in ['ActorPhaseCommandBegin','ActorPhaseCommandCurrent']:
  body=fun(text,'static int '+name+'(');replace(body,body[:body.index('{')].rstrip()+';')
 resources=(phase.HOST/'g_cod1_actor_scripted_resources.inc').read_text();scripted=(phase.HOST/'g_cod1_actor_scripted_frame.inc').read_text()
 replace(fun(text,'static int ActorScriptedIndex('),fun(resources,'static int ActorScriptedIndex('))
 replace(fun(text,'static int ActorOrdinaryClockOwner('),'static int ActorOrdinaryClockOwner(const C1GARecord*r){(void)r;return 0;}')
 # The new user trace proves the Generic named branch was reached. The older
 # fixture classifies every supplied metadata leaf as locomotion in two modes;
 # that authored service is outside this selected Generic-domain component.
 replace(fun(text,'static int ActorLocomotionTarget('),'static int ActorLocomotionTarget(unsigned n){(void)n;return 0;}')
 support='#include "'+str(ROOT/'src/qcommon/cod1_actor_flagged_knob14.h').replace('\\','/')+'"\n'+'''typedef struct {uint64_t epoch,revision,busy;c1asb14Bank_t bank;} C1ScriptedResources;
static C1ScriptedResources cod1ScriptedResources;
static struct {uint64_t revision;c1anm14Metadata_t metadata;} cod1JumperResources;
static int ActorGenericBinding(const GscAnimationLengthRequest*,uint64_t);
static int ActorLocomotionMutate(C1GARecord*,const GscActorAnimationRequest*);
static int MoodyStopped(const C1GARecord*r){(void)r;return 0;}
static int MoodyQueuedIdle(const C1GARecord*r){(void)r;return 0;}
'''
 replace(fun(text,'static int ActorScriptedMutate('),support+fun(resources,'static int ActorScriptedReady(')+'\n'+fun(scripted,'static int ActorScriptedMutate('))
 f.write_text(text,encoding='utf-8');r['fixture_edits']=replacements
 core=(phase.HOST/'g_cod1_actor_generic_host.inc').read_text();(d/'phase_command_actual.inc').write_text(fun(core,'static int ActorGenericReadOwnerCurrent(')+'\n'+(phase.HOST/'g_cod1_actor_phase_command.inc').read_text(),encoding='utf-8')
 base=(ROOT/'tools/tests/actor_phase_command_test.c').read_text()
 base=base.replace('static struct {uint64_t revision;} cod1FaceResources,cod1ScriptedResources,cod1JumperResources;','static struct {uint64_t revision;} cod1FaceResources;')
 base=base.replace('int main(void){','int ScriptedUnusedPhaseMain(void){')
 (d/'scripted_phase_base.inc').write_text(base,encoding='utf-8')
 (d/'scripted_invoke_actual.inc').write_text(fun(scripted,'static int ActorScriptedInvoke('),encoding='utf-8')
 r['actual_sources']=[phase.pin(phase.HOST/x)for x in ['g_cod1_actor_scripted_frame.inc','g_cod1_actor_scripted_resources.inc','g_cod1_actor_generic_host.inc','g_cod1_actor_phase_command.h']]
 base_text=(Path(__file__).parent.parent/'iteration-0290/look_family_test.c').read_text();assert base_text.count('int main(void){')==1
 (d/'look_state_base.inc').write_text(base_text.replace('int main(void){','int HistoricalLookFamilyMain(void){',1),encoding='utf-8')
 text=(Path(__file__).parent.parent/'iteration-0291/look_state_sequence_test.c').read_text();assert text.count('int main(void){')==1
 (d/'nodes_state_base.inc').write_text(text.replace('int main(void){','int HistoricalStateSequenceMain(void){',1),encoding='utf-8')
 text=(Path(__file__).parent.parent/'iteration-0293/look_nodes_command_test.c').read_text();assert text.count('int main(void){')==1
 (d/'typed_nodes_base.inc').write_text(text.replace('int main(void){','int HistoricalNodesMain(void){',1),encoding='utf-8')
 r['command']=command
 step=measure(command,d,'compile',windows_api());r['steps'].append(step);assert not step['exit_code']
 if a.asan:shutil.copyfile(Path(shutil.which('cl.exe')).parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
 with prepare_assets(a.main,d,r)as inputs:
  with zipfile.ZipFile(a.main/'pak0.pk3')as z:pass
  found=[]
  # Names come from the production catalog, not a second hand-maintained list.
  header=(ROOT/'src/qcommon/cod1_actor_scripted_bank14.h').read_text()
  names=re.findall(r'"([^"]+)"',header[header.index('static const char*const c1asb14Names[]='):header.index('static const char*C1ASB14_Name')])
  for archive in sorted(a.main.glob('pak*.pk3')):
   with zipfile.ZipFile(archive)as z:
    members={n.lower():n for n in z.namelist()}
    for name in names:
     key=('xanim/'+name).lower()
     if key in members:
      payload=z.read(members[key]);(inputs/('scripted-'+name+'.clip')).write_bytes(payload);found.append(dict(name=name,archive=archive.name,member=members[key],sha256=hashlib.sha256(payload).hexdigest()))
  assert len(found)==60;r['original_clips']=found
  step=measure([str(d/'phase.exe')],d,'run',windows_api(),cwd=inputs);r['steps'].append(step)
 assert not step['exit_code']and not Path(step['stderr']).read_bytes()
 r['output']=Path(step['stdout']).read_text();assert 'LOOK_TYPED_NODES_RESULT'in r['output'];r['status']='passed';r['generated']=[phase.pin(q)for q in sorted(d.glob('*.inc'))];print(r['output'].splitlines()[-1])
finally:(d/'report.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
