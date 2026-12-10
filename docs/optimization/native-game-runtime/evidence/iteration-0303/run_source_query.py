"""Extend E0304 with real Scripted resources and SourcePose head sampling."""
from pathlib import Path
import sys,importlib.util,json,hashlib,re,zipfile
from contextlib import contextmanager
ROOT=Path(__file__).resolve().parents[5]
spec=importlib.util.spec_from_file_location('e0304_query',Path(__file__).parents[1]/'iteration-0302/run_query_provider.py');prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
original_build=prior.cache.build;original_assets=prior.prepare_assets
from native_game_setanim_assets import archive_receipt,PIN
sha=lambda b:hashlib.sha256(b).hexdigest()

def build(d,*args,**kwargs):
 command,exe,proof=original_build(d,*args,**kwargs);host=ROOT/'src/game/gsc_host';fn=prior.cache.abi.function;records=[]
 def body(file,signature):
  b=fn((host/file).read_text(),signature);records.append(dict(source='src/game/gsc_host/'+file,signature=signature,normalized_sha256=sha(b.encode())));return b
 def replace_file(file,signature,replacement):
  p=d/file;t=p.read_text();old=fn(t,signature);assert t.count(old)==1;p.write_text(t.replace(old,'\n'+replacement+'\n'),encoding='utf-8')
 loco=(host/'g_cod1_actor_locomotion_resources.inc').read_text();start=loco.index('static const struct {unsigned ordinal;const char*name;} cod1RestLeaves[]');end=loco.index('/* ActorGenericReset retires',start);segment=loco[start:end]
 # Ordinary controller selection is an unselected refusing fixture boundary;
 # the real loaded run subtree proves LocomotionActive and reachable source.
 actual=body('g_cod1_actor_locomotion_resources.inc','static int ActorLocomotionActive(')+'\n'+segment
 (d/'source_loco_actual.inc').write_text(actual,encoding='utf-8')
 for name in ['ActorRestActive','ActorTraverseActive','ActorMovementActive','ActorProneTreeActive','ActorAimActive','ActorAimFaceActive','ActorGeneralClockActiveView','ActorGeneralClockActive']:
  body('g_cod1_actor_locomotion_resources.inc','static int '+name+'(')
 replace_file('eye_face_setanim.inc','static int ActorLocomotionReady(',body('g_cod1_actor_locomotion_resources.inc','static int ActorLocomotionReady('))
 for name in ['ActorAimTarget','ActorAimFaceLeaf']:
  replace_file('eye_face_setanim.inc','static int '+name+'(','static int '+name+'(unsigned);')
 replace_file('eye_face_setanim.inc','static int ActorGeneralClockActiveView(','')
 replace_file('eye_face_setanim.inc','static int ActorGeneralClockActive(','#include "source_loco_actual.inc"')
 replace_file('eye_face_setanim.inc','static const c1ar14Root_t *ActorLocomotionRoot(',body('g_cod1_actor_locomotion_resources.inc','static const c1ar14Root_t*ActorLocomotionRoot(')+'\n'+body('g_cod1_actor_locomotion_resources.inc','static const c1ab14Clip_t*ActorLocomotionBody('))
 fixture=d/'eye_head_face_fixture.inc';t=fixture.read_text();anchor='static struct {uint64_t revision;} cod1ScriptedResources,cod1JumperResources;';assert t.count(anchor)==1
 resources=(host/'g_cod1_actor_scripted_resources.inc').read_text();a=resources.index('typedef struct {');b=resources.index('#include "g_cod1_actor_jumper_resources.inc"',a)
 t=t.replace(anchor,resources[a:b]+'\nstatic struct {uint64_t revision;} cod1JumperResources;');fixture.write_text(t,encoding='utf-8')
 t=fixture.read_text();anchor='CHECK(SAInvoke(i,saTargets[2],.5f));';assert t.count(anchor)==1
 # EFWorld only supplies model/actor input records here. Its unrelated Look
 # SET relied on the old always-true general classifier. The source fixture
 # constructs its own numeric input using the actual Clear/SetAnim kernels.
 fixture.write_text(t.replace(anchor,''),encoding='utf-8')
 replace_file('eye_head_face_fixture.inc','static int ActorScriptedReady(',body('g_cod1_actor_scripted_resources.inc','static int ActorScriptedReady('))
 pose='#include "cod1_xanim_pose.h"\n#include "cod1_actor_prone_pose_apply14.h"\n#include "cod1_actor_prone_controller14.h"\n'+body('g_cod1_actor_source_pose.inc','static int ActorSourcePoseCollect(')+'\n'+body('g_cod1_actor_source_pose.inc','static int ActorSourcePoseSelection(')
 (d/'source_pose_actual.inc').write_text(pose,encoding='utf-8')
 replace_file('eye_head_face_fixture.inc','static int ActorSourcePoseSelection(','#include "source_pose_actual.inc"')
 for name in ['ActorSourceTagRevision','ActorSourceTagSample','ActorSourceTagChannels']:
  prefix='static uint64_t 'if name.endswith('Revision')else'static int '
  replace_file('eye_head_face_fixture.inc',prefix+name+'(',body('g_cod1_actor_source_tags.inc',prefix+name+'('))
 replace_file('eye_head_face_fixture.inc','static int ActorPronePosePacket(',body('g_cod1_actor_prone_pose.inc','static int ActorPronePosePacket('))
 command[1:1]=['/DCOD1_TOWER_GREETING','/I'+str(ROOT/'src/qcommon')]
 (d/'source-extra.json').write_bytes((json.dumps(dict(functions=records,actual_loco_segment_sha256=sha(segment.encode()),actual_scripted_layout_sha256=sha(resources[a:b].encode()),boundaries=['OrdinaryClockOwner remains unselected fixture; no native bootstrap/INIT claim','Scripted readiness uses actual full60-bank Add/Ready plus loaded Face bank; resource initialization is controlled, full GAME loader not executed','ASB numeric sampler/MG/Jumper remain fail-fast leaves; no query success from them']),indent=2)+'\n').encode())
 return command,exe,proof

