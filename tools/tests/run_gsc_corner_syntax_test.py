"""One whole original Corner module: public compile-only syntax, no link/runtime.
Exact private original bytes and errors never enter published payloads.
"""
import argparse,ast,hashlib,json,os,re,shutil,stat,subprocess,sys,types,zipfile
from pathlib import Path
import run_gsc_move_delta_resource_test as support

ROOT=support.ROOT
w=support.w
need,pin,sha,same,save,load=w.require,w.pin,w.sha,w.same,w.save,support.load
PARENT='2a11dac747bd4c3f4e3f97b51b4f7ecbf9e76eed'
TREE='0fe962e5eb7495f8727f177ddc42b0a228895658'
SOURCE=ROOT/'tools/tests/gsc_corner_syntax_test.c'
PLAN=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0048/corner-syntax-case-plan.json'
MANIFEST='gsc-corner-syntax-manifest.json'
EXE='gsc-corner-syntax.exe'
HEADER='gsc_corner_syntax_build.h'
MAP='gsc-corner-syntax.map'
RESOURCE='private-source-inputs.json'
GROUPS=('whole_original_compile_owned_IR','public_function_and_audit_copies','Rambo39_indexed_arguments','Attack43_whole_table_relation','positive_guard37_AST_key_relation','GetMoveDelta270_argument_shape')


