"""E0038 independent metadata-only readback. --go requires explicit root GO.
No native/compiler/GAME calls, input tampering or commercial asset extraction.
"""
from pathlib import Path
import argparse,base64,collections,hashlib,json,math,os,subprocess,sys,tempfile,zlib
ROOT=Path(r'C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime')
E=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0036'
BASE=ROOT/'build/native-game-runtime/iteration-0036'
PARENT='6b1260f143ccb06b11f480124fbde7e5b94a4ed9'
CONTROL='5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a'
CANDIDATE='5bb7b8dfe6028421ce9cb716b87eb7c968baf131'
OWNED={'src/game/g_cod1_actor_module_name.h','src/game/gsc_host/g_cod1_actor_bootstrap_host.inc','src/game/gsc_host/g_cod1_actor_aitype_resources.inc','src/game/gsc_host/g_cod1_actor_entity_hooks.inc','src/game/gsc_host/g_cod1_actor_bsp_construction.inc'}
def req(c,m):
 if not c:raise ValueError(m)
def read(p):return Path(p).read_bytes()
def sha(b):return hashlib.sha256(b).hexdigest()
def unique(pairs):
 d={}
 for k,v in pairs:req(k not in d,'Duplicate JSON '+k);d[k]=v
 return d
def load(p):return json.loads(read(p),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('NonfiniteJSON '+x)))
def same(a,b):return json.dumps(a,sort_keys=True,allow_nan=False)==json.dumps(b,sort_keys=True,allow_nan=False)
def pin(p):
 p=Path(p).resolve();b=read(p);return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
def exact(p,row):
 b=read(p);req(type(row['bytes'])is int and len(b)==row['bytes']and sha(b)==row['sha256'],'Exact file pin '+str(p));return b
def git(*a,env=None):return subprocess.check_output(['git',*a],cwd=ROOT,env=env)
def typed(d,expected):
 req(type(d)is dict and set(d)==set(expected),'Exact native keys')
 for k,t in expected.items():req(type(d[k])is t,'Native type '+k)

def native(text,manifest,resources):
 lines=text.splitlines();names=['ACTOR_MODULE_SOURCE','ACTOR_MODULE_LAYOUT','ACTOR_MODULE_SERVER','ACTOR_MODULE_VM','ACTOR_MODULE_RESULT'];req(len(lines)==5,'Exactly five native rows');rows=[]
 for line,name in zip(lines,names):
  marker,body=line.split(' ',1);req(marker==name,'Native marker order');rows.append(json.loads(body,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError(x))))
 source,layout,server,vm,result=rows;i=manifest['identity'];candidate=i['candidate']
 expected={'schema':1,'build_id':manifest['build_id'],'configuration':i['configuration'],'candidate':candidate,'stock_bytes':2101,'stock_fnv64':7697676614326071674,'stock_execution':False,'GAME_authority':False};typed(source,{k:type(v)for k,v in expected.items()});req(source==expected,'Actual source/original stock/config identity')
 keys={'schema':int,'pointer_bytes':int,'host_bytes':int,'capacity':int,'root_bytes':int,'module_count_offset':int,'module_roots_offset':int,'history_bytes':int,'parent_history_bytes':int,'history_delta':int,'history_capacity_source':int,'history_static_delta':int,'phase_hook_serial_bytes_source':int};typed(layout,keys)
 expected={'schema':1,'pointer_bytes':4,'capacity':32,'root_bytes':128,'module_count_offset':4,'module_roots_offset':8,'history_bytes':176 if candidate else 48,'parent_history_bytes':48,'history_delta':128 if candidate else 0,'history_capacity_source':1024,'history_static_delta':131072 if candidate else 0,'phase_hook_serial_bytes_source':256 if candidate else 0};req(all(layout[k]==v for k,v in expected.items())and layout['host_bytes']>=4104,'Critical independent layout/source capacity facts')
 expected={'schema':1,'edge_cases':20,'suffix_byte_cases':256,'suffix_helper_cases':256 if candidate else 0,'capacity_calls':36,'unique_stock_cases':90,'stock_admitted':90 if candidate else 88,'stock_refused':0 if candidate else 2,'metadata_sequence_maps':49,'metadata_sequence_calls':2117,'metadata_sequence_admitted':2117 if candidate else 2106,'metadata_sequence_refused':0 if candidate else 11,'direct_helper_cases':9 if candidate else 0,'raw_class_comparison_cases':9 if candidate else 0,'raw_comparator_is_not_certificate':True,'refusal_state_preserved':True,'raw_classnames_preserved':True,'full_capacity_alias_checked':True};typed(server,{k:type(v)for k,v in expected.items()});req(server==expected,'Finite declaration/capacity/comparator results')
 expected={'schema':1,'stock_compile_profiles':2,'stock_function_labels':3,'stock_dependency_modules':12,'stock_link_refused_missing_dependencies':True,'wire_link_profiles':4,'duplicate_refusals':4,'strict_function_case_refusals':6,'names_function_case_matches':6,'factory_function_policy_unchanged':True,'canonical_module_identity':True,'server_digit_first_preserved':True,'VM_digit_first_refused':True};typed(vm,{k:type(v)for k,v in expected.items()});req(vm==expected,'Separate stock diagnostic and strict/names linked wire profiles')
 expected={'schema':1,'status':'passed','GAME_bootstrap_execution':False,'stock_GSC_execution':False,'stock_GSC_modified':False};typed(result,{k:type(v)for k,v in expected.items()});req(result==expected,'No bootstrap/stock execution claim')
 req(resources['stock_fnv64']==source['stock_fnv64'],'Actual original source metadata vs native FNV')
 return dict(zip(('source','layout','server','vm','result'),rows))

