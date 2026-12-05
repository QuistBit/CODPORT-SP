"""E0089 bounded protocol/model-gate diagnosis in an MSVC x86 prompt."""
import argparse,json,os,shutil,sys,re,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5];sys.path.insert(0,str(ROOT/'tools/tests'))
import run_gsc_declaration_namespace_test as base
import run_weapon_registry_cost_test as fragments
w=base.w
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args();d=a.build_dir.resolve()
 if os.name!='nt' or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86':p.error('Initialized Windows/MSVC x86 required')
 if not d.is_relative_to(ROOT/'build/native-game-runtime') or (d.exists() and any(d.iterdir())):p.error('Fresh private build directory required')
 cc=Path(shutil.which('cl'));ld=Path(shutil.which('link'));ref=base.load(w.REFERENCE);w.require(w.sha(cc)==ref['compiler']['sha256'] and w.sha(ld)==ref['linker']['sha256'],'Accepted exact toolchain')
 lib=next(Path(q)/'kernel32.lib' for q in os.environ['LIB'].split(';') if (Path(q)/'kernel32.lib').is_file());d.mkdir(parents=True,exist_ok=True);(d/'dependencies').mkdir()
 source=ROOT/'src/game/gsc_host/g_cod1_entity_host.c';s=source.read_text();i,j=fragments.function_span(s,'EntitySetModel');body=s[i:j].encode();marker=ROOT/'src/game/bg_cod1_script_entity.h';value=re.search(r'^#define COD1_SCRIPT_MODEL_NET_MARKER\s+(\d+)',marker.read_text(),re.M).group(1)
 shared=ROOT/'src/game/q_shared.h';models=re.search(r'^#define\s+MAX_MODELS\s+(\d+)',shared.read_text(),re.M).group(1)
 (d/'entity_setmodel_production.inc').write_bytes(('#define COD1_SCRIPT_MODEL_NET_MARKER '+value+'\n#define MAX_MODELS '+models+'\n').encode()+body+b'\n')
 factory,origin=base.factory(False);old=b'GscEntityHost entities={t,lookup,record,validate};';w.require(factory.count(old)==1,'Exact actual factory host shape');factory=factory.replace(old,b'GscEntityHost entities={t,lookup,record,SpawnValidate};');(d/'gsc_declaration_namespace_factory.inc').write_bytes(factory);(d/'gsc_declaration_namespace_build.h').write_text('#define NS_BUILD_ID "E0089"\n#define NS_CONFIGURATION "'+('asan' if a.asan else 'plain')+'"\n#define NS_AVAILABLE 1\n')
 base.SOURCE=Path(__file__).with_name('spawn_factory_boundary_probe.c');base.EXE='spawn-factory-boundary.exe';commands,link=base.commands(d,str(cc),str(ld),str(lib),a.asan,False)
 report={'status':'running','source_HEAD':w.git_output('rev-parse','HEAD'),'production_src_tree':w.actual_src_tree(),'compiler':w.pin(cc),'linker':w.pin(ld),'probe':w.pin(base.SOURCE),'runner':w.pin(__file__),'factory':origin,'extracted_setmodel':{'source':w.pin(source),'body_sha256':hashlib.sha256(body).hexdigest(),'marker':w.pin(marker),'shared':w.pin(shared)},'commands':commands+[link],'steps':[],'genuine_GAME':False}
 try:
  if a.asan:shutil.copy2(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
  for k,command in enumerate(commands+[link,[str(d/base.EXE)]]):
   step=w.measure(command,d,'step-'+str(k),w.windows_api(),180);report['steps'].append(step);w.require(step['exit_code']==0 and not step['timed_out'],'Actual native compile/link/run')
  out=Path(report['steps'][-1]['stdout']).read_text();w.require(len(out.strip().splitlines())==29 and out.strip().endswith('FACTORY_RESULT cases=28 model_cases=4 passed genuine_GAME=0'),'Exact finite result');w.require(not Path(report['steps'][-1]['stderr']).read_bytes(),'No unexpected output/ASan')
  report['dependencies']=base.capture(d,False);w.require(w.actual_src_tree()==report['production_src_tree'],'Production source unchanged');report.update(status='passed',protocol_cases=28,model_cases=4,output=out,binary=w.pin(d/base.EXE));print(out,end='')
 except BaseException:report['status']='failed';raise
 finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
