"""Current-only bounded real-asset catalog/decoder/MoveDelta DATA component.
Private commercial inputs remain readonly and unpublished for final readback.
No Session/VM execution, GAME provider invocation, world or Actor authority.
"""
import argparse,ast,hashlib,json,os,re,shutil,stat,subprocess,sys,zipfile
from pathlib import Path
import run_gsc_declaration_namespace_test as support
import run_gsc_model_part_test as compiler_support

ROOT=support.ROOT
w=support.w
need,pin,sha,same,save,load=w.require,w.pin,w.sha,w.same,w.save,support.load
PARENT='460d19f9d804fd879207614ae7cd4e5b707399a5'
TREE='0fe962e5eb7495f8727f177ddc42b0a228895658'
SOURCE=ROOT/'tools/tests/gsc_move_delta_resource_test.c'
PLAN=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0047/move-delta-resource-case-plan.json'
CENSUS=support.RESOURCE_REFERENCE
IDENTITIES=PLAN.parent/'corner-resource-identities.json'
MANIFEST='gsc-move-delta-resource-manifest.json'
EXE='gsc-move-delta-resource.exe'
HEADER='gsc_move_delta_resource_build.h'
MAP='gsc-move-delta-resource.map'
RESOURCE='private-resource-inputs.json'
LEAVES=('corner2rambo_right','corner2rambo_left')
GROUPS=('catalog_unique_leaf','owned_double_decode','argc1_defaults','argc1_ignored_nonfinite','argc2_defaults','argc2_ignored_end','equal_phase_zero','forward_finite_repeat','reverse_finite_repeat','invalid_consumed_phase_atomic','invalid_call_atomic','decoder_exact_end')
OUTPUT_ROOT=ROOT/'build/native-game-runtime/iteration-0047'
CORNER_PROFILE=(PARENT,PLAN,IDENTITIES,LEAVES,OUTPUT_ROOT)


def select_profile(name):
 # Fixed source-qualified domains only; no arbitrary asset-list input. Default
 # globals remain Corner-compatible for importers such as the syntax probe.
 global PARENT,TREE,PLAN,IDENTITIES,LEAVES,OUTPUT_ROOT
 TREE='0fe962e5eb7495f8727f177ddc42b0a228895658'
 if name=='corner':
  PARENT,PLAN,IDENTITIES,LEAVES,OUTPUT_ROOT=CORNER_PROFILE;return
 if name=='remaining':
  PARENT='6714b602ade341e1019ba37585be563a8ce63f4f'
  TREE='1f24b412b4365fd91b48bc26db9966e15ab1f69e'
  PLAN=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0071/resource-case-plan.json'
  IDENTITIES=PLAN.parent/'remaining-resource-identities.json'
  LEAVES=('crouchrun2prone_straight','crouchrun2prone_left','crouchrun2prone_right','crouch2prone_gunsupport','ladder_climbdown','climbstairs_down','climbstairs_down_armed','climbstairs_up','climbstairs_up_armed')
  OUTPUT_ROOT=ROOT/'build/native-game-runtime/iteration-0071';return
 if name=='ladder-up':
  PARENT='952d16e7def019551422bad62e86ae0882c01d46'
  PLAN=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0067/resource-case-plan.json'
  IDENTITIES=PLAN.parent/'ladder-up-resource-identities.json'
  LEAVES=('ladder_climboff','ladder_climbup')
  OUTPUT_ROOT=ROOT/'build/native-game-runtime/iteration-0067';return
 need(name=='exposedcombat','Known bounded resource profile')
 PARENT='af7ab6ed93c556b453069de592baf6191fa05d18'
 PLAN=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0066/resource-case-plan.json'
 IDENTITIES=PLAN.parent/'exposedcombat-resource-identities.json'
 LEAVES=('stand_shoot_jump_left','stand_shoot_jump_right','stand_shoot_walk_left','stand_shoot_walk_right','stand_shoot_run_left','stand_shoot_run_right')
 OUTPUT_ROOT=ROOT/'build/native-game-runtime/iteration-0066'


