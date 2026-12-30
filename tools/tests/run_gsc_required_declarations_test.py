"""Bounded automatic declaration protocol using the existing namespace harness.

Whole current production TUs; authored catalogs only, no GAME authority/assets.
"""
import argparse,ast,hashlib,json,os,shutil,subprocess,sys,types
from pathlib import Path
import run_gsc_declaration_namespace_test as support

ROOT=support.ROOT
w=support.w
SOURCE=ROOT/'tools/tests/gsc_required_declarations_test.c'
PARENT='a470bcc8f6d363a28b1ed7c6b01de5f57449eb53'
PLAN=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0068/required-declarations-plan.json'
EXE='gsc-required-declarations.exe'
MANIFEST='required-declarations-manifest.json'
need,pin,save=support.need,support.pin,support.save

def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))

def shared():
 scope=dict(vars(support));scope.update(SOURCE=SOURCE,EXE=EXE)
 for name in ('sources','commands','capture'):
  old=getattr(support,name);need(old.__closure__ is None,'No hidden orchestration closure')
  scope[name]=types.FunctionType(old.__code__,scope,name,old.__defaults__)
 return scope

def tools():
 todo=[Path(__file__).resolve()];seen=set();folder=ROOT/'tools/tests'
 while todo:
  p=todo.pop()
  if p in seen:continue
  seen.add(p)
  for node in ast.walk(ast.parse(p.read_bytes())):
   names=[x.name.split('.')[0]for x in node.names]if isinstance(node,ast.Import)else[node.module.split('.')[0]]if isinstance(node,ast.ImportFrom)and node.module and not node.level else[]
   for name in names:
    q=folder/(name+'.py')
    if q.is_file()and q not in seen:todo.append(q)
 return sorted(seen|{SOURCE,SOURCE.with_name('gsc_declaration_namespace_test.c'),PLAN,w.REFERENCE,Path(sys.executable).resolve()},key=str)

def verify(d):
 m=load(d/MANIFEST);i=m['identity'];need(w.digest(i)==m['build_id'],'Sealed build identity')
 need(w.actual_src_tree()==i['production_src_tree'],'Unchanged actual production tree')
 for row in i['tool_sources']+[i['compiler'],i['linker'],i['library'],m['binary'],m['map'],*m['objects']]:need(pin(row['path'])==row,'Pinned current input/artifact')
 need(i['tool_sources']==[pin(p)for p in tools()],'Actual transitive tool sources')
 scope=shared();need(scope['capture'](d,False)==m['capture'],'Actual four whole Source/Include readsets')
 need(scope['commands'](d,i['compiler']['path'],i['linker']['path'],i['library']['path'],i['asan'],False)==(i['compile_commands'],i['link_command']),'Exact compiler/link commands')
 factory,origin=support.factory(False);need(origin==i['factory']and hashlib.sha256(factory).hexdigest()==i['factory_sha256']and(d/'gsc_declaration_namespace_factory.inc').read_bytes()==factory,'Generated genuine public constructor wiring')
 header=('#define NS_BUILD_ID "'+m['build_id']+'"\n#define NS_CONFIGURATION "'+i['configuration']+'"\n#define NS_AVAILABLE 1\n').encode()
 need((d/'gsc_declaration_namespace_build.h').read_bytes()==header,'Exact generated identity header')
 if m['asan_runtime']:need(pin(m['asan_runtime']['path'])==m['asan_runtime']and w.sha(d/Path(m['asan_runtime']['path']).name)==m['asan_runtime']['sha256'],'Pinned ASan runtime')
 return m

