"""Current-only baseline for existing GetPartName VM/Session contract.
Whole production TUs/headers, no GAME resource authority or parent overlays.
Actual repository compiler inputs are compared with parent Git blobs in one batch.
"""
import argparse,ast,hashlib,json,os,re,shutil,subprocess,sys
from pathlib import Path
import run_gsc_declaration_namespace_test as support

ROOT=support.ROOT
w=support.w
need,pin,sha,same,save,load=w.require,w.pin,w.sha,w.same,w.save,support.load
PARENT='0238dee39591de0569b1cf0743cf3a360f5dc8ca'
BASE_SRC='9c755f36d6928ba65c0c220f528a4896499c838d'
SOURCE=ROOT/'tools/tests/gsc_model_part_test.c'
PLAN=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0045/model-part-case-plan.json'
MANIFEST='gsc-model-part-manifest.json'
EXE='gsc-model-part.exe'
HEADER='gsc_model_part_build.h'
FACTORY='gsc_model_part_factory.inc'
GROUPS=('default_unselected','invalid_selector_atomic_retry','copied_provider_duplicate_reload','late_selection_preserves_runtime','expression_and_statement','missing_model_runtime_error','nonstring_model_runtime_error','missing_index_forwarded','fractional_index_forwarded','string_index_forwarded','negative_index_forwarded','int32_max_forwarded','empty_model_forwarded','extra_arguments_order16','two_result_strings_are_owned','wait_preserves_result_and_clock','query_refusal','query_invalid_status','borrowed_request_mutation','empty_result_refused','unterminated_result_refused','max127_result','public_unload_reentry_and_current','local_script_shadow')


