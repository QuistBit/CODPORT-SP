"""Whole production VM/Session declaration metadata component; no GAME authority."""
import argparse,ast,hashlib,json,os,re,shutil,stat,subprocess,sys,tempfile,zipfile
from contextlib import contextmanager
from pathlib import Path
import run_gsc_float32_randomfloat_test as w
ROOT=w.ROOT
PARENT='b87c3f469655a537f4d0df3fc740443f53635340'
BASE_SRC='73dc8ae6befdfcec9b1cdab81f223295b60dd173'
SOURCE=ROOT/'tools/tests/gsc_declaration_namespace_test.c'
CONTROL=ROOT/'build/native-game-runtime/iteration-0041/control-source'
RECEIPT=ROOT/'build/native-game-runtime/iteration-0041/control-source-receipt.json'
PLAN=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0041/namespace-case-plan.json'
RESOURCE_REFERENCE=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0040/delta-census.json'
DEFAULT_MAIN=Path(r'C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/Main')
MANIFEST='gsc-declaration-namespace-manifest.json'
EXE='gsc-declaration-namespace.exe'
COMMON=('default_integer','default_namespace_refused','r211_metadata','r211_missing_leaf_refused','r211_retired_before_load','default_float_math_preserved')
SELECT=('zero_count_retry','over_count_retry','duplicate_names_retry','invalid_name_retry','unterminated_name_retry','malformed_ATR_retry','empty_ATR_retry','missing_certificate_retry','retired_certificate_retry','callback_descriptor_mutation_retry','callback_payload_owned_copy','callback_selector_reentry','error_descriptor_overlap_retry','payload_descriptor_overlap_retry','duplicate_selection_preserves','r211_before_new','new_before_r211','late_selection_preserves','actor_plan_before_namespace','namespace_before_actor_plan','callback_actor_plan_nonfatal','callback_result_two_retry')
RUNTIME=('one_copy_reload','two_context_wait','eight_catalogs','real_generic_human','retired_runtime_preparation','retired_wait','move_delta_preflight','scalar_profile_coexist','no_root_or_module_float_grant')
need=w.require
pin=w.pin
sha=w.sha
same=w.same
save=w.save

def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def side(control):return CONTROL if control else ROOT
def sources(control):
 g=side(control)/'src/game/cod1_gsc';return[SOURCE,g/'gsc_fixture.c',g/'gsc_session.c',g/'gsc_native_imports.c']