def validate(text,m):
 def unique(pairs):
  result={}
  for key,value in pairs:need(key not in result,'Duplicate native key');result[key]=value
  return result
 lines=text.splitlines();need([s.split(' ',1)[0]for s in lines]==['NA_SOURCE']+['NA_CASE']*44+['NA_RESULT'],'Exact44 native markers')
 rows=[json.loads(s.split(' ',1)[1],object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('NonfiniteJSON')))for s in lines]
 need(rows[0]==dict(schema=1,build_id=m['build_id'],configuration=m['identity']['configuration'],pointer_bytes=4,original_resources=False,GAME_authority=False),'Native build/scope identity')
 names=load(PLAN)['cases'];need(len(names)==22,'Frozen22 identities')
 for i,row in enumerate(rows[1:-1]):
  fields={k:int for k in ('schema','case','first','second','prepared','runtime','started','provider_reads','acquired','released','outputs','state','query_calls')};fields.update(backend=str,name=str,has_runtime=bool,sticky_error=bool)
  support.typed(row,fields);k=i%22
  need(row['schema']==1 and row['case']==k and row['name']==names[k]and row['backend']==('legacy'if i<22 else'stack'),'Exact group/backend identity')
  need(row['acquired']==row['released']and row['query_calls']==0,'Exact leases/no native query')
  if k<=3 or k in (13,15,16,17,19):need(row['started']==1 and row['runtime']==1 and row['outputs']>0 and not row['sticky_error'],'Actual VM execution')
  if k in (4,5,6,7,8,9,10,11,12,20):need(row['prepared']==0 and row['runtime']==-1 and row['outputs']==0 and row['sticky_error']and not row['has_runtime'],'Terminal preparation refusal')
  if k==18:need(row['prepared']==1 and row['runtime']==0 and row['provider_reads']==0 and row['outputs']==0,'Direct pending Program guard')
  if k==21:need(row['prepared']==1 and row['runtime']==0 and row['outputs']==0 and row['sticky_error'],'Missing leaf is not namespace readiness')
 need(rows[-1]==dict(schema=1,status='passed',groups=44,native_queries=0,GAME_or_Actor_start=False,performance_claim=False),'Exact bounded result')
 return dict(source=rows[0],cases=rows[1:-1],result=rows[-1])

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args();d=a.build_dir.resolve()
 if os.name!='nt'or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl'):p.error('Initialized Windows/MSVC x86 required')
 if not d.is_relative_to(ROOT/'build/native-game-runtime/iteration-0068')or(d.exists()and(not d.is_dir()or any(d.iterdir()))):p.error('Fresh E0070 output required')
 need(w.git_output('branch','--show-current')=='optimization/native-game-runtime'and subprocess.run(['git','merge-base','--is-ancestor',PARENT,'HEAD'],cwd=ROOT,capture_output=True).returncode==0,'Owned branch and accepted parent ancestry')
 d.mkdir(parents=True,exist_ok=True);report=dict(schema=1,status='running',steps=[],original_resources=False,GAME_authority=False)
 try:
  compiler=str(Path(shutil.which('cl')).resolve());linker=str(Path(shutil.which('link')).resolve());ref=load(w.REFERENCE)
  need(w.sha(compiler)==ref['compiler']['sha256']and w.sha(linker)==ref['linker']['sha256'],'Exact accepted compiler/linker')
  library=next((Path(q)/'kernel32.lib'for q in os.environ['LIB'].split(';')if(Path(q)/'kernel32.lib').is_file()),None);need(library is not None,'Explicit kernel32.lib')
  scope=shared();cc,link=scope['commands'](d,compiler,linker,str(library.resolve()),a.asan,False);factory,origin=support.factory(False)
  identity=dict(schema=1,source_parent=PARENT,production_src_tree=w.actual_src_tree(),configuration='asan'if a.asan else'plain',asan=a.asan,tool_sources=[pin(q)for q in tools()],compiler=pin(compiler),linker=pin(linker),library=pin(library),compile_commands=cc,link_command=link,factory=origin,factory_sha256=hashlib.sha256(factory).hexdigest(),scope='Whole current main plus three production GSC TUs; authored catalogs, no original resources/GAME authority')
  bid=w.digest(identity);(d/'gsc_declaration_namespace_build.h').write_bytes(('#define NS_BUILD_ID "'+bid+'"\n#define NS_CONFIGURATION "'+identity['configuration']+'"\n#define NS_AVAILABLE 1\n').encode());(d/'gsc_declaration_namespace_factory.inc').write_bytes(factory);(d/'dependencies').mkdir()
  for i,command in enumerate([*cc,link]):
   step=w.measure(command,d,'build-'+str(i),w.windows_api(),timeout=180);step['phase']='link'if i==len(cc)else'compile';report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes(),'Whole compile/link exit/stderr')
  w.require_x86(d/EXE);runtime=None
  if a.asan:
   runtime=pin(Path(compiler).parent/'clang_rt.asan_dynamic-i386.dll');shutil.copy2(runtime['path'],d/Path(runtime['path']).name)
  m=dict(identity=identity,build_id=bid,capture=scope['capture'](d,False),objects=[pin(d/(q.stem+'.obj'))for q in scope['sources'](False)],binary=pin(d/EXE),map=pin(d/'gsc-declaration-namespace.map'),asan_runtime=runtime);save(d/MANIFEST,m);before=verify(d)
  step=w.measure([str(d/EXE)],d,'native',w.windows_api(),timeout=60);step['phase']='native';report['steps'].append(step)
  need(step['exit_code']==0 and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes(),'Actual automatic namespace child exit/stderr')
  report['validation']=validate(Path(step['stdout']).read_text(),m);need(verify(d)==before,'Final compiled input/artifact readback');report['inputs']=before;report['status']='passed'
 finally:save(d/'report.json',report)
 print('PASS '+str(d/'report.json'))

if __name__=='__main__':main()
