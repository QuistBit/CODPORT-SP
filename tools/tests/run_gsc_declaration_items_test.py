"""Bounded real VM/Session independent item admission and ownership."""
import argparse,json,os,shutil
from pathlib import Path
import run_gsc_declaration_namespace_test as base
w=base.w
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args();d=a.build_dir.resolve()
 if os.name!='nt' or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86' or not shutil.which('cl'):p.error('Initialized Windows/MSVC x86 required')
 if not d.is_relative_to(base.ROOT/'build/native-game-runtime') or (d.exists() and any(d.iterdir())):p.error('Fresh private build directory required')
 d.mkdir(parents=True,exist_ok=True);(d/'dependencies').mkdir();base.SOURCE=base.ROOT/'tools/tests/gsc_declaration_items_test.c';base.EXE='gsc-declaration-items.exe'
 cc=Path(shutil.which('cl'));ld=Path(shutil.which('link'));ref=base.load(w.REFERENCE);w.require(w.sha(cc)==ref['compiler']['sha256'] and w.sha(ld)==ref['linker']['sha256'],'Accepted exact toolchain')
 lib=next(Path(q)/'kernel32.lib' for q in os.environ['LIB'].split(';') if (Path(q)/'kernel32.lib').is_file());commands,link=base.commands(d,str(cc),str(ld),str(lib),a.asan,False)
 factory,origin=base.factory(False);old=b'GscEntityHost entities={t,lookup,record,validate};';w.require(factory.count(old)==1,'Actual factory host shape');factory=factory.replace(old,b'GscEntityHost entities={t,lookup,record,ItemValidate,ItemSpawn,ItemFlagSpawn};')
 (d/'gsc_declaration_namespace_factory.inc').write_bytes(factory);(d/'gsc_declaration_namespace_build.h').write_text('#define NS_BUILD_ID "E0086-items"\n#define NS_CONFIGURATION "'+('asan' if a.asan else 'plain')+'"\n#define NS_AVAILABLE 1\n')
 report={'status':'running','source_HEAD':w.git_output('rev-parse','HEAD'),'production_src_tree':w.actual_src_tree(),'factory':origin,'compiler':w.pin(cc),'linker':w.pin(ld),'test':w.pin(base.SOURCE),'runner':w.pin(__file__),'commands':commands+[link],'steps':[],'genuine_GAME':False}
 try:
  if a.asan:shutil.copy2(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
  for i,command in enumerate(commands+[link,[str(d/base.EXE)]]):
   step=w.measure(command,d,'step-'+str(i),w.windows_api(),180);report['steps'].append(step);w.require(step['exit_code']==0 and not step['timed_out'],'Actual native build/run')
  report['dependencies']=base.capture(d,False);out=Path(report['steps'][-1]['stdout']).read_text();w.require(out.strip().endswith('ITEM_RESULT cases=56 passed genuine_GAME=0') and len(out.strip().splitlines())==57,'Finite backend/case markers');w.require(not Path(report['steps'][-1]['stderr']).read_bytes(),'No unexpected output/ASan')
  w.require(w.actual_src_tree()==report['production_src_tree'],'No source mutation during tests');report.update(status='passed',cases=56,output=out,binary=w.pin(d/base.EXE));print(out,end='')
 except BaseException:
  report['status']='failed';raise
 finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
