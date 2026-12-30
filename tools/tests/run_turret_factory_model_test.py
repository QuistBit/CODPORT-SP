"""Bounded real GAME factory-model transition and setmodel entry regression."""
import argparse,hashlib,json,os,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/tests'))
import run_gsc_float32_randomfloat_test as w
import run_weapon_registry_cost_test as fragments

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args();d=a.build_dir.resolve()
 if os.name!='nt' or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86':p.error('Initialized Windows/MSVC x86 required')
 if not d.is_relative_to(ROOT/'build/native-game-runtime') or (d.exists() and any(d.iterdir())):p.error('Fresh private build directory required')
 cc=Path(shutil.which('cl'));ld=Path(shutil.which('link'));ref=json.loads(w.REFERENCE.read_text());w.require(w.sha(cc)==ref['compiler']['sha256'] and w.sha(ld)==ref['linker']['sha256'],'Exact accepted toolchain')
 d.mkdir(parents=True,exist_ok=True);(d/'dependencies').mkdir();pins=[]
 factory=ROOT/'src/game/gsc_host/g_cod1_turret_factory.inc';raw=factory.read_bytes();s=raw.decode();prefix=s[:s.index('static int GscTurretFactoryDestroy(')].encode();(d/'factory_prefix_production.inc').write_bytes(prefix);pins.append({'source':w.pin(factory),'prefix_sha256':hashlib.sha256(prefix).hexdigest()})
 frame=[]
 for name in ('GscTurretFactoryFrameFence','GscTurretFactoryFrames'):
  i,j=fragments.function_span(s,name);part=s[i:j].encode();frame.append(part);pins.append({'function':name,'body_sha256':hashlib.sha256(part).hexdigest()})
 (d/'factory_frames_production.inc').write_bytes(b'\n'.join(frame)+b'\n')
 item=ROOT/'src/game/gsc_host/g_cod1_item_precache_host.inc';s=item.read_text();i=s.index('typedef struct {');j=s.index('} GscTestItemScene;',i)+len('} GscTestItemScene;');(d/'item_scene_production.inc').write_text('#include "bg_cod1_item_precache.h"\n'+s[i:j]+'\n');pins.append(w.pin(item))
 setter=ROOT/'src/game/gsc_host/g_cod1_entity_host.c';s=setter.read_text();i,j=fragments.function_span(s,'EntitySetModel');body=s[i:j].encode();(d/'entity_setmodel_production.inc').write_bytes(body+b'\n');pins.append({'source':w.pin(setter),'body_sha256':hashlib.sha256(body).hexdigest()})
 source=Path(__file__).with_name('turret_factory_model_test.c');lib=next(Path(q)/'kernel32.lib' for q in os.environ['LIB'].split(';') if (Path(q)/'kernel32.lib').is_file())
 flags=['/nologo','/c','/O2','/Ob1','/Oy-','/MD','/GS','/Gy','/W3','/fp:precise','/TC','/std:c11','/arch:SSE2','/DWIN32','/DNDEBUG','/D_CRT_SECURE_NO_WARNINGS','/I'+str(ROOT/'src/game'),'/I'+str(ROOT/'src/game/gsc_host'),'/I'+str(d)]
 flags+=['/fsanitize=address','/Zi']if a.asan else['/GL']
 compile=[str(cc),*flags,str(source),'/Fo:'+str(d/'model.obj'),'/sourceDependencies',str(d/'dependencies')]
 link=[str(ld),'/NOLOGO','/MACHINE:X86','/SUBSYSTEM:CONSOLE','/DYNAMICBASE:NO','/INCREMENTAL:NO',str(d/'model.obj'),str(lib),'/OUT:'+str(d/'model.exe'),'/OPT:REF']+(['/DEBUG']if a.asan else['/LTCG'])
 report={'status':'running','source_HEAD':w.git_output('rev-parse','HEAD'),'production_src_tree':w.actual_src_tree(),'source':w.pin(source),'runner':w.pin(__file__),'compiler':w.pin(cc),'linker':w.pin(ld),'extracted':pins,'commands':[compile,link],'steps':[],'genuine_GAME':False,'topology_pose':False}
 try:
  if a.asan:shutil.copy2(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
  for k,cmd in enumerate([compile,link,[str(d/'model.exe')]]):
   step=w.measure(cmd,d,'step-'+str(k),w.windows_api(),180);report['steps'].append(step);w.require(step['exit_code']==0 and not step['timed_out'],'Actual native compile/link/run')
  out=Path(report['steps'][-1]['stdout']).read_text();w.require(out.strip()=='TURRET_MODEL_RESULT cases=91 passed genuine_GAME=0 topology_pose=0','Exact finite outcome');w.require(not Path(report['steps'][-1]['stderr']).read_bytes(),'No unexpected output/ASan')
  report['dependencies']=[{'record':w.pin(q),'data':json.loads(q.read_text(encoding='utf-8-sig'))} for q in (d/'dependencies').glob('*.json')];w.require(len(report['dependencies'])==1,'One actual dependency record')
  report['inputs']=[w.pin(q) for q in report['dependencies'][0]['data']['Data']['Includes']];w.require(w.actual_src_tree()==report['production_src_tree'],'Production source unchanged during run');report.update(status='passed',cases=91,binary=w.pin(d/'model.exe'),output=out);print(out,end='')
 finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
