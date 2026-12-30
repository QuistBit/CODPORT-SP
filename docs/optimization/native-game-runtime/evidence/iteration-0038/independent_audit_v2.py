"""E0040 metadata-only final readback; execute only with explicit root --go.
No native/retail/GAME/compiler jobs or extraction. Historical Windows inputs.
"""
from pathlib import Path
import argparse,base64,collections,hashlib,json,math,os,subprocess,sys,zlib
ROOT=Path(r'C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime')
E=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0038'
BASE=ROOT/'build/native-game-runtime/iteration-0038'
SRC='5bb7b8dfe6028421ce9cb716b87eb7c968baf131'
TOOLS={'randomfloat_native_oracle_test.c':'9220afe7a349f028a7c7548b7a08c0a9fc3b87d87c0ed39f4e7e2ec3e28739a7','run_randomfloat_native_oracle_test.py':'8eac0439ad6f5d1029fe02cab78213501b17329cda1f49e7792c7adad0d04dff'}
def req(v,m):
 if not v:raise ValueError(m)
def read(p):return Path(p).read_bytes()
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):
 p=Path(p).resolve();b=read(p);return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
def exact(row):
 b=read(row['path']);req(len(b)==row['bytes']and sha(b)==row['sha256'],'Exact file pin '+row['path']);return b
def unique(pairs):
 d={}
 for k,v in pairs:req(k not in d,'Duplicate JSON key '+k);d[k]=v
 return d
def decode(b):return json.loads(b,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('NonfiniteJSON '+x)))
def load(p):return decode(read(p))
def same(a,b):return json.dumps(a,sort_keys=True,allow_nan=False)==json.dumps(b,sort_keys=True,allow_nan=False)
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT).decode().strip()

def unpack(directory,status):
 directory=directory.resolve();req(directory.is_relative_to(E.resolve()),'Own selected evidence collection');idx=load(directory/'raw-index.json');verdict=load(directory/'collection-verdict.json');req(verdict['status']==status,'Explicit accepted metadata collector status');exact(verdict['raw_index']);containers=[];used=set();rawpaths=set();total=0
 for r in idx['containers']:
  b=read(directory/r['file']);req(len(b)==r['bytes']and sha(b)==r['sha256']and len(b)<=700000,'Exact bounded raw container');v=decode(b);req(v['schema']==1 and v['encoding']=='independent-zlib-base64-chunks'and len(v['records'])==r['chunk_records'],'Raw container count/schema');containers.append(v)
 for r in idx['raw_files']:
  parts=[];offset=0
  for i,ref in enumerate(r['chunks']):
   key=(ref['container_ordinal'],ref['record_ordinal']);req(key not in used,'Unique raw chunk');used.add(key);c=containers[key[0]]['records'][key[1]];req(c['original_path']==r['path']and c['original_sha256']==r['sha256']and c['ordinal']==ref['ordinal']==i and c['offset']==ref['offset']==offset and c['encoding']=='zlib+base64','Raw chunk identity/order');b=zlib.decompress(base64.b64decode(c['content'],validate=True));req(len(b)==c['bytes']==ref['bytes']and len(b)<=262144 and sha(b)==c['sha256']==ref['sha256'],'Exact raw decompressed chunk');parts.append(b);offset+=len(b)
  b=b''.join(parts);req(len(b)==r['bytes']and sha(b)==r['sha256']and b==read(r['path'])and r['path']not in rawpaths,'Complete physical raw file equality');rawpaths.add(r['path']);total+=len(b)
  path=Path(r['path']).resolve();req((path.is_relative_to(ROOT.resolve())or path.is_relative_to(Path(__file__).parent.resolve()))and path.suffix.lower()in('.json','.log','.py','.md','.c','.h','.inc','.rsp'),'Explicit retained metadata/source path and suffix, no original DLL/GSC/BSP/disassembly payload')
 req(len(rawpaths)==idx['raw_file_count']and total==idx['raw_bytes']and len(used)==sum(len(c['records'])for c in containers),'Every retained raw/chunk exactly once')
 opaque=list(idx['opaque_files']);parts=[];offset=0
 for r in idx.get('opaque_inventory_parts',[]):
  b=read(directory/r['file']);req(len(b)==r['bytes']and sha(b)==r['sha256'],'Exact opaque inventory part');d=decode(b);req(d['schema']==1 and d['offset']==offset and len(d['records'])==r['record_count'],'Opaque inventory order/count');opaque+=d['records'];offset+=len(d['records']);parts.append(pin(directory/r['file']))
 for r in opaque:req(r['raw_payload_retained']is False,'No opaque payload retention');exact(r)
 req(len(opaque)==idx['opaque_file_count']and idx['commercial_asset_payloads_retained']is False and idx['original_DLL_or_GSC_payload_retained']is False,'No original commercial payload retained')
 review_path=E/'raw-log-review.json';review=load(review_path);req(review['status']=='reviewed'and len(review['logs'])==28,'All28 logs have declared root review')
 for r in review['logs']:exact(r);req(r['approved_for_lossless_retention']is True and r['contains_original_script_or_asset_payload']is False,'Exact all-log original-payload review')
 req({str(Path(p).resolve())for p in rawpaths if Path(p).suffix.lower()=='.log'}=={str(Path(r['path']).resolve())for r in review['logs']},'All and only28 approved logs losslessly retained')
 return {'raw_index':pin(directory/'raw-index.json'),'verdict':pin(directory/'collection-verdict.json'),'raw_files':len(rawpaths),'raw_bytes':total,'containers':len(containers),'chunks':len(used),'opaque_hash_only_files':len(opaque),'opaque_inventory_parts':parts,'raw_log_review':pin(review_path)}