def boundary():
 p=load(PLAN);need(p['source_parent']==PARENT and p['production_src_tree']==TREE and p['groups']==list(GROUPS)and p['groups_per_configuration']==6 and p['original_Program_compiles_per_configuration']==1,'Frozen six-group compile-only plan');need(w.git_output('branch','--show-current')=='optimization/native-game-runtime'and subprocess.run(['git','merge-base','--is-ancestor',PARENT,'HEAD'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE).returncode==0,'Owned branch and accepted parent');need(w.actual_src_tree()==TREE,'Exact unchanged production tree');return {'source_parent':PARENT,'source_HEAD':w.git_output('rev-parse','HEAD'),'production_src_tree':TREE,'compiled_src_tree':TREE,'current_only':True,'existing_contract':True}


def sources():return[SOURCE,*[ROOT/'src/game/cod1_gsc'/n for n in('gsc_fixture.c','gsc_session.c','gsc_native_imports.c')]]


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
 return sorted(seen|{SOURCE,PLAN,support.CENSUS,w.REFERENCE,Path(sys.executable).resolve()},key=lambda p:str(p).casefold())


def orchestration():
 # Exact accepted function code; only isolated orchestration globals are rebound.
 scope=dict(vars(support));scope.update({k:globals()[k]for k in('ROOT','PARENT','TREE','SOURCE','HEADER','MAP','EXE','sources')})
 for name in('commands','capture','parent_equivalence'):
  old=getattr(support,name);need(old.__closure__ is None,'No hidden shared-helper closure');scope[name]=types.FunctionType(old.__code__,scope,name,old.__defaults__)
 return scope


def syntax_tokens():
 p=ROOT/'src/game/cod1_gsc/gsc_fixture.c';raw=p.read_bytes();m=re.search(rb'enum\s*\{\s*T_EOF\s*=\s*256\s*,(.*?)\};',raw,re.S);need(m is not None,'Existing parser token enum');values={'T_EOF':256};n=256
 for part in m.group(1).split(b','):
  name=part.strip().decode('ascii');need(re.fullmatch(r'T_[A-Z_]+',name)is not None,'Bounded simple current enum spelling');n+=1;values[name]=n
 need(set(('T_AND','T_NE')).issubset(values),'Current internal fixture tokens available');return {'source':pin(p),'enum_sha256':hashlib.sha256(m.group(0)).hexdigest(),'values':{k:values[k]for k in('T_AND','T_NE')},'scope':'Internal existing fixture tokens only, not public native CoD opcode or new ABI.'}


def header(bid,configuration):
 t=syntax_tokens()['values'];return ('#define CS_BUILD_ID "'+bid+'"\n#define CS_CONFIGURATION "'+configuration+'"\n#define CS_AND_TOKEN '+str(t['T_AND'])+'\n#define CS_NE_TOKEN '+str(t['T_NE'])+'\n').encode()


def build(d,asan,report):
 b=boundary();helpers=orchestration();compiler=str(Path(shutil.which('cl')).resolve());linker=str(Path(shutil.which('link')).resolve());ref=load(w.REFERENCE);need(sha(compiler)==ref['compiler']['sha256']and sha(linker)==ref['linker']['sha256'],'Exact accepted MSVC toolchain');lib=next((Path(p)/'kernel32.lib'for p in os.environ['LIB'].split(';')if(Path(p)/'kernel32.lib').is_file()),None);need(lib is not None,'Explicit kernel32.lib');cc,link=helpers['commands'](d,compiler,linker,str(lib.resolve()),asan)
 identity={'schema':1,**b,'asan':asan,'configuration':'asan'if asan else'plain','source_mode':'whole-current-three-GSC-TUs-public-prelink-syntax-no-overlay-or-seam','test_sources':[pin(p)for p in tool_sources()],'internal_parser_tokens':syntax_tokens(),'compiler':pin(compiler),'linker':pin(linker),'explicit_library':pin(lib),'compile_commands':cc,'link_command':link,'environment':{n:os.environ.get(n,'')for n in('VCToolsInstallDir','WindowsSdkDir','INCLUDE','LIB','VSCMD_ARG_TGT_ARCH')},'implicit_libraries':'MSVC/SDK CRT context, not exhaustively byte-pinned','ASan_scope':'Fresh test main plus all three whole production GSC TUs. Only compile/public syntax executes; no Runtime, GAME or ENGINE instrumentation claim.'}
 bid=w.digest(identity);(d/HEADER).write_bytes(header(bid,identity['configuration']));(d/'dependencies').mkdir();save(d/MANIFEST,{'identity':identity,'build_id':bid})
 for index,command in enumerate(cc):
  step=w.measure(command,d,'compile-'+str(index),w.windows_api(),timeout=180);step['phase']='compile';report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out']and not Path(step['stderr']).read_bytes(),'Whole production/main compile exit/stderr')
 step=w.measure(link,d,'link',w.windows_api(),timeout=180);step['phase']='link';report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out']and not Path(step['stderr']).read_bytes(),'Whole-object link exit/stderr');w.require_x86(d/EXE);runtime=None
 if asan:
  p=Path(compiler).parent/'clang_rt.asan_dynamic-i386.dll';runtime=pin(p);shutil.copy2(p,d/p.name);need(sha(d/p.name)==runtime['sha256'],'Exact ASan runtime copy')
 readsets=helpers['capture'](d);proof=helpers['parent_equivalence'](readsets);save(d/'parent-source-equivalence.json',proof);m={'identity':identity,'build_id':bid,'capture':readsets,'parent_equivalence':proof,'parent_equivalence_pin':pin(d/'parent-source-equivalence.json'),'objects':[pin(d/(p.stem+'.obj'))for p in sources()],'binary':pin(d/EXE),'map':pin(d/MAP),'asan_runtime':runtime};save(d/MANIFEST,m);return m


def verify_inputs(directory):
 d=Path(directory).resolve();m=load(d/MANIFEST);i=m['identity'];need(i['current_only']is True and i['existing_contract']is True and type(i['asan'])is bool and i['configuration']==('asan'if i['asan']else'plain')and w.digest(i)==m['build_id'],'Typed current-only syntax identity');need(boundary()['production_src_tree']==i['production_src_tree']==i['compiled_src_tree']and i['source_parent']==PARENT,'Frozen unchanged production source identity')
 for p in i['test_sources']+[i['compiler'],i['linker'],i['explicit_library'],m['binary'],m['map'],*m['objects']]:need(pin(p['path'])==p,'Pinned source/tool/artifact changed')
 helpers=orchestration();need([p['path']for p in i['test_sources']]==[str(p.resolve())for p in tool_sources()]and helpers['commands'](d,i['compiler']['path'],i['linker']['path'],i['explicit_library']['path'],i['asan'])==(i['compile_commands'],i['link_command']),'Exact transitive owned tool set/commands');readsets=helpers['capture'](d);need(same(readsets,m['capture'])and same(syntax_tokens(),i['internal_parser_tokens']),'Actual compiler readsets/internal-token derivation unchanged');need((d/HEADER).read_bytes()==header(m['build_id'],i['configuration']),'Exact generated build/token header')
 proof=helpers['parent_equivalence'](readsets);need(same(proof,m['parent_equivalence'])and same(load(d/'parent-source-equivalence.json'),proof)and pin(d/'parent-source-equivalence.json')==m['parent_equivalence_pin'],'Whole actual compiler input parent-byte equality');primary=next(x for x in readsets if Path(x['data']['Data']['Source']).resolve()==SOURCE);included={Path(x['path']).resolve()for x in primary['inputs']};need(all(p.resolve()in included for p in(ROOT/'src/game/cod1_gsc/gsc_fixture.h',d/HEADER)),'Actual public API/identity headers in main readset')
 if m['asan_runtime']:need(pin(m['asan_runtime']['path'])==m['asan_runtime']and sha(d/Path(m['asan_runtime']['path']).name)==m['asan_runtime']['sha256'],'Exact source/copied ASan runtime')
 return {'manifest':m,'manifest_pin':pin(d/MANIFEST)}


def prepare_resources(d,main):
 paths,before=support.support.originals(main);spec=load(PLAN)['original_source'];key=spec['key'];winner=None
 for order,p in enumerate(paths):
  with zipfile.ZipFile(p)as z:
   matches=[x for x in z.infolist()if x.filename.replace('\\','/').replace(':','/').casefold()==key];need(len(matches)<=1,'Unambiguous selected original module in archive')
   if matches:winner=(p,order,matches[0].filename,matches[0].CRC,matches[0].file_size)
 need(winner is not None,'Winning bounded whole original module');archive,order,member,crc,size=winner
 with zipfile.ZipFile(archive)as z:data=z.read(member)
 identity={'key':key,'archive':archive.name,'archive_order':order,'bytes':size,'CRC32':f'{crc:08x}','sha256':hashlib.sha256(data).hexdigest()};need(identity==spec and len(data)==size,'Exact saved winning whole-module identity, no transform or new census');private=d/'private-originals';need(not private.exists(),'Fresh private original source directory');private.mkdir();target=private/'corner.gsc';target.write_bytes(data);target.chmod(stat.S_IREAD)
 _,after=support.support.originals(main);need(before==after,'Original all16PK3 unchanged across bounded intake');r={'schema':1,'source_parent':PARENT,'production_src_tree':TREE,'scope':'One exact winning WHOLE original corner module, read only for public compile-only Program syntax. No source transform, snippets, alternate profile or fallback.','private_directory':str(private.resolve()),'private_file':pin(target),'private_readonly':not bool(target.stat().st_mode&stat.S_IWRITE),'winning_member':{**identity,'member':member},'archives_before':before,'archives_after':after,'original_assets_unchanged':True,'private_inputs_retained':True,'commercial_payloads_published':False,'original_GSC_read':True,'Runtime_or_Session_execution':False,'GAME_or_Actor_authority':False};save(d/RESOURCE,r);verify_resources(d);return r


def verify_resources(directory):
 d=Path(directory).resolve();r=load(d/RESOURCE);private=d/'private-originals';need(r['source_parent']==PARENT and r['production_src_tree']==TREE and Path(r['private_directory']).resolve()==private and r['archives_before']==r['archives_after']and r['original_assets_unchanged']is True and r['private_inputs_retained']is True and r['commercial_payloads_published']is False and r['original_GSC_read']is True and r['Runtime_or_Session_execution']is False and r['GAME_or_Actor_authority']is False,'Exact bounded retained/no-authority original source receipt');need({p.name for p in private.iterdir()}=={'corner.gsc'},'Only one original module privately retained');p=Path(r['private_file']['path']).resolve();need(p==private/'corner.gsc'and pin(p)==r['private_file']and r['private_readonly']is True and not bool(p.stat().st_mode&stat.S_IWRITE),'Exact readonly original private bytes');need({k:v for k,v in r['winning_member'].items()if k!='member'}==load(PLAN)['original_source']and r['private_file']['bytes']==r['winning_member']['bytes']and r['private_file']['sha256']==r['winning_member']['sha256'],'Private bytes match selected original member');return {'receipt':r,'receipt_pin':pin(d/RESOURCE)}


def validate_output(text,m,resource):
 def unique(pairs):
  out={}
  for key,value in pairs:need(key not in out,'Duplicate native JSON key');out[key]=value
  return out
 lines=text.splitlines();need([x.split(' ',1)[0]for x in lines]==['CS_SOURCE']+['CS_CASE']*6+['CS_RESULT'],'Exact six native syntax-group markers');rows=[json.loads(x.split(' ',1)[1],object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('NonfiniteJSON')))for x in lines]
 expected={'schema':1,'build_id':m['build_id'],'configuration':m['identity']['configuration'],'pointer_bytes':4,'current_only':True,'constructor':'gsc_program_create_with_modules','original_whole_modules':1,'link_calls':0,'Runtime_or_Session_objects':0,'CFG_inspection':False,'original_payload_output':False};support.support.typed(rows[0],{k:type(v)for k,v in expected.items()});need(rows[0]==expected,'Exact compile-only constructor/source/no-authority classification');need(resource['winning_member']['sha256']==load(PLAN)['original_source']['sha256'],'Output bound to exact private original source')
 fields={k:int for k in('schema','case','argc','kind0','kind1','kind2','binding','issues','key_line','conjuncts','positive_defined','less_than','not_equal')};fields.update(name=str,same_table_or_key=bool,uncommitted=bool)
 expected_rows=((-1,-1,-1,-1,-1,0,-1,False,0,0,0,0),(-1,-1,-1,-1,-1,0,-1,False,0,0,0,0),(2,9,9,-1,1,0,39,True,0,0,0,0),(3,4,4,2,1,0,-1,True,0,0,0,0),(1,9,-1,-1,-1,0,37,True,3,1,1,1),(3,4,1,1,0,1,-1,False,0,0,0,0))
 keys=('argc','kind0','kind1','kind2','binding','issues','key_line','same_table_or_key','conjuncts','positive_defined','less_than','not_equal')
 for n,row in enumerate(rows[1:-1]):
  support.support.typed(row,fields);need(row['schema']==1 and row['case']==n and row['name']==GROUPS[n]and row['uncommitted']is True,'Exact finite group identity and no committed binding');need(tuple(row[k]for k in keys)==expected_rows[n],'Exact public function/call/positive-key expression shapes, no CFG assertion')
 expected={'schema':1,'status':'passed','groups':6,'original_Program_compiles':1,'Program_objects':1,'link_calls':0,'Runtime_or_Session_objects':0,'public_AST_key_relation':True,'CFG_or_dominance_proof':False,'original_native_binding_acceptance':False,'GAME_or_Actor_authority':False,'production_speed_claim':False};support.support.typed(rows[-1],{k:type(v)for k,v in expected.items()});need(rows[-1]==expected,'Exact bounded original syntax completion');return {'source':rows[0],'cases':rows[1:-1],'result':rows[-1]}


