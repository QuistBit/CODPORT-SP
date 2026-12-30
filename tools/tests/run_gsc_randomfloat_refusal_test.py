"""Current-only RF1 diagnostics plus unchanged E0041 typed reference main.
Two mains share whole production GSC objects. The VM uses EXACT existing E0041
whole-TU include plus append-only owned Runtime counter seam; no body overlay.
"""
import argparse,ast,hashlib,json,os,re,shutil,subprocess,sys
from pathlib import Path
import run_gsc_float32_randomfloat_test as reference
ROOT=reference.ROOT
w=reference
need,pin,sha,same,save=w.require,w.pin,w.sha,w.same,w.save
def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
PARENT='df334ce2485c5ad10b07ad34272cba5164a6bd3e'
TREE='0fe962e5eb7495f8727f177ddc42b0a228895658'
SOURCE=ROOT/'tools/tests/gsc_randomfloat_refusal_test.c'
REFERENCE_SOURCE=ROOT/'tools/tests/gsc_float32_randomfloat_test.c'
PLAN=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0046/randomfloat-refusal-case-plan.json'
SCHEMA=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0046/randomfloat-refusal-schema.json'
MANIFEST='gsc-randomfloat-refusal-manifest.json'
EXES={'diagnostic':'gsc-randomfloat-refusal.exe','reference':'gsc-float32-randomfloat.exe'}
PROGRAMS=('typed_integer513','typed_string_casefold','typed_vector','typed_localized_string','typed_empty_array','binary_first_left_failure','binary_first_right_failure','depth49','typed_tiny_float','native_string_query_shape','dependency_owner','long_module_capacity','retry_and_postreset','atomic_small_buffers','unrelated_unknown','default_mode_off','alternate_profile_copy')
REFERENCE_SHA='7abc6a89c4bf1aa4f52149650655fa26f9e6b4a79df4465e49e06924235fc875'