@contextmanager
def assets(main,d,report):
 with original_assets(main,d,report)as inputs:
  h=(ROOT/'src/qcommon/cod1_actor_scripted_bank14.h').read_text();start=h.index('c1asb14Names[');names=re.findall(r'"([^"]+)"',h[start:h.index('};',start)]);assert len(names)==60
  source=(ROOT/'src/qcommon/cod1_actor_source_pose_profile14.h').read_text();ordinals=list(map(int,re.search(r'c1asp14Source\[C1ASP14_RESOURCES\]=\{([^}]+)',source)[1].split(',')));sources=re.findall(r'"([^"]+)"',re.search(r'c1asp14Name\[.*?\]=\{(.*?)\};',source,re.S)[1]);run=sources[ordinals.index(166)]
  needed={'xanim/'+name.lower():f'scripted-{i}.clip'for i,name in enumerate(names)};assert len(needed)==60;needed['xanim/'+run.lower()]='source-166.clip';pins={x['name']:x for x in json.loads(PIN.read_text())['original_pk3']};receipts=[]
  for archive in sorted(main.glob('*.pk3'),reverse=True):
   if not needed:break
   with zipfile.ZipFile(archive)as z:
    matches=[n for n in z.namelist()if n.lower()in needed]
    if not matches:continue
    pin=archive_receipt(archive,pins)
    for n in matches:
     raw=z.read(n);local=needed.pop(n.lower());(inputs/local).write_bytes(raw);receipts.append(dict(path=n,local=local,bytes=len(raw),sha256=sha(raw),**pin))
  assert not needed and len(receipts)==61
  report['source_resource_inputs']=receipts
  yield inputs

prior.cache.build=build;prior.prepare_assets=assets;prior.__file__=__file__
if __name__=='__main__':prior.main()