def unpack(directory):
 directory=directory.resolve();req(directory.is_relative_to(E.resolve()),'Selected collection stays in evidence directory');index=load(directory/'raw-index.json');verdict=load(directory/'collection-verdict.json');exact(directory/'raw-index.json',verdict['raw_index']);req(verdict['status']=='COLLECTED_COMPONENT_PROOF_VERIFIED','Component collector completed')
 containers=[];raws={};used=set()
 for ref in index['containers']:
  p=directory/ref['file'];b=exact(p,ref);req(len(b)<=700000,'Bounded metadata container');v=load(p);req(v['schema']==1 and v['encoding']=='independent-zlib-base64-chunks'and len(v['records'])==ref['chunk_records'],'Raw container schema/count');containers.append(v)
 for item in index['raw_files']:
  pieces=[];offset=0
  for ordinal,ref in enumerate(item['chunks']):
   key=(ref['container_ordinal'],ref['record_ordinal']);req(key not in used,'Unique raw chunk');used.add(key);v=containers[key[0]]['records'][key[1]]
   req(v['original_path']==item['path']and v['original_sha256']==item['sha256']and v['ordinal']==ref['ordinal']==ordinal and v['offset']==ref['offset']==offset and v['encoding']=='zlib+base64','Raw chunk identity/order')
   b=zlib.decompress(base64.b64decode(v['content'],validate=True));req(len(b)==v['bytes']==ref['bytes']and sha(b)==v['sha256']==ref['sha256']and len(b)<=262144,'Exact bounded raw chunk');pieces.append(b);offset+=len(b)
  b=b''.join(pieces);req(len(b)==item['bytes']and sha(b)==item['sha256']and b==read(item['path']),'Exact raw physical reassembly');req(item['path']not in raws,'Unique original raw path');raws[item['path']]={'bytes':len(b),'sha256':sha(b),'role':item['role']}
 req(len(raws)==index['raw_file_count']and len(used)==sum(len(c['records'])for c in containers),'Every retained raw/chunk exactly once')
 req(sum(r['bytes']for r in raws.values())==index['raw_bytes'],'Raw bytes aggregate')
 opaque=list(index['opaque_files']);parts=[];cursor=0
 for ref in index.get('opaque_inventory_parts',[]):
  p=directory/ref['file'];exact(p,ref);part=load(p);req(part['schema']==1 and part['offset']==cursor and len(part['records'])==ref['record_count'],'Exact opaque inventory part');opaque+=part['records'];cursor+=len(part['records']);parts.append(pin(p))
 req(len(opaque)==index['opaque_file_count'],'Complete opaque hash-only inventory')
 for row in opaque:req(row['raw_payload_retained']is False,'Opaque payload boundary');exact(row['path'],row)
 req(index['commercial_asset_payloads_retained']is False and index['original_GSC_or_BSP_text_retained']is False,'No original commercial payload retention')
 return {'raw_index':pin(directory/'raw-index.json'),'raw_files':len(raws),'chunks':len(used),'containers':len(containers),'raw_bytes':index['raw_bytes'],'opaque_hash_only_files':len(opaque),'opaque_inventory_parts':parts,'raw_descriptors':raws},verdict