def resource_lifetime(r,spec):
 req(r['cleanup_passed']is True and r['commercial_payloads_published']is False and r['original_file_modified']is False and r['original_GAME_authority']is False and r['post_original_check_passed']is True and r['post_private_check_passed']is True and r['private_file_read_only_during_child']is True,'Checked original/private bytes and cleanup on actual outcome');req(r['original']==r['original_after']==spec['original'],'Exact original before/after identity');exact(r['original']);private=Path(r['private_directory']);file=Path(r['private_file']['path']);req(not private.exists()and not file.exists(),'Private directory/member removed');req(private.name==file.parent.name and os.path.samefile(private.parent,file.parent.parent)and private.resolve()==file.parent.resolve()==Path(r['resolved_private_directory']),'Long/8.3 Temp spelling binds actual existing ancestor and removed member');req(r['private_file']['bytes']==r['private_after']['bytes']==spec['original']['bytes']and r['private_file']['sha256']==r['private_after']['sha256']==spec['original']['sha256'],'Private copy exact before/after original content')
 return {'recorded_private_directory':str(private),'canonical_private_directory':str(private.resolve()),'original_before_after':r['original'],'private_bytes':r['private_file']['bytes'],'private_sha256':r['private_file']['sha256'],'post_checks_passed':True,'removed':True,'commercial_payload_retained':False}

