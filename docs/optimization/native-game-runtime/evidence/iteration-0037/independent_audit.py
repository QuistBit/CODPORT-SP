"""E0039 metadata-only readback. Explicit --go after root collector GO required.
No native/VM/GAME/compiler jobs, source changes, input tampering or extraction.
"""
from pathlib import Path
import argparse,base64,collections,hashlib,json,math,os,subprocess,sys,zlib
ROOT=Path(r'C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime')
E=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0037'
BASE=ROOT/'build/native-game-runtime/iteration-0037'
PARENT='7263dd1a79c7f2c479b833f9df597d49f2be6ecb'
SRC='5bb7b8dfe6028421ce9cb716b87eb7c968baf131'
TOOLS={'gsc_native_capability_test.c':'98af63442ea45761b034d13cf6152074bed8607a80ee75d65f7bd85819c5188c','run_gsc_native_capability_test.py':'cabef9e4f4eed56598ea8fcf9ae13e7a6f965c9c4fd6352dd1fe195dd55a9017'}
LINK=(0,0,1,1,1,1,0,0,0,0,1,0,1,1,1,1,0,0,0,1,1,1,1,1,0,0,0,1,0,0,1,0)
NATIVE=(0,0,1,1,1,1,0,0,0,0,1,0,1,1,1,1,0,0,0,1,1,1,0,0,0,0,0,0,0,0,1,0)
def req(v,m):
 if not v:raise ValueError(m)
def read(p):return Path(p).read_bytes()
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):
 p=Path(p).resolve();b=read(p);return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
def exact(row):
 b=read(row['path']);req(type(row['bytes'])is int and len(b)==row['bytes']and sha(b)==row['sha256'],'Exact file pin '+row['path']);return b
def unique(pairs):
 d={}
 for k,v in pairs:req(k not in d,'Duplicate JSON key '+k);d[k]=v
 return d
def decode(b):return json.loads(b,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('NonfiniteJSON '+x)))
def load(p):return decode(read(p))
def same(a,b):return json.dumps(a,sort_keys=True,allow_nan=False)==json.dumps(b,sort_keys=True,allow_nan=False)
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT).decode().strip()

def unpack(directory,expected_status):
 directory=directory.resolve();req(directory.is_relative_to(E.resolve()),'Selected collection in own evidence');index=load(directory/'raw-index.json');verdict=load(directory/'collection-verdict.json');req(verdict['status']==expected_status,'Explicit final collector status');exact(verdict['raw_index']);containers=[];used=set();raw_paths=set();raw_bytes=0
 for ref in index['containers']:
  p=directory/ref['file'];b=read(p);req(len(b)==ref['bytes']and sha(b)==ref['sha256']and len(b)<=700000,'Exact bounded container');v=decode(b);req(v['schema']==1 and v['encoding']=='independent-zlib-base64-chunks'and len(v['records'])==ref['chunk_records'],'Exact raw container schema/count');containers.append(v)
 for row in index['raw_records']:
  pieces=[];at=0
  for ordinal,ref in enumerate(row['chunks']):
   key=(ref['container_ordinal'],ref['record_ordinal']);req(key not in used,'Unique raw chunk');used.add(key);c=containers[key[0]]['records'][key[1]]
   req(c['original_path']==row['path']and c['original_sha256']==row['sha256']and c['ordinal']==ref['ordinal']==ordinal and c['offset']==ref['offset']==at and c['encoding']=='zlib+base64','Exact raw chunk identity/order');b=zlib.decompress(base64.b64decode(c['content'],validate=True));req(len(b)==c['bytes']==ref['bytes']and len(b)<=262144 and sha(b)==c['sha256']==ref['sha256'],'Exact bounded decompressed chunk');pieces.append(b);at+=len(b)
  b=b''.join(pieces);req(len(b)==row['bytes']and sha(b)==row['sha256']and b==read(row['path'])and row['path']not in raw_paths,'Physical complete raw byte equality');raw_paths.add(row['path']);raw_bytes+=len(b)
 req(len(raw_paths)==verdict['raw_files']and raw_bytes==verdict['raw_bytes']and len(used)==sum(len(c['records'])for c in containers),'Every retained raw/chunk exactly once')
 opaque=list(index['opaque_records']);parts=[];offset=0
 for ref in index.get('opaque_inventory_parts',[]):
  p=directory/ref['file'];b=read(p);req(len(b)==ref['bytes']and sha(b)==ref['sha256'],'Exact opaque inventory part');d=decode(b);req(d['schema']==1 and d['offset']==offset and len(d['records'])==ref['record_count'],'Opaque part order/count');opaque+=d['records'];offset+=len(d['records']);parts.append(pin(p))
 req(len(opaque)==verdict['opaque_files'],'All opaque files retained by hash')
 for row in opaque:req(row['raw_payload_retained']is False,'Opaque payload boundary');exact(row)
 req(verdict['commercial_game_payloads_retained']is False and verdict['experiment_accepted_by_collection']is False and verdict['startup_acceptance']is False and verdict['performance_claim']is False,'No commercial payload/implicit acceptance/performance retained');exact(index['utility']);exact(verdict['raw_log_review'])
 return {'raw_index':pin(directory/'raw-index.json'),'collection_verdict':pin(directory/'collection-verdict.json'),'raw_files':len(raw_paths),'raw_bytes':raw_bytes,'chunks':len(used),'containers':len(containers),'opaque_files':len(opaque),'opaque_parts':parts},verdict

