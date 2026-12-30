"""Independent E0037 metadata readback. --go required after timing quiet.
No native children, compiler, GAME loading, sampling, input mutations or asset copies.
"""
from pathlib import Path
import argparse,base64,collections,hashlib,json,math,statistics,subprocess,sys,zlib

ROOT=Path(r'C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime')
E=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0035'
BASE=ROOT/'build/native-game-runtime/iteration-0035'
PARENT='7eea153f6da40a9f8c7814768ab14178475874c7'
SRC='5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a'
N={'car':5248,'mask':5760}

def req(c,m):
 if not c:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return Path(p).read_bytes()
def unique(pairs):
 d={}
 for k,v in pairs:req(k not in d,'Duplicate JSON key '+k);d[k]=v
 return d
def load(p):return json.loads(read(p),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('NonfiniteJSON '+x)))
def pin(p):
 p=Path(p).resolve();b=read(p);return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
def exact(p,row):
 b=read(p);req(type(row['bytes'])is int and len(b)==row['bytes']and sha(b)==row['sha256'],'Exact file pin '+str(p));return b
def same(a,b):return json.dumps(a,sort_keys=True,allow_nan=False)==json.dumps(b,sort_keys=True,allow_nan=False)
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def typed(d,keys):
 req(type(d)is dict and set(d)==set(keys),'Exact native keys')
 for k,t in keys.items():req(type(d[k])is t,'Native type '+k)

LAYOUT={'schema':1,'cw_def':19440,'cw_align':8,'mask_def':19456,'mask_align':8,'cache':1244544,'cache_align':8,'receipt':19300,'receipt_align':4,
 'cw_offsets':[0,64,16448,17440,19424,19428,19432,19436], 'mask_offsets':[0,4,8,16],
 'cache_offsets':[0,4,8,12,264,520,1225240],
 'receipt_offsets':[0,4,8,12,16,20,24,28,32,36,6180,10532,14884,19236]}