def boundary():
 p=load(PLAN);need(p['source_parent']==PARENT and p['production_src_tree']==TREE and p['leaves']==list(LEAVES)and p['groups']==list(GROUPS)and p['groups_per_configuration']==len(LEAVES)*len(GROUPS),'Frozen source-qualified DATA case plan')
 need(w.git_output('branch','--show-current')=='optimization/native-game-runtime'and subprocess.run(['git','merge-base','--is-ancestor',PARENT,'HEAD'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE).returncode==0,'Owned branch and accepted parent');need(w.actual_src_tree()==TREE,'Exact unchanged production tree')
 return {'source_parent':PARENT,'source_HEAD':w.git_output('rev-parse','HEAD'),'production_src_tree':TREE,'compiled_src_tree':TREE,'current_only':True,'existing_contract':True}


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
 return sorted(seen|{SOURCE,PLAN,CENSUS,IDENTITIES,w.REFERENCE,Path(sys.executable).resolve()},key=lambda p:str(p).casefold())


def declarations():
 rows=load(CENSUS)['provider21'];selected=[]
 for name in LEAVES:
  found=[x for x in rows if x['name']==name];need(len(found)==1,'Exact saved metadata for proven leaf');x=found[0];e=x['generic_human_declaration'];need(e['name']==name and e['branch']is False and e['flags']==[],'Saved unique unflagged declaration');selected.append(x)
 return selected


def resource_identities():
 r=load(IDENTITIES);need(r['source_parent']==PARENT and r['production_src_tree']==TREE and r['archive_count']==16 and len(r['resources'])==len(LEAVES)+1,'Independent bounded resource identity receipt');return {x['key']:x for x in r['resources']}


def exact_winner(identity):
 e=resource_identities()[identity['key']]['winner']
 expected={'archive':Path(e['archive']).name,'archive_order':e['archive_order'],'member':e['member'],'member_bytes':e['bytes'],'CRC32':e['CRC32'],'key':identity['key'],'member_sha256':e['sha256']}
 need(identity==expected,'Exact independent bounded winning resource identity')


def header(build_id,configuration):
 text='#define DR_BUILD_ID "'+build_id+'"\n#define DR_CONFIGURATION "'+configuration+'"\n#define DR_LEAF_COUNT '+str(len(LEAVES))+'u\n'
 text+='static const struct {const char *name;unsigned ordinal,parent;} DR_LEAVES[DR_LEAF_COUNT]={\n'
 for x in declarations():
  e=x['generic_human_declaration'];text+=' {"'+x['name']+'",'+str(e['ordinal'])+'u,'+str(e['parent'])+'u},\n'
 return (text+'};\n').encode()


def commands(d,compiler,linker,lib,asan):
 g=ROOT/'src/game/cod1_gsc';flags=['/nologo','/c','/O2','/Ob1','/Oy-','/MD','/GS','/Gy','/W3','/fp:precise','/TC','/std:c11','/arch:SSE2','/DWIN32','/DNDEBUG','/D_CRT_SECURE_NO_WARNINGS','/I'+str(g),'/I'+str(d)]+(['/fsanitize=address','/Zi']if asan else['/GL'])
 cc=[[compiler,*flags,str(p),'/Fo:'+str(d/(p.stem+'.obj')),'/sourceDependencies',str(d/'dependencies')]for p in sources()]
 link=[linker,'/NOLOGO','/MACHINE:X86','/SUBSYSTEM:CONSOLE','/DYNAMICBASE:NO','/INCREMENTAL:NO','/OPT:REF','/STACK:8388608',*[str(d/(p.stem+'.obj'))for p in sources()],lib,'/OUT:'+str(d/EXE),'/MAP:'+str(d/MAP)]+(['/DEBUG']if asan else['/LTCG']);return cc,link


def capture(d):
 rows=[]
 for p in sorted((d/'dependencies').glob('*.json')):
  data=load(p);src=Path(data['Data']['Source']).resolve();need(src in sources(),'Allowed actual compiler Source');rows.append({'record':pin(p),'data':data,'inputs':[pin(q)for q in[src,*data['Data']['Includes']]]})
 need(sorted(x['data']['Data']['Source'].casefold()for x in rows)==sorted(str(p).casefold()for p in sources()),'Exact four actual main/production TUs');return rows


def parent_equivalence(readsets):
 # Reuse the already accepted byte-framed Git batch verifier in isolated globals.
 import types
 old=compiler_support.parent_equivalence;scope=dict(vars(compiler_support));scope.update(PARENT=PARENT,BASE_SRC=TREE,SOURCE=SOURCE)
 need(old.__closure__ is None,'No hidden parent verifier closure');return types.FunctionType(old.__code__,scope,old.__name__,old.__defaults__)(readsets)


def build(d,asan,report):
 b=boundary();compiler=str(Path(shutil.which('cl')).resolve());linker=str(Path(shutil.which('link')).resolve());ref=load(w.REFERENCE);need(sha(compiler)==ref['compiler']['sha256']and sha(linker)==ref['linker']['sha256'],'Exact accepted MSVC toolchain');lib=next((Path(p)/'kernel32.lib'for p in os.environ['LIB'].split(';')if(Path(p)/'kernel32.lib').is_file()),None);need(lib is not None,'Explicit kernel32.lib');cc,link=commands(d,compiler,linker,str(lib.resolve()),asan)
 identity={'schema':1,**b,'asan':asan,'configuration':'asan'if asan else'plain','source_mode':'whole-current-three-GSC-TUs-and-production-DATA-headers-no-overlay-or-seam','test_sources':[pin(p)for p in tool_sources()],'compiler':pin(compiler),'linker':pin(linker),'explicit_library':pin(lib),'compile_commands':cc,'link_command':link,'environment':{n:os.environ.get(n,'')for n in('VCToolsInstallDir','WindowsSdkDir','INCLUDE','LIB','VSCMD_ARG_TGT_ARCH')},'implicit_libraries':'MSVC/SDK CRT context, not exhaustively byte-pinned','ASan_scope':'Fresh test main and all three whole production GSC TUs; only catalog/decoder/DATA executes, no GAME host/ENGINE instrumentation claim'}
 bid=w.digest(identity);(d/HEADER).write_bytes(header(bid,identity['configuration']));(d/'dependencies').mkdir();save(d/MANIFEST,{'identity':identity,'build_id':bid})
 for index,command in enumerate(cc):
  step=w.measure(command,d,'compile-'+str(index),w.windows_api(),timeout=180);step['phase']='compile';report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out']and not Path(step['stderr']).read_bytes(),'Whole production/main compile exit/stderr')
 step=w.measure(link,d,'link',w.windows_api(),timeout=180);step['phase']='link';report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out']and not Path(step['stderr']).read_bytes(),'Actual whole-object link exit/stderr');w.require_x86(d/EXE);runtime=None
 if asan:
  p=Path(compiler).parent/'clang_rt.asan_dynamic-i386.dll';runtime=pin(p);shutil.copy2(p,d/p.name);need(sha(d/p.name)==runtime['sha256'],'Exact ASan runtime copy')
 readsets=capture(d);proof=parent_equivalence(readsets);save(d/'parent-source-equivalence.json',proof);m={'identity':identity,'build_id':bid,'capture':readsets,'parent_equivalence':proof,'parent_equivalence_pin':pin(d/'parent-source-equivalence.json'),'objects':[pin(d/(p.stem+'.obj'))for p in sources()],'binary':pin(d/EXE),'map':pin(d/MAP),'asan_runtime':runtime};save(d/MANIFEST,m);return m


def verify_inputs(directory):
 d=Path(directory).resolve();m=load(d/MANIFEST);i=m['identity'];need(i['current_only']is True and i['existing_contract']is True and type(i['asan'])is bool and i['configuration']==('asan'if i['asan']else'plain')and w.digest(i)==m['build_id'],'Typed current-only DATA identity');need(boundary()['production_src_tree']==i['production_src_tree']==i['compiled_src_tree']and i['source_parent']==PARENT,'Frozen unchanged production source identity')
 for p in i['test_sources']+[i['compiler'],i['linker'],i['explicit_library'],m['binary'],m['map'],*m['objects']]:need(pin(p['path'])==p,'Pinned source/tool/artifact changed')
 need([p['path']for p in i['test_sources']]==[str(p.resolve())for p in tool_sources()]and commands(d,i['compiler']['path'],i['linker']['path'],i['explicit_library']['path'],i['asan'])==(i['compile_commands'],i['link_command']),'Exact transitive owned tool set and commands');readsets=capture(d);need(same(readsets,m['capture']),'Actual compiler Source/Includes unchanged');need((d/HEADER).read_bytes()==header(m['build_id'],i['configuration']),'Exact finite metadata/identity generated header')
 proof=parent_equivalence(readsets);need(same(proof,m['parent_equivalence'])and same(load(d/'parent-source-equivalence.json'),proof)and pin(d/'parent-source-equivalence.json')==m['parent_equivalence_pin'],'Whole actual compiler input parent-byte equality')
 primary=next(x for x in readsets if Path(x['data']['Data']['Source']).resolve()==SOURCE);included={Path(x['path']).resolve()for x in primary['inputs']};need(all(p.resolve()in included for p in(ROOT/'src/game/cod1_gsc/gsc_fixture.h',ROOT/'src/game/cod1_gsc/move-delta-data.h',ROOT/'src/qcommon/cod1_actor_root14.h',ROOT/'src/qcommon/cod1_actor_root_interval14.h',d/HEADER)),'Actual catalog/root/DATA/identity headers in main readset')
 if m['asan_runtime']:need(pin(m['asan_runtime']['path'])==m['asan_runtime']and sha(d/Path(m['asan_runtime']['path']).name)==m['asan_runtime']['sha256'],'Exact source/copied ASan runtime')
 return {'manifest':m,'manifest_pin':pin(d/MANIFEST)}


def prepare_resources(d,main):
 paths,before=support.originals(main);private=d/'private-originals';need(not private.exists(),'Fresh private commercial input directory');private.mkdir();records=[]
 keys=[('generic_human.atr','animtrees/generic_human.atr',None)]+[(x['name'],'xanim/'+x['name'],x['winning_xanim'])for x in declarations()]
 for filename,key,expected in keys:
  winner=None
  for order,p in enumerate(paths):
   with zipfile.ZipFile(p)as z:
    matches=[x for x in z.infolist()if x.filename.replace('\\','/').replace(':','/').casefold()==key];need(len(matches)<=1,'Unambiguous selected resource in archive')
    if matches:winner=(p,order,matches[0].filename,matches[0].CRC,matches[0].file_size)
  need(winner is not None,'Winning bounded required resource');archive,order,member,crc,size=winner
  with zipfile.ZipFile(archive)as z:data=z.read(member)
  need(0<size<=131072 if expected is None else 9<size<=16*1024*1024,'Bounded selected resource size');need(len(data)==size,'Exact selected resource size')
  identity={'archive':archive.name,'archive_order':order,'member':member,'member_bytes':size,'CRC32':f'{crc:08x}','key':key,'member_sha256':hashlib.sha256(data).hexdigest()}
  exact_winner(identity)
  if expected is not None:need(identity==expected,'Exact previously sealed winning XAnim identity, no new census')
  target=private/filename;target.write_bytes(data);target.chmod(stat.S_IREAD);records.append({'key':key,'winning_member':identity,'private_file':pin(target),'private_readonly':not bool(target.stat().st_mode&stat.S_IWRITE)})
 _,after=support.originals(main);need(before==after,'Original sixteen PK3 unchanged across bounded resource intake')
 r={'schema':1,'source_parent':PARENT,'production_src_tree':TREE,'scope':'One real ATR and the fixed source-qualified clips; private commercial bytes retained for readback only, never publish/bundle. No original GSC extracted or read.','private_directory':str(private.resolve()),'records':records,'archives_before':before,'archives_after':after,'original_assets_unchanged':True,'private_inputs_retained':True,'commercial_payloads_published':False,'original_GSC_read':False,'GAME_or_Actor_authority':False};save(d/RESOURCE,r);verify_resources(d);return r


def verify_resources(directory):
 d=Path(directory).resolve();r=load(d/RESOURCE);private=d/'private-originals';need(r['source_parent']==PARENT and r['production_src_tree']==TREE and Path(r['private_directory']).resolve()==private and r['archives_before']==r['archives_after']and r['original_assets_unchanged']is True and r['private_inputs_retained']is True and r['commercial_payloads_published']is False and r['original_GSC_read']is False and r['GAME_or_Actor_authority']is False,'Exact bounded retained/no-authority resource receipt')
 need(len(r['records'])==len(LEAVES)+1 and {p.name for p in private.iterdir()}=={'generic_human.atr',*LEAVES},'Only bounded ATR/selected clips privately retained');need([x['key']for x in r['records']]==['animtrees/generic_human.atr',*['xanim/'+n for n in LEAVES]],'Exact selected resource order')
 for x in r['records']:
  p=Path(x['private_file']['path']).resolve();need(p.parent==private and pin(p)==x['private_file']and x['private_readonly']is True and not bool(p.stat().st_mode&stat.S_IWRITE),'Exact readonly original private bytes');need(x['winning_member']['member_bytes']==x['private_file']['bytes']and x['winning_member']['member_sha256']==x['private_file']['sha256'],'Private bytes match selected original member');exact_winner(x['winning_member'])
 for row,x in zip(declarations(),r['records'][1:]):need(row['winning_xanim']==x['winning_member'],'Saved winning clip identity preserved')
 return {'receipt':r,'receipt_pin':pin(d/RESOURCE)}


def validate_output(text,m,resource):
 def unique(pairs):
  out={}
  for key,value in pairs:need(key not in out,'Duplicate native JSON key');out[key]=value
  return out
 lines=text.splitlines();need([x.split(' ',1)[0]for x in lines]==['DR_SOURCE']+['DR_CASE']*(len(LEAVES)*len(GROUPS))+['DR_RESULT'],'Exact native DATA group marker sequence');rows=[json.loads(x.split(' ',1)[1],object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('NonfiniteJSON')))for x in lines]
 expected={'schema':1,'build_id':m['build_id'],'configuration':m['identity']['configuration'],'pointer_bytes':4,'current_only':True,'whole_production_GSC_TUs':3,'VM_or_Session_execution':False,'GAME_or_Actor_authority':False,'original_private_inputs':True,'commercial_payload_output':False};support.typed(rows[0],{k:type(v)for k,v in expected.items()});need(rows[0]==expected,'Exact compiled/executed scope and no-authority source classification')
 fields={k:int for k in('schema','case','leaf_index','group','ordinal','parent','declaration_flags','source_offset','root_flags','frames','serialized_frames','fps','rotation_keys','translation_keys','notes','DATA_accepted','DATA_refused')};fields.update(leaf=str,name=str,vector_digest=str);accept=(0,0,2,2,2,2,3,3,2,0,0,0);refuse=(0,0,0,0,0,0,0,0,0,10,5,0)
 decl=declarations();atrbytes=resource['records'][0]['private_file']['bytes'];identities=resource_identities()
 for index,row in enumerate(rows[1:-1]):
  support.typed(row,fields);leaf=index//12;group=index%12;e=decl[leaf]['generic_human_declaration'];need(row['schema']==1 and row['case']==index and row['leaf_index']==leaf and row['leaf']==LEAVES[leaf]and row['group']==group and row['name']==GROUPS[group],'Exact finite leaf/group identity');need(row['ordinal']==e['ordinal']and row['parent']==e['parent']and row['declaration_flags']==0 and 0<=row['source_offset']<atrbytes,'Exact saved metadata with actual production parser offset')
  need(row['root_flags']in(2,3)and 1<=row['frames']<=4095 and row['serialized_frames']==row['frames']+(row['root_flags']&1)and 1<=row['fps']<=120 and 0<=row['rotation_keys']<=row['serialized_frames']and 0<=row['translation_keys']<=row['serialized_frames']and 0<=row['notes']<=255,'Bounded actual decoded root metadata')
  h=identities['xanim/'+LEAVES[leaf]]['header_metadata'];need(row['root_flags']==h['flags']and row['frames']==h['frames']and row['fps']==h['fps'],'Actual production decode agrees with independently read exact header metadata')
  need(row['DATA_accepted']==accept[group]and row['DATA_refused']==refuse[group]and re.fullmatch('[0-9a-f]{8}',row['vector_digest'])is not None,'Exact typed DATA acceptance/refusal accounting and bounded vector digest')
  if group not in(2,3,4,5,6,7,8):need(row['vector_digest']=='811c9dc5','No DATA vector derived in metadata/refusal-only group')
  if group:need(all(row[k]==rows[1+leaf*12][k]for k in('ordinal','parent','declaration_flags','source_offset','root_flags','frames','serialized_frames','fps','rotation_keys','translation_keys','notes')),'Same immutable catalog/root metadata throughout leaf groups')
  if group==3:need(row['vector_digest']==rows[index]['vector_digest'],'argc1 ignored nonfinite exact default digest')
  if group==5:need(row['vector_digest']==rows[index]['vector_digest'],'argc2 ignored nonfinite end exact default digest')
 count=len(LEAVES);expected={'schema':1,'status':'passed','leaves':count,'groups':count*len(GROUPS),'decoded_owned_roots':count*2,'decoder_refusals':count*2,'DATA_accepted':count*16,'DATA_refused':count*15,'catalog_parser_calls':1,'successful_GAME_queries':0,'original_numeric_equivalence_claim':False,'full_GAME_tick_claim':False,'production_speed_claim':False};support.typed(rows[-1],{k:type(v)for k,v in expected.items()});need(rows[-1]==expected,'Exact bounded real-asset DATA completion');return {'source':rows[0],'cases':rows[1:-1],'result':rows[-1]}