def candidate_source():
 receipt=load(E/'candidate-source.json');req(receipt['status']=='CANDIDATE_V2_SOURCE_SNAPSHOT_AND_REVERSE_PASS'and receipt['candidate_src_tree']==CANDIDATE and receipt['source_parent']==PARENT and set(receipt['source_paths'])==OWNED,'Final v2 source identity')
 for row in receipt['files']:
  raw=read(ROOT/row['file']);req(len(raw)==row['raw_bytes']and sha(raw)==row['raw_sha256'],'Current production raw pin');blob=git('cat-file','blob',row['Git_blob']);req(raw.replace(b'\r\n',b'\n')==blob and sha(blob)==row['Git_LF_sha256'],'Exact current raw/Git LF bridge')
 req(git('rev-parse',receipt['candidate_full_tree_source_only']+':src').decode().strip()==CANDIDATE,'Stored candidate root/src tree')
 patch=E/receipt['patch']['file'];exact(patch,receipt['patch'])
 with tempfile.TemporaryDirectory(prefix='e38-independent-index-',dir=Path(__file__).parent)as temp:
  t=Path(temp).resolve();req(t.is_relative_to(Path(__file__).resolve().parent),'Own temporary reverse-proof index')
  env=os.environ.copy();env['GIT_INDEX_FILE']=str(t/'index');git('read-tree',receipt['candidate_full_tree_source_only'],env=env);git('apply','--reverse','--cached','--check',str(patch),env=env);git('apply','--reverse','--cached',str(patch),env=env);tree=git('write-tree',env=env).decode().strip();req(tree==git('rev-parse',PARENT+'^{tree}').decode().strip(),'Independent reverse yields exact parent')
 old=load(E/'candidate-source-v1.json');req(old['candidate_src_tree']=='8fde20bfee7c4478a87b0cda3c4e89e5fec2d39d','Rejected v1 preserved');exact(E/'candidate-v1.patch',old['patch'])
 proof=load(E/'hooks-source-proof.json');req(proof['status']=='SOURCE_CONTROL_FLOW_BINDING_PASS'and proof['candidate_src_tree']==CANDIDATE and proof['native_jobs_invoked']==0,'Guard source-proof scope')
 req(proof['phase_uses_captured_original_serial']is True and proof['phase_reads_replacement_history_serial']is False and proof['runtime_scope']['full_Current_Phase_runtime_exercised_by_this_proof']is False and proof['runtime_scope']['reset_reuse_runtime_certificate_claim']is False,'No pure-leaf-as-certificate claim')
 raw=read(ROOT/proof['source']);req(sha(raw)==proof['raw_sha256'],'Actual guard source bound')
 for row in proof['reversed_body_checks']:
  sys.path.insert(0,str(ROOT/'tools/tests'));import run_actor_module_identity_test as suite
  a,z=suite.body_span(raw,row['name']);b=raw[a:z];req(sha(b)==row['candidate_raw_sha256'],'Actual candidate body hash');s=b.replace(b'\r\n',b'\n').decode()
  for left,right in row['new_fragments']:req(s.count(left)==1,'Exact new guard fragment');s=s.replace(left,right)
  oldraw=git('show',PARENT+':'+proof['source']);oa,oz=suite.body_span(oldraw,row['name']);req(s.encode()==oldraw[oa:oz]and sha(s.encode())==row['parent_LF_sha256'],'Only new guard/capture reverses to exact parent body')
 return {'candidate_source':pin(E/'candidate-source.json'),'patch':pin(patch),'candidate_src_tree':CANDIDATE,'reverse_equals_parent':True,'guard_source_proof':pin(E/'hooks-source-proof.json'),'full_Current_Phase_runtime_proof':False}