def boundary():
 plan=load(PLAN);need(plan['source_parent']==PARENT and plan['production_src_tree']==TREE and plan['Program_groups']==list(PROGRAMS)and plan['diagnostic_groups_per_configuration']==25,'Frozen25 diagnostic plan');need(pin(SCHEMA)['sha256']=='227125d8df80dbd94ed478f818ca82ed4da460e16c971000ac8e923c8d6509c3','Frozen RF1 private schema')
 need(w.git_output('branch','--show-current')=='optimization/native-game-runtime'and subprocess.run(['git','merge-base','--is-ancestor',PARENT,'HEAD'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE).returncode==0,'Owned branch and accepted parent');need(w.actual_src_tree()==TREE,'Exact frozen diagnostic-only production source');return {'source_parent':PARENT,'source_HEAD':w.git_output('rev-parse','HEAD'),'production_src_tree':TREE,'compiled_src_tree':TREE,'current_only':True,'existing_contract':True}


def sources(d):return[SOURCE,REFERENCE_SOURCE,d/'gsc_float32_randomfloat_vm.c',ROOT/'src/game/cod1_gsc/gsc_session.c',ROOT/'src/game/cod1_gsc/gsc_native_imports.c']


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
 return sorted(seen|{SOURCE,REFERENCE_SOURCE,PLAN,SCHEMA,w.REFERENCE,Path(sys.executable).resolve()},key=lambda p:str(p).casefold())


def commands(d,compiler,linker,lib,asan):
 g=ROOT/'src/game/cod1_gsc';flags=['/nologo','/c','/O2','/Ob1','/Oy-','/MD','/GS','/Gy','/W3','/fp:precise','/TC','/std:c11','/arch:SSE2','/DWIN32','/DNDEBUG','/D_CRT_SECURE_NO_WARNINGS','/I'+str(g),'/I'+str(d)]+(['/fsanitize=address','/Zi']if asan else['/GL'])
 compile=[[compiler,*flags,str(p),'/Fo:'+str(d/(p.stem+'.obj')),'/sourceDependencies',str(d/'dependencies')]for p in sources(d)];shared=[d/(p.stem+'.obj')for p in sources(d)[2:]];links={}
 for unit,main in(('diagnostic',SOURCE),('reference',REFERENCE_SOURCE)):
  links[unit]=[linker,'/NOLOGO','/MACHINE:X86','/SUBSYSTEM:CONSOLE','/DYNAMICBASE:NO','/INCREMENTAL:NO','/OPT:REF','/STACK:8388608',str(d/(main.stem+'.obj')),*map(str,shared),lib,'/OUT:'+str(d/EXES[unit]),'/MAP:'+str(d/(unit+'.map'))]+(['/DEBUG']if asan else['/LTCG'])
 return compile,links


def capture(d):
 rows=[]
 for p in sorted((d/'dependencies').glob('*.json')):
  data=load(p);src=Path(data['Data']['Source']).resolve();need(src in sources(d),'Actual allowed compiler Source');rows.append({'record':pin(p),'data':data,'inputs':[pin(q)for q in[src,*data['Data']['Includes']]]})
 need(sorted(x['data']['Data']['Source'].casefold()for x in rows)==sorted(str(p).casefold()for p in sources(d)),'Exact five actual main/shared GSC TU Sources');return rows


def generated(d,identity,bid):
 factory,origins=w.factory_source(False);wrapper=w.vm_wrapper(False)
 headers={'gsc_float32_randomfloat_build.h':('#define RF32_BUILD_ID "'+bid+'"\n#define RF32_CONFIGURATION "'+identity['configuration']+'"\n#define RF32_AVAILABLE 1\n').encode(),'gsc_randomfloat_refusal_build.h':('#define RD_BUILD_ID "'+bid+'"\n#define RD_CONFIGURATION "'+identity['configuration']+'"\n').encode()}
 files={**headers,'gsc_float32_randomfloat_factory.inc':factory,'gsc_float32_randomfloat_vm.c':wrapper};return files,origins


def build(d,asan,report):
 b=boundary();need(sha(REFERENCE_SOURCE)==REFERENCE_SHA,'Unchanged published E0041 main');compiler=str(Path(shutil.which('cl')).resolve());linker=str(Path(shutil.which('link')).resolve());toolchain=load(w.REFERENCE);need(sha(compiler)==toolchain['compiler']['sha256']and sha(linker)==toolchain['linker']['sha256'],'Accepted exact toolchain');lib=next((Path(p)/'kernel32.lib'for p in os.environ['LIB'].split(';')if(Path(p)/'kernel32.lib').is_file()),None);need(lib is not None,'Explicit kernel32.lib');compile,links=commands(d,compiler,linker,str(lib.resolve()),asan);factory,origins=w.factory_source(False);wrapper=w.vm_wrapper(False)
 identity={'schema':1,**b,'asan':asan,'configuration':'asan'if asan else'plain','test_sources':[pin(p)for p in tool_sources()],'private_wire_schema':pin(SCHEMA),'reference_main':pin(REFERENCE_SOURCE),'reference_existing_API_available':True,'reference_stdout_candidate_boolean':'Historical E0041 feature availability only; preserved raw stdout, not an E0048 new API/source A/B label.','factory_origins':origins,'factory_sha256':hashlib.sha256(factory).hexdigest(),'wrapper_sha256':hashlib.sha256(wrapper).hexdigest(),'wrapper_generator':pin(w.__file__),'test_counter_seam':'EXACT existing whole-production-VM include plus append-only RF32_TestSetNextOp; owned Runtime only, no GAME owner writes; diagnostic main never calls it.','source_mode':'whole-current-production-include-plus-exact-existing-owned-counter-test-seam','compiler':pin(compiler),'linker':pin(linker),'explicit_library':pin(lib),'compile_commands':compile,'link_commands':links,'environment':{n:os.environ.get(n,'')for n in('VCToolsInstallDir','WindowsSdkDir','INCLUDE','LIB','VSCMD_ARG_TGT_ARCH')},'ASan_scope':'Both fresh mains and all three shared whole GSC TUs; no GAME host/ENGINE instrumentation claim'}
 bid=w.digest(identity);files,_=generated(d,identity,bid)
 for name,data in files.items():(d/name).write_bytes(data)
 (d/'dependencies').mkdir();save(d/MANIFEST,{'identity':identity,'build_id':bid})
 for index,command in enumerate(compile):
  step=w.measure(command,d,'compile-'+str(index),w.windows_api(),timeout=180);step['phase']='compile';report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out']and not Path(step['stderr']).read_bytes(),'Actual whole GSC/main compile exit/stderr')
 shared_before=[pin(d/(p.stem+'.obj'))for p in sources(d)[2:]]
 for unit,command in links.items():
  step=w.measure(command,d,'link-'+unit,w.windows_api(),timeout=180);step.update(phase='link',unit=unit);report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out']and not Path(step['stderr']).read_bytes(),'Actual shared-object link exit/stderr');w.require_x86(d/EXES[unit]);need([pin(d/(p.stem+'.obj'))for p in sources(d)[2:]]==shared_before,'Both mains reuse byte-identical shared objects')
 runtime=None
 if asan:
  p=Path(compiler).parent/'clang_rt.asan_dynamic-i386.dll';runtime=pin(p);shutil.copy2(p,d/p.name);need(sha(d/p.name)==runtime['sha256'],'Exact ASan runtime copy')
 m={'identity':identity,'build_id':bid,'capture':capture(d),'generated_inputs':[pin(d/name)for name in files],'objects':[pin(d/(p.stem+'.obj'))for p in sources(d)],'shared_objects':shared_before,'binaries':{unit:pin(d/name)for unit,name in EXES.items()},'maps':{unit:pin(d/(unit+'.map'))for unit in EXES},'asan_runtime':runtime};save(d/MANIFEST,m);return m


def verify_inputs(directory):
 d=Path(directory).resolve();m=load(d/MANIFEST);i=m['identity'];need(i['current_only']is True and i['existing_contract']is True and i['reference_existing_API_available']is True and type(i['asan'])is bool and i['configuration']==('asan'if i['asan']else'plain')and w.digest(i)==m['build_id'],'Typed current-only reference/diagnostic identity');need(boundary()['production_src_tree']==i['production_src_tree']==i['compiled_src_tree']and i['source_parent']==PARENT,'Frozen diagnostic-only source')
 for p in i['test_sources']+[i['compiler'],i['linker'],i['explicit_library'],*m['objects'],*m['generated_inputs'],*m['binaries'].values(),*m['maps'].values(),i['wrapper_generator']]:need(pin(p['path'])==p,'Pinned source/tool/artifact changed')
 need(sha(REFERENCE_SOURCE)==REFERENCE_SHA and [p['path']for p in i['test_sources']]==[str(p.resolve())for p in tool_sources()]and commands(d,i['compiler']['path'],i['linker']['path'],i['explicit_library']['path'],i['asan'])==(i['compile_commands'],i['link_commands']),'Unchanged E0041 main/exact transitive tool set/commands');files,origins=generated(d,i,m['build_id']);need(origins==i['factory_origins']and all((d/name).read_bytes()==data for name,data in files.items()),'Exact prior factory/wrapper methods and generated header bytes')
 need(hashlib.sha256(files['gsc_float32_randomfloat_factory.inc']).hexdigest()==i['factory_sha256']and hashlib.sha256(files['gsc_float32_randomfloat_vm.c']).hexdigest()==i['wrapper_sha256'],'Exact append-only owned counter seam generation');need([pin(d/(p.stem+'.obj'))for p in sources(d)[2:]]==m['shared_objects']and same(capture(d),m['capture']),'Actual same shared objects and Source/Include readsets')
 rows={Path(x['data']['Data']['Source']).resolve():{p['path']for p in x['inputs']}for x in m['capture']};g=ROOT/'src/game/cod1_gsc';need(all(str(p.resolve())in rows[d/'gsc_float32_randomfloat_vm.c']for p in(g/'gsc_fixture.c',g/'gsc_randomfloat_refusal.inc',g/'gsc_float32_randomfloat.h')),'Actual whole VM/current private receipt helper compiled, no body overlay')
 for main,header in((SOURCE,'gsc_randomfloat_refusal_build.h'),(REFERENCE_SOURCE,'gsc_float32_randomfloat_build.h')):need(all(str(p.resolve())in rows[main]for p in(g/'gsc_fixture.h',g/'gsc_session.h',d/header,d/'gsc_float32_randomfloat_factory.inc')),'Actual public APIs/generated factories/identity in both mains')
 if m['asan_runtime']:need(pin(m['asan_runtime']['path'])==m['asan_runtime']and sha(d/Path(m['asan_runtime']['path']).name)==m['asan_runtime']['sha256'],'Exact original/copied ASan runtime')
 return {'manifest':m,'manifest_pin':pin(d/MANIFEST)}


def fnv(text):
 value=2166136261
 for byte in text.encode('ascii'):value=((value^byte)*16777619)&0xffffffff
 return value


def diagnostic_output(text,m):
 def unique(pairs):
  out={}
  for key,value in pairs:need(key not in out,'Duplicate native JSON key');out[key]=value
  return out
 lines=text.splitlines();need([line.split(' ',1)[0]for line in lines]==['RD_SOURCE']+['RD_CASE']*25+['RD_RESULT'],'Exact25 diagnostic marker order/count');rows=[json.loads(line.split(' ',1)[1],object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('NonfiniteJSON')))for line in lines]
 expected={'schema':1,'build_id':m['build_id'],'configuration':m['identity']['configuration'],'pointer_bytes':4,'current_only':True,'error_text_only':True,'observer_API':False,'shared_exact_E41_owned_counter_seam':True,'counter_seam_calls':0,'GAME_authority':False,'original_asset_access':False};w.typed(rows[0],{k:type(v)for k,v in expected.items()});need(rows[0]==expected,'Exact diagnostic/no-authority source classification')
 fields={k:int for k in('schema','case','attempts','linked','prepared','runtime','started','advanced','post_reset_unknown','public_argc','public_kind','state','reads','releases','draws')};fields.update({k:bool for k in('syntax_unchanged','generic_prefix_preserved','canaries_preserved','has_program','has_runtime')});fields.update(name=str,category=str,backend=str,outputs=list,times=list,operations=list,receipts=list)
 receipt_fields={k:int for k in('owner','length','hash','flags','argc','kind','op','failed_kind','failed_op','tag','class','depth','path','reason','lanes','descriptor','modes','precision','rounding','profile_valid')};receipt_fields['prefix']=str
 kinds=(0,1,11,2,14,5,5,5,0,9,0,0,0,0,0,0,4)
 for index,row in enumerate(rows[1:-1]):
  w.typed(row,fields);program=index<17;sessionfail=index in(17,18);tail=index-19;sessionwait=index>=19 and tail%3==2;shadow=index>=19 and tail%3==1;name=PROGRAMS[index]if program else('session_refusal_256'if index==17 else'session_unrelated_unknown')if sessionfail else'session_wait'if sessionwait else'local_shadow'if shadow else'admitted_exact';category='program'if program else'session_failure'if sessionfail else'session_wait'if sessionwait else'runtime';backend='none'if index<19 else'legacy'if index<22 else'stack'
  need(row['schema']==1 and row['case']==index and row['name']==name and row['category']==category and row['backend']==backend,'Exact finite group/category/backend identity');failed=program or sessionfail
  want={'attempts':(2 if index in(11,12)else 5 if index==13 else 1)if program else 1 if sessionfail else 0,'linked':int(not failed),'prepared':0 if sessionfail else 1 if sessionwait else-1,'runtime':int(not failed),'started':-1 if failed else 1,'advanced':1 if sessionwait else-1,'post_reset_unknown':1 if program else-1,'public_argc':(2 if index==1 else 1)if program else-1,'public_kind':kinds[index]if program else-1,'state':5 if sessionfail else 4 if sessionwait else-1,'reads':1 if sessionfail or sessionwait else 0,'draws':0 if failed or shadow else 2 if sessionwait else 1}
  need(all(row[k]==v for k,v in want.items()),'Exact refusal/lifecycle/audit outcome');need(all(row[k]is True for k in('syntax_unchanged','generic_prefix_preserved','canaries_preserved'))and row['releases']==row['reads']and row['has_program']==row['has_runtime']==sessionwait,'Unchanged syntax/error-prefix/canaries and owned lifetime')
  out=[]if failed else[0x41100000]if shadow else[0x3e000000]*(2 if sessionwait else 1);need(all(type(v)is int for v in row['outputs'])and row['outputs']==out and row['times']==([]if failed or shadow else[0,50]if sessionwait else[0])and row['operations']==([]if failed or shadow else[1,2]if sessionwait else[1]),'Exact unchanged draw/effect/time/operation behavior')
  count=0 if index in(14,18)or index>=19 else 2 if index in(11,12)else 1;need(len(row['receipts'])==count,'Exactly failure-only whole receipts, no observer on admitted/unrelated/shadow')
  for number,q in enumerate(row['receipts']):
   w.typed(q,receipt_fields);k=index if program else 0;module='child'if k==10 else'diag/'+'a'*80 if k==11 else'diag/rf48';size=(48 if number==0 else 16)if k==11 else len(module);kind=kinds[k];op=43 if k in(5,6,7)else 45 if k==16 else 0;fkind=0 if k in(5,6,16)else-1 if k in(7,15)else kind;tag=1 if k in(0,5,6,10,11,12,13,16)else 0 if k==8 else-1;cls=4 if tag==1 else 3 if k==8 else 0;depth=49 if k==7 else 1 if k in(5,6,16)else 0;reason=6 if k in(1,2,3,4)else 4 if k==7 else 8 if k==9 else 1 if k==15 else 5;lanes=8 if reason==5 else 0
   expected={'owner':1 if k==10 else 0,'prefix':module[:size],'length':len(module),'hash':fnv(module),'flags':1 if k==11 else 0,'argc':2 if k==1 else 1,'kind':kind,'op':op,'failed_kind':fkind,'failed_op':0,'tag':tag,'class':cls,'depth':depth,'path':1 if k==6 else 0,'reason':reason,'lanes':lanes,'descriptor':-1,'modes':0 if k==15 else 7,'precision':0 if k==15 else 24 if k==16 else 53,'rounding':2 if k==16 else 0,'profile_valid':0 if k==15 else 1};need(q==expected,'Exact live mode/profile/owner/argc/first-failed path receipt')
 expected={'schema':1,'status':'passed','groups':25,'Program_refusal_groups':17,'Session_refusal_groups':2,'Runtime_execution_groups':4,'Session_wait_groups':2,'GAME_authority':False,'new_semantic_admission':False,'production_speed_claim':False};w.typed(rows[-1],{k:type(v)for k,v in expected.items()});need(rows[-1]==expected,'Exact diagnostic-only completion');return {'source':rows[0],'cases':rows[1:-1],'result':rows[-1]}


