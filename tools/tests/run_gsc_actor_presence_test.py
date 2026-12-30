"""Whole production VM/Session isAI admission; diagnostic typed hosts only.
Exact published Python orchestration code is reused in isolated globals.
Production C is always compiled as whole own-side TUs, never extracted/overlaid.
"""
import argparse,ast,hashlib,json,os,re,sys,types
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
PARENT='3ddb2df3dcd7a2c5fac1ce29fc03b22b4e5276a8'
BASE_SRC='abbb8e29e5068750709237c68cd8a3c802407233'
SOURCE=ROOT/'tools/tests/gsc_actor_presence_test.c'
CONTROL=ROOT/'build/native-game-runtime/iteration-0044/control-source'
RECEIPT=ROOT/'build/native-game-runtime/iteration-0044/control-source-receipt.json'
PLAN=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0044/isai-case-plan.json'
MANIFEST='gsc-actor-presence-manifest.json'
EXE='gsc-actor-presence.exe'
SUPPORT_SHA='6a244bbb99f6c718dc22403af22fa4c3686d550be453859645a0a4d9aa13dec7'
RECEIPT_SHA='1e43f6a6eadb3ad6d51a7351fd07ce5e76a71832d39d660408cf306d5b49782e'
COMMON=('default_isai_unresolved','old_r233_requires_turret','old_map_requires_root','namespace_is_not_presence','local_isai_script_shadow','ordinary_scalar_preserved')
SELECTED=('invalid_selector_atomic_retry','copied_provider_duplicate_reload','late_selector_preserves_runtime','missing_argument_held','arity_and_argument_order','nonentities_are_false','diagnostic_serial_true','diagnostic_serial_zero_false','diagnostic_current_false','read_refusal','read_invalid_status','current_invalid_status','read_borrowed_identity_mutation','current_borrowed_identity_mutation','stale_after_wait','reuse_during_read','reuse_during_current','namespace_before_presence','presence_before_namespace_retirement','unload_reentry_during_read','unload_reentry_during_current','wait_resume_stable')


def boundary():
 need(w.git_output('branch','--show-current')=='optimization/native-game-runtime','Owned branch')
 need(support.subprocess.run(['git','merge-base','--is-ancestor',PARENT,'HEAD'],cwd=ROOT,stdout=support.subprocess.PIPE,stderr=support.subprocess.PIPE).returncode==0,'Accepted parent ancestry')
 plan=load(PLAN);tree=w.actual_src_tree();need(plan['source_parent']==PARENT and plan['control_src_tree']==BASE_SRC and plan['candidate_src_tree']==tree,'Exact frozen candidate plan/source tree')
 need(plan['common']==list(COMMON)and plan['selected']==list(SELECTED)and plan['groups']=={'control':12,'candidate':56,'four_build_total':136},'Accepted finite case plan')
 return {'source_parent':PARENT,'source_HEAD':w.git_output('rev-parse','HEAD'),'actual_current_src_tree':tree,'control_src_tree':BASE_SRC}


def control_receipt():
 r=load(RECEIPT);need(sha(RECEIPT)==RECEIPT_SHA and r['source_parent']==PARENT and r['src_tree']==BASE_SRC and Path(r['control_source_root']).resolve()==CONTROL and r['file_count']==1845 and r['source_mode']=='complete-immutable-parent-src-tree-no-overlays','Exact complete parent source receipt')
 need(pin(r['archive']['path'])==r['archive']and len(r['records'])==1845 and len({x['path']for x in r['records']})==1845,'Exact whole parent archive/inventory')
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


