"""Whole production R243 Session catalog proof; every diagnostic query refuses.

Reuse exact E0043 Python orchestration function code in isolated configuration
globals. No old file/module mutation, production function extraction or overlay.
"""
import argparse,ast,hashlib,json,os,sys,types
from pathlib import Path
import run_gsc_declaration_namespace_test as support

ROOT=support.ROOT
w=support.w
need=w.require
pin=w.pin
sha=w.sha
same=w.same
save=w.save
load=support.load
PARENT='55ebfe5ed75df0c6fe2cd614bfd23b8906633708'
BASE_SRC='9a8cbd364c1596a9f3c52b3db6bc90b5027a4b25'
SOURCE=ROOT/'tools/tests/gsc_move_delta_catalog_test.c'
CONTROL=ROOT/'build/native-game-runtime/iteration-0042/control-source'
RECEIPT=ROOT/'build/native-game-runtime/iteration-0042/control-source-receipt.json'
PLAN=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0042/move-delta-catalog-case-plan.json'
MANIFEST='gsc-move-delta-catalog-manifest.json'
EXE='gsc-move-delta-catalog.exe'
SUPPORT_SHA='6a244bbb99f6c718dc22403af22fa4c3686d550be453859645a0a4d9aa13dec7'
GROUPS=tuple(load(PLAN)['groups'])


def control_receipt():
 r=load(RECEIPT);need(r['source_parent']==PARENT and r['src_tree']==BASE_SRC and Path(r['control_source_root']).resolve()==CONTROL and r['file_count']==1843 and r['source_mode']=='complete-immutable-parent-src-tree-no-overlays','Complete immutable E0043 parent source')
 need(pin(r['archive']['path'])==r['archive']and len(r['records'])==1843 and len({x['path']for x in r['records']})==1843,'Exact complete parent inventory/archive')
 for x in r['records']:
  p=CONTROL/x['path'];need(p.resolve().is_relative_to(CONTROL)and p.is_file()and p.stat().st_size==x['bytes']and sha(p)==x['sha256'],'Immutable full parent bytes')
 return pin(RECEIPT)


def tool_sources():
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
 return sorted(seen|{SOURCE,PLAN,RECEIPT,w.REFERENCE,Path(sys.executable).resolve()},key=lambda p:str(p).casefold())


def orchestration():
 need(sha(support.__file__)==SUPPORT_SHA,'Exact published E0043 Python orchestration')
 # Function code is reused directly; production C is always compiled whole.
 scope=dict(vars(support));scope.update({k:globals()[k]for k in('PARENT','BASE_SRC','SOURCE','CONTROL','RECEIPT','PLAN','MANIFEST','EXE','control_receipt','tool_sources')})
 for name in('boundary','side','sources','factory','commands','capture','build','verify_inputs'):
  old=getattr(support,name);need(old.__closure__ is None,'Shared orchestration has no hidden closure');scope[name]=types.FunctionType(old.__code__,scope,name,old.__defaults__)
 return scope


def verify_inputs(directory):
 shared=orchestration();verified=shared['verify_inputs'](directory);m=verified['manifest'];control=not m['identity']['candidate'];g=shared['side'](control)/'src/game/cod1_gsc'
 primary=next(x for x in m['capture']if Path(x['data']['Data']['Source']).resolve()==SOURCE)
 need(str((g/'gsc_declaration_namespace.h').resolve())in{x['path']for x in primary['inputs']},'Actual private declaration header compiled in BOTH parent/candidate main')
 return verified


