"""Actual GAME declaration adapter + whole GSC TUs; bounded VFS/owner fixtures."""
import argparse,hashlib,json,os,shutil,subprocess
from pathlib import Path
import run_gsc_required_declarations_test as base

ROOT=base.ROOT
SOURCE=ROOT/'tools/tests/gsc_game_declaration_provider_test.c'
EXE='gsc-game-declaration-provider.exe'
need,pin,save,w=base.need,base.pin,base.save,base.w

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args();d=a.build_dir.resolve()
 if os.name!='nt'or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl'):p.error('Initialized Windows/MSVC x86 required')
 if not d.is_relative_to(ROOT/'build/native-game-runtime')or(d.exists()and(not d.is_dir()or any(d.iterdir()))):p.error('Fresh private build directory required')
 branch=w.git_output('branch','--show-current')
 need(branch in ('optimization/native-game-runtime','experimental/actor-runtime-architecture') and subprocess.run(['git','merge-base','--is-ancestor','73d0489075d7622ea54ffac69713749b059cec13','HEAD'],cwd=ROOT,capture_output=True).returncode==0,'Own branch/accepted parent ancestry')
 d.mkdir(parents=True,exist_ok=True);report=dict(schema=1,status='running',steps=[],GAME_authority=False,VFS_fixture=True)
 try:
  compiler=str(Path(shutil.which('cl')).resolve());linker=str(Path(shutil.which('link')).resolve());ref=base.load(w.REFERENCE)
  need(w.sha(compiler)==ref['compiler']['sha256']and w.sha(linker)==ref['linker']['sha256']and not os.environ.get('CL')and not os.environ.get('_CL_'),'Accepted compiler/linker, no ambient flags')
  library=next((Path(q)/'kernel32.lib'for q in os.environ['LIB'].split(';')if(Path(q)/'kernel32.lib').is_file()),None);need(library is not None,'Explicit SDK library')
  scope=base.shared();scope.update(SOURCE=SOURCE,EXE=EXE)
  cc,link=scope['commands'](d,compiler,linker,str(library.resolve()),a.asan,False);factory,origin=base.support.factory(False)
  tools=sorted({Path(__file__).resolve(),SOURCE,*base.tools()},key=str)
  identity=dict(production_src_tree=w.actual_src_tree(),source_branch=branch,source_HEAD=w.git_output('rev-parse','HEAD'),configuration='asan'if a.asan else'plain',asan=a.asan,tool_sources=[pin(q)for q in tools],compiler=pin(compiler),linker=pin(linker),library=pin(library),compile_commands=cc,link_command=link,factory=origin,scope='Actual GAME adapter/include and three whole GSC TUs; authored catalogs and bounded early-authority/VFS leaves. Not genuine GAME or whole GAME ASan.')
  bid=w.digest(identity);(d/'gsc_declaration_namespace_build.h').write_bytes(('#define NS_BUILD_ID "'+bid+'"\n#define NS_CONFIGURATION "'+identity['configuration']+'"\n#define NS_AVAILABLE 1\n').encode());(d/'gsc_declaration_namespace_factory.inc').write_bytes(factory);(d/'dependencies').mkdir()
  for i,command in enumerate([*cc,link]):
   step=w.measure(command,d,'build-'+str(i),w.windows_api(),timeout=180);step['phase']='link'if i==len(cc)else'compile';report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes(),'Actual whole compile/link exit/stderr')
  w.require_x86(d/EXE);runtime=None
  if a.asan:
   runtime=pin(Path(compiler).parent/'clang_rt.asan_dynamic-i386.dll');shutil.copy2(runtime['path'],d/Path(runtime['path']).name)
  capture=scope['capture'](d,False)
  readset={x['path']:x for row in capture for x in row['inputs']}
  need(str((ROOT/'src/game/gsc_host/g_cod1_declaration_namespace.inc').resolve())in readset,'Actual GAME adapter compiled')
  m=dict(identity=identity,build_id=bid,capture=capture,binary=pin(d/EXE),map=pin(d/'gsc-declaration-namespace.map'),objects=[pin(d/(q.stem+'.obj'))for q in scope['sources'](False)],asan_runtime=runtime)
  save(d/'game-declaration-provider-manifest.json',m)
  step=w.measure([str(d/EXE)],d,'native',w.windows_api(),timeout=60);step['phase']='native';report['steps'].append(step)
  need(step['exit_code']==0 and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes(),'Actual adapter/Session child exit/stderr')
  lines=Path(step['stdout']).read_text().splitlines();need([s.split(' ',1)[0]for s in lines]==['GP_SOURCE']+['GP_CASE']*44+['GP_RESULT'],'Exact44 native markers')
  rows=[json.loads(s.split(' ',1)[1])for s in lines]
  need(rows[0]==dict(schema=1,build_id=bid,configuration=identity['configuration'],GAME_authority=False,VFS_fixture=True),'Native actual build/scope')
  need(rows[-1]==dict(schema=1,status='passed',groups=44,GAME_authority=False,performance_claim=False),'Native bounded result')
  for i,row in enumerate(rows[1:-1]):
   need(row['case']==i%22 and row['backend']==('legacy'if i<22 else'stack')and row['allocations']==row['frees']and row['closes']==row['opens']-(1 if i%22==2 else 0),'Case/backend/lifetime checks')
  frozen=[*identity['tool_sources'],identity['compiler'],identity['linker'],identity['library'],m['binary'],m['map'],*m['objects'],*readset.values()]
  need(all(pin(x['path'])==x for x in frozen)and w.actual_src_tree()==identity['production_src_tree'],'Unchanged actual compiler inputs/artifacts/source tree')
  if runtime:need(pin(runtime['path'])==runtime and w.sha(d/Path(runtime['path']).name)==runtime['sha256'],'Exact ASan runtime')
  report.update(status='passed',inputs=m,validation=dict(source=rows[0],cases=rows[1:-1],result=rows[-1]))
 finally:save(d/'report.json',report)
 print('PASS '+str(d/'report.json'))

if __name__=='__main__':main()