def boundary():
 need(w.git_output('branch','--show-current')=='optimization/native-game-runtime','Owned branch')
 need(subprocess.run(['git','merge-base','--is-ancestor',PARENT,'HEAD'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE).returncode==0,'Accepted parent ancestry')
 return {'source_parent':PARENT,'source_HEAD':w.git_output('rev-parse','HEAD'),'actual_current_src_tree':w.actual_src_tree(),'control_src_tree':BASE_SRC}
def control_receipt():
 r=load(RECEIPT);need(r['source_parent']==PARENT and r['src_tree']==BASE_SRC and Path(r['control_source_root']).resolve()==CONTROL and r['file_count']==1842 and r['source_mode']=='complete-immutable-parent-src-tree-no-overlays','Complete immutable parent source identity')
 need(pin(r['archive']['path'])==r['archive'],'Immutable complete parent archive');need(len(r['records'])==1842 and len({x['path']for x in r['records']})==1842,'Exact full parent inventory')
 for x in r['records']:
  p=CONTROL/x['path'];need(p.resolve().is_relative_to(CONTROL)and p.is_file()and p.stat().st_size==x['bytes']and sha(p)==x['sha256'],'Immutable complete parent bytes')
 return pin(RECEIPT)
def tool_sources():
 todo=[Path(__file__).resolve()];seen=set();folder=ROOT/'tools/tests'
 while todo:
  p=todo.pop()
  if p in seen:continue
  seen.add(p)
  for n in ast.walk(ast.parse(p.read_bytes())):
   names=[x.name.split('.')[0]for x in n.names]if isinstance(n,ast.Import)else[n.module.split('.')[0]]if isinstance(n,ast.ImportFrom)and n.module and not n.level else[]
   for name in names:
    q=folder/(name+'.py')
    if q.is_file()and q not in seen:todo.append(q)
 return sorted(seen|{SOURCE,PLAN,RECEIPT,RESOURCE_REFERENCE,w.REFERENCE,Path(sys.executable).resolve()},key=lambda p:str(p).casefold())
def factory(control):
 p=side(control)/'src/game/cod1_gsc/gsc_session.c';s=p.read_text();m=re.search(r'^GscSession\s*\*gsc_session_create_with_dynamic_randomfloat\((.*?)\)\s*\{',s,re.M|re.S);need(m is not None,'Actual public constructor signature');names=[re.search(r'([A-Za-z_]\w*)\s*$',v).group(1)for v in m.group(1).split(',')]
 supplied={'host':'&host','entities':'&entities','access':'&access','controls':'&controls','console':'&console','native_queries':'&native','randomfloat':'&randomfloat','err':'t->error','cap':'sizeof(t->error)'};args=[supplied.get(n,'NULL')for n in names]
 data=('static GscSession*make_session(Trial*t){\n GscEntityHost entities={t,lookup,record,validate};GscEntityAccessHost access={0};GscEntityControlHost controls={0};controls.user=t;controls.setorigin=record;\n GscSessionHost host={1,t,read_source,release_source,fog};GscSessionConsoleHost console={t,console_gate,console_emit,console_emit};GscSessionNativeQueryHost native={t,query};GscSessionRandomFloatHost randomfloat={t,draw};\n return gsc_session_create_with_dynamic_randomfloat('+','.join(args)+');\n}\n').encode()
 return data,{'source':pin(p),'function':'gsc_session_create_with_dynamic_randomfloat','signature':m.group(0)[:-1],'parameters':names,'arguments':args}
def commands(d,compiler,linker,lib,asan,control):
 g=side(control)/'src/game/cod1_gsc';flags=['/nologo','/c','/O2','/Ob1','/Oy-','/MD','/GS','/Gy','/W3','/fp:precise','/TC','/std:c11','/arch:SSE2','/DWIN32','/DNDEBUG','/D_CRT_SECURE_NO_WARNINGS','/I'+str(g),'/I'+str(d)]+(['/fsanitize=address','/Zi']if asan else['/GL'])
 compile=[[compiler,*flags,str(p),'/Fo:'+str(d/(p.stem+'.obj')),'/sourceDependencies',str(d/'dependencies')]for p in sources(control)]
 link=[linker,'/NOLOGO','/MACHINE:X86','/SUBSYSTEM:CONSOLE','/DYNAMICBASE:NO','/INCREMENTAL:NO','/OPT:REF','/STACK:8388608',*[str(d/(p.stem+'.obj'))for p in sources(control)],lib,'/OUT:'+str(d/EXE),'/MAP:'+str(d/'gsc-declaration-namespace.map')]+(['/DEBUG']if asan else['/LTCG'])
 return compile,link
def capture(d,control):
 rows=[]
 for p in sorted((d/'dependencies').glob('*.json')):
  v=load(p);src=Path(v['Data']['Source']).resolve();need(src in sources(control),'Actual allowed compiler Source');rows.append({'record':pin(p),'data':v,'inputs':[pin(q)for q in[src,*v['Data']['Includes']]]})
 need(sorted(x['data']['Data']['Source'].casefold()for x in rows)==sorted(str(p).casefold()for p in sources(control)),'Exact actual four-TU compiler multiset');return rows
def build(d,asan,control,report):
 b=boundary();receipt=control_receipt();compiler=str(Path(shutil.which('cl')).resolve());linker=str(Path(shutil.which('link')).resolve());ref=load(w.REFERENCE);need(sha(compiler)==ref['compiler']['sha256']and sha(linker)==ref['linker']['sha256'],'Accepted exact toolchain');lib=next((Path(p)/'kernel32.lib'for p in os.environ['LIB'].split(';')if(Path(p)/'kernel32.lib').is_file()),None);need(lib is not None,'Explicit kernel32.lib');compile,link=commands(d,compiler,linker,str(lib.resolve()),asan,control);fact,origin=factory(control)
 identity={'schema':1,'asan':asan,'candidate':not control,'configuration':'asan'if asan else'plain',**b,'compiled_src_tree':BASE_SRC if control else b['actual_current_src_tree'],'source_mode':'whole-immutable-parent-TUs-and-headers'if control else'whole-current-production-TUs-and-headers','test_sources':[pin(p)for p in tool_sources()],'control_source_receipt':receipt,'factory':origin,'factory_sha256':hashlib.sha256(fact).hexdigest(),'compiler':pin(compiler),'linker':pin(linker),'explicit_library':pin(lib),'compile_commands':compile,'link_command':link,'environment':{n:os.environ.get(n,'')for n in('VCToolsInstallDir','WindowsSdkDir','INCLUDE','LIB','VSCMD_ARG_TGT_ARCH')},'implicit_libraries':'MSVC/SDK CRT context, not exhaustively byte-pinned','ASan_scope':'Fresh main plus all three actual GSC TUs in ASan configuration; no full GAME/retail code instrumentation claim'}
 bid=w.digest(identity);header=('#define NS_BUILD_ID "'+bid+'"\n#define NS_CONFIGURATION "'+identity['configuration']+'"\n#define NS_AVAILABLE '+str(int(not control))+'\n').encode();(d/'gsc_declaration_namespace_build.h').write_bytes(header);(d/'gsc_declaration_namespace_factory.inc').write_bytes(fact);(d/'dependencies').mkdir();save(d/MANIFEST,{'identity':identity,'build_id':bid})
 for i,command in enumerate(compile):
  step=w.measure(command,d,'compile-'+str(i),w.windows_api(),timeout=180);step['phase']='compile';report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out']and not Path(step['stderr']).read_bytes(),'Actual full GSC compile exit/stderr')
 step=w.measure(link,d,'link',w.windows_api(),timeout=180);step['phase']='link';report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out']and not Path(step['stderr']).read_bytes(),'Actual link exit/stderr');w.require_x86(d/EXE);runtime=None
 if asan:
  p=Path(compiler).parent/'clang_rt.asan_dynamic-i386.dll';runtime=pin(p);shutil.copy2(p,d/p.name);need(sha(d/p.name)==runtime['sha256'],'Exact ASan runtime copy')
 m={'identity':identity,'build_id':bid,'capture':capture(d,control),'objects':[pin(d/(p.stem+'.obj'))for p in sources(control)],'binary':pin(d/EXE),'map':pin(d/'gsc-declaration-namespace.map'),'asan_runtime':runtime};save(d/MANIFEST,m);return m
def verify_inputs(directory):
 d=Path(directory).resolve();m=load(d/MANIFEST);i=m['identity'];need(type(i['candidate'])is bool and type(i['asan'])is bool and i['configuration']==('asan'if i['asan']else'plain')and w.digest(i)==m['build_id'],'Typed source/config/build identity');control=not i['candidate'];need(boundary()['actual_current_src_tree']==i['actual_current_src_tree']and control_receipt()==i['control_source_receipt'],'Frozen current source/complete parent source');need(i['compiled_src_tree']==(BASE_SRC if control else i['actual_current_src_tree'])and i['source_mode']==('whole-immutable-parent-TUs-and-headers'if control else'whole-current-production-TUs-and-headers'),'Truthful compiled-side source identity')
 for p in i['test_sources']+[i['compiler'],i['linker'],i['explicit_library'],m['binary'],m['map'],*m['objects']]:need(pin(p['path'])==p,'Pinned source/tool/artifact changed')
 need([p['path']for p in i['test_sources']]==[str(p.resolve())for p in tool_sources()],'Exact transitive owned tool/source set');need(commands(d,i['compiler']['path'],i['linker']['path'],i['explicit_library']['path'],i['asan'],control)==(i['compile_commands'],i['link_command'])and same(capture(d,control),m['capture']),'Actual commands/Source/Include readback')
 fact,origin=factory(control);need(same(origin,i['factory'])and hashlib.sha256(fact).hexdigest()==i['factory_sha256']and(d/'gsc_declaration_namespace_factory.inc').read_bytes()==fact,'Exact generated public constructor wiring');header=('#define NS_BUILD_ID "'+m['build_id']+'"\n#define NS_CONFIGURATION "'+i['configuration']+'"\n#define NS_AVAILABLE '+str(int(i['candidate']))+'\n').encode();need((d/'gsc_declaration_namespace_build.h').read_bytes()==header,'Exact generated identity header')
 primary=next(x for x in m['capture']if Path(x['data']['Data']['Source']).resolve()==SOURCE);inc={x['path']for x in primary['inputs']};g=side(control)/'src/game/cod1_gsc';required=[g/'gsc_fixture.h',g/'gsc_session.h',d/'gsc_declaration_namespace_build.h',d/'gsc_declaration_namespace_factory.inc']+([]if control else[g/'gsc_declaration_namespace.h']);need(all(str(p.resolve())in inc for p in required),'Actual public/private/generated headers compiled')
 for x in m['capture']:
  for p in x['data']['Data']['Includes']:
   p=Path(p).resolve()
   if p.is_relative_to(ROOT/'src')or p.is_relative_to(CONTROL/'src'):need(p.is_relative_to(side(control)/'src'),'No mixed-side production Include')
 if m['asan_runtime']:need(pin(m['asan_runtime']['path'])==m['asan_runtime']and sha(d/Path(m['asan_runtime']['path']).name)==m['asan_runtime']['sha256'],'Exact source/copied ASan runtime')
 return {'manifest':m,'manifest_pin':pin(d/MANIFEST)}

def catalog_reference(data):
 text=data.decode('ascii');tokens=re.findall(r'/\*.*?\*/|//[^\n]*|[A-Za-z_][A-Za-z_0-9]*|[{}:]|\S',text,re.S);tokens=[t for t in tokens if not t.startswith(('/*','//'))];at=0;rows=[];seen=set()
 def seq(depth):
  nonlocal at
  need(depth<=64,'Reference ATR depth')
  while at<len(tokens)and tokens[at]!='}':
   name=tokens[at];at+=1;need(re.fullmatch('[A-Za-z_][A-Za-z_0-9]*',name)is not None and name.casefold()not in seen,'Reference ATR unique name');seen.add(name.casefold());row={'name':name.casefold(),'branch':False,'flags':[]};rows.append(row)
   if at<len(tokens)and tokens[at]==':':
    at+=1
    while at<len(tokens)and re.fullmatch('[A-Za-z_][A-Za-z_0-9]*',tokens[at]):need(tokens[at]in('complete','loopsync','nonloopsync'),'Reference ATR flags');row['flags'].append(tokens[at]);at+=1
    need(row['flags']and at<len(tokens)and tokens[at]=='{','Reference flagged branch')
   if at<len(tokens)and tokens[at]=='{':row['branch']=True;at+=1;seq(depth+1);need(at<len(tokens)and tokens[at]=='}','Reference ATR close');at+=1
 seq(0);need(at==len(tokens)and 0<len(rows)<=4096,'Reference complete nonempty ATR');leaf=next((r for r in rows if r['name']=='stand_shoot_run_back'),None);need(leaf and not leaf['branch']and not leaf['flags'],'Known original declared leaf is metadata only');return len(rows)
def originals(main):
 paths=sorted(Path(main).resolve().glob('*.pk3'),key=lambda p:p.name.replace('\\','/').replace(':','/').casefold());ref=load(RESOURCE_REFERENCE)['archives_before'];expected={Path(r['path']).name.casefold():r for r in ref};need(len(paths)==len(expected)==16,'Exact sixteen original archives');pins=[]
 for p in paths:
  x=pin(p);r=expected.get(p.name.casefold());need(r is not None and x['bytes']==r['bytes']and x['sha256']==r['sha256'],'Original archive differs from accepted census');pins.append(x)
 return paths,pins
@contextmanager
def original_context(main):
 paths,before=originals(main);winner=None
 for n,p in enumerate(paths):
  with zipfile.ZipFile(p)as z:
   matches=[x for x in z.infolist()if x.filename.replace('\\','/').replace(':','/').casefold()=='animtrees/generic_human.atr'];need(len(matches)<=1,'Unambiguous selected member within archive')
   if matches:winner=(p,n,matches[0].filename,matches[0].CRC,matches[0].file_size)
 need(winner is not None,'Winning original generic_human ATR');archive,index,member,crc,size=winner
 with zipfile.ZipFile(archive)as z:data=z.read(member)
 need(0<len(data)<=131072 and len(data)==size,'Bounded original ATR payload');count=catalog_reference(data);parent=Path(tempfile.gettempdir()).resolve();private=Path(tempfile.mkdtemp(prefix='ngr-ns-e43-',dir=parent));resolved=private.resolve();leaf=private/'generic_human.atr';need(resolved.parent==parent and not resolved.is_relative_to(ROOT)and not resolved.is_relative_to(Path(main).resolve().parent),'Owned disjoint private context');leaf.write_bytes(data);leaf.chmod(stat.S_IREAD)
 receipt={'schema':1,'scope':'One original declaration ATR only, not loaded clips or Game bank authority','archives_before':before,'winning_member':{'archive':str(archive),'archive_order':index,'member':member,'CRC32':f'{crc:08x}','bytes':size,'sha256':hashlib.sha256(data).hexdigest()},'reference_catalog_entries':count,'private_directory':str(private),'resolved_private_directory':str(resolved),'expected_temp_parent':str(parent),'private_file':pin(leaf),'private_readonly_during_child':not bool(leaf.stat().st_mode&stat.S_IWRITE),'original_payload_published':False,'cleanup_passed':False}
 try:
  need(receipt['private_readonly_during_child'],'Private original ATR readonly during child');yield leaf,receipt
 finally:
  try:
   receipt['private_after']=pin(leaf);need(receipt['private_after']==receipt['private_file'],'Private original ATR unchanged');_,after=originals(main);receipt['archives_after']=after;need(after==before,'Original archives unchanged before/after');receipt['post_original_check_passed']=receipt['post_private_check_passed']=True
  finally:
   need(private.resolve()==resolved and resolved.parent==parent and leaf.resolve().parent==resolved,'Exact owned cleanup target')
   if leaf.exists():leaf.chmod(stat.S_IREAD|stat.S_IWRITE);leaf.unlink()
   private.rmdir();receipt['cleanup_passed']=not private.exists()and not leaf.exists()
  need(receipt['cleanup_passed'],'Private original ATR context removed')

def typed(row,fields):need(type(row)is dict and set(row)==set(fields)and all(type(row[k])is typ for k,typ in fields.items()),'Strict native field names/types')
def validate_output(text,manifest,resource=None):
 def unique(pairs):
  r={}
  for k,v in pairs:need(k not in r,'Duplicate native JSON key');r[k]=v
  return r
 candidate=manifest['identity']['candidate'];count=52 if candidate else 12;lines=text.splitlines();need([s.split(' ',1)[0]for s in lines]==['NS_SOURCE']+['NS_CASE']*count+['NS_RESULT'],'Exact finite native marker/order/count');rows=[json.loads(s.split(' ',1)[1],object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('NonfiniteJSON')))for s in lines]
 expected={'schema':1,'build_id':manifest['build_id'],'configuration':manifest['identity']['configuration'],'candidate':candidate,'pointer_bytes':4,'original_ATR_bytes':resource['private_file']['bytes']if candidate else 0,'original_catalog_entries':resource['reference_catalog_entries']if candidate else 0,'diagnostic_metadata_certificate':True,'GAME_bank_authority':False,'Actor_or_MapReady_authority':False,'original_clip_decoder':False};typed(rows[0],{k:type(v)for k,v in expected.items()});need(rows[0]==expected,'Exact source/build/resource/authority classification')
 fields={k:int for k in('schema','case','first','second','prepared','runtime','started','advanced','reloaded','plan_selected','map_float','root_map','reads','releases','draws','query_calls','callback_fired','nested','plan_calls','state','active_threads')};fields.update({k:str for k in('name','backend','group')});fields.update({k:bool for k in('program_present','program_fresh','has_program','has_runtime','sticky_error')});fields.update({k:list for k in('certificates','outputs')});cases=rows[1:-1]
 identities=[(n,b,'common')for b in('legacy','stack')for n in COMMON]+([(n,'legacy','selector')for n in SELECT]+[(n,b,'runtime')for b in('legacy','stack')for n in RUNTIME]if candidate else[])
 for index,(row,(name,backend,group))in enumerate(zip(cases,identities)):
  typed(row,fields);need(row['schema']==1 and row['case']==index and(row['name'],row['backend'],row['group'])==(name,backend,group),'Exact frozen group identity');need(row['reads']==row['releases']and row['reads']>=0 and row['query_calls']==0 and row['draws']==int(name=='scalar_profile_coexist'),'Exact source lease and diagnostic native activity');need(len(row['certificates'])==6 and all(type(v)is int and v>=0 for v in row['certificates'])and row['certificates'][5]==0,'Finite phase-specific metadata certificate observations');need(all(type(v)is int and 0<=v<=0xffffffff for v in row['outputs']),'Exact result payload types');need(all(row[k]in(-1,0,1)for k in('first','second','prepared','runtime','started','advanced','reloaded','plan_selected','map_float','root_map','nested')),'Typed operation result domains');need(row['state']in(1,2,3,4,5,6)and row['active_threads']==0,'Public state/thread retirement');need(row['root_map']==(0 if name=='no_root_or_module_float_grant'else-1)and row['map_float']==(0 if name=='no_root_or_module_float_grant'else-1),'Exact downstream execution-authority refusal observations');need(row['program_present']==(row['prepared']==1)and row['program_fresh']==(name=='one_copy_reload'),'Exact public program identity observations');need(row['reloaded']==(1 if name=='one_copy_reload'else-1),'Exact unload/reload observation')
  outputs=[]
  if name in('default_integer','late_selection_preserves'):outputs=[0x40e00000]
  elif name in('default_float_math_preserved','no_root_or_module_float_grant'):outputs=[0x3f000000]
  elif name in('r211_metadata','callback_payload_owned_copy','duplicate_selection_preserves','r211_before_new','new_before_r211','callback_actor_plan_nonfatal','real_generic_human'):outputs=[0x3f800000]
  elif name=='one_copy_reload':outputs=[0x3f800000]*2
  elif name=='two_context_wait':outputs=[0x3f800000]*3
  elif name=='eight_catalogs':outputs=[0x3f800000]*8
  elif name=='scalar_profile_coexist':outputs=[w.projection(0x3e4ccccd,16383,0),0x3f800000]
  need(row['outputs']==outputs,'Independent exact numerical/namespace result payloads')
  success=bool(outputs);failure=name in('default_namespace_refused','r211_missing_leaf_refused','r211_retired_before_load','retired_runtime_preparation','retired_wait','actor_plan_before_namespace','namespace_before_actor_plan')
  if success:need(row['state']==4 and row['has_program']and row['has_runtime']and not row['sticky_error']and row['active_threads']==0 and row['prepared']==row['runtime']==row['started']==1,'Actual completed VM path')
  if failure:need(row['state']==5 and row['sticky_error']and row['started']in(-1,0,1),'Actual terminal refusal with no values')
  if group=='common':
   need(row['first']==(1 if name.startswith('r211_')else-1)and row['second']==row['advanced']==row['reloaded']==row['plan_selected']==row['map_float']==row['nested']==-1 and not row['callback_fired']and not row['plan_calls'],'Unchanged public default/old selection facts')
   if not name.startswith('r211_'):need(row['certificates']==[0]*6,'Unselected defaults do not gain metadata callbacks')
   else:need(row['certificates'][0]==1,'Old R211 selection callback count unchanged')
  elif group=='selector':
   n=SELECT.index(name);retry=n<10 or n in(12,13,21)
   if retry:need(row['first']==0 and row['second']==1 and row['prepared']==row['runtime']==row['started']==-1 and row['state']==1 and not row['sticky_error']and not row['has_program']and not row['has_runtime'],'Rejected selection is atomic and recoverable')
   if n in(10,20):need(row['first']==1 and row['second']==-1 and row['callback_fired']==1,'Owned payload/nonfatal reentry success')
   if n==11:need(row['first']==0 and row['nested']==0 and row['callback_fired']==1 and row['sticky_error']and not row['has_program']and not row['has_runtime'],'Nested selector poisons outer without publication')
   if n in(14,15,16):need(row['first']==1 and row['second']==0,'Mutually exclusive selection preserves first copied namespace')
   if n==17:need(row['first']==0 and row['second']==-1,'Late selection refusal preserves prepared runtime')
   if n in(18,19):need(row['first']==row['plan_selected']==row['prepared']==1 and row['runtime']==0 and row['program_present']and not row['has_program']and not row['has_runtime']and row['plan_calls']>0,'Declaration-only Actor compatibility compiles but terminal cohort refusal clears program/runtime')
   if n==20:need(row['nested']==0 and row['plan_calls']==0,'Nested Actor-plan early busy refusal stays nonfatal')
   wanted0=2 if n in(8,9,21)else 0 if n==17 else 1;need(row['certificates'][0]==wanted0,'Exact prestart copy/guard certificate count')
   need(row['callback_fired']==int(n in(9,10,11,20)),'Exact authored callback mutation/reentry action')
  else:
   need(row['first']==1,'Independent metadata selected')
   if name=='one_copy_reload':need(row['second']==0 and row['reloaded']==1 and row['program_fresh']and row['reads']==2,'Unload retains exclusive metadata and reload mints a fresh public program')
   if name=='two_context_wait':need(row['advanced']==1,'Actual two-catalog wait/resume completion')
   if name=='retired_wait':need(row['started']==1 and row['advanced']==0,'Metadata retirement refuses wait continuation')
   if name=='retired_runtime_preparation':need(row['prepared']==1 and row['runtime']==0 and not row['has_runtime'],'Retired metadata refuses runtime creation')
   if name=='move_delta_preflight':need(row['prepared']==row['runtime']==1 and row['started']==-1 and row['state']==2 and row['has_runtime']and not row['sticky_error']and row['active_threads']==0,'Existing MoveDelta provider binding is preflight only')
   if name=='no_root_or_module_float_grant':need(row['second']==row['map_float']==row['root_map']==0,'Old map metadata/arithmetic authority not gained')
   need(row['certificates'][0]==(2 if name=='move_delta_preflight'else 1),'Exact metadata selection plus optional MoveDelta provider currentness callback')
 expected={'schema':1,'status':'passed','groups':count,'query_calls':0,'genuine_Actor_start':False,'full_GAME_tick_claim':False,'production_speed_claim':False};typed(rows[-1],{k:type(v)for k,v in expected.items()});need(rows[-1]==expected,'Exact bounded completion scope');return {'source':rows[0],'cases':cases,'result':rows[-1]}