def factory(control):
 p=(CONTROL if control else ROOT)/'src/game/cod1_gsc/gsc_session.c';text=p.read_text();code=[];origins=[]
 supplied={'host':'&host','entities':'&entities','access':'&access','controls':'&controls','console':'&console','native_queries':'&native','randomfloat':'&randomfloat','err':'t->error','cap':'sizeof(t->error)','error':'t->error','size':'sizeof(t->error)'}
 for function,generated in(('gsc_session_create_with_names','make_session'),('gsc_session_create_with_dynamic_randomfloat','make_dynamic_session')):
  m=re.search(r'^GscSession\s*\*'+function+r'\((.*?)\)\s*\{',text,re.M|re.S);need(m is not None,'Actual public constructor signature');parameters=[re.search(r'([A-Za-z_]\w*)\s*$',v).group(1)for v in m.group(1).split(',')];arguments=[supplied.get(n,'NULL')for n in parameters]
  setup=' GscEntityHost entities={t,lookup,record,validate};GscEntityAccessHost access={0};GscEntityControlHost controls={0};controls.user=t;controls.setorigin=record;\n GscSessionHost host={1,t,read_source,release_source,fog};\n'
  if generated=='make_dynamic_session':setup+=' GscSessionConsoleHost console={t,console_gate,console_emit,console_emit};GscSessionNativeQueryHost native={t,query};GscSessionRandomFloatHost randomfloat={t,draw};\n'
  code.append('static GscSession*'+generated+'(Trial*t){\n'+setup+' return '+function+'('+','.join(arguments)+');\n}\n');origins.append({'function':function,'signature':m.group(0)[:-1],'parameters':parameters,'arguments':arguments})
 return ''.join(code).encode(),{'source':pin(p),'constructors':origins,'primary':'R107 names without RNG/resources; dynamic factory only three metadata groups'}


def orchestration():
 need(sha(support.__file__)==SUPPORT_SHA,'Exact unchanged E0043 orchestration')
 scope=dict(vars(support));scope.update({k:globals()[k]for k in('PARENT','BASE_SRC','SOURCE','CONTROL','RECEIPT','PLAN','MANIFEST','EXE','boundary','control_receipt','tool_sources','factory')})
 for name in('side','sources','commands','capture','build','verify_inputs'):
  old=getattr(support,name);need(old.__closure__ is None,'Shared orchestration has no hidden closure');scope[name]=types.FunctionType(old.__code__,scope,name,old.__defaults__)
 return scope


def verify_inputs(directory):
 shared=orchestration();verified=shared['verify_inputs'](directory);m=verified['manifest'];control=not m['identity']['candidate'];g=shared['side'](control)/'src/game/cod1_gsc'
 primary=next(x for x in m['capture']if Path(x['data']['Data']['Source']).resolve()==SOURCE);included={x['path']for x in primary['inputs']}
 need(str((g/'gsc_declaration_namespace.h').resolve())in included,'Actual existing private declaration header in BOTH sides')
 need((str((g/'gsc_actor_presence.h').resolve())in included)==(not control),'New private presence header only on own candidate side')
 return verified