def boundary():
 plan=load(PLAN);need(plan['source_parent']==PARENT and plan['parent_src_tree']==BASE_SRC and plan['groups']==list(GROUPS)and plan['counts']=={'per_backend':24,'per_build':48,'two_builds':96},'Frozen existing-contract case plan')
 need(w.git_output('branch','--show-current')=='optimization/native-game-runtime'and subprocess.run(['git','merge-base','--is-ancestor',PARENT,'HEAD'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE).returncode==0,'Owned branch and accepted parent')
 tree=w.actual_src_tree();need(tree==plan['production_src_tree'],'Frozen one-file GAME binding tree');return {'source_parent':PARENT,'parent_src_tree':BASE_SRC,'source_HEAD':w.git_output('rev-parse','HEAD'),'production_src_tree':tree,'compiled_src_tree':tree,'current_only':True,'existing_contract':True}


def sources():return[SOURCE,*[ROOT/'src/game/cod1_gsc'/name for name in('gsc_fixture.c','gsc_session.c','gsc_native_imports.c')]]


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
 return sorted(seen|{SOURCE,PLAN,w.REFERENCE,Path(sys.executable).resolve()},key=lambda p:str(p).casefold())


def factory():
 p=ROOT/'src/game/cod1_gsc/gsc_session.c';text=p.read_text();function='gsc_session_create_with_names';m=re.search(r'^GscSession\s*\*'+function+r'\((.*?)\)\s*\{',text,re.M|re.S);need(m is not None,'Actual public R107 signature');parameters=[re.search(r'([A-Za-z_]\w*)\s*$',v).group(1)for v in m.group(1).split(',')];supplied={'host':'&host','entities':'&entities','access':'&access','controls':'&controls','err':'t->error','cap':'sizeof(t->error)'};args=[supplied.get(n,'NULL')for n in parameters];need(len(args)==9,'Existing nine-argument names constructor')
 data=('static GscSession*make_session(Trial*t){\n GscEntityHost entities={t,lookup,record,validate};GscEntityAccessHost access={0};GscEntityControlHost controls={0};controls.user=t;controls.setorigin=record;\n GscSessionHost host={1,t,read_source,release_source,fog};\n return '+function+'('+','.join(args)+');\n}\n').encode();return data,{'source':pin(p),'function':function,'signature':m.group(0)[:-1],'parameters':parameters,'arguments':args,'no_RNG_resources_namespace_root_or_turret':True}


def commands(d,compiler,linker,lib,asan):
 g=ROOT/'src/game/cod1_gsc';flags=['/nologo','/c','/O2','/Ob1','/Oy-','/MD','/GS','/Gy','/W3','/fp:precise','/TC','/std:c11','/arch:SSE2','/DWIN32','/DNDEBUG','/D_CRT_SECURE_NO_WARNINGS','/I'+str(g),'/I'+str(d)]+(['/fsanitize=address','/Zi']if asan else['/GL'])
 compile=[[compiler,*flags,str(p),'/Fo:'+str(d/(p.stem+'.obj')),'/sourceDependencies',str(d/'dependencies')]for p in sources()]
 link=[linker,'/NOLOGO','/MACHINE:X86','/SUBSYSTEM:CONSOLE','/DYNAMICBASE:NO','/INCREMENTAL:NO','/OPT:REF','/STACK:8388608',*[str(d/(p.stem+'.obj'))for p in sources()],lib,'/OUT:'+str(d/EXE),'/MAP:'+str(d/'gsc-model-part.map')]+(['/DEBUG']if asan else['/LTCG']);return compile,link


def capture(d):
 rows=[]
 for p in sorted((d/'dependencies').glob('*.json')):
  data=load(p);src=Path(data['Data']['Source']).resolve();need(src in sources(),'Allowed actual compiler Source');rows.append({'record':pin(p),'data':data,'inputs':[pin(q)for q in[src,*data['Data']['Includes']]]})
 need(sorted(x['data']['Data']['Source'].casefold()for x in rows)==sorted(str(p).casefold()for p in sources()),'Exact four actual main/production TUs');return rows


def parent_equivalence(readsets):
 paths=sorted({Path(p['path']).resolve()for row in readsets for p in row['inputs']if Path(p['path']).resolve().is_relative_to(ROOT/'src')},key=lambda p:str(p).casefold());need(len(paths)>=3 and ROOT/'src/game/gsc_host/g_cod1_gsc_test.c'not in paths,'Only unchanged GSC contract is compiled, not changed GAME binding')
 refs=[PARENT+':'+p.relative_to(ROOT).as_posix()for p in paths];child=subprocess.run(['git','cat-file','--batch'],cwd=ROOT,input=('\n'.join(refs)+'\n').encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE);need(child.returncode==0 and not child.stderr,'Read-only parent Git blob batch');data=child.stdout;at=0;rows=[]
 for p,ref in zip(paths,refs):
  end=data.index(b'\n',at);header=data[at:end].split();need(len(header)==3 and header[1]==b'blob','Parent compiler input exists as a Git blob');size=int(header[2]);old=data[end+1:end+1+size];need(data[end+1+size:end+2+size]==b'\n'and hashlib.sha1(b'blob '+str(size).encode()+b'\0'+old).hexdigest()==header[0].decode(),'Exact complete Git blob framing/hash');at=end+2+size;raw=p.read_bytes();mode='exact_raw'if raw==old else'CRLF_transport_only';need(raw==old or raw.replace(b'\r\n',b'\n')==old.replace(b'\r\n',b'\n'),'Compiled GSC production input changed relative to parent');rows.append({'actual':pin(p),'parent_ref':ref,'parent_git_blob':header[0].decode(),'parent_bytes':size,'parent_sha256':hashlib.sha256(old).hexdigest(),'match':mode})
 need(at==len(data),'No extra parent batch payload');return {'source_parent':PARENT,'parent_src_tree':BASE_SRC,'input_count':len(rows),'records':rows,'whole_actual_repo_src_readset':True,'production_body_overlays':False,'original_assets_read':False,'GAME_binding_TU_compiled':False,'scope':'Exact raw equality or explicitly recorded CRLF-only transport; SDK/generated/main inputs retain their independent raw compiler pins.'}


def build(d,asan,report):
 b=boundary();compiler=str(Path(shutil.which('cl')).resolve());linker=str(Path(shutil.which('link')).resolve());ref=load(w.REFERENCE);need(sha(compiler)==ref['compiler']['sha256']and sha(linker)==ref['linker']['sha256'],'Accepted exact toolchain');lib=next((Path(p)/'kernel32.lib'for p in os.environ['LIB'].split(';')if(Path(p)/'kernel32.lib').is_file()),None);need(lib is not None,'Explicit kernel32.lib');compile,link=commands(d,compiler,linker,str(lib.resolve()),asan);fact,origin=factory()
 identity={'schema':1,**b,'asan':asan,'configuration':'asan'if asan else'plain','source_mode':'whole-current-production-TUs-and-headers-existing-contract','test_sources':[pin(p)for p in tool_sources()],'factory':origin,'factory_sha256':hashlib.sha256(fact).hexdigest(),'compiler':pin(compiler),'linker':pin(linker),'explicit_library':pin(lib),'compile_commands':compile,'link_command':link,'environment':{n:os.environ.get(n,'')for n in('VCToolsInstallDir','WindowsSdkDir','INCLUDE','LIB','VSCMD_ARG_TGT_ARCH')},'implicit_libraries':'MSVC/SDK CRT context, not exhaustively byte-pinned','ASan_scope':'Fresh test main plus all three actual GSC TUs; no GAME host/ENGINE instrumentation claim'}
 bid=w.digest(identity);header=('#define MP_BUILD_ID "'+bid+'"\n#define MP_CONFIGURATION "'+identity['configuration']+'"\n').encode();(d/HEADER).write_bytes(header);(d/FACTORY).write_bytes(fact);(d/'dependencies').mkdir();save(d/MANIFEST,{'identity':identity,'build_id':bid})
 for index,command in enumerate(compile):
  step=w.measure(command,d,'compile-'+str(index),w.windows_api(),timeout=180);step['phase']='compile';report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out']and not Path(step['stderr']).read_bytes(),'Whole GSC compile exit/stderr')
 step=w.measure(link,d,'link',w.windows_api(),timeout=180);step['phase']='link';report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out']and not Path(step['stderr']).read_bytes(),'Actual link exit/stderr');w.require_x86(d/EXE);runtime=None
 if asan:
  p=Path(compiler).parent/'clang_rt.asan_dynamic-i386.dll';runtime=pin(p);shutil.copy2(p,d/p.name);need(sha(d/p.name)==runtime['sha256'],'Exact ASan runtime copy')
 readsets=capture(d);proof=parent_equivalence(readsets);save(d/'parent-gsc-equivalence.json',proof);m={'identity':identity,'build_id':bid,'capture':readsets,'parent_equivalence':proof,'parent_equivalence_pin':pin(d/'parent-gsc-equivalence.json'),'objects':[pin(d/(p.stem+'.obj'))for p in sources()],'binary':pin(d/EXE),'map':pin(d/'gsc-model-part.map'),'asan_runtime':runtime};save(d/MANIFEST,m);return m


def verify_inputs(directory):
 d=Path(directory).resolve();m=load(d/MANIFEST);i=m['identity'];need(i['current_only']is True and i['existing_contract']is True and type(i['asan'])is bool and i['configuration']==('asan'if i['asan']else'plain')and w.digest(i)==m['build_id'],'Typed current-only existing-contract identity');need(boundary()['production_src_tree']==i['production_src_tree']==i['compiled_src_tree']and i['source_parent']==PARENT and i['parent_src_tree']==BASE_SRC,'Frozen production/parent source identity')
 for p in i['test_sources']+[i['compiler'],i['linker'],i['explicit_library'],m['binary'],m['map'],*m['objects']]:need(pin(p['path'])==p,'Pinned source/tool/artifact changed')
 need([p['path']for p in i['test_sources']]==[str(p.resolve())for p in tool_sources()]and commands(d,i['compiler']['path'],i['linker']['path'],i['explicit_library']['path'],i['asan'])==(i['compile_commands'],i['link_command']),'Exact transitive owned tool set/commands');readsets=capture(d);need(same(readsets,m['capture']),'Actual compiler Source/Include readsets')
 fact,origin=factory();need(same(origin,i['factory'])and hashlib.sha256(fact).hexdigest()==i['factory_sha256']and(d/FACTORY).read_bytes()==fact,'Actual public R107 generated factory');header=('#define MP_BUILD_ID "'+m['build_id']+'"\n#define MP_CONFIGURATION "'+i['configuration']+'"\n').encode();need((d/HEADER).read_bytes()==header,'Exact generated identity header');proof=parent_equivalence(readsets);need(same(proof,m['parent_equivalence'])and same(load(d/'parent-gsc-equivalence.json'),proof)and pin(d/'parent-gsc-equivalence.json')==m['parent_equivalence_pin'],'Whole actual production input parent-byte equality')
 primary=next(x for x in readsets if Path(x['data']['Data']['Source']).resolve()==SOURCE);included={x['path']for x in primary['inputs']};need(all(str(p.resolve())in included for p in(ROOT/'src/game/cod1_gsc/gsc_fixture.h',ROOT/'src/game/cod1_gsc/gsc_session.h',d/HEADER,d/FACTORY)),'Actual API/factory/identity headers in main readset')
 if m['asan_runtime']:need(pin(m['asan_runtime']['path'])==m['asan_runtime']and sha(d/Path(m['asan_runtime']['path']).name)==m['asan_runtime']['sha256'],'Exact source/copied ASan runtime')
 return {'manifest':m,'manifest_pin':pin(d/MANIFEST)}


def validate_output(text,manifest):
 def unique(pairs):
  out={}
  for key,value in pairs:need(key not in out,'Duplicate native JSON key');out[key]=value
  return out
 lines=text.splitlines();need([line.split(' ',1)[0]for line in lines]==['MP_SOURCE']+['MP_CASE']*48+['MP_RESULT'],'Exact48 native marker order/count');rows=[json.loads(line.split(' ',1)[1],object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('NonfiniteJSON')))for line in lines]
 expected={'schema':1,'build_id':manifest['build_id'],'configuration':manifest['identity']['configuration'],'pointer_bytes':4,'existing_contract':True,'current_only_build':True,'primary_constructor':'R107_names_no_RNG_or_resources','whole_production_VM_Session':True,'diagnostic_typed_leaf':True,'GAME_model_resource_authority':False,'GAME_resolution_before_GetInt1_execution_claim':False,'original_asset_access':False,'GameInit_calls':0};support.typed(rows[0],{k:type(v)for k,v in expected.items()});need(rows[0]==expected,'Exact existing-contract/no-authority source classification')
 fields={k:int for k in('schema','case','selected','second','prepared','runtime','started','advanced','reloaded','nested','stale','invalid_refusals','reads','releases','state','active_threads')};fields.update({k:bool for k in('id_fresh','program_fresh','has_program','has_runtime','sticky_error')});fields.update(name=str,backend=str,events=str,outputs=list,queries=list)
 outputs=([],[1],[1,1],[7],[1,7],[],[],[],[],[],[],[],[],None,[1,1],[1,1],[],[],[],[],[],[1],[],[1]);events=('','QO','QOQO','O','QOQO','','','Q','Q','Q','Q','Q','Q','OOOOQO','QQOO','QQOO','Q','Q','Q','Q','Q','QO','Q','O')
 for index,row in enumerate(rows[1:-1]):
  support.typed(row,fields);k=index%24;stack=index>=24;need(row['schema']==1 and row['case']==index and row['name']==GROUPS[k]and row['backend']==('stack'if stack else'legacy'),'Exact group/backend identity');failure=k==0 or 5<=k<=12 or 16<=k<=20 or k==22
  want={'selected':-1 if k==0 else 0 if k==3 else 1,'second':0 if k==2 else-1,'prepared':0 if k==0 else 1,'runtime':-1 if k==0 else 1,'started':-1 if k==0 else int(not failure),'advanced':1 if k==15 else-1,'reloaded':1 if k==2 else-1,'nested':0 if k==22 else-1,'stale':0 if k==2 else-1,'invalid_refusals':4 if k==1 else 0,'reads':2 if k==2 else 1,'state':5 if failure else 4,'active_threads':0}
  need(all(row[key]==value for key,value in want.items()),'Exact public selector/lifecycle outcome');need(row['releases']==row['reads']and row['id_fresh']==row['program_fresh']==(k==2)and row['has_program']==row['has_runtime']==(not failure)and row['sticky_error']==failure,'Source lifetime/copied provider reload/failure cleanup')
  expected_out=([12,11,20,10,1]if stack else[10,20,11,12,1])if k==13 else outputs[k];need(all(type(v)is int for v in row['outputs'])and row['outputs']==expected_out and row['events']==events[k],'Exact output/known backend argument/native order')
  count=0 if k in(0,3,5,6,23)else 2 if k in(2,4,14,15)else 1;need(len(row['queries'])==count,'Exact synchronous typed query count')
  for n,q in enumerate(row['queries']):
   support.typed(q,{'model':str,'index':int,'index_valid':int,'now_ms':int,'current_before':int,'current_after':int,'status':int,'reply_length':int});valid=int(k not in(7,8,9));value=-1 if k==10 else 2147483647 if k==11 else 1 if n==1 and k in(4,14,15)else 0;status=0 if 7<=k<=12 or k in(16,22)else 2 if k==17 else 1;length=0 if k==19 else 127 if k==21 else 128 if 7<=k<=12 or k in(16,17,20)else 8 if value==1 else 9
   need(q=={'model':''if k==12 else'fixture','index':value,'index_valid':valid,'now_ms':50 if k==15 and n==1 else 0,'current_before':1,'current_after':0 if k==22 else 1,'status':status,'reply_length':length},'Exact model/index/current/result transport; no genuine model resolution claim')
 expected={'schema':1,'status':'passed','groups':48,'GAME_authority':False,'genuine_model_resource_acceptance':False,'INIT_or_Actor_acceptance':False,'full_GAME_tick_claim':False,'production_speed_claim':False};support.typed(rows[-1],{k:type(v)for k,v in expected.items()});need(rows[-1]==expected,'Exact bounded existing-contract completion');return {'source':rows[0],'cases':rows[1:-1],'result':rows[-1]}