def main():
 p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group(required=True);g.add_argument('--build-dir',type=Path);g.add_argument('--reuse-build',type=Path);p.add_argument('--output',type=Path);p.add_argument('--control',action='store_true');p.add_argument('--asan',action='store_true');p.add_argument('--build-only',action='store_true');p.add_argument('--main',type=Path,default=DEFAULT_MAIN);a=p.parse_args()
 if os.name!='nt':p.error('Windows only')
 if a.reuse_build and(a.control or a.asan or a.build_only or not a.output):p.error('Reuse requires output and no build options')
 if a.build_dir and(os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl')or not shutil.which('link')):p.error('Use initialized MSVC x86 environment')
 d=(a.output if a.reuse_build else a.build_dir).resolve();mainpath=a.main.resolve()
 if d==ROOT or d in ROOT.parents or d.is_relative_to(ROOT/'src')or d.is_relative_to(ROOT/'.git')or d==mainpath or d.is_relative_to(mainpath.parent)or(a.reuse_build and(d==a.reuse_build.resolve()or d.is_relative_to(a.reuse_build.resolve())))or(d.exists()and(not d.is_dir()or any(d.iterdir()))):p.error('Fresh disjoint safe output required')
 d.mkdir(parents=True,exist_ok=True);report={'schema':1,'status':'running','steps':[],'resource_inputs':[]}
 try:
  b=a.reuse_build.resolve()if a.reuse_build else d
  if not a.reuse_build:build(b,a.asan,a.control,report)
  v=verify_inputs(b);report['inputs']=v
  if not a.build_only:
   if v['manifest']['identity']['candidate']:
    with original_context(mainpath)as(private,resource):
     report['resource_inputs'].append(resource);step=w.measure([str(b/EXE),'run',str(private)],d,'native',w.windows_api(),timeout=60);step['phase']='native';report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes(),'Candidate actual namespace child exit/stderr');report['validation']=validate_output(Path(step['stdout']).read_text(),v['manifest'],resource)
    save(d/'resource-inputs.json',resource)
   else:
    step=w.measure([str(b/EXE),'run'],d,'native',w.windows_api(),timeout=60);step['phase']='native';report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes(),'Control actual namespace child exit/stderr');report['validation']=validate_output(Path(step['stdout']).read_text(),v['manifest'])
  need(same(verify_inputs(b),v),'Frozen compiled sources/inputs after component');report['status']='passed'
 except BaseException as ex:report.update(status='failed',error=type(ex).__name__+': '+str(ex));raise
 finally:save(d/'report.json',report)
 print('PASS '+str(d/'report.json'))
if __name__=='__main__':main()