def wire(report,verified,mode,suite):
 step=report['steps'][0];req(step['phase']=='native'and step['exit_code']==0 and step['timed_out']is False and read(step['stderr'])==b''and step['timeout_seconds']==60,'Owned finite child exit/empty stderr');lines=read(step['stdout']).decode().splitlines();markers=['ORACLE_SOURCE','ORACLE_IMAGE']+([]if mode=='inspect'else['ORACLE_GUARD']*16+['ORACLE_CELL']*192)+['ORACLE_RESULT'];req([s.split(' ',1)[0]for s in lines]==markers,'Independent wire phase/order/count');rows=[decode(s.split(' ',1)[1])for s in lines];source,image,result=rows[0],rows[1],rows[-1]
 req(source['build_id']==verified['manifest']['build_id']and source['configuration']==verified['manifest']['identity']['configuration']and source['mode']==mode and source['GAME_authority']is False and source['original_getter_coercion_claim']is False and source['original_ambient_FP_claim']is False and source['retail_instrumented']is False,'Conditional actual source identity/limits');req(image['preferred_base']==0x20000000 and image['verified_ranges']==6 and image['load_flag']==1 and image['DllMain_called']is False and image['import_resolution_requested']is False and image['GAME_init_called']is False,'Actual closed preferred image/no initialization')
 expected_calls=0 if mode=='inspect'else 1536 if mode=='smoke'else 6291456
 req(result['native_calls']==result['original_native_entry_calls']==expected_calls and result['vmMain_calls']==(0 if mode=='inspect'else 1)and result['world_startup_calls']==0 and result['module_unloaded']is True and result['GAME_init_called']is False and result['original_GetFloat_conversion_proved']is False and result['retail_instrumented']is False and result['speed_claim']is False,'Actual entry/scalar counts, unload and explicit no-world scope')
 if mode!='inspect':
  cells=rows[18:-1];req(len(cells)==192,'16bounds times12FP profiles');count=8 if mode=='smoke'else 32768
  for i,row in enumerate(cells):
   req(type(row['case'])is int and row['case']==i//12 and row['pc']==(24,53,64)[i%12//4]and row['rounding']==i%4 and row['draws']==row['native_calls']==row['get_calls']==row['set_calls']==count,'Independent cell ordering/all15-bit draw counts');req(row['native_hash']==row['port_hash']and row['cw_preserved']is True and row['stack_balanced']is True and row['tag_empty']is True and row['caller_environment_restored']is True,'Actual numerical/ABI invariants');req(row['mxcsr_before']==row['mxcsr_after']and row['caller_cw_before']==row['caller_cw_after']and row['sticky_flags_observed']in(0,32),'Control state preserved, precision sticky separately observed')
 validated=suite.validate_output('\n'.join(lines)+'\n',mode,verified['manifest'],report['resource_inputs'][0]);req(same(validated,report['validation']),'Frozen strict typed validator and independent rational checksum rerun agree');req(math.isclose(step['cpu_seconds'],step['user_cpu_seconds']+step['kernel_cpu_seconds'],rel_tol=0,abs_tol=1e-12),'Whole finite child CPU arithmetic')
 return validated,{'cpu_seconds':step['cpu_seconds'],'wall_seconds':step['wall_seconds'],'peak_working_set_bytes':step['peak_working_set_bytes'],'peak_pagefile_bytes':step['peak_pagefile_bytes'],'scope':'Whole finite diagnostic child; not server tick or speed comparison'}

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--go',action='store_true');parser.add_argument('--packed',type=Path,required=True);parser.add_argument('--collector-status',default='COLLECTED_COMPONENT_PROOF_VERIFIED');parser.add_argument('--typed-count',type=int,required=True);parser.add_argument('--tamper-count',type=int,required=True);parser.add_argument('--cli-count',type=int,required=True);args=parser.parse_args();req(args.go,'Explicit root GO after final collection required')
 req(git('branch','--show-current')=='optimization/native-game-runtime'and git('rev-parse','HEAD:src')==SRC and not git('diff','--name-only','HEAD','--','src')and not git('ls-files','--others','--exclude-standard','--','src'),'Own branch/whole accepted production source unchanged')
 for name,value in TOOLS.items():req(sha(read(ROOT/'tools/tests'/name))==value,'Final reviewed frozen tool '+name)
 retention=unpack(args.packed,args.collector_status);sys.path.insert(0,str(ROOT/'tools/tests'));import run_randomfloat_native_oracle_test as suite
 builds=[];runs=[];contexts=[];common={};native_total=0;vm_total=0
 for config in('plain','asan'):
  directory=BASE/'components'/config;v=suite.verify_inputs(directory);m=v['manifest'];req(m['identity']['configuration']==config and m['identity']['asan']is(config=='asan'),'Actual intended compiler configuration');cap=m['capture'];exact(cap['record']);req(same(load(cap['record']['path']),cap['data']),'Exact compiler dependency data');actual=collections.Counter(str(Path(p).resolve()).casefold()for p in[cap['data']['Data']['Source'],*cap['data']['Data']['Includes']]);declared=collections.Counter(r['path'].casefold()for r in cap['inputs']);req(actual==declared,'Actual primary/Include multiset')
  spec=m['identity']['original_spec'];req(spec['preferred_base']==0x20000000 and spec['TLS_directory_zero']is True and len(spec['regions'])==6 and len(spec['closed_region_relocations'])==20,'Actual original6closedregions/20HIGHLOW/TLS0 source witness');built=load(directory/'report.json');req(built['status']=='passed'and [s['phase']for s in built['steps']]==['compile','link']and all(s['exit_code']==0 for s in built['steps']),'One actual compile/link per configuration');builds.append({'configuration':config,'manifest':pin(directory/'randomfloat-native-oracle-manifest.json'),'compiler_TUs':1,'compiler_input_contexts':len(cap['inputs']),'original_spec':spec})
  for mode in('inspect','smoke','full'):
   p=BASE/mode/config/'report.json';r=load(p);req(r['status']=='passed'and r['mode']==mode and same(r['inputs'],v)and len(r['steps'])==len(r['resource_inputs'])==1,'Accepted exact mode/config report');req(same(load(p.parent/'resource-inputs.json'),r['resource_inputs'][0]),'Actual resource lifetime peer receipt');lifetime=resource_lifetime(r['resource_inputs'][0],spec);contexts.append(lifetime['canonical_private_directory']);validated,accounting=wire(r,v,mode,suite);norm={'image':validated['image'],'guards':validated['guards'],'cells':[{k:value for k,value in row.items()if k not in('mxcsr_before','mxcsr_after','caller_cw_before','caller_cw_after')}for row in validated['cells']],'result':validated['result']}
   if mode in common:req(same(common[mode],norm),'Cross-configuration exact payload/conditional FP semantics; caller baseline independently preserved')
   else:common[mode]=norm
   native_total+=validated['result']['native_calls'];vm_total+=validated['result']['vmMain_calls'];runs.append({'configuration':config,'mode':mode,'report':pin(p),'lifetime':lifetime,'validation':validated,'accounting':accounting})
 req(len(set(contexts))==6 and native_total==12585984 and vm_total==4,'Six distinct removed original copy contexts; exact total conditional calls')
 protocol_path=BASE/'protocol/protocol.json';p=load(protocol_path);req(p['status']=='passed'and p['typed_negative_count']==args.typed_count==202 and p['input_tamper_count']==args.tamper_count==4 and p['native_CLI_refusals']==args.cli_count==2 and p['native_missing_DLL_refusals']==2 and p['restoration_passed']is True and p['original_inputs_modified']is False and p['production_sources_modified']is False and p['cross_configuration_equal']is True,'Declared202/4/2/2 final protocol/restoration scope')
 req(p['cross_configuration_normalized_fields']==['source.build_id','source.configuration','source.fixture_sanitized','cells[].caller_cw_before','cells[].caller_cw_after','cells[].mxcsr_before','cells[].mxcsr_after'],'Only exact declared seven cross-configuration fields normalized')
 req(len(p['negatives'])==202 and all(r['status']=='refused'for r in p['negatives'])and len({(r['configuration'],r['case'])for r in p['negatives']})==202,'Actual unique typed refusal cases')
 req(len(p['restorations'])==4 and len(p['CLI'])==len(p['missing_DLL'])==2,'Actual finite local/no-load refusal matrix')
 for r in p['restorations']:req(r['refused']is True and r['exact_restoration']is True,'Each local input refused/restored');exact(r['input'])
 for r in p['CLI']:req(r['exit_code']==2 and r['original_DLL_context_created']is False and exact(r['stdout'])==exact(r['stderr'])==b'','Native bad-mode CLI refuses before original context')
 for r in p['missing_DLL']:
  step=r['step'];req(step['exit_code']==3 and step['timed_out']is False and read(step['stderr'])==b''and r['original_DLL_context_created']is False,'Actual missing-copy refusal with no original context');lines=read(step['stdout']).decode().splitlines();req([s.split(' ',1)[0]for s in lines]==['ORACLE_SOURCE','ORACLE_REFUSED','ORACLE_RESULT'],'Missing-copy exact no-image wire');raw=[decode(s.split(' ',1)[1])for s in lines];req(same(raw[1],r['refusal'])and same(raw[2],r['result'])and raw[1]['reason']=='exact private file identity'and raw[1]['native_calls']==0 and raw[2]['native_calls']==raw[2]['original_native_entry_calls']==raw[2]['vmMain_calls']==raw[2]['world_startup_calls']==0 and raw[2]['actual_handoff']is False and raw[2]['code_verified']is False,'No binder/scalar/world call before missing original copy refusal')
 boundary=load(E/'source-boundary.json');req(boundary['production_src_tree']==SRC and boundary['production_changed']is False and boundary['native_or_compiler_jobs_invoked']==0,'Separate source-only proof scope')
 for row in boundary['sources']:
  b=exact(row);req(git('rev-parse','HEAD:'+row['file'])==row['Git_blob']and sha(b.replace(b'\r\n',b'\n'))==row['Git_LF_sha256'],'Exact raw/Git source bridge')
  for f in row['body_spans']:req(sha(b[f['raw_offset']:f['raw_offset']+f['raw_bytes']])==f['raw_sha256'],'Exact current function source span')
 out={'schema':1,'status':'passed','scope':'Independent exact retained metadata/compiled source/conditional original scalar arithmetic proof readback, not native execution by this auditor','production_src_tree':SRC,'production_changed':False,'retention':retention,'builds':builds,'runs':runs,'conditional_original_scalar_calls':native_total,'actual_vmMain13_handoffs':vm_total,'world_startup_calls':0,'resource_contexts_removed':6,'cross_configuration_conditional_payloads_equal':True,'protocol':{'report':pin(protocol_path),'typed_negative_count':args.typed_count,'input_tamper_count':args.tamper_count,'native_cli_refusals':args.cli_count},'source_boundary':pin(E/'source-boundary.json'),'claims':{'all_float32_inputs_exhaustively_tested':False,'all_32bit_rng_seeds_exhaustively_tested':False,'original_GetFloat_conversion':False,'original_ambient_FP_policy':False,'original_DLL_ASan_instrumented':False,'real_port_Game_or_Session_authority':False,'production_numeric_capability_implemented':False,'full_campaign_or_tick':False,'performance':False},'native_jobs_invoked_by_auditor':0,'input_mutations':False,'script_source':{'encoding':'utf-8','bytes':len(read(__file__)),'sha256':sha(read(__file__)),'content':read(__file__).decode()}}
 out['protocol']['native_missing_DLL_refusals']=2
 out['reader_attempts']=[{'attempt':1,'status':'metadata_schema_adapter_failed','reason':'E0040 uses original_DLL_or_GSC_payload_retained instead of the earlier GSC/BSP field','source':pin(Path(__file__).with_name('independent_audit.py')),'log':pin(Path(__file__).with_name('independent-audit-attempt1.log')),'native_jobs_invoked':0,'frozen_packed_source_modified':False},{'attempt':2,'status':'passed','source':pin(__file__),'native_jobs_invoked':0}]
 destination=E/'independent-final-readback.json';destination.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps({'status':'passed','output':pin(destination),'raw_files':retention['raw_files'],'original_scalar_calls':native_total,'production_changed':False}))
if __name__=='__main__':main()