def validate_output(diag_text,reference_text,m):
 # Preserve the old RF32 SOURCE/candidate field exactly: this adapter means the
 # already accepted typed feature is enabled, never an E0048 source candidate.
 legacy={'build_id':m['build_id'],'identity':{'configuration':m['identity']['configuration'],'candidate':True}}
 return {'diagnostic':diagnostic_output(diag_text,m),'reference':w.validate_output(reference_text,legacy)}


def main():
 parser=argparse.ArgumentParser(description=__doc__);group=parser.add_mutually_exclusive_group(required=True);group.add_argument('--build-dir',type=Path);group.add_argument('--reuse-build',type=Path);parser.add_argument('--output',type=Path);parser.add_argument('--asan',action='store_true');parser.add_argument('--build-only',action='store_true');a=parser.parse_args()
 if os.name!='nt':parser.error('Windows only')
 if a.reuse_build and(a.asan or a.build_only or not a.output):parser.error('Reuse requires output and no build options')
 if a.build_dir and(os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl')or not shutil.which('link')):parser.error('Initialize MSVC x86 first')
 d=(a.output if a.reuse_build else a.build_dir).resolve()
 if d==ROOT or d in ROOT.parents or d.is_relative_to(ROOT/'src')or d.is_relative_to(ROOT/'.git')or(a.reuse_build and(d==a.reuse_build.resolve()or d.is_relative_to(a.reuse_build.resolve())))or(d.exists()and(not d.is_dir()or any(d.iterdir()))):parser.error('Fresh disjoint safe output required')
 d.mkdir(parents=True,exist_ok=True);report={'schema':1,'status':'running','steps':[],'current_only':True,'existing_contract':True,'original_resource_access':False,'production_speed_claim':False}
 try:
  b=a.reuse_build.resolve()if a.reuse_build else d
  if not a.reuse_build:build(b,a.asan,report)
  before=verify_inputs(b);report['inputs']=before
  if not a.build_only:
   texts={}
   for unit in('diagnostic','reference'):
    command=[str(b/EXES[unit])]+(['run']if unit=='diagnostic'else[]);step=w.measure(command,d,unit,w.windows_api(),timeout=60);step.update(phase='native',unit=unit);report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes(),'Actual '+unit+' exit/stderr');texts[unit]=Path(step['stdout']).read_text()
   report['validation']=validate_output(texts['diagnostic'],texts['reference'],before['manifest']);report['totals']={'diagnostic_groups':25,'reference_cases':88,'reference_domains':12,'reference_exhaustion':4,'reference_selector_checks':11,'reference_checks':115,'native_mains':2}
  need(same(verify_inputs(b),before),'Frozen compiled inputs after native mains');report['status']='passed'
 except BaseException as ex:report.update(status='failed',error=type(ex).__name__+': '+str(ex));raise
 finally:save(d/'report.json',report)
 print('PASS '+str(d/'report.json'))
if __name__=='__main__':main()