def main():
 parser=argparse.ArgumentParser(description=__doc__);group=parser.add_mutually_exclusive_group(required=True);group.add_argument('--build-dir',type=Path);group.add_argument('--reuse-build',type=Path);parser.add_argument('--output',type=Path);parser.add_argument('--asan',action='store_true');parser.add_argument('--build-only',action='store_true');args=parser.parse_args()
 if os.name!='nt':parser.error('Windows only')
 if args.reuse_build and(args.asan or args.build_only or not args.output):parser.error('Reuse requires output and no build options')
 if args.build_dir and(os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl')or not shutil.which('link')):parser.error('Use initialized MSVC x86 environment')
 directory=(args.output if args.reuse_build else args.build_dir).resolve()
 if directory==ROOT or directory in ROOT.parents or directory.is_relative_to(ROOT/'src')or directory.is_relative_to(ROOT/'.git')or(args.reuse_build and(directory==args.reuse_build.resolve()or directory.is_relative_to(args.reuse_build.resolve())))or(directory.exists()and(not directory.is_dir()or any(directory.iterdir()))):parser.error('Fresh disjoint safe output required')
 directory.mkdir(parents=True,exist_ok=True);report={'schema':1,'status':'running','steps':[],'existing_contract':True,'current_only':True,'original_resource_access':False,'production_speed_claim':False}
 try:
  builddir=args.reuse_build.resolve()if args.reuse_build else directory
  if not args.reuse_build:build(builddir,args.asan,report)
  before=verify_inputs(builddir);report['inputs']=before
  if not args.build_only:
   step=w.measure([str(builddir/EXE),'run'],directory,'native',w.windows_api(),timeout=60);step['phase']='native';report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes(),'Actual existing-contract native exit/stderr');report['validation']=validate_output(Path(step['stdout']).read_text(),before['manifest'])
  need(same(verify_inputs(builddir),before),'Frozen compiled inputs after component');report['status']='passed'
 except BaseException as ex:report.update(status='failed',error=type(ex).__name__+': '+str(ex));raise
 finally:save(directory/'report.json',report)
 print('PASS '+str(directory/'report.json'))
if __name__=='__main__':main()