def native(text,config,bid,mode,start=0,count=19440,n=0):
 lines=text.splitlines();req(len(lines)==3,'Exactly three native rows');rows=[]
 for line in lines:
  marker,body=line.split(' ',1);rows.append((marker,json.loads(body,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError(x)))))
 req([a for a,b in rows]==['WEAPON_REGISTRY_SOURCE','WEAPON_REGISTRY_LAYOUT','WEAPON_REGISTRY_CHECK'if mode=='check'else'WEAPON_REGISTRY_BENCHMARK'],'Native marker order')
 source,layout,result=[b for a,b in rows]
 typed(source,{'schema':int,'build_id':str,'configuration':str,'pointer_bits':int,'bank_count':int,'name_fingerprint':int,'family_count':int,'registry_hash':int,'metadata_fingerprint':int,'backend_avx2':bool,'max_entities':int,'role':str,'production_changed':bool})
 expected={'schema':1,'build_id':bid,'configuration':config,'pointer_bits':32,'bank_count':48,'name_fingerprint':16052901891689555383,'family_count':43,'registry_hash':0x56ad0aa0,'max_entities':1024,'role':'actual-existing-predicates','production_changed':False}
 req(all(source[k]==v for k,v in expected.items())and source['metadata_fingerprint']>0,'Actual fixed bank/source fields')
 typed(layout,{k:type(v)for k,v in LAYOUT.items()});req(all(type(x)is int for value in layout.values()if type(value)is list for x in value),'Typed source offsets');req(layout==LAYOUT,'Independent source-derived layout')
 if mode=='check':
  expected={'schema':1,'byte_start':start,'byte_count':count,'last_definition_bytes':19440,'row_selected_byte_cases':144,'state_cases':18,'recovery_pairs':count+162,'car_root_refused':True,'mask_root_accepted':True,'cache_valid_flag_ignored_by_leaf':True,'raw_fault_bank_restored':True,'actual_reset_refused':True,'reloaded':True}
  typed(result,{k:type(v)for k,v in expected.items()});req(result==expected,'Exact functional range/recovery semantics')
 else:
  typed(result,{'schema':int,'route':str,'iterations':int,'checksum':int,'all_current':bool,'bank_count':int,'logical_definition_bytes_per_check':int,'scoped_thread_user_100ns':int,'scoped_thread_kernel_100ns':int,'scoped_process_user_100ns':int,'scoped_process_kernel_100ns':int,'wall_qpc_ticks':int,'qpc_frequency':int})
  req(result['schema']==1 and result['route']==mode and result['iterations']==n and result['checksum']==n*(n+1)//2 and result['all_current']is True and result['bank_count']==48 and result['logical_definition_bytes_per_check']==933120,'Exact benchmark route/N/checksum')
  req(all(result[k]>=0 for k in result if k.endswith('_100ns'))and result['wall_qpc_ticks']>0 and result['qpc_frequency']>0,'Separate monotonic CPU/QPC')
 return {'source':source,'layout':layout,'check'if mode=='check'else'benchmark':result}

def unpack():
 directory=E/'packed';index=load(directory/'raw-index.json');verdict=load(directory/'collection-verdict.json');exact(directory/'raw-index.json',verdict['raw_index']);req(verdict['status']=='COLLECTED_FUNCTIONAL_VERIFIED'and verdict['production_changed']is False,'Collected bounded verdict');containers=[];used=set();raws={}
 req(index['lossless_reassembly_verified']is True and index['commercial_asset_payloads_retained']is False,'Retention scope')
 for ref in index['containers']:
  p=directory/ref['file'];b=exact(p,ref);req(len(b)<=700000,'Bounded raw container');c=load(p)
  req(c['schema']==1 and c['encoding']=='independent-zlib-base64-chunks'and len(c['records'])==ref['chunk_records'],'Raw container schema/count');containers.append(c)
 chunk_count=0
 for item in index['raw_files']:
  data=[];offset=0
  for ordinal,ref in enumerate(item['chunks']):
   key=(ref['container_ordinal'],ref['record_ordinal']);req(key not in used,'Unique retained chunk');used.add(key);record=containers[key[0]]['records'][key[1]]
   req(record['encoding']=='zlib+base64'and record['original_path']==item['path']and record['original_sha256']==item['sha256'],'Chunk source identity')
   req(record['ordinal']==ref['ordinal']==ordinal and record['offset']==ref['offset']==offset,'Contiguous ordered chunks')
   b=zlib.decompress(base64.b64decode(record['content'],validate=True));req(type(record['bytes'])is int and len(b)==record['bytes']==ref['bytes']and sha(b)==record['sha256']==ref['sha256'],'Exact retained block')
   req(len(b)<=262144,'Bounded raw block');data.append(b);offset+=len(b);chunk_count+=1
  result=b''.join(data);req(len(result)==item['bytes']and sha(result)==item['sha256']and result==read(item['path']),'Exact raw physical reassembly')
  req(item['path']not in raws,'Unique original raw path');raws[item['path']]={'bytes':len(result),'sha256':sha(result),'role':item['role']}
 req(len(raws)==index['raw_file_count']and sum(x['bytes']for x in raws.values())==index['raw_bytes'],'Raw index aggregate')
 req(len(used)==sum(len(c['records'])for c in containers),'No unreferenced retained chunks')
 for item in index['opaque_files']:req(item['raw_payload_retained']is False,'Opaque payload boundary');exact(item['path'],item)
 req(len(index['opaque_files'])==index['opaque_file_count'],'Opaque pin count')
 return {'raw_index':pin(directory/'raw-index.json'),'raw_files':len(raws),'chunks':chunk_count,'containers':len(containers),'opaque_hash_only_files':len(index['opaque_files']),'raw_bytes':index['raw_bytes'],'raw_descriptors':raws}

def resource(receipt,canonical,archive,names,original_names):
 req(receipt['suite']=='weapon-registry-cost'and receipt['commercial_bytes_published']is False and receipt['cleanup_passed']is True and not Path(receipt['private_directory']).exists(),'Actual private cleanup/no payload')
 req(receipt['ordered_names']==list(names)and receipt['ordered_original_zip_names']==list(original_names)and receipt['source_name_fingerprint']==16052901891689555383,'Original/VFS names explicit')
 a=receipt['archive'];req(a['archive']=='pak0.pk3'and a['archive_bytes']==archive['bytes']and a['archive_sha256']==archive['sha256'],'Original archive pin')
 req(len(receipt['resources'])==48 and {r['member']for r in receipt['resources']}==set(canonical),'Exact48 resource metadata')
 for row in receipt['resources']:
  req(set(row)=={'member','private_path','name','bytes','crc32','sha256'},'Metadata-only resource fields');expect=canonical[row['member']]
  req(type(row['bytes'])is int and type(row['crc32'])is int and row['bytes']==expect['bytes']and row['crc32']==int(expect['crc32'],16)and row['sha256']==expect['sha256'],'Actual member SHA/length/CRC')
  req(row['name']==expect['basename'].lower()and row['private_path']=='weapons/sp/'+row['name'],'Actual ENGINE lowercase naming')
 req(set(receipt['list_file'])=={'path','bytes','sha256'}and receipt['list_file']['bytes']>48,'Metadata-only private list pin')

def successful_report(path,config,verified,mode,start=0,count=19440,n=0):
 report=load(path);req(report['status']=='passed'and report['mode']==mode and same(report['inputs'],verified[config]),'Actual accepted build/report')
 steps=[x for x in report['steps']if x['phase']=='native'];req(len(steps)==1,'Exactly one accepted native child');step=steps[0]
 req(type(step['exit_code'])is int and step['exit_code']==0 and step['timed_out']is False and read(step['stderr'])==b'','Native exit/timeout/stderr')
 req(step['command']==[str(BASE/'build-v3'/config/'weapon-registry-cost.exe'),*(['check',str(start),str(count)]if mode=='check'else[mode,str(n)])],'Exact actual native argv')
 parsed=native(read(step['stdout']).decode(),config,verified[config]['manifest']['build_id'],mode,start,count,n);req(same(parsed,report['validation']),'Native independent parse vs report')
 for k in('wall_seconds','user_cpu_seconds','kernel_cpu_seconds','cpu_seconds'):
  req(type(step[k])in(int,float)and not isinstance(step[k],bool)and math.isfinite(step[k])and step[k]>=0,'Whole child metric '+k)
 req(math.isclose(step['cpu_seconds'],step['user_cpu_seconds']+step['kernel_cpu_seconds'],rel_tol=0,abs_tol=1e-10),'Whole child CPU arithmetic')
 for k in('peak_working_set_bytes','peak_pagefile_bytes'):req(type(step[k])is int and step[k]>0,'Whole child memory metric '+k)
 return report,parsed,step

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--go',action='store_true');a=ap.parse_args();req(a.go,'Root GO after timing quiet required')
 req(git('branch','--show-current').decode().strip()=='optimization/native-game-runtime','Own branch')
 req(git('rev-parse','HEAD').decode().strip()==PARENT and git('rev-parse','HEAD:src').decode().strip()==SRC and not git('diff','HEAD','--','src')and not git('ls-files','--others','--exclude-standard','--','src'),'Accepted source/parent and all protected source paths unchanged')
 retention=unpack();sys.path.insert(0,str(ROOT/'tools/tests'));import run_weapon_registry_cost_test as suite
 verified={c:suite.verify_inputs(BASE/'build-v3'/c)for c in('plain','asan')}
 packed_index=load(E/'packed/raw-index.json');collection=load(E/'packed/collection-verdict.json')
 for config,v in verified.items():
  m=v['manifest'];cp=packed_index['compiled_input_pins'][config];req(cp['manifest_sha256']==v['manifest_sha256']and cp['binary']==m['binary']and cp['compiler_input_count']==172,'Collector compiled input witnesses');req(len(m['capture'])==1 and len(m['identity']['sources'])==24,'Actual compiler/tool source closure')
  cap=m['capture'][0];actual=collections.Counter(str(Path(p).resolve()).casefold()for p in[cap['data']['Data']['Source'],*cap['data']['Data']['Includes']]);inventory=collections.Counter(p['path'].casefold()for p in cap['inputs']);req(actual==inventory and sum(inventory.values())==172 and len(inventory)==144,'Actual compiler input multiset')
 functional=load(BASE/'functional-v2/functional.json');req(functional['status']=='PASS_BOUNDED_FUNCTIONAL_COVERAGE'and len(functional['runs'])==42,'42 accepted functional batches')
 common=None;ranges={'plain':[],'asan':[]};totals={};frows=[]
 for item in functional['runs']:
  config=item['configuration'];start,end=item['start'],item['end'];req(config in ranges and type(start)is int and type(end)is int and 0<=start<end<=19440,'Typed actual range')
  req(sha(read(item['report']))==item['report_sha256'],'Functional sealed report SHA');report,parsed,step=successful_report(item['report'],config,verified,'check',start,end-start)
  value={'source':{k:v for k,v in parsed['source'].items()if k not in('build_id','configuration')},'layout':parsed['layout']}
  if common is None:common=value
  else:req(same(value,common),'Exact cross-configuration semantic bank/ABI fields')
  ranges[config].append((start,end));frows.append({'configuration':config,'start':start,'end':end,'report_sha256':item['report_sha256'],'native_exit':0,'recovery_pairs':parsed['check']['recovery_pairs']})
 for config,children in(('plain',4),('asan',38)):
  expected=[(i*4860,(i+1)*4860)for i in range(4)]if config=='plain'else[(i,min(i+512,19440))for i in range(0,19440,512)]
  req(sorted(ranges[config])==expected,'Exact complete partition '+config)
  totals[config]={'children':children,'raw_byte_cases':19440,'selected_row_cases':144*children,'state_cases':18*children,'recovery_pairs':19440+162*children};req(functional['counts'][config]==totals[config],'Functional counters reflect repeated batches')
 frozen=load(BASE/'series/formal-freeze.json');pilot=load(BASE/'series/pilot.json');formal=load(BASE/'series/formal.json')
 req(frozen['selected']==pilot['selected']==N and pilot['status']=='READY_FOR_FORMAL'and sha(read(BASE/'series/pilot.json'))==frozen['pilot_sha256'],'Preformal pilot/N freeze')
 for row in frozen['pins']:exact(row['path'],row)
 req(formal['status']=='PASS_BOUNDED_CONFIGURATION_BASELINE'and formal['production_speed_claim']is False and formal['post_inputs_unchanged']is True and len(formal['runs'])==32 and sha(read(BASE/'series/formal-freeze.json'))==formal['freeze_sha256'],'All32 formal children, no speed candidate')
 bmetrics=[];cells={};pairs={};schedule=[(route,pair,config)for route in('car','mask')for pair in range(8)for config in(('plain','asan')if pair%2==0 else('asan','plain'))]
 for row,(route,pair,config)in zip(formal['runs'],schedule):
  req(row['route']==route and type(row['pair'])is int and row['pair']==pair and row['configuration']==config and row['iterations']==N[route],'Actual32 ABBA route/config/order/N')
  req(sha(read(row['report']))==row['report_sha256']and len(read(row['report']))==row['report_bytes'],'Formal sealed report bytes')
  report,parsed,step=successful_report(row['report'],config,verified,route,n=N[route]);bench=parsed['benchmark'];req(same(bench,row['benchmark']),'Actual formal native record')
  cpu=(bench['scoped_thread_user_100ns']+bench['scoped_thread_kernel_100ns'])/1e7;wall=bench['wall_qpc_ticks']/bench['qpc_frequency'];req(cpu>=.25 and row['scoped_thread_cpu_seconds']==cpu and row['scoped_wall_seconds']==wall,'Scoped CPU floor/independent arithmetic')
  outer=load(BASE/'series'/(row['label']+'-outer.json'));req(outer['exit']==0 and outer['stderr']=='','Formal outer supervisor success');req('--reuse-build'in outer['argv']and str(BASE/'build-v3'/config)in outer['argv']and outer['argv'][-4:]==['--mode',route,'--iterations',str(N[route])],'Formal outer route/config/N')
  metric={'route':route,'pair':pair,'configuration':config,'iterations':N[route],'scoped_thread_cpu_seconds':cpu,'scoped_process_cpu_seconds':(bench['scoped_process_user_100ns']+bench['scoped_process_kernel_100ns'])/1e7,'scoped_wall_seconds':wall,'cpu_us_per_check':cpu/N[route]*1e6,'wall_us_per_check':wall/N[route]*1e6,'whole_child_cpu_seconds':step['cpu_seconds'],'whole_child_wall_seconds':step['wall_seconds'],'peak_working_set_bytes':step['peak_working_set_bytes'],'peak_pagefile_bytes':step['peak_pagefile_bytes'],'report_sha256':row['report_sha256']};bmetrics.append(metric)
 for route in('car','mask'):
  for config in('plain','asan'):
   rows=[x for x in bmetrics if x['route']==route and x['configuration']==config];us=[x['cpu_us_per_check']for x in rows];walls=[x['wall_us_per_check']for x in rows]
   cell={'children':len(rows),'iterations_per_child':N[route],'median_cpu_us_per_check':statistics.median(us),'minimum_cpu_us_per_check':min(us),'maximum_cpu_us_per_check':max(us),'median_scoped_wall_us_per_check':statistics.median(walls)};req(same(cell,formal['cells'][route+'/'+config]),'Published cell exact recomputation')
   cell.update(median_peak_working_set_bytes=statistics.median(x['peak_working_set_bytes']for x in rows),maximum_peak_working_set_bytes=max(x['peak_working_set_bytes']for x in rows),median_peak_pagefile_bytes=statistics.median(x['peak_pagefile_bytes']for x in rows),maximum_peak_pagefile_bytes=max(x['peak_pagefile_bytes']for x in rows),median_whole_child_CPU_seconds=statistics.median(x['whole_child_cpu_seconds']for x in rows),median_whole_child_wall_seconds=statistics.median(x['whole_child_wall_seconds']for x in rows));cells[route+'/'+config]=cell
  ratios=[]
  for pair in range(8):
   rows={x['configuration']:x for x in bmetrics if x['route']==route and x['pair']==pair};ratios.append(rows['asan']['scoped_thread_cpu_seconds']/rows['plain']['scoped_thread_cpu_seconds'])
  pairs[route]={'pairs':8,'ratios_ASan_over_plain':ratios,'median_paired_CPU_ratio':statistics.median(ratios),'ratio_of_cell_medians':cells[route+'/asan']['median_cpu_us_per_check']/cells[route+'/plain']['median_cpu_us_per_check'],'interpretation':'coupled configuration comparison; not production gain or isolated sanitizer factor'}
 protocol=load(BASE/'protocol/protocol.json');req(protocol['status']=='PASS_BOUNDED_PROTOCOL','Completed actual protocol')
 req([len(protocol[k])for k in('typed_refusals','input_refusals','resource_refusals','cli_refusals')]==[51,8,1,4],'Actual51/8/1/4 refusal matrix')
 req(all(r['exception']=='ValueError'for r in protocol['typed_refusals'])and len({(r['mode'],r['case'])for r in protocol['typed_refusals']})==51,'Distinct typed refusal evidence')
 for row in protocol['input_refusals']:req(row['restored_exactly']is True and sha(read(row['path']))==row['original_sha256']and len(read(row['path']))==row['original_bytes'],'Exact protocol restoration')
 req(protocol['resource_refusals'][0]['original_installation_modified']is False and protocol['resource_refusals'][0]['yielded_assets']is False and protocol['wrong_bank_private_cleanup']is True,'Wrong original-bank refusal scope')
 for row in protocol['cli_refusals']:req(row['exit']==2 and read(row['stdout'])==read(row['stderr'])==b''and row['no_original_assets_required']is True,'Actual native CLI2/empty outputs')
 canonical_path=Path(__file__).parent/'resource-bank-metadata.json';canonical_raw=load(canonical_path);req(canonical_raw['member_count']==48 and canonical_raw['PK3_count']==16 and canonical_raw['resource_payloads_written']is False,'Independent original resource inventory');canonical={x['member']:x for x in canonical_raw['source_ordered_rows']};archive=next(x for x in load(suite.PIN)['original_pk3']if x['name']=='pak0.pk3')
 contexts=[];steps=collections.Counter();failed=[]
 for path in sorted(BASE.rglob('report.json')):
  report=load(path)
  for receipt in report.get('resource_inputs',[]):
   resource(receipt,canonical,archive,suite.NAMES,suite.ORIGINAL_NAMES);req(same(load(path.parent/'resource-inputs.json'),receipt),'Exact private resource peer record');contexts.append(receipt['private_directory'])
  for step in report.get('steps',[]):steps[step['phase']]+=1
  if report['status']!='passed':failed.append({'report':str(path),'status':report['status'],'error':report.get('error'),'steps':[{'phase':x['phase'],'exit_code':x['exit_code'],'timed_out':x.get('timed_out',False)}for x in report.get('steps',[])]})
 req(len(contexts)==len(set(contexts)),'No duplicated private resource context')
 counts=collection['all_report_step_counts'];req(counts['compile_attempts']==steps['compile']and counts['link_attempts']==steps['link']and counts['native_attempts_from_report_steps']==steps['native']and counts['CLI_protocol_refusals']==4 and counts['native_attempts_including_cli_refusals']==steps['native']+4 and counts['resource_contexts']==len(contexts),'Collector raw process/resource counts')
 for config in ('plain','asan'):
  c=collection['functional']['totals'][config];a=totals[config];req(c['accepted_native_children']==a['children']and c['distinct_last_definition_byte_cases']==19440 and all(c[k]==a[k]for k in('selected_row_cases','state_cases','recovery_pairs')),'Collector functional coverage counters')
 out={'schema':1,'status':'passed','scope':'Independent byte restoration, source/input, functional and arithmetic readback; zero native jobs','source_parent':PARENT,'production_src_tree':SRC,'production_changed':False,'retention':retention,'functional':{'children':42,'totals':totals,'cross_configuration_semantic_receipt':common,'ranges':frows},'formal':{'children':32,'schedule':'8 alternating plain/asan and asan/plain pairs perroute; no discarded rows','min_scoped_CPU_seconds':min(x['scoped_thread_cpu_seconds']for x in bmetrics),'cells':cells,'pair_comparisons':pairs,'runs':bmetrics},'protocol':{'typed':51,'restored_inputs':8,'resource':1,'nativeCLI':4,'sha256':sha(read(BASE/'protocol/protocol.json'))},'resources':{'original_resource_count':48,'cleaned_contexts':len(contexts),'commercial_payload_retention':False},'all_report_step_counts':dict(steps),'nonaccepted_attempts':failed,'claims':{'full_E0035_acceptance':False,'graph_completion':False,'production_speed_gain':False,'fulltick':False,'isolated_sanitizer_overhead':False},'native_jobs_invoked':0,'input_mutations':False,'script_source':{'encoding':'utf-8','bytes':len(read(__file__)),'sha256':sha(read(__file__)),'content':read(__file__).decode()}}
 dest=E/'independent-final-readback.json';dest.write_text(json.dumps(out,indent=2,ensure_ascii=True)+'\n',encoding='utf-8',newline='\n');print(json.dumps({'status':'passed','file':str(dest),'bytes':dest.stat().st_size,'sha256':sha(read(dest)),'raw_files':retention['raw_files'],'formal_children':32,'functional_children':42,'cells':cells,'pair_comparisons':pairs}))
if __name__=='__main__':main()