def main():
 parser=argparse.ArgumentParser(description=__doc__);group=parser.add_mutually_exclusive_group(required=True);group.add_argument('--build-dir',type=Path);group.add_argument('--reuse-build',type=Path);parser.add_argument('--output',type=Path);parser.add_argument('--game-main',type=Path,default=support.DEFAULT_MAIN);parser.add_argument('--asan',action='store_true');parser.add_argument('--build-only',action='store_true');parser.add_argument('--profile',choices=('corner','exposedcombat','ladder-up','remaining'),default='corner');args=parser.parse_args();select_profile(args.profile)
 if os.name!='nt':parser.error('Windows only')
 if args.reuse_build and(args.asan or args.build_only or not args.output):parser.error('Reuse requires output and no build options')
 if args.build_dir and(os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl')or not shutil.which('link')):parser.error('Use initialized MSVC x86 environment')
 directory=(args.output if args.reuse_build else args.build_dir).resolve()
 if directory==ROOT or directory in ROOT.parents or directory.is_relative_to(ROOT/'src')or directory.is_relative_to(ROOT/'.git')or not directory.is_relative_to(OUTPUT_ROOT)or(args.reuse_build and(directory==args.reuse_build.resolve()or directory.is_relative_to(args.reuse_build.resolve())))or(directory.exists()and(not directory.is_dir()or any(directory.iterdir()))):parser.error('Fresh disjoint profile-specific build output required')
 directory.mkdir(parents=True,exist_ok=True);report={'schema':1,'status':'running','steps':[],'current_only':True,'production_speed_claim':False,'original_resource_access':False,'original_payloads_published':False}
 try:
  d=args.reuse_build.resolve()if args.reuse_build else directory
  if not args.reuse_build:build(d,args.asan,report)
  before=verify_inputs(d);report['inputs']=before
  if not args.build_only:
   if args.reuse_build:resource=verify_resources(d)['receipt']
   else:resource=prepare_resources(d,args.game_main)
   report['original_resource_access']=True;report['resource_inputs']=verify_resources(d)
   step=w.measure([str(d/EXE),'run',resource['private_directory']],directory,'native',w.windows_api(),timeout=60);step['phase']='native';report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes(),'Actual catalog/decoder/DATA child exit/stderr');report['validation']=validate_output(Path(step['stdout']).read_text(),before['manifest'],resource)
   paths,after=support.originals(args.game_main);need(after==resource['archives_before'],'Original all16PK3 unchanged before/after actual component');need(same(verify_resources(d),report['resource_inputs']),'Retained private bytes unchanged after component')
  need(same(verify_inputs(d),before),'Frozen compiled sources/inputs after component');report['status']='passed'
 except BaseException as ex:report.update(status='failed',error=type(ex).__name__+': '+str(ex));raise
 finally:save(directory/'report.json',report)
 print('PASS '+str(directory/'report.json'))
if __name__=='__main__':main()