def cleanup(resource):
 req(resource['cleanup_passed']is True and resource['stock_GSC_modified']is False and resource['original_payloads_published']is False and resource['GAME_authority']is False,'Cleaned immutable original inputs/no authority');private=Path(resource['private_directory']);req(not private.exists(),'Private directory removed');canonical=private.parent.resolve()/private.name;rows=[]
 for row in resource['resources']:
  path=Path(row['private_file']['path']);req(not path.exists()and path.parent.name==private.name and os.path.samefile(path.parent.parent,private.parent)and path.parent.resolve()==canonical,'Same actual existing Temp ancestor/member ownership without username spelling replacement');rows.append({'member':row['member'],'bytes':row['bytes'],'sha256':row['sha256'],'fnv64':row['fnv64'],'owner':row['owner'],'line':row['line'],'argc':row['argc'],'removed':True})
 req(len(rows)==2 and len(resource['archives'])==2,'Two whole stock inputs only');return {'recorded_private_directory':str(private),'canonical_private_directory':str(canonical),'source':'Read-only samefile of existing Temp ancestor + canonical removed-member parent; removed payloads not reopened','resources':rows}

def wire(report,verified,suite):
 step=report['steps'][0];req(step['phase']=='native'and step['exit_code']==0 and read(step['stderr'])==b'','Native actual exit/empty stderr');text=read(step['stdout']).decode();lines=text.splitlines();req(len(lines)==36 and [x.split(' ',1)[0]for x in lines]==['CAPABILITY_SOURCE']+['CAPABILITY_CASE']*34+['CAPABILITY_RESULT'],'Independent native marker order/count');raw=[decode(line.split(' ',1)[1])for line in lines];source,cases,result=raw[0],raw[1:-1],raw[-1]
 req(source['build_id']==verified['manifest']['build_id']and source['configuration']==verified['manifest']['identity']['configuration']and source['audit_randomfloat_tag']==30 and source['expression_randomfloat_tag']==23,'Compiled source identity/public enum values')
 for k in('runtime_construction','GAME_authority','stock_execution','numeric_semantics_claim'):req(source[k]is False,'No runtime/authority/numeric semantics claim')
 for i,row in enumerate(cases):
  req(type(row['case'])is int and row['case']==i and row['compile_ok']is True and row['runtime_permission']is False and type(row['draws'])is int and row['draws']==0,'Finite full-module compile-only rows')
  req(same(row['arguments_before'],row['arguments_after']),'Exact public syntax stable across link attempt');before,after=row['before'],row['after'];req(before['expression_committed']is False and after['expression_committed']==(row['link_ok']and after['expression_binding_available']),'Public pre/post committed policy')
  if i<32:req(row['link_ok']==bool(LINK[i])and bool(row['link_ok']and(after['audit_randomfloat_native']or after['expression_randomfloat_native']))==bool(NATIVE[i]),'Independent predeclared32-case link/native matrix')
  else:
   req(row['link_ok']is False and row['profile']==3 and row['authored_entry_bridge']is True,'Partial stock graph not admitted')
   req(before['function']==('RechamberThread'if i==32 else 'temp_bullet')and before['line']==(350 if i==32 else 563)and before['argc']==(1 if i==32 else 3),'Actual public compiler owner/site attribution')
   roots=[n for n in row['arguments_before']if n['parent']==-1];numbers=[n['number_bits']for n in row['arguments_before']if n['kind']==1]
   req([n['kind']for n in roots]==([1]if i==32 else[2,6,6]),'Independent stock argument root classes')
   if i==32:req(numbers==[0x3e4ccccd],'Actual0.2binary32 representation')
   req(row['diagnostic_line']not in(350,563),'Partial-graph link diagnostic is not full original target-preflight reproduction')
 req(result=={'schema':1,'status':'completed','authored_passed':32,'stock_compiled':2,'stock_diagnostics':2,'runtime_construction':False,'draws':0,'GAME_authority':False,'console_calls':0,'stock_payloads_published':False},'Strict finite completed component scope')
 validated=suite.validate_output(text,verified['manifest'],report['resource_inputs'][0]);req(same(validated,report['validation']),'Frozen full typed validator independent rerun agrees')
 req(math.isclose(step['cpu_seconds'],step['user_cpu_seconds']+step['kernel_cpu_seconds'],rel_tol=0,abs_tol=1e-12),'Whole process CPU arithmetic')
 return validated,{'exit_code':0,'cpu_seconds':step['cpu_seconds'],'wall_seconds':step['wall_seconds'],'peak_working_set_bytes':step['peak_working_set_bytes'],'peak_pagefile_bytes':step['peak_pagefile_bytes'],'scope':'Whole finite diagnostic child; no cost comparison, runtime or GAME timing'}

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--go',action='store_true');parser.add_argument('--packed',type=Path,required=True);parser.add_argument('--collector-status',default='COLLECTED_LOSSLESS_METADATA_ONLY');args=parser.parse_args();req(args.go,'Explicit root collector GO required')
 req(git('branch','--show-current')=='optimization/native-game-runtime'and git('rev-parse','HEAD:src')==SRC and not git('diff','--name-only','HEAD','--','src')and not git('ls-files','--others','--exclude-standard','--','src'),'Own branch/unchanged entire accepted production source')
 for name,value in TOOLS.items():req(sha(read(ROOT/'tools/tests'/name))==value,'Final reviewed frozen tool '+name)
 retention,collection=unpack(args.packed,args.collector_status);sys.path.insert(0,str(ROOT/'tools/tests'));import run_gsc_native_capability_test as suite
 rows=[];common=None;contexts=[]
 for config in('plain','asan'):
  directory=BASE/'components'/config;verified=suite.verify_inputs(directory);manifest=verified['manifest'];req(manifest['identity']['configuration']==config and manifest['identity']['asan']is(config=='asan')and len(manifest['capture'])==4,'Actual intended configuration/four translation units');count=0
  for row in manifest['capture']:
   exact(row['record']);req(same(load(row['record']['path']),row['data']),'Exact compiler dependency data');actual=collections.Counter(str(Path(p).resolve()).casefold()for p in[row['data']['Data']['Source'],*row['data']['Data']['Includes']]);declared=collections.Counter(p['path'].casefold()for p in row['inputs']);req(actual==declared,'Actual compiler Source/Includes multiset');count+=len(row['inputs'])
  built=load(directory/'report.json');req(built['status']=='passed'and len(built['steps'])==5 and [x['phase']for x in built['steps']]==['compile']*4+['link']and all(x['exit_code']==0 for x in built['steps']),'Four actual compile/one link per configuration')
  report_path=BASE/'functional'/config/'report.json';report=load(report_path);req(report['status']=='passed'and same(report['inputs'],verified)and len(report['steps'])==1 and len(report['resource_inputs'])==1,'Accepted exact functional report');resource=report['resource_inputs'][0];req(same(load(report_path.parent/'resource-inputs.json'),resource),'Actual resource lifetime peer receipt');lifetime=cleanup(resource);contexts.append(lifetime['canonical_private_directory']);validated,accounting=wire(report,verified,suite);norm={'source':{k:v for k,v in validated['source'].items()if k not in('build_id','configuration')},'cases':validated['cases'],'result':validated['result']}
  if common is None:common=norm
  else:req(same(common,norm),'Exact semantic native rows across plain/ASan')
  rows.append({'configuration':config,'manifest':pin(directory/'gsc-native-capability-manifest.json'),'report':pin(report_path),'compiler_TUs':4,'compiler_input_contexts':count,'lifetime':lifetime,'native_rows':validated,'accounting':accounting})
 req(len(set(contexts))==2,'Two distinct actual cleaned temporary contexts')
 protocol_path=BASE/'protocol/protocol.json';p=load(protocol_path);req(p['status']=='passed'and p['typed_negative_count']==186 and len(p['negatives'])==186 and all(x['status']=='refused'for x in p['negatives'])and p['input_tamper_count']==4 and len(p['restorations'])==4 and p['native_cli_refusals']==2 and len(p['CLI'])==2 and p['restoration_passed']is True and p['original_assets_modified']is False and p['production_sources_modified']is False and p['cross_configuration_metadata_equal']is True and p['runtime_construction']is False and p['GAME_authority']is False,'Actual186/4/2 protocol/zero-runtime scope')
 for row in p['restorations']:req(row['refused']is True and row['exact_restoration']is True and sha(read(row['path']))==row['original_sha256'],'Exact local input restoration')
 for row in p['CLI']:req(row['exit_code']==2 and read(row['stdout'])==read(row['stderr'])==b'','Actual native argc refusal/empty outputs')
 archive_path=E/'original-archive-readback.json';archive=load(archive_path);req(archive['status']=='PASS_EXACT_16_ORIGINAL_PK3_IDENTITIES'and archive['resource_payloads_written']is False and archive['GAME_execution']is False,'Root final read-only original archive proof scope');reference=decode(exact(archive['reference']));golden={r['name']:(r['bytes'],r['sha256'])for r in reference['original_pk3']};observed={r['archive']:(r['archive_bytes'],r['archive_sha256'])for r in archive['archives']};req(len(golden)==len(archive['archives'])==16 and observed==golden,'All16 final reported archive identities match pinned existing inventory')
 boundary=load(E/'source-boundary.json');req(boundary['production_src_tree']==SRC and boundary['production_changed']is False and boundary['native_or_compiler_jobs_invoked']==0,'Separate source-only audit scope')
 for row in boundary['sources']:
  b=exact(row);req(git('rev-parse',PARENT+':'+row['file'])==row['Git_blob']and sha(b.replace(b'\r\n',b'\n'))==row['Git_LF_sha256'],'Actual source raw/published Git bridge')
  for body in row['body_spans']:req(sha(b[body['raw_offset']:body['raw_offset']+body['raw_bytes']])==body['raw_sha256'],'Exact production function span witness')
 out={'schema':1,'status':'passed','scope':'Independent physical-byte/provenance/finite public compiler/link audit readback, not native execution or numeric implementation acceptance','source_parent':PARENT,'production_src_tree':SRC,'production_changed':False,'retention':retention,'components':rows,'cross_configuration_native_metadata_equal':True,'protocol':{'report':pin(protocol_path),'typed_negatives':186,'local_restorations':4,'actual_CLI_refusals':2},'source_boundary':pin(E/'source-boundary.json'),'original_archive_readback':{'receipt':pin(archive_path),'reference':archive['reference'],'identities_compared':16,'large_archive_hashing_repeated_by_auditor':False},'claims':{'full_Session_capability_reproduction':False,'runtime_construction':False,'draws_executed':False,'original_stock_execution':False,'general_numeric_implementation':False,'magicbullet_implementation':False,'full_campaign':False,'performance':False,'fulltick':False},'native_jobs_invoked_by_auditor':0,'input_mutations':False,'script_source':{'encoding':'utf-8','bytes':len(read(__file__)),'sha256':sha(read(__file__)),'content':read(__file__).decode()}}
 destination=E/'independent-final-readback.json';destination.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps({'status':'passed','output':pin(destination),'raw_files':retention['raw_files'],'components':2,'typed_sites':68,'production_changed':False}))
if __name__=='__main__':main()