def main():
 parser=argparse.ArgumentParser(description=__doc__);group=parser.add_mutually_exclusive_group(required=True);group.add_argument('--build-dir',type=Path);group.add_argument('--reuse-build',type=Path);parser.add_argument('--output',type=Path);parser.add_argument('--game-main',type=Path,default=support.support.DEFAULT_MAIN);parser.add_argument('--asan',action='store_true');parser.add_argument('--build-only',action='store_true');args=parser.parse_args()
 if os.name!='nt':parser.error('Windows only')
 if args.reuse_build and(args.asan or args.build_only or not args.output):parser.error('Reuse requires output and no build options')
 if args.build_dir and(os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl')or not shutil.which('link')):parser.error('Use initialized MSVC x86 environment')
 directory=(args.output if args.reuse_build else args.build_dir).resolve()
 if directory==ROOT or directory in ROOT.parents or directory.is_relative_to(ROOT/'src')or directory.is_relative_to(ROOT/'.git')or not directory.is_relative_to(ROOT/'build/native-game-runtime/iteration-0048')or(args.reuse_build and(directory==args.reuse_build.resolve()or directory.is_relative_to(args.reuse_build.resolve())))or(directory.exists()and(not directory.is_dir()or any(directory.iterdir()))):parser.error('Fresh disjoint E50 output required')
 directory.mkdir(parents=True,exist_ok=True);report={'schema':1,'status':'running','steps':[],'current_only':True,'production_speed_claim':False,'original_resource_access':False,'original_payloads_published':False}
 try:
  d=args.reuse_build.resolve()if args.reuse_build else directory
  if not args.reuse_build:build(d,args.asan,report)
  before=verify_inputs(d);report['inputs']=before
  if not args.build_only:
   resource=verify_resources(d)['receipt']if args.reuse_build else prepare_resources(d,args.game_main);report['original_resource_access']=True;report['resource_inputs']=verify_resources(d)
   step=w.measure([str(d/EXE),'run',resource['private_file']['path']],directory,'native',w.windows_api(),timeout=60);step['phase']='native';report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes(),'Actual whole-original public-syntax child exit/stderr');report['validation']=validate_output(Path(step['stdout']).read_text(),before['manifest'],resource)
   _,after=support.support.originals(args.game_main);need(after==resource['archives_before'],'Original all16PK3 unchanged before/after actual component');need(same(verify_resources(d),report['resource_inputs']),'Retained private source unchanged after component')
  need(same(verify_inputs(d),before),'Frozen compiled sources/inputs after component');report['status']='passed'
 except BaseException as ex:report.update(status='failed',error=type(ex).__name__+': '+str(ex));raise
 finally:save(directory/'report.json',report)
 print('PASS '+str(directory/'report.json'))
if __name__=='__main__':main()
