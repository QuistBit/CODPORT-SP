"""Compile/test the separate proposed ENGINE/GAME DObj first-factory path."""
import argparse,hashlib,json,os,shutil,sys,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5];sys.path.insert(0,str(ROOT/'tools/tests'))
import run_gsc_float32_randomfloat_test as w
import run_weapon_registry_cost_test as fragments
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args();d=a.build_dir.resolve();o=a.proposal_root.resolve();e=Path(__file__).parent;manifest=json.loads((e/'proposal-inputs.json').read_text())
 if os.name!='nt' or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86':p.error('Initialized Windows/MSVC x86 required')
 if not d.is_relative_to(ROOT/'build/native-game-runtime')or(d.exists()and any(d.iterdir())):p.error('Fresh private build directory required')
 for row in manifest['files']:
  actual=(o/row['path']).read_bytes();normalized=hashlib.sha256(actual.replace(b'\r\n',b'\n')).hexdigest()
  w.require(w.sha(o/row['path'])==row['proposal_sha256']or normalized==row.get('proposal_normalized_sha256'),'Exact proposal source modulo recorded CRLF/LF normalization')
 cc=Path(shutil.which('cl'));ld=Path(shutil.which('link'));ref=json.loads(w.REFERENCE.read_text());w.require(w.sha(cc)==ref['compiler']['sha256']and w.sha(ld)==ref['linker']['sha256'],'Exact accepted tools')
 d.mkdir(parents=True,exist_ok=True);(d/'dependencies').mkdir();pins=[]
 factory=o/'src/game/gsc_host/g_cod1_turret_factory.inc';s=factory.read_text();prefix=s[:s.index('static int GscTurretFactoryDestroy(')].encode();(d/'factory_prefix_production.inc').write_bytes(prefix);pins.append({'source':w.pin(factory),'prefix_sha256':hashlib.sha256(prefix).hexdigest()})
 maptext=(o/'src/game/gsc_host/g_cod1_map_items.inc').read_text();i=maptext.index('static struct {');j=maptext.index('\n',i);body=fragments.function_span(maptext,'GscMapItemOwner');(d/'map_owner_production.inc').write_text(maptext[i:j]+'\n'+maptext[body[0]:body[1]]+'\n')
 body=fragments.function_span(maptext,'GscMapItemStorageProtected');(d/'map_storage_production.inc').write_text(maptext[body[0]:body[1]]+'\n')
 i=maptext.index('/* Initial registration belongs');j=maptext.index('static int GscMapItemStorageProtected(',i);k=maptext.index('static int GscModelRegistrationIdentity(');actual_scope=maptext[i:j]+maptext[k:maptext.index('/* The immutable ready CAR registry')];w.require(actual_scope==(ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0106/model-registration-scope.inc').read_text(),'Exact actual-source scope');(d/'scope_production.inc').write_text(actual_scope);pins.append({'source':w.pin(o/'src/game/gsc_host/g_cod1_map_items.inc'),'scope_sha256':hashlib.sha256(actual_scope.encode()).hexdigest()})
 for target,source,names in [('factory_frames_production.inc',factory,['GscTurretFactoryFrameFence','GscTurretFactoryFrames']),('engine_factory_proposal.inc',o/'src/server/sv_cod1_dobj.inc',['CD_FactoryBody','CD_FactoryEligible','CD_TransactionValid']),('model_find_production.inc',o/'src/game/g_cod1_mapspawn.h',['G_Cod1ScriptModelFind']),('entity_setmodel_production.inc',o/'src/game/gsc_host/g_cod1_entity_host.c',['EntitySetModel'])]:
  text=source.read_text();parts=[]
  for name in names:
   i,j=fragments.function_span(text,name);part=text[i:j].encode();parts.append(part);pins.append({'source':w.pin(source),'function':name,'body_sha256':hashlib.sha256(part).hexdigest()})
  (d/target).write_bytes(b'\n'.join(parts)+b'\n')
 item=o/'src/game/gsc_host/g_cod1_item_precache_host.inc';s=item.read_text();i=s.index('typedef struct {');j=s.index('} GscTestItemScene;',i)+len('} GscTestItemScene;');(d/'item_scene_production.inc').write_text('#include "bg_cod1_item_precache.h"\n'+s[i:j]+'\n')
 original=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0101/factory_model_registration_test.c';fixture=original.read_text();needle='static int gscTestItemInitialization,gscTestStopRequested,gscTestCompleted;';w.require(fixture.count(needle)==1,'Exact fixture declaration hook');fixture=fixture.replace(needle,needle+'\n#include "g_cod1_item_registration_owner.inc"');source=d/'factory_model_regression.c';source.write_text(fixture);lib=next(Path(q)/'kernel32.lib'for q in os.environ['LIB'].split(';')if(Path(q)/'kernel32.lib').is_file());flags=['/nologo','/c','/O2','/Ob1','/Oy-','/MD','/GS','/Gy','/W3','/fp:precise','/TC','/std:c11','/arch:SSE2','/DWIN32','/DCOD1_GSC_R216_GAMEPLAY_WIP=1','/DNDEBUG','/D_CRT_SECURE_NO_WARNINGS','/I'+str(o/'src/game'),'/I'+str(o/'src/game/gsc_host'),'/I'+str(d)];flags+=['/fsanitize=address','/Zi']if a.asan else['/GL']
 compile=[str(cc),*flags,str(source),'/Fo:'+str(d/'proposal.obj'),'/sourceDependencies',str(d/'dependencies')];link=[str(ld),'/NOLOGO','/MACHINE:X86','/SUBSYSTEM:CONSOLE','/DYNAMICBASE:NO','/INCREMENTAL:NO',str(d/'proposal.obj'),str(lib),'/OUT:'+str(d/'proposal.exe'),'/OPT:REF']+(['/DEBUG']if a.asan else['/LTCG'])
 report={'status':'running','base_HEAD':w.git_output('rev-parse','HEAD'),'base_src_tree':w.actual_src_tree(),'proposal':manifest,'compiler':w.pin(cc),'linker':w.pin(ld),'source':w.pin(source),'runner':w.pin(__file__),'extracted':pins,'commands':[compile,link],'steps':[],'production_applied':False,'genuine_GAME':False,'actual_current_pose':False}
 try:
  if a.asan:shutil.copy2(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
  for k,cmd in enumerate([compile,link,[str(d/'proposal.exe')]]):
   step=w.measure(cmd,d,'step-'+str(k),w.windows_api(),180);report['steps'].append(step);w.require(step['exit_code']==0 and not step['timed_out'],'Actual native compile/link/run')
  out=Path(report['steps'][-1]['stdout']).read_text();m=re.fullmatch(r'FACTORY_MODEL_LIFECYCLE_RESULT cases=(\d+) passed genuine_GAME=0 current_pose=0 native_prefix=1\s*',out);w.require(m and int(m[1])==195,'Exact finite result');w.require(not Path(report['steps'][-1]['stderr']).read_bytes(),'No unexpected output/ASan')
  deps=[json.loads(q.read_text(encoding='utf-8-sig'))for q in(d/'dependencies').glob('*.json')];w.require(len(deps)==1,'Actual dependency record');report['dependencies']=deps;report['inputs']=[w.pin(q)for q in deps[0]['Data']['Includes']];w.require(w.actual_src_tree()==report['base_src_tree'],'Production branch unchanged');report.update(status='passed',cases=195,binary=w.pin(d/'proposal.exe'),output=out);print(out,end='')
 finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