def fullbuild():
 paths=[p for p in E.glob('build-manifest*.json')if load(p).get('status')=='passed'];req(len(paths)==1,'Exactly one accepted full build');p=paths[0];b=load(p)
 req(b['production_src_tree']==CANDIDATE and b['control_src_tree']==CONTROL and b['production_changed']is True and b['performance_claim']is False and b['full_campaign_acceptance']is False,'Actual full-build source/scope')
 req(set(b['changed_production_files'])==OWNED,'Five private production paths');exact(b['candidate_source_receipt']['path'],b['candidate_source_receipt'])
 for row in b['production_inputs']:req(sha(read(ROOT/row['path']))==row['sha256'],'Actual production input')
 for row in b['copied_production_inputs']:req(read(row['copied_path'])==read(ROOT/row['path'])and sha(read(row['copied_path']))==row['copied_sha256'],'Actual copied compiler private bytes')
 deps=b['actual_compiler_dependencies'];seen=set();targets=collections.Counter();records=[]
 for row in deps['records']:
  exact(row['path'],row);d=load(row['path'])['Data'];req(d['Source']==row['Source']and len(d['Includes'])==row['Includes_count']and sha(read(row['Source']))==row['Source_sha256'],'Raw actual compiler dependency Source/Includes')
  targets[row['target']]+=1
  if 'Includes'in row:req(d['Includes']==row['Includes'],'Exact critical-TU emitted Includes')
  for hit in row['owned_private_Include_bindings']:
   req(str(Path(hit['actual_Include']).resolve()).casefold()in{str(Path(x).resolve()).casefold()for x in d['Includes']}and sha(read(hit['actual_Include']))==hit['sha256'],'Actual private include witness')
   if row['target']=='game':seen.add(hit['path'])
  records.append({'target':row['target'],'path':row['path'],'sha256':row['sha256']})
 req(seen==OWNED and deps['critical_GAME_inputs_verified']==5 and dict(targets)==deps['per_target_dependency_count']and targets['game']==60,'Actual complete60 GAME objects and five includes')
 req(len(b['binaries'])==4,'Four actual module outputs')
 for row in b['binaries']:exact(row['path'],row);req(row['machine']==332 and row['optional_magic']==267,'Actual PE32 module')
 for row in b['actual_response_files']+b['actual_compile_link_logs']:exact(row['path'],row)
 req(b['process']['exit_code']==0,'Full-build supervisor success')
 return {'manifest':pin(p),'per_target_dependencies':dict(targets),'critical_GAME_inputs':sorted(seen),'binary_pins':b['binaries'],'scope':b['measurement_scope'],'shared_index_mutation_by_helper':False}

