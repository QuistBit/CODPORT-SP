"""E0085 bounded link diagnosis; run in an initialized MSVC x86 prompt."""
import argparse,json,os,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT/'tools/tests'))
import run_gsc_declaration_namespace_test as base
w=base.w

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--build-dir',type=Path,required=True)
 a=p.parse_args();d=a.build_dir.resolve()
 if os.name!='nt' or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86':
  p.error('Initialized Windows/MSVC x86 required')
 if not d.is_relative_to(ROOT/'build/native-game-runtime') or (d.exists() and any(d.iterdir())):
  p.error('Fresh private build directory required')
 cc=Path(shutil.which('cl'));ld=Path(shutil.which('link'));ref=base.load(w.REFERENCE)
 w.require(w.sha(cc)==ref['compiler']['sha256'] and w.sha(ld)==ref['linker']['sha256'],'Accepted exact toolchain')
 lib=next(Path(q)/'kernel32.lib' for q in os.environ['LIB'].split(';') if (Path(q)/'kernel32.lib').is_file())
 d.mkdir(parents=True,exist_ok=True);(d/'dependencies').mkdir()
 base.SOURCE=Path(__file__).with_name('spawn_admission_probe.c');base.EXE='spawn-admission.exe'
 commands,link=base.commands(d,str(cc),str(ld),str(lib),False,False)
 report={'status':'running','source_HEAD':w.git_output('rev-parse','HEAD'),'production_src_tree':w.actual_src_tree(),
         'scope':'authored link-only diagnosis; no production modification, host execution or gameplay',
         'compiler':w.pin(cc),'linker':w.pin(ld),'probe':w.pin(base.SOURCE),'runner':w.pin(__file__),
         'commands':commands+[link],'steps':[]}
 try:
  for i,command in enumerate(commands+[link,[str(d/base.EXE)]]):
   step=w.measure(command,d,'step-'+str(i),w.windows_api(),180);report['steps'].append(step)
   w.require(step['exit_code']==0 and not step['timed_out'],'Owned compiler/linker/diagnostic completion')
  report['dependencies']=base.capture(d,False)
  out=Path(report['steps'][-1]['stdout']).read_text()
  w.require(out.strip().endswith('SPAWN_RESULT cases=11 passed link_only=1') and len(out.strip().splitlines())==12,'Exact finite markers')
  w.require(not Path(report['steps'][-1]['stderr']).read_bytes(),'No unexpected diagnostic output')
  w.require(w.actual_src_tree()==report['production_src_tree'],'Production source unchanged during diagnosis')
  report.update(status='passed',cases=11,output=out,binary=w.pin(d/base.EXE));print(out,end='')
 finally:
  (d/'report.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':main()