def validate_output(text,manifest):
 def unique(pairs):
  out={}
  for key,value in pairs:need(key not in out,'Duplicate native JSON key');out[key]=value
  return out
 candidate=manifest['identity']['candidate'];names=COMMON+(SELECTED if candidate else());count=len(names)*2;lines=text.splitlines()
 need([line.split(' ',1)[0]for line in lines]==['AP_SOURCE']+['AP_CASE']*count+['AP_RESULT'],'Exact finite native marker order/count')
 rows=[json.loads(line.split(' ',1)[1],object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('NonfiniteJSON')))for line in lines]
 expected={'schema':1,'build_id':manifest['build_id'],'configuration':manifest['identity']['configuration'],'candidate':candidate,'pointer_bytes':4,'whole_production_VM_Session':True,'diagnostic_typed_hosts':True,'primary_constructor':'R107_names_no_RNG_or_resources','GAME_authority':False,'Actor_or_MapReady_authority':False,'original_asset_access':False,'GameInit_calls':0,'fresh_Runtime_identity_source_only':True};support.typed(rows[0],{k:type(v)for k,v in expected.items()});need(rows[0]==expected,'Exact source/build/authority classification')
 ints=('schema','case','selected','second','namespace','prepared','runtime','started','advanced','reloaded','nested','invalid_refusals','reads','releases','presence_reads','presence_current','reference_checked','generation','state','active_threads')
 fields={k:int for k in ints};fields.update({k:bool for k in('id_fresh','program_fresh','has_program','has_runtime','sticky_error')});fields.update(name=str,backend=str,events=str,outputs=list,times=list,certificates=list)
 outputs=([1],[1,1],[7],[],[1,11,12,1],[0,0,0,0,0],[1],[0],[0],[],[],[],[],[],[0],[0],[0],[1],[1],[],[],[1,1])
 callbacks=((1,1),(2,2),(0,0),(0,0),(2,2),(0,0),(1,1),(1,1),(1,1),(1,0),(1,0),(1,1),(1,0),(1,1),(0,0),(1,0),(1,1),(1,1),(2,1),(1,0),(1,1),(2,2))
 events=('RCO','RCORCO','O','','RCOOORCO','OOOOO','RCO','RCO','RCO','R','R','RC','R','RC','O','RO','RCO','RCO','RCOR','R','RC','RCORCO')
 for index,row in enumerate(rows[1:-1]):
  support.typed(row,fields);position=index%len(names);name=names[position];need(row['schema']==1 and row['case']==index and row['name']==name and row['backend']==('legacy'if index<len(names)else'stack'),'Exact group/backend identity')
  common=position<6;k=position if common else position-6;failure=k in(0,3)if common else k in(3,9,10,11,12,13,18,19,20);preflight_fail=k in(0,3)if common else k==3
  want={'selected':(0 if k in(1,2)else-1)if common else(0 if k==2 else 1),'second':0 if not common and k==1 else-1,'namespace':1 if(common and k==3)or(not common and k in(17,18))else-1,'prepared':int(not preflight_fail),'runtime':-1 if preflight_fail else 1,'started':-1 if preflight_fail else 0 if failure and(not common and k!=18)else 1,'advanced':(1 if k in(14,21)else 0 if k==18 else-1)if not common else-1,'reloaded':1 if not common and k==1 else-1,'nested':0 if not common and k in(19,20)else-1,'invalid_refusals':5 if not common and k==0 else 0,'reads':2 if not common and k==1 else 1,'generation':8 if not common and k in(14,15,16)else 7,'state':5 if failure else 4,'active_threads':0}
  for key,value in want.items():need(row[key]==value,'Exact public lifecycle/selection outcome: '+name+'/'+key)
  need(row['releases']==row['reads']and row['id_fresh']==row['program_fresh']==(not common and k==1),'Copied provider reload/source lifetime and public identity facts')
  need(row['has_program']==row['has_runtime']==(not failure)and row['sticky_error']==failure,'Actual terminal cleanup and sticky failure')
  out=([9]if k==4 else[7]if k in(1,2,5)else[])if common else outputs[k];calls=(0,0)if common else callbacks[k];order=('O'if out else'')if common else events[k]
  if not common and k==4 and row['backend']=='stack':out=[1,12,11,1]
  need(all(type(v)is int for v in row['outputs'])and row['outputs']==out and row['events']==order,'Exact result and argument/native/effect order')
  need((row['presence_reads'],row['presence_current'])==calls and row['reference_checked']==sum(calls),'Exact typed callback/mutated identity boundary')
  times=([0,0,50]if k==18 else[0,0,50,50]if k==21 else[0]*sum(calls))if not common else[];need(all(type(v)is int for v in row['times'])and row['times']==times,'Actual callback logical time, including original50ms wait')
  cert=row['certificates'];need(len(cert)==4 and all(type(v)is int and v>=0 for v in cert),'Typed phase-specific declaration currentness counters')
  if row['namespace']==1:need(cert[0]>0 and cert[1]>0 and(common or all(v>0 for v in cert[2:])),'Owned diagnostic declaration scope currentness observed')
  else:need(cert==[0,0,0,0],'No implicit namespace/certificate prerequisite')
 expected={'schema':1,'status':'passed','groups':count,'GAME_authority':False,'genuine_Actor_presence_acceptance':False,'full_GAME_tick_claim':False,'production_speed_claim':False};support.typed(rows[-1],{k:type(v)for k,v in expected.items()});need(rows[-1]==expected,'Exact bounded completion without GAME/Actor/performance claim')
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
   child=w.measure([str(build/EXE),'run'],directory,'native',w.windows_api(),timeout=60);child['phase']='native';report['steps'].append(child);need(child['exit_code']==0 and not child['timed_out']and child['owned_child_reaped']and not Path(child['stderr']).read_bytes(),'Actual whole VM/Session child exit/stderr');report['validation']=validate_output(Path(child['stdout']).read_text(),before['manifest'])
  need(same(verify_inputs(build),before),'Frozen compiled sources/inputs after component');report['status']='passed'
 except BaseException as ex:report.update(status='failed',error=type(ex).__name__+': '+str(ex));raise
 finally:save(directory/'report.json',report)
 print('PASS '+str(directory/'report.json'))
if __name__=='__main__':main()