def engine_probe(build):
 report_path=BASE/'engine-burnville/report.json';d=load(report_path)
 req(d['status'] in ('EXECUTED','TIMED_OUT'),'Sealed owned ENGINE execution record')
 for key in ('performance_claim','startup_acceptance','full_campaign_acceptance','full_game_tick_acceptance','graph_completion_claim','ASan_graph_acceptance'):req(d[key] is False,'No unsupported ENGINE claim '+key)
 req(d['production_changed']is True and d['production_src_tree']==CANDIDATE and d['map']=='burnville'and d['root_script']=='maps/burnville.gsc'and d['post_input_verification']is True,'Bounded general-profile source/map/source validation')
 req(d['source_binding']==d['post_source_binding']and d['source_binding']['production_src_tree']==CANDIDATE,'Exact pre/post actual build/source')
 expected_game=next(row for row in build['binary_pins']if row['name']=='qagamex86.dll');req(d['source_binding']['GAME_binary']==expected_game,'Actual launched GAME vs accepted full build binary')
 req(any(Path(row['path']).name=='qagamex86.dll'and row['sha256']==expected_game['sha256']for row in d['runtime']),'Exact private GAME runtime copy')
 req(d['original_PK3_before']==d['original_PK3_after']and len(d['original_PK3_before'])==16,'Original16 archives exact pre/post')
 for row in d['original_PK3_before']:exact(row['path'],row)
 for row in d['source_pins']+d['runtime']:exact(row['path'],row)
 req(any(Path(row['path']).name=='run_actor_module_engine_probe.py'and row['sha256']=='18b7134e1a5eb7751328fb8f2d592e449c47c4110caed42a2974ac446a4c108c'for row in d['source_pins']),'Frozen reviewed probe source')
 req(d['general_settings']['sha256']=='d9cc353f215e0b3a109bc469631d802508816e2f9776fc21fa0a26752a00df8b','Exact general profile')
 process=d['process'];req(process['spawned']is True and process['reaped']is True and type(process['pid'])is int and process['pid']>0,'Actual owned child spawned/reaped')
 owner=process['owner'];req(owner['pid']==process['pid']and owner['creation_time_100ns']==process['creation_time_100ns']and owner['creation_time_100ns']>0 and Path(owner['image']).resolve()==(report_path.parent/'runtime/WolfSP.exe').resolve(),'Actual retained-handle owner path/birth')
 req(process['command']==d['command']and process['cwd']==d['cwd']and d['command'][0]==str(report_path.parent/'runtime/WolfSP.exe'),'Actual command/image/cwd')
 req(type(d['timeout_seconds'])in(int,float)and math.isfinite(d['timeout_seconds'])and 1<=d['timeout_seconds']<=60 and type(process['timed_out'])is bool,'Finite declared native deadline')
 req(math.isclose(process['cpu_seconds'],process['user_cpu_seconds']+process['kernel_cpu_seconds'],rel_tol=0,abs_tol=1e-10),'Whole child CPU arithmetic only')
 for row in d['raw_logs']:exact(row['path'],row);req(row['requires_original_snippet_review_before_publication']is True,'Raw log review scope')
 req(d['publication_requires_raw_log_review']is True,'No automatic raw commercial-snippet publication')
 review_path=report_path.parent/'raw-log-review.json';review=load(review_path);req(review['status']=='reviewed'and len(review['logs'])==len(d['raw_logs'])==3,'Full root console/output review')
 for row,raw in zip(review['logs'],d['raw_logs']):req({k:row[k]for k in('path','bytes','sha256')}=={k:raw[k]for k in('path','bytes','sha256')}and row['approved_for_lossless_retention']is True and row['contains_original_script_or_asset_payload']is False,'Exact all-three review pins')
 qualification=load(E/'engine-boundary.json');req(qualification['status']=='ADVANCED_PAST_ACTOR_DECLARATION_PREPASS'and qualification['production_src_tree']==CANDIDATE and qualification['raw_ENGINE_report']==pin(report_path)and qualification['raw_console']['sha256']==review['logs'][2]['sha256'],'Independent qualified later diagnostic/source binding')
 req(qualification['inferred_conditions']['private_flags_directly_observed']is False and qualification['next_barrier']['runtime_diagnostic_reports_module_identity']is False and all(v is False for v in qualification['claims'].values()),'Necessary conditions inferred; no runtime module/campaign/warm/perf claim')
 req(len(qualification['sources'])==4 and sum(len(r['bodies'])for r in qualification['sources'])==10,'Four actual source files/ten body witnesses')
 for row in qualification['sources']:
  raw=exact(row['path'],row);req(Path(row['path']).resolve()==(ROOT/row['file']).resolve(),'Actual source path')
  for body in row['bodies']:part=raw[body['raw_offset']:body['raw_offset']+body['raw_bytes']];req(sha(part)==body['raw_sha256'],'Actual qualified body bytes')
 for proof in qualification['source_order']:
  found=[(row,body)for row in qualification['sources']for body in row['bodies']if body['function']==proof['function']];req(len(found)==1,'Qualified order body binding');row,body=found[0];raw=read(row['path'])[body['raw_offset']:body['raw_offset']+body['raw_bytes']];positions=[]
  for term in proof['ordered_offsets']:needle=term['condition'].encode();req(raw.count(needle)==1 and raw.index(needle)==term['offset'],'Actual exact source order');positions.append(term['offset'])
  req(positions==sorted(positions),'Strict actual source phase order')
 return {'report':pin(report_path),'status':d['status'],'process_owner':owner,'process_exit':process['exit_code'],'timed_out':process['timed_out'],'reaped':True,'pre_post_inputs_verified':True,'post_compilation_source_tree':CANDIDATE,'startup_acceptance':False,'full_campaign_acceptance':False,'graph_completion_claim':False,'raw_logs':d['raw_logs'],'raw_log_review':pin(review_path),'qualification':pin(E/'engine-boundary.json'),'qualification_status':qualification['status'],'private_flags_inferred_only':True}

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--go',action='store_true');ap.add_argument('--packed',type=Path,default=E/'packed-v2');a=ap.parse_args();req(a.go,'Explicit root GO after protocol/collection required')
 req(git('branch','--show-current').decode().strip()=='optimization/native-game-runtime'and git('rev-parse','HEAD').decode().strip()==PARENT,'Own expected parent branch')
 changed=set(git('diff','--name-only',PARENT,'--','src').decode().splitlines());untracked=set(git('ls-files','--others','--exclude-standard','--','src').decode().splitlines());req(changed|untracked==OWNED,'Only authorized private source paths')
 retention,collection=unpack(a.packed);source=candidate_source();sys.path.insert(0,str(ROOT/'tools/tests'));import run_actor_module_identity_test as suite
 rows=[];common=None;contexts=[];compiler_counts=[]
 for role in('control','candidate'):
  for config in('plain','asan'):
   directory=BASE/'components'/role/config;verified=suite.verify_inputs(directory);m=verified['manifest'];req(m['identity']['candidate']is(role=='candidate')and m['identity']['configuration']==config and m['identity']['asan']is(config=='asan'),'Actual intended side/config')
   req(len(m['capture'])==4,'Four actual compiler TU captures');count=0
   for cap in m['capture']:
    exact(cap['record']['path'],cap['record']);req(same(load(cap['record']['path']),cap['data']),'Exact compiler dependency data');actual=collections.Counter(str(Path(x).resolve()).casefold()for x in[cap['data']['Data']['Source'],*cap['data']['Data']['Includes']]);inv=collections.Counter(x['path'].casefold()for x in cap['inputs']);req(actual==inv,'Compiler input multiset');count+=len(cap['inputs'])
   report=load(BASE/'functional'/role/config/'report.json');req(report['status']=='passed'and same(report['inputs'],verified)and len(report['steps'])==1 and len(report['resource_inputs'])==1,'Accepted exact component report/context');step=report['steps'][0]
   req(step['command']==[str(directory/'actor-module-identity.exe')]and step['exit_code']==0 and read(step['stderr'])==b'','Native actual argv/exit/empty stderr')
   resource=report['resource_inputs'][0];req(resource['cleanup_passed']is True and not Path(resource['private_directory']).exists()and resource['original_payloads_published']is False and resource['GAME_authority']is False,'Private original payloads cleaned/no authority');req(same(load(BASE/'functional'/role/config/'resource-inputs.json'),resource),'Actual peer resource receipt')
   req(resource['stock_source_bytes']==2101 and resource['stock_source_sha256']=='014f371bd117b38feef229604aa14ec6a6826e19683c4c85de111b976a2bb9d7'and resource['stock_member']=='aitype/ally_airborne_BAR_82nd.gsc','Exact original source metadata')
   req(resource['control_stock_admitted']==88 and resource['candidate_stock_admitted']==90 and resource['control_sequence_admitted']==2106 and resource['candidate_sequence_admitted']==2117,'Census-driven declaration differential')
   actual=native(read(step['stdout']).decode(),m,resource);req(same(actual,report['validation']),'Independent strict native wire readback')
   shared={'source':{k:v for k,v in actual['source'].items()if k not in('build_id','configuration','candidate')},'layout':{k:v for k,v in actual['layout'].items()if k not in('history_bytes','history_delta','history_static_delta','phase_hook_serial_bytes_source')},'vm':actual['vm']}
   if common is None:common=shared
   else:req(same(common,shared),'Same VM/common observed ABI/stock content all four binaries')
   contexts.append(resource['private_directory']);compiler_counts.append({'side':role,'configuration':config,'translation_units':4,'compiler_input_contexts':count,'manifest_sha256':verified['manifest_sha256']});rows.append({'side':role,'configuration':config,'report':pin(BASE/'functional'/role/config/'report.json'),'validation':actual})
 req(len(set(contexts))==4 and common['layout']['host_bytes']==4736,'Four distinct cleaned contexts; observed public host size')
 protocol=load(BASE/'protocol/protocol.json');req(protocol['status']=='passed'and protocol['restoration_passed']is True and protocol['original_assets_modified']is False and protocol['production_sources_modified']is False,'Completed protocol/source restoration')
 req(protocol['typed_negative_count']==168 and len(protocol['typed_negatives'])==4 and all(len(x['cases'])==42 and all(t['refused']is True for t in x['cases'])for x in protocol['typed_negatives']),'Actual168 typed refusals')
 req(protocol['input_tamper_count']==16 and len(protocol['input_tampers'])==16 and protocol['native_cli_refusals']==4,'Actual16/4 protocol matrix')
 for row in protocol['input_tampers']:req(row['refused']is True and row['restored']is True,'Each input refused/restored');exact(row['file']['path'],row['file'])
 for row in protocol['cli_refusals']:req(row['exit_code']==2 and row['private_resource_context_created']is False and exact(row['stdout']['path'],row['stdout'])==exact(row['stderr']['path'],row['stderr'])==b'','Native CLI no assets/exit2/empty outputs')
 build=fullbuild();engine=engine_probe(build);central=load(BASE/'central/report.json');req(central['status']=='passed','Central regressions passed')
 for row in central['steps']:req(row['exit_code']==0,'Central actual command success')
 out={'schema':1,'status':'passed','scope':'Independent exact retained-byte/source/component/compiler readback; zero native jobs or input mutations','source_parent':PARENT,'control_src_tree':CONTROL,'candidate_src_tree':CANDIDATE,'production_changed':True,'retention':retention,'source_patch':source,'components':rows,'compiler_contexts':compiler_counts,'cross_configuration_common':common,'protocol':{'typed':168,'input_restoration':16,'nativeCLI':4,'source':pin(BASE/'protocol/protocol.json')},'full_build':build,'ENGINE_probe':engine,'central':{'report':pin(BASE/'central/report.json'),'steps':len(central['steps'])},'claims':{'full_Current_Phase_runtime_certificate':False,'stock_GSC_execution':False,'full_campaign':False,'graph_completion':False,'speed_gain':False,'fulltick':False},'native_jobs_invoked':0,'input_mutations':False,'script_source':{'encoding':'utf-8','bytes':len(read(__file__)),'sha256':sha(read(__file__)),'content':read(__file__).decode()}}
 dest=E/'independent-final-readback.json';dest.write_text(json.dumps(out,indent=2,ensure_ascii=True)+'\n',encoding='utf-8',newline='\n');print(json.dumps({'status':'passed','file':str(dest),'bytes':dest.stat().st_size,'sha256':sha(read(dest)),'rawfiles':retention['raw_files'],'component_builds':4,'compiler_contexts':compiler_counts,'GAME_inputs':build['critical_GAME_inputs']}))
if __name__=='__main__':main()
