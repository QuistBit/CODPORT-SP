"""Actual native common GAME producer/owned cooldown publication; authored Session/ENGINE leaves."""
from pathlib import Path
import argparse,sys,os,json,shutil
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--asan',action='store_true');a=p.parse_args();P=a.proposal_root.resolve();d=a.build_dir.resolve();E=Path(__file__).parent
sys.path.insert(0,str(E.parent/'iteration-0143'));from run_factory_frame import prepare,w
d.mkdir(parents=True,exist_ok=False);(d/'dependencies').mkdir();pins=prepare(d,P)
import importlib.util,hashlib
from run_frame_pair import fragment
path=P/'src/game/g_utils.c';text=path.read_text();body=fragment(text,'void G_Cod1AddEvent(');helper=d/'entity_helpers.inc';helper.write_text(helper.read_text()+'\n'+body+'\n');pins.append(dict(source=w.pin(path),function='G_Cod1AddEvent',body_sha256=hashlib.sha256(body.encode()).hexdigest()))
shutil.copyfile(E.parent/'iteration-0143/entity_component_support.inc',d/'entity_component_support.inc')
(d/'factory_frame_test.c').write_text((E.parent/'iteration-0143/factory_frame_test.c').read_text());(d/'prior_entity.inc').write_text((E.parent/'iteration-0143/entity_frame_test.c').read_text().replace('int main(void){','static int PriorEntityMain(void){'))
prior=(E.parent/'iteration-0148/loop_projection_test.c').read_text().replace('int main(void){','static int RetainedLoopMain(void){')
old_expect='check(fixtureFatal==1&&!nativeEntityPublishes&&gscFactoryTurrets[0].record.soundMsec==50&&!gscFactoryTurrets[0].loopAlias,"cooldown event remains refused, never dropped or treated as mixer stop")'
new_expect='check(!fixtureFatal&&nativeEntityPublishes==1&&gscFactoryTurrets[0].record.soundMsec==0&&!gscFactoryTurrets[0].loopAlias&&nativeEntityLast.state.eventSequence==1&&nativeEntityLast.state.events[0]==0xac&&nativeEntityLast.state.eventParms[0]==14,"native cooldown publishes common alias-play event")'
assert prior.count(old_expect)==1;prior=prior.replace(old_expect,new_expect);(d/'loop_projection_adapted.inc').write_text(prior)

cc=Path(shutil.which('cl'));ld=Path(shutil.which('link'));ref=json.loads(w.REFERENCE.read_text());assert w.sha(cc)==ref['compiler']['sha256']and w.sha(ld)==ref['linker']['sha256']
lib=next(Path(q)/'kernel32.lib'for q in os.environ['LIB'].split(';')if(Path(q)/'kernel32.lib').is_file());source=E/'cooldown_publication_test.c'
flags=['/nologo','/c','/O2','/Ob1','/Oy-','/MD','/GS','/Gy','/W3','/fp:precise','/TC','/std:c11','/arch:SSE2','/DWIN32','/DCOD1_GSC_TEST_WIP=1','/DCOD1_GSC_R216_GAMEPLAY_WIP=1','/DNDEBUG','/D_CRT_SECURE_NO_WARNINGS','/I'+str(P/'src/game'),'/I'+str(P/'src/game/gsc_host'),'/I'+str(d)]+(['/fsanitize=address','/Zi']if a.asan else['/GL'])
if a.asan:shutil.copy2(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
cmds=[[str(cc),*flags,str(source),'/Fo:'+str(d/'test.obj'),'/sourceDependencies',str(d/'dependencies')],[str(ld),'/NOLOGO','/MACHINE:X86','/SUBSYSTEM:CONSOLE','/DYNAMICBASE:NO','/INCREMENTAL:NO',str(d/'test.obj'),str(lib),'/OUT:'+str(d/'test.exe'),'/OPT:REF',*(['/DEBUG']if a.asan else['/LTCG'])],[str(d/'test.exe'),'factory'],[str(d/'test.exe')]]
r=dict(status='running',asan=a.asan,source=w.pin(source),runner=w.pin(__file__),actual_functions=pins,steps=[])
try:
 for i,cmd in enumerate(cmds):
  step=w.measure(cmd,d,'step-'+str(i),w.windows_api(),150);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']
 r['factory_result']=Path(r['steps'][-2]['stdout']).read_text();assert 'FACTORY_OWNER_RESULT cases=162 passed'in r['factory_result'];assert not Path(r['steps'][-2]['stderr']).read_bytes();r['result']=Path(r['steps'][-1]['stdout']).read_text();assert 'COOLDOWN_RESULT producer_cases=96 groups=19 factory=162 entity=85 loop=16 passed'in r['result'];assert not Path(r['steps'][-1]['stderr']).read_bytes();assert 'C4013'not in Path(r['steps'][0]['stdout']).read_text(errors='replace');r['status']='passed';print(r['result'])
finally:(d/'report.json').write_text(json.dumps(r,indent=2)+'\n')