def validate_output(text,manifest):
 def unique(pairs):
  out={}
  for key,value in pairs:need(key not in out,'Duplicate native JSON key');out[key]=value
  return out
 need(len(GROUPS)==24 and len(set(GROUPS))==24,'Frozen24 identities')
 lines=text.splitlines();need([line.split(' ',1)[0]for line in lines]==['MD_SOURCE']+['MD_CASE']*48+['MD_RESULT'],'Exact48 native marker order/count')
 rows=[json.loads(line.split(' ',1)[1],object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('NonfiniteJSON')))for line in lines];candidate=manifest['identity']['candidate']
 expected={'schema':1,'build_id':manifest['build_id'],'configuration':manifest['identity']['configuration'],'candidate':candidate,'pointer_bytes':4,'diagnostic_metadata_only':True,'GameInit_calls':0,'Actor_or_MapReady_authority':False,'original_asset_access':False,'accepted_delta_queries':0}
 support.typed(rows[0],{k:type(v)for k,v in expected.items()});need(rows[0]==expected,'Exact source/build/no-authority classification')
 fields={k:int for k in('schema','case','catalogs','target','first','selected','prepared','runtime','started','queries','reads','releases','nested','callback_fired','baseline','independent','metadata','mismatch','null_catalog','copy_after','buffers_before','buffers_after','outside_before','outside_after','state','active_threads')}
 fields.update({k:bool for k in('legacy_names','origin','request_unchanged','reply_unchanged','independent_storage','has_program','has_runtime','sticky_error')});fields.update(name=str,backend=str,outputs=list,certificates=list)
 for index,row in enumerate(rows[1:-1]):
  k=index%24;support.typed(row,fields);need(row['schema']==1 and row['case']==index and row['name']==GROUPS[k]and row['backend']==('legacy'if index<24 else'stack'),'Exact group/backend identity')
  count=3 if k<3 else 2 if k in(5,6,19,21)else 8 if 7<=k<=14 else 1;target=k if k<3 else 1 if k in(5,6,19)else k-7 if 7<=k<=14 else 0
  need(row['legacy_names']==(k<3)and row['catalogs']==count and row['target']==target,'Exact actual selected topology')
  baseline=int(candidate or k in(0,1,2,3,15,16,17,18,20,21,22,23));metadata=baseline
  if 15<=k<=18 or k in(20,22,23):metadata=0
  if k==19:metadata=int(not candidate)
  if k==21:metadata=int(candidate)
  need(row['baseline']==row['independent']==baseline and row['metadata']==metadata,'Independent exact catalog lookup oracle, including old false positive/new false refusal repairs')
  need(all(row[x]==1 for x in('first','selected','prepared','runtime','queries','reads','releases','buffers_before'))and row['started']==0,'Actual public preparation and exactly one deliberately refused provider query')
  need(row['buffers_after']==int(k<22)and row['nested']==(0 if k==23 else-1)and row['callback_fired']==int(k>=21)and row['copy_after']==(0 if k==21 else-1),'Controlled copy mutation, retirement and normal public reentry facts')
  need(all(row[x]==0 for x in('mismatch','null_catalog','outside_before','outside_after','active_threads'))and row['outputs']==[],'No mismatched/outside-frame authority, delta or live task')
  need(all(row[x]is True for x in('origin','request_unchanged','reply_unchanged','independent_storage','sticky_error'))and row['state']==5 and not row['has_program']and not row['has_runtime'],'Real sealed origin/poisoned reply preserved and terminal cleanup')
  need(len(row['certificates'])==4 and all(type(v)is int and v>=0 for v in row['certificates'])and row['certificates'][0]==2 and all(v>0 for v in row['certificates'][1:]),'Phase-specific diagnostic currentness callbacks without backend normalization')
 expected={'schema':1,'status':'passed','groups':48,'query_callbacks':48,'accepted_queries':0,'numeric_outputs':0,'full_GAME_tick_claim':False,'production_speed_claim':False};support.typed(rows[-1],{k:type(v)for k,v in expected.items()});need(rows[-1]==expected,'Exact bounded refusal-only completion')
 return {'source':rows[0],'cases':rows[1:-1],'result':rows[-1]}


def main():
 parser=argparse.ArgumentParser(description=__doc__);group=parser.add_mutually_exclusive_group(required=True);group.add_argument('--build-dir',type=Path);group.add_argument('--reuse-build',type=Path);parser.add_argument('--output',type=Path);parser.add_argument('--control',action='store_true');parser.add_argument('--asan',action='store_true');parser.add_argument('--build-only',action='store_true');args=parser.parse_args()
 if os.name!='nt':parser.error('Windows only')
 if args.reuse_build and(args.control or args.asan or args.build_only or not args.output):parser.error('Reuse requires output and no build options')
 if args.build_dir and(os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not support.shutil.which('cl')or not support.shutil.which('link')):parser.error('Use initialized MSVC x86 environment')
 directory=(args.output if args.reuse_build else args.build_dir).resolve()
 if directory==ROOT or directory in ROOT.parents or directory.is_relative_to(ROOT/'src')or directory.is_relative_to(ROOT/'.git')or(args.reuse_build and(directory==args.reuse_build.resolve()or directory.is_relative_to(args.reuse_build.resolve())))or(directory.exists()and(not directory.is_dir()or any(directory.iterdir()))):parser.error('Fresh disjoint safe output required')
 directory.mkdir(parents=True,exist_ok=True);report={'schema':1,'status':'running','steps':[],'original_resource_access':False,'production_speed_claim':False}
 try:
  build=args.reuse_build.resolve()if args.reuse_build else directory
  if not args.reuse_build:orchestration()['build'](build,args.asan,args.control,report)
  before=verify_inputs(build);report['inputs']=before
  if not args.build_only:
   child=w.measure([str(build/EXE),'run'],directory,'native',w.windows_api(),timeout=60);child['phase']='native';report['steps'].append(child);need(child['exit_code']==0 and not child['timed_out']and child['owned_child_reaped']and not Path(child['stderr']).read_bytes(),'Actual whole VM/Session refusal-only child exit/stderr');report['validation']=validate_output(Path(child['stdout']).read_text(),before['manifest'])
  need(same(verify_inputs(build),before),'Frozen compiled sources/inputs after component');report['status']='passed'
 except BaseException as ex:report.update(status='failed',error=type(ex).__name__+': '+str(ex));raise
 finally:save(directory/'report.json',report)
 print('PASS '+str(directory/'report.json'))
if __name__=='__main__':main()
